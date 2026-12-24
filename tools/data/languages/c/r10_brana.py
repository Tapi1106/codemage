"""C, oblast 10: Brána Programů. Celé programy, scanf a jeho návratová hodnota, formáty printf."""
from kit import code, hide, io, show


def fill(c):
    c.program("r10_kovarna", "forgemaster", ("Uhlí na ingoty", "Coal for ingots"),
        ("Na každý ingot spálím tři lopaty uhlí. Oprav načítání počtu ingotů. Pro vstup 4 má program vypsat „ingoty: 4“ a na druhý řádek „uhli: 12“. Čísla se mění podle vstupu.",
         "Every ingot takes three shovels of coal. Fix how the program reads the number of ingots. For input 4, print “ingoty: 4” and then “uhli: 12” on the next line. The numbers depend on the input."),
        starter=code(r"""
            #include <stdio.h>

            int main(void) {
                int ingoty = 0;
                scanf("%d", ingoty);
                printf("ingoty: %d\n", ingoty);
                printf("uhli: %d\n", ingoty * 3);
                return 0;
            }
        """),
        solution=code(r"""
            #include <stdio.h>

            int main(void) {
                int ingoty = 0;
                scanf("%d", &ingoty);
                printf("ingoty: %d\n", ingoty);
                printf("uhli: %d\n", ingoty * 3);
                return 0;
            }
        """),
        tests=[io("4\n", "ingoty: 4\nuhli: 12\n"), io("11\n", "ingoty: 11\nuhli: 33\n"), io("0\n", "ingoty: 0\nuhli: 0\n", False)],
        hints=[("Podívej se, co dostane scanf jako druhou věc.", "Look at what scanf gets as its second argument."),
               ("scanf potřebuje vědět, kam zapsat. Proto dostává adresu proměnné, ne její hodnotu.",
                "scanf needs to know where to write. That is why it takes the address of the variable, not its value.")])

    c.program("r10_q01", "courier", ("Kolik vozů přistavit", "How many wagons to bring"),
        ("Vezu balíky z brány do města. Na vstupu je počet balíků a pak jejich nezáporné celočíselné hmotnosti v kilogramech. Vypiš celkovou hmotnost a nejmenší potřebný počet vozů ve formátu „celkem: 120 kg“ a na dalším řádku „vozu: 2“. Jeden vůz uveze 100 kg a náklad se dá libovolně rozdělit. Pro nulový náklad vypiš nula vozů.",
         "I haul parcels from the gate to town. The input gives the parcel count followed by their non-negative whole-number weights in kilograms. Print the total weight and the minimum number of wagons, for example “celkem: 120 kg” and “vozu: 2” on separate lines. One wagon holds 100 kg and the load can be divided freely. A load of zero needs no wagons."),
        starter=code(r"""
            #include <stdio.h>

            int main(void) {
                int pocet = 0;
                scanf("%d", &pocet);
                int celkem = 0;
                // tady načti váhy a sečti je
                int vozu = 0;
                printf("celkem: %d kg\n", celkem);
                printf("vozu: %d\n", vozu);
                return 0;
            }
        """),
        solution=code(r"""
            #include <stdio.h>

            int main(void) {
                int pocet = 0;
                scanf("%d", &pocet);
                int celkem = 0;
                for (int i = 0; i < pocet; i++) {
                    int vaha = 0;
                    scanf("%d", &vaha);
                    celkem += vaha;
                }
                int vozu = (celkem + 99) / 100;
                printf("celkem: %d kg\n", celkem);
                printf("vozu: %d\n", vozu);
                return 0;
            }
        """),
        tests=[io("3\n40 50 30\n", "celkem: 120 kg\nvozu: 2\n"), io("2\n50 50\n", "celkem: 100 kg\nvozu: 1\n"),
               io("0\n", "celkem: 0 kg\nvozu: 0\n", False), io("1\n201\n", "celkem: 201 kg\nvozu: 3\n", False)],
        hints=[("Kolik balíků přijde, víš z prvního čísla. Přesně tolikrát pak volej scanf.",
                "The first number tells you how many parcels come. Call scanf exactly that many times."),
               ("Celočíselné dělení zaokrouhluje dolů. Když před dělením přičteš o jedno méně než dělitel, zaokrouhlí nahoru.",
                "Whole-number division rounds down. Add one less than the divisor before dividing and it rounds up.")])

    c.program("r10_q02", "linker", ("Cena řetězu", "The price of a chain"),
        ("Za řetěz účtuju podle počtu článků. Na vstupu je cena jednoho článku s desetinnou tečkou a pak celočíselný počet článků. Vypiš celkovou cenu ve formátu „cena: 10.00“. Vždy vypiš dvě desetinná místa.",
         "I charge by the link. The input gives the price of one link with a decimal point, followed by the whole-number count of links. Print the total price in the format “cena: 10.00”, always with two decimal places."),
        starter=code(r"""
            #include <stdio.h>

            int main(void) {
                double clanek = 0.0;
                int pocet = 0;
                // tady načti obě čísla
                printf("cena: %d\n", pocet);
                return 0;
            }
        """),
        solution=code(r"""
            #include <stdio.h>

            int main(void) {
                double clanek = 0.0;
                int pocet = 0;
                scanf("%lf %d", &clanek, &pocet);
                printf("cena: %.2f\n", clanek * pocet);
                return 0;
            }
        """),
        tests=[io("2.5 4\n", "cena: 10.00\n"), io("0.75 3\n", "cena: 2.25\n"), io("12.5 0\n", "cena: 0.00\n", False),
               io("1.1 7\n", "cena: 7.70\n", False)],
        hints=[("Každý typ má ve scanf vlastní značku. Desetinné číslo typu double není %d.",
                "Every type has its own mark in scanf. A double is not %d."),
               ("Pro double se čte %lf a vypisuje %f. Počet desetinných míst napíšeš mezi % a f s tečkou.",
                "A double is read with %lf and printed with %f. The number of decimals goes between % and f after a dot.")])

    c.predict("r10_q03", "forgemaster", ("Předpověz: štítky na bedny", "Predict: labels for crates"),
        ("Razím štítky na bedny a záleží mi na každé mezeře. Číslo mezi % a d je nejmenší šířka, minus zarovná doleva a nula doplní nuly. Co program vypíše?",
         "I stamp labels for crates and every space matters to me. The number between % and d is the minimum width, a minus aligns to the left and a zero pads with zeros. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int bedna = 7;
                printf("[%4d]\n", bedna);
                printf("[%-4d]\n", bedna);
                printf("[%04d]\n", bedna);
                printf("[%.2f]\n", 3.14159);
                printf("%c%c\n", 'A', 'A' + 2);
                return 0;
            }
        """), "[   7]\n[7   ]\n[0007]\n[3.14]\nAC",
        hints=[("Šířka čtyři znamená, že mezi závorkami budou aspoň čtyři znaky.", "Width four means there are at least four characters between the brackets."),
               ("Znak je v C také číslo. Písmeno o dvě dál dostaneš přičtením dvojky.", "A character is a number in C too. Adding two gives the letter two places further.")])

    c.program("r10_q04", "courier", ("Nejtěžší zásilka dne", "The heaviest delivery of the day"),
        ("Hmotnosti balíků ti diktuju až do konce vstupu. Jsou to kladná celá čísla. Vypiš počet balíků a hmotnost nejtěžšího ve formátu „pocet: 3“ a na druhém řádku „nejtezsi: 45“. Když nepřijde žádný balík, obě čísla jsou 0.",
         "I will read out parcel weights until the input ends. They are positive integers. Print the parcel count and the heaviest weight in the format “pocet: 3” and “nejtezsi: 45” on separate lines. If there are no parcels, both numbers are 0."),
        starter=code(r"""
            #include <stdio.h>

            int main(void) {
                int pocet = 0;
                int nejtezsi = 0;
                int vaha = 0;
                if (scanf("%d", &vaha) == 1) {
                    pocet = 1;
                    nejtezsi = vaha;
                }
                printf("pocet: %d\n", pocet);
                printf("nejtezsi: %d\n", nejtezsi);
                return 0;
            }
        """),
        solution=code(r"""
            #include <stdio.h>

            int main(void) {
                int pocet = 0;
                int nejtezsi = 0;
                int vaha = 0;
                while (scanf("%d", &vaha) == 1) {
                    pocet++;
                    if (vaha > nejtezsi) {
                        nejtezsi = vaha;
                    }
                }
                printf("pocet: %d\n", pocet);
                printf("nejtezsi: %d\n", nejtezsi);
                return 0;
            }
        """),
        tests=[io("12 45 30\n", "pocet: 3\nnejtezsi: 45\n"), io("8\n", "pocet: 1\nnejtezsi: 8\n"),
               io("", "pocet: 0\nnejtezsi: 0\n", False), io("3\n9\n2\n9\n1\n", "pocet: 5\nnejtezsi: 9\n", False)],
        hints=[("Šablona přečte jen první váhu. Čtení se má opakovat.", "The template reads only the first weight. The reading has to repeat."),
               ("scanf vrací, kolik hodnot se mu povedlo načíst. Cyklus běží, dokud je to 1.",
                "scanf returns how many values it managed to read. The loop runs while that is 1.")])

    c.program("r10_q05", "translator", ("Počty v cizím zápisu", "Sums in a foreign hand"),
        ("Kupci z jihu mi posílají příklady jako „7 + 5“ nebo „9+1“. Mezery kolem operátoru jsou volitelné. Na vstupu jsou dvě celá čísla a mezi nimi +, - nebo *. Vypiš jen výsledek. Program teď zaměňuje mezeru za operátor.",
         "Merchants from the south send me sums like “7 + 5” or “9+1”. Spaces around the operator are optional. The input has two integers with +, - or * between them. Print only the result. The program currently mistakes a space for the operator."),
        starter=code(r"""
            #include <stdio.h>

            int main(void) {
                int a = 0;
                int b = 0;
                char znak = ' ';
                scanf("%d%c%d", &a, &znak, &b);
                if (znak == '+') {
                    printf("%d\n", a + b);
                } else if (znak == '-') {
                    printf("%d\n", a - b);
                } else if (znak == '*') {
                    printf("%d\n", a * b);
                }
                return 0;
            }
        """),
        solution=code(r"""
            #include <stdio.h>

            int main(void) {
                int a = 0;
                int b = 0;
                char znak = ' ';
                scanf("%d %c %d", &a, &znak, &b);
                if (znak == '+') {
                    printf("%d\n", a + b);
                } else if (znak == '-') {
                    printf("%d\n", a - b);
                } else if (znak == '*') {
                    printf("%d\n", a * b);
                }
                return 0;
            }
        """),
        tests=[io("7 + 5\n", "12\n"), io("20 - 33\n", "-13\n"), io("6 * 7\n", "42\n", False), io("9+1\n", "10\n", False)],
        hints=[("%c vezme úplně další znak, ať je to cokoli.", "%c takes the very next character, whatever it is."),
               ("Mezera ve formátu scanf znamená „přeskoč všechna bílá místa“.", "A space in a scanf format means “skip all whitespace”.")])

    c.program("r10_q06", "forgemaster", ("Jméno do rukojeti", "A name on the hilt"),
        ("Do rukojeti vyryju celé jméno i s příjmením. Na vstupu je jeden řádek s nejvýš 63 znaky ASCII, klidně i prázdný nebo bez závěrečného odřádkování. Vypiš jméno i s mezerami a jeho délku bez znaku konce řádku, například „Vitej, Jana Mala! (9 znaku)“.",
         "I engrave the full name on the hilt. The input is a single line of up to 63 ASCII characters. It may be empty or have no final newline. Print the name, including any spaces, and its length excluding the newline, for example “Vitej, Jana Mala! (9 znaku)”."),
        starter=code(r"""
            #include <stdio.h>
            #include <string.h>

            int main(void) {
                char jmeno[64] = "";
                scanf("%63s", jmeno);
                printf("Vitej, %s! (%zu znaku)\n", jmeno, strlen(jmeno));
                return 0;
            }
        """),
        solution=code(r"""
            #include <stdio.h>
            #include <string.h>

            int main(void) {
                char jmeno[64] = "";
                fgets(jmeno, sizeof jmeno, stdin);
                size_t delka = strlen(jmeno);
                if (delka > 0 && jmeno[delka - 1] == '\n') {
                    delka--;
                    jmeno[delka] = '\0';
                }
                printf("Vitej, %s! (%zu znaku)\n", jmeno, delka);
                return 0;
            }
        """),
        tests=[io("Jana Mala\n", "Vitej, Jana Mala! (9 znaku)\n"), io("Borek\n", "Vitej, Borek! (5 znaku)\n"),
               io("Ota Stary z Lhoty", "Vitej, Ota Stary z Lhoty! (17 znaku)\n", False), io("\n", "Vitej, ! (0 znaku)\n", False)],
        hints=[("%s skončí u první mezery. Potřebuješ přečíst celý řádek najednou.", "%s stops at the first space. You need to read the whole line at once."),
               ("fgets(pole, velikost, stdin) přečte i znak konce řádku, pokud na něj zbývá místo. Pokud ho najdeš na konci textu, nahraď ho koncovou nulou.",
                "fgets(array, size, stdin) reads the newline if it fits. If the last character is a newline, replace it with a terminating zero.")])

    c.parsons("r10_q07", "translator", ("Šifra v číslicích", "A cipher in the digits"),
        ("V kupeckých dopisech bývá schovaný klíč: součet všech číslic v textu. Funkce isdigit z ctype.h pozná, že znak je číslice. Seřaď řádky, dva nepatří nikam.",
         "Merchant letters often hide a key: the sum of all the digits in the text. The function isdigit from ctype.h tells you a character is a digit. Put the lines in order, two do not belong."),
        entry="klic",
        lines=["#include <ctype.h>", "int klic(const char *dopis) {", "    int soucet = 0;",
               "    for (int i = 0; dopis[i] != '\\0'; i++) {", "        if (isdigit(dopis[i])) {",
               "            soucet += dopis[i] - '0';", "        }", "    }", "    return soucet;", "}"],
        distractors=["            soucet += dopis[i];", "    for (int i = 0; i < 10; i++) {"],
        tests=[show(["a1b2c3"], 6), show(["brana 9, vuz 9"], 18), hide([""], 0, "prázdný dopis"), hide(["bez cisel"], 0), hide(["100 a 5 pytlu soli"], 6)],
        hints=[("Text projdi znak po znaku až k ukončovací nule.", "Walk the text character by character up to the terminating zero."),
               ("Znak '7' není číslo 7. Rozdíl od znaku '0' ti dá jeho hodnotu.", "The character '7' is not the number 7. Its distance from '0' gives you the value.")])

    c.program("r10_q08", "linker", ("Kde se řetěz přetrhl", "Where the chain broke"),
        ("Posílám ti celá čísla oddělená bílými znaky. Někdy se mezi ně vloudí neplatný údaj. Po úspěšném přečtení celého vstupu vypiš součet ve formátu „soucet: 6“. Pro prázdný vstup je součet 0. Pokud scanf při čtení dalšího čísla narazí na neplatný údaj, vypiš jen hlášku ve formátu „chyba po 1 cislech“ s počtem dosud načtených čísel.",
         "I send you integers separated by whitespace. Sometimes an invalid entry slips in. If the whole input is read successfully, print the sum in the format “soucet: 6”. The sum of empty input is 0. If scanf encounters an invalid entry while reading the next integer, print only a message in the format “chyba po 1 cislech”, using the number of integers already read."),
        starter=code(r"""
            #include <stdio.h>

            int main(void) {
                int soucet = 0;
                int pocet = 0;
                int cislo = 0;
                while (scanf("%d", &cislo) == 1) {
                    soucet += cislo;
                    pocet++;
                }
                printf("soucet: %d\n", soucet);
                return 0;
            }
        """),
        solution=code(r"""
            #include <stdio.h>

            int main(void) {
                int soucet = 0;
                int pocet = 0;
                int cislo = 0;
                int stav = scanf("%d", &cislo);
                while (stav == 1) {
                    soucet += cislo;
                    pocet++;
                    stav = scanf("%d", &cislo);
                }
                if (stav == 0) {
                    printf("chyba po %d cislech\n", pocet);
                } else {
                    printf("soucet: %d\n", soucet);
                }
                return 0;
            }
        """),
        tests=[io("1 2 3\n", "soucet: 6\n"), io("5 x 7\n", "chyba po 1 cislech\n"), io("", "soucet: 0\n", False),
               io("kotva\n", "chyba po 0 cislech\n", False), io("10 -4 8 ?\n", "chyba po 3 cislech\n", False)],
        hints=[("Cyklus skončí ze dvou důvodů a potřebuješ je od sebe poznat.", "The loop ends for two reasons and you need to tell them apart."),
               ("Na konci vstupu vrací scanf EOF, u textu místo čísla vrací 0. Ulož si, co vrátil.",
                "At the end of input scanf returns EOF, on text where a number should be it returns 0. Keep what it returned.")])

    c.program("r10_boss", "gatekeeper", ("Kniha brány", "The book of the gate"),
        ("Zapiš mi celý den obchodů. Každý záznam má písmeno, nezáporný celočíselný počet kusů a nezápornou celočíselnou cenu za kus. Prodej „p“ přidá hodnotu obchodu k bilanci a nákup „n“ ji odečte. Jiné písmeno pouze započítej jako odmítnutý záznam. Neúplný záznam na konci ignoruj. Vypiš tři řádky v tomto formátu: „bilance: 20“, „nejvetsi: 30“ a „odmitnuto: 0“. Největší obchod porovnávej podle ceny všech kusů dohromady, ať jde o nákup nebo prodej. Bez platného obchodu je maximum 0.",
         "Write up a whole day of trade for me. Each record has a letter, a non-negative whole-number quantity and a non-negative whole-number unit price. A sale “p” adds the value to the balance and a purchase “n” subtracts it. Count any other letter as a rejected record. Ignore an incomplete record at the end. Print three lines in this format: “bilance: 20”, “nejvetsi: 30” and “odmitnuto: 0”. Compare trades by their total price, whether purchases or sales. With no valid trades, the maximum is 0."),
        starter=code(r"""
            #include <stdio.h>

            int main(void) {
                int bilance = 0;
                int nejvetsi = 0;
                int odmitnuto = 0;
                // tady zpracuj záznamy
                printf("bilance: %d\n", bilance);
                printf("nejvetsi: %d\n", nejvetsi);
                printf("odmitnuto: %d\n", odmitnuto);
                return 0;
            }
        """),
        solution=code(r"""
            #include <stdio.h>

            int main(void) {
                int bilance = 0;
                int nejvetsi = 0;
                int odmitnuto = 0;
                char druh = ' ';
                int kusy = 0;
                int cena = 0;
                while (scanf(" %c %d %d", &druh, &kusy, &cena) == 3) {
                    if (druh != 'p' && druh != 'n') {
                        odmitnuto++;
                        continue;
                    }
                    int obchod = kusy * cena;
                    if (obchod > nejvetsi) {
                        nejvetsi = obchod;
                    }
                    bilance += druh == 'p' ? obchod : -obchod;
                }
                printf("bilance: %d\n", bilance);
                printf("nejvetsi: %d\n", nejvetsi);
                printf("odmitnuto: %d\n", odmitnuto);
                return 0;
            }
        """),
        tests=[io("p 3 10\nn 2 5\n", "bilance: 20\nnejvetsi: 30\nodmitnuto: 0\n"),
               io("n 4 25\nx 1 1\np 1 30\n", "bilance: -70\nnejvetsi: 100\nodmitnuto: 1\n"),
               io("", "bilance: 0\nnejvetsi: 0\nodmitnuto: 0\n", False),
               io("p 2 7\np 5\n", "bilance: 14\nnejvetsi: 14\nodmitnuto: 0\n", False),
               io("z 100 100\np 1 1\n", "bilance: 1\nnejvetsi: 1\nodmitnuto: 1\n", False)],
        hints=[("Nejdřív napiš cyklus, který čte celé záznamy a skončí, když se některý nepovede přečíst celý.",
                "First write a loop that reads whole records and stops when one cannot be read completely."),
               ("Před %c patří mezera, jinak přečteš konec předchozího řádku. Návratová hodnota scanf řekne, kolik polí se povedlo.",
                "Put a space before %c or you will read the end of the previous line. The return value of scanf tells how many fields worked.")])

    # ------------------------------------------------------------ polní úlohy
    c.field(10, ("Funkce má vrátit hodnotu číslice zapsané jako znak, třeba 7 pro '7'.", "The function should return the value of a digit written as a character, for example 7 for '7'."),
        entry="hodnota",
        starter="int hodnota(char znak) {\n    return znak;\n}\n",
        solution="int hodnota(char znak) {\n    return znak - '0';\n}\n",
        tests=[show(["7"], 7), show(["0"], 0), hide(["9"], 9)])
    c.field(10, ("Kurýr měří délku zprávy přečtené pomocí fgets. Pokud řádek končí znakem '\\n', do délky ho nezapočítej. Prázdná zpráva má délku 0.",
                 "The courier measures a message read with fgets. If it ends in '\\n', leave that character out of the length. An empty message has length 0."),
        entry="delka",
        starter="#include <string.h>\n\nint delka(const char *radek) {\n    return (int)strlen(radek);\n}\n",
        solution="#include <string.h>\n\nint delka(const char *radek) {\n    int n = (int)strlen(radek);\n    if (n > 0 && radek[n - 1] == '\\n') { n--; }\n    return n;\n}\n",
        tests=[show(["klic\n"], 4), show(["klic"], 4), hide(["\n"], 0), hide([""], 0)])
    c.field(10, ("scanf měl načíst dvě čísla a vrátil, kolik jich načetl. Vrať true, jen když načetl obě.", "scanf was to read two numbers and returned how many it read. Return true only when it read both."),
        entry="obe",
        starter="#include <stdbool.h>\n\nbool obe(int nacteno) {\n    return nacteno != 0;\n}\n",
        solution="#include <stdbool.h>\n\nbool obe(int nacteno) {\n    return nacteno == 2;\n}\n",
        tests=[show([2], True), show([1], False), hide([0], False), hide([-1], False, "konec vstupu")])
    c.field(10, ("Funkce počítá číslice v textu, ale počítá něco jiného. Oprav ji.", "The function counts the digits in a text but counts something else. Fix it."),
        entry="cislic",
        starter="#include <ctype.h>\n\nint cislic(const char *text) {\n    int n = 0;\n    for (int i = 0; text[i] != '\\0'; i++) {\n        if (isalpha(text[i])) { n++; }\n    }\n    return n;\n}\n",
        solution="#include <ctype.h>\n\nint cislic(const char *text) {\n    int n = 0;\n    for (int i = 0; text[i] != '\\0'; i++) {\n        if (isdigit((unsigned char)text[i])) { n++; }\n    }\n    return n;\n}\n",
        tests=[show(["a12"], 2), show(["vez"], 0), hide([""], 0), hide(["2026"], 4)])
    c.field(10, ("Strážkyně bere první písmeno odpovědi. Vrať je jako velké písmeno. Vstup začíná písmenem ASCII.",
                 "The gatekeeper takes the first letter of an answer. Return it in upper case. The input starts with an ASCII letter."),
        entry="volba",
        starter="#include <ctype.h>\n\nchar volba(const char *odpoved) {\n    return odpoved[0];\n}\n",
        solution="#include <ctype.h>\n\nchar volba(const char *odpoved) {\n    return (char)toupper((unsigned char)odpoved[0]);\n}\n",
        tests=[show(["ano"], "A"), show(["Ne"], "N"), hide(["x"], "X")])

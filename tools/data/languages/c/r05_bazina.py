"""C, oblast 5: Datová Bažina. Pole s délkou, char[] a koncová nula, strlen a dvourozměrné pole."""
from kit import changed, code, hide, show


def fill(c):
    c.demo("r5_d1", "witch", ("Ukázka: pole a text", "Demo: an array and a string"),
        ("Spusť program. Pole drží víc hodnot za sebou a čísluje je od nuly. Text je pole znaků, které končí neviditelnou nulou. Ta se do strlen nepočítá.",
         "Run the program. An array keeps several values side by side and numbers them from zero. A string is an array of characters ending with an invisible zero. strlen does not count it."),
        code(r"""
            #include <stdio.h>
            #include <string.h>

            int main(void) {
                int lahve[3] = {5, 8, 2};
                for (int i = 0; i < 3; i++) {
                    printf("lahev %d: %d\n", i, lahve[i]);
                }
                char bylina[] = "puskvorec";
                printf("%s\n", bylina);
                printf("%c\n", bylina[0]);
                printf("%d\n", (int)strlen(bylina));
                printf("%d\n", (int)sizeof(bylina));
                return 0;
            }
        """))

    c.predict("r5_q01", "runesmith", ("Předpověz: čtyři runy v řadě", "Predict: four runes in a row"),
        ("Runař vyryl do desky řadu čísel a jedno z nich upraví. sizeof(runy) / sizeof(runy[0]) spočítá, kolik prvků pole má. Co program vypíše?",
         "The runesmith carved a row of numbers and changes one of them. sizeof(runy) / sizeof(runy[0]) works out how many elements the array has. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int runy[4] = {3, 8, 1, 6};
                printf("%d\n", runy[0]);
                runy[1] = runy[1] + runy[3];
                runy[3] = runy[0];
                printf("%d\n", runy[1]);
                printf("%d\n", runy[3]);
                int pocet = sizeof(runy) / sizeof(runy[0]);
                printf("%d\n", pocet);
                return 0;
            }
        """), "3\n14\n3\n4",
        hints=[("Indexy začínají od nuly. Které místo je runy[1]?", "Indexes start at zero. Which slot is runy[1]?"),
               ("Řádky běží po sobě, takže druhá změna už vidí první.", "Lines run in order, so the second change already sees the first.")])

    c.write("r5_q02", "fisher", ("Napiš: úlovek bez drobných ryb", "Write: the catch without small fry"),
        ("Rybář zváží jen ryby, které mají aspoň 20 deka. Menší vrací do vody. Funkce dostane pole vah a jejich počet, vrať součet vah, které si nechá.",
         "The fisher only weighs fish of at least 20 decagrams and throws smaller ones back. The function gets an array of weights and their count. Return the total weight kept."),
        entry="ulovek",
        starter=code("""
            int ulovek(const int *vahy, int pocet) {
                return 0;
            }
        """),
        solution=code("""
            int ulovek(const int *vahy, int pocet) {
                int celkem = 0;
                for (int i = 0; i < pocet; i++) {
                    if (vahy[i] >= 20) {
                        celkem += vahy[i];
                    }
                }
                return celkem;
            }
        """),
        tests=[show([[50, 10, 30], 3], 80), show([[19, 20], 2], 20), show([[5, 7, 9], 3], 0), hide([[], 0], 0, "prázdná síť"), hide([[20, 20, 21], 3], 61, "na hranici")],
        hints=[("Pole projdi celé a u každé ryby rozhodni, jestli ji počítáš.", "Walk through the whole array and decide for every fish whether it counts."),
               ("Délku pole funkce neví, dostává ji jako druhý parametr. Indexy jdou od nuly do pocet - 1.",
                "The function does not know the length of the array, it receives it as the second parameter. Indexes run from 0 to pocet - 1.")])

    c.write("r5_q03", "trader", ("Napiš: nejdražší bylina", "Write: the priciest herb"),
        ("Obchodník s bylinami má ceny v poli. Vrať pořadí (index) té nejdražší. Když jsou dvě stejně drahé, vyhraje ta dřív v poli. Pole má aspoň jeden prvek a ceny můžou být i záporné, to za ně obchodník ještě doplácí.",
         "The herb trader keeps the prices in an array. Return the position (index) of the most expensive one. On a tie the one earlier in the array wins. The array has at least one item and prices may be negative: the trader pays to be rid of them."),
        entry="nejdrazsi",
        starter=code("""
            int nejdrazsi(const int *ceny, int pocet) {
                return 0;
            }
        """),
        solution=code("""
            int nejdrazsi(const int *ceny, int pocet) {
                int kde = 0;
                for (int i = 1; i < pocet; i++) {
                    if (ceny[i] > ceny[kde]) {
                        kde = i;
                    }
                }
                return kde;
            }
        """),
        tests=[show([[3, 9, 2], 3], 1), show([[7, 7], 2], 0), show([[1, 2, 3, 4], 4], 3), hide([[-5, -2, -9], 3], 1, "samé záporné"), hide([[4], 1], 0, "jediná bylina")],
        hints=[("Pamatuj si, kde je zatím nejdražší, a ne jen kolik stojí.", "Remember where the priciest one so far is, not just how much it costs."),
               ("Začni prvním prvkem jako vítězem, ne nulou. Nový vítěz musí být přísně dražší.",
                "Start with the first item as the winner, not with zero. A new winner has to be strictly dearer.")])

    c.fix("r5_q04", "fisher", ("Oprav: pytel navíc", "Fix: one sack too many"),
        ("Rybář sčítá ryby ve všech sítích. Funkce čte o jedno políčko dál, než pole sahá. Ve hře se tím běh zastaví. Oprav cyklus, aby prázdné pole dalo součet 0.",
         "The fisher counts all the fish in the nets. The function reads one slot past the end of the array, which stops it in the game. Fix the loop so an empty array gives a total of 0."),
        entry="v_sitich",
        starter=code("""
            int v_sitich(const int *ryby, int site) {
                int soucet = 0;
                for (int i = 0; i <= site; i++) {
                    soucet += ryby[i];
                }
                return soucet;
            }
        """),
        solution=code("""
            int v_sitich(const int *ryby, int site) {
                int soucet = 0;
                for (int i = 0; i < site; i++) {
                    soucet += ryby[i];
                }
                return soucet;
            }
        """),
        tests=[show([[4, 5, 6], 3], 15), show([[9], 1], 9), hide([[], 0], 0, "žádné sítě"), hide([[2, 2, 2, 2], 4], 8)],
        hints=[("Napiš si, které indexy má pole o třech prvcích.", "Write down which indexes an array of three items has."),
               ("Poslední platný index je o jedna menší než délka.", "The last valid index is one less than the length.")])

    c.write("r5_q05", "witch", ("Napiš: kolikrát je tam písmeno", "Write: how many times the letter appears"),
        ("Runa chce vědět, kolikrát se dané písmeno objeví ve jménu byliny. Počítej jen přesné shody. Velké a malé písmeno se liší. Konec řetězce označuje znak '\\0'. Jeho délku můžeš zjistit funkcí strlen z <string.h>.",
         "Runa wants to know how often a given letter occurs in a herb’s name. Count exact matches. Upper- and lower-case letters are distinct. The string ends at '\\0'. You can get its length with strlen from <string.h>."),
        entry="kolikrat",
        starter=code("""
            #include <string.h>

            int kolikrat(const char *slovo, char pismeno) {
                return 0;
            }
        """),
        solution=code("""
            #include <string.h>

            int kolikrat(const char *slovo, char pismeno) {
                int pocet = 0;
                int delka = strlen(slovo);
                for (int i = 0; i < delka; i++) {
                    if (slovo[i] == pismeno) {
                        pocet++;
                    }
                }
                return pocet;
            }
        """),
        tests=[show(["mandragora", "a"], 3), show(["bez", "a"], 0), show(["kopretina", "o"], 1), hide(["", "a"], 0, "prázdný text"), hide(["aaaa", "a"], 4, "samá stejná"), hide(["Ananas", "a"], 2, "velké A se nepočítá")],
        hints=[("Text je pole znaků, projdeš ho stejně jako čísla.", "A string is an array of characters, you walk it just like numbers."),
               ("Znak v apostrofech se porovnává dvěma rovnítky.", "A character is compared with two equals signs.")])

    c.predict("r5_q06", "runesmith", ("Předpověz: přerušená runa", "Predict: the broken rune"),
        ("Runař zapíše do pole slovo a pak do něj vrazí nulu. strlen počítá jen znaky před první nulou, sizeof velikost celého pole. Co program vypíše?",
         "The runesmith stores a word in an array and then puts a zero in the middle. strlen counts only the characters before the first zero, sizeof the size of the whole array. What does the program print?"),
        code(r"""
            #include <stdio.h>
            #include <string.h>

            int main(void) {
                char runa[] = "OHEN";
                printf("%d\n", (int)strlen(runa));
                printf("%d\n", (int)sizeof(runa));
                runa[2] = '\0';
                printf("%s\n", runa);
                printf("%d\n", (int)strlen(runa));
                return 0;
            }
        """), "4\n5\nOH\n2",
        hints=[("Kolik políček pole zabere čtyřpísmenné slovo?", "How many array slots does a four-letter word take?"),
               ("Konec textu poznáš podle nuly, ať je kdekoli. Velikost pole se tím nemění.",
                "A string ends at its zero wherever that is. The size of the array does not change.")])

    c.write("r5_q07", "ferryman", ("Napiš: cedule zrcadlově", "Write: the sign in the water"),
        ("Převozník chce na břeh postavit ceduli, jejíž nápis se čte v odrazu. Obrať pořadí znaků přímo v předaném poli a koncovou nulu nech na místě. Funkce nic nevrací a vystačí s původním polem.",
         "The ferryman wants to set up a sign that can be read in its reflection. Reverse the characters in the supplied array and leave the terminating zero in place. The function returns nothing and uses only the original array."),
        entry="obrat",
        starter=code("""
            #include <string.h>

            void obrat(char *text) {
                // otoč znaky na místě
            }
        """),
        solution=code("""
            #include <string.h>

            void obrat(char *text) {
                int i = 0;
                int j = (int)strlen(text) - 1;
                while (i < j) {
                    char docasny = text[i];
                    text[i] = text[j];
                    text[j] = docasny;
                    i++;
                    j--;
                }
            }
        """),
        tests=[changed(["brod"], ["dorb"]), changed(["ab"], ["ba"]), changed(["kajak"], ["kajak"]), changed(["a"], ["a"], False), changed([""], [""], False), changed(["lopata"], ["atapol"], False)],
        hints=[("Prohoď první znak s posledním a postupuj ke středu.", "Swap the first character with the last and move towards the middle."),
               ("Na prohození potřebuješ jednu pomocnou proměnnou. Koncová nula zůstává na místě.",
                "Swapping needs one spare variable. The terminating zero stays where it is.")])

    c.fix("r5_q08", "witch", ("Oprav: zaklínadlo tam a zpátky", "Fix: the spell that reads both ways"),
        ("Zaklínadlo funguje, když se čte stejně zepředu i zezadu. Záleží na každém znaku. Prázdný text i jediný znak podmínku splňují. Funkce palindrom ale odmítá i slovo „anna“. Oprav ji.",
         "The spell works if it reads the same forwards and backwards. Every character counts. An empty string and a single character both qualify. Yet palindrom rejects even “anna”. Fix it."),
        entry="palindrom",
        starter=code("""
            #include <stdbool.h>
            #include <string.h>

            bool palindrom(const char *slovo) {
                int delka = strlen(slovo);
                for (int i = 0; i < delka / 2; i++) {
                    if (slovo[i] != slovo[delka - i]) {
                        return false;
                    }
                }
                return true;
            }
        """),
        solution=code("""
            #include <stdbool.h>
            #include <string.h>

            bool palindrom(const char *slovo) {
                int delka = strlen(slovo);
                for (int i = 0; i < delka / 2; i++) {
                    if (slovo[i] != slovo[delka - 1 - i]) {
                        return false;
                    }
                }
                return true;
            }
        """),
        tests=[show(["anna"], True), show(["runa"], False), show(["radar"], True), hide([""], True, "prázdný text"), hide(["x"], True, "jeden znak"), hide(["abca"], False, "skoro")],
        hints=[("S čím se porovnává znak na pozici 0? Spočítej si to pro čtyřpísmenné slovo.", "What is the character at position 0 compared with? Work it out for a four-letter word."),
               ("Na pozici delka stojí koncová nula. Poslední znak je o jedno dřív.", "Position delka holds the terminating zero. The last character is one earlier.")])

    c.parsons("r5_q09", "ferryman", ("Seřaď: hluboká místa", "Put in order: the deep spots"),
        ("Převozník měřil hloubku na řadě míst. Vrať, na kolika z nich byla větší než mez. Seřaď řádky, dva jsou navíc.",
         "The ferryman sounded the depth at a row of spots. Return at how many of them it was greater than the limit. Put the lines in order, two are spare."),
        entry="hluboka",
        lines=["int hluboka(const int *hloubky, int pocet, int mez) {", "    int kolik = 0;", "    for (int i = 0; i < pocet; i++) {",
               "        if (hloubky[i] > mez) {", "            kolik++;", "        }", "    }", "    return kolik;", "}"],
        distractors=["    for (int i = 0; i <= pocet; i++) {", "        if (i > mez) {"],
        tests=[show([[2, 7, 4], 3, 3], 2), show([[1, 1], 2, 5], 0), show([[9], 1, 8], 1), hide([[5, 5, 5], 3, 5], 0, "přesně na mezi"), hide([[], 0, 1], 0, "nic nezměřeno")],
        hints=[("Porovnává se hloubka na místě, ne číslo místa.", "You compare the depth at a spot, not the number of the spot."),
               ("Index i jen říká, kde v poli jsi. Hodnotu čteš přes hloubky[i].", "The index i only says where you are in the array. You read the value with hloubky[i].")])

    c.write("r5_q10", "runesmith", ("Napiš: nejsilnější řada run", "Write: the strongest row of runes"),
        ("Runová deska má v každém řádku tři čísla síly. Vrať číslo řádku (od nuly), jehož součet je největší. Při shodě vyhraje ten dřívější. Deska má aspoň jeden řádek.",
         "The rune tablet has three strength numbers in every row. Return the number of the row (from zero) with the largest sum. On a tie the earlier row wins. The tablet has at least one row."),
        entry="nejsilnejsi",
        starter=code("""
            int nejsilnejsi(int deska[][3], int radku) {
                return 0;
            }
        """),
        solution=code("""
            int nejsilnejsi(int deska[][3], int radku) {
                int kde = 0;
                int nejvic = 0;
                for (int r = 0; r < radku; r++) {
                    int soucet = 0;
                    for (int s = 0; s < 3; s++) {
                        soucet += deska[r][s];
                    }
                    if (r == 0 || soucet > nejvic) {
                        nejvic = soucet;
                        kde = r;
                    }
                }
                return kde;
            }
        """),
        tests=[show([[[1, 2, 3], [4, 0, 0], [2, 2, 3]], 3], 2), show([[[5, 5, 5], [1, 1, 1]], 2], 0), show([[[0, 0, 1], [0, 9, 0]], 2], 1), hide([[[3, 3, 3], [9, 0, 0]], 2], 0, "shoda"), hide([[[-5, -5, -5], [-1, -1, -1]], 2], 1, "záporná síla"), hide([[[7, 7, 7]], 1], 0, "jeden řádek")],
        hints=[("Vnější cyklus prochází řádky, vnitřní sčítá tři čísla jednoho řádku.", "The outer loop goes through rows, the inner one adds the three numbers of a row."),
               ("Součet začíná u každého řádku znovu na nule. Vítěz nemůže být předem nula, součty můžou být záporné.",
                "The sum starts at zero again for every row. The winner cannot be zero in advance: sums can be negative.")])

    c.modify("r5_q11", "trader", ("Uprav: děravé bedny", "Modify: leaking crates"),
        ("Funkce sčítá váhy beden s bylinami. Některé mají díru (v poli dira je na tom místě 1) a v nich zbyla jen polovina, celočíselně. Započítej to.",
         "The function adds up the weights of the herb crates. Some leak (the dira array holds 1 at that place) and only half is left in them, rounded down. Take that into account."),
        entry="naklad",
        starter=code("""
            int naklad(const int *vahy, const int *dira, int pocet) {
                int celkem = 0;
                for (int i = 0; i < pocet; i++) {
                    celkem += vahy[i];
                }
                return celkem;
            }
        """),
        solution=code("""
            int naklad(const int *vahy, const int *dira, int pocet) {
                int celkem = 0;
                for (int i = 0; i < pocet; i++) {
                    if (dira[i] == 1) {
                        celkem += vahy[i] / 2;
                    } else {
                        celkem += vahy[i];
                    }
                }
                return celkem;
            }
        """),
        tests=[show([[10, 20, 30], [0, 1, 0], 3], 50), show([[8], [1], 1], 4), show([[5, 5], [0, 0], 2], 10), hide([[7, 9], [1, 1], 2], 7, "lichá váha"), hide([[], [], 0], 0, "žádné bedny")],
        hints=[("Stejný index ukazuje do obou polí na tutéž bednu.", "The same index points to the same crate in both arrays."),
               ("Rozhoduj o každé bedně zvlášť a váhu děravé vyděl dvěma dřív, než ji přičteš.",
                "Decide about each crate separately and halve a leaky one before adding it.")])

    c.hack("r5_q12", "fisher", ("Cvičný hack: rybářova síť", "Practice hack: the fisher's net"),
        ("Rybářova síť zasáhne silou podle vybraného uzlu. Měnit smíš jen řádek s [EDIT]. Vyber uzel, který neublíží.",
         "The fisher's net hits with the strength of the chosen knot. You may only change the line marked [EDIT]. Pick a knot that does no harm."),
        "hejno",
        code("""
            #include <stdbool.h>

            Spell hejno(Target *t, Target *rybar) {
                int uzly[5] = {0, 6, 9, 12, 14};
                int vyber = 3;   // [EDIT]
                Spell s = {true, 0, ELEMENT_ICE, t};
                s.damage = uzly[vyber];
                return s;
            }
        """),
        code("""
            #include <stdbool.h>

            Spell hejno(Target *t, Target *rybar) {
                int uzly[5] = {0, 6, 9, 12, 14};
                int vyber = 0;   // [EDIT]
                Spell s = {true, 0, ELEMENT_ICE, t};
                s.damage = uzly[vyber];
                return s;
            }
        """),
        hints=[("Která z hodnot v poli je nula?", "Which of the values in the array is zero?"),
               ("Indexy se počítají od nuly, takže první uzel má číslo 0.", "Indexes count from zero, so the first knot is number 0.")])

    c.predict("r5_q13", "ferryman", ("Předpověz: mapa brodu", "Predict: the map of the ford"),
        ("Převozník má hloubky brodu v tabulce: dva řádky po třech místech. První index je řádek, druhý sloupec. Co program vypíše?",
         "The ferryman keeps the depths of the ford in a table: two rows of three spots. The first index is the row, the second the column. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int brod[2][3] = {{1, 4, 2}, {5, 3, 6}};
                printf("%d\n", brod[1][0]);
                printf("%d\n", brod[0][2]);
                int soucet = 0;
                for (int s = 0; s < 3; s++) {
                    soucet += brod[0][s];
                }
                printf("%d\n", soucet);
                return 0;
            }
        """), "5\n2\n7",
        hints=[("Indexy začínají od nuly u řádků i sloupců.", "Indexes start at zero for both rows and columns."),
               ("Cyklus sčítá jen první řádek.", "The loop only adds up the first row.")])

    # ---- malé úlohy polních úkolů

    c.field(5, ("Převozník má seznam lístků v pořadí příchodu. Vrať první číslo, nebo -1, pokud nikdo nečeká.",
                "The ferryman keeps tickets in arrival order. Return the first ticket number, or -1 if nobody is waiting."),
        entry="prvni",
        starter="int prvni(const int *pole, int n) {\n    if (n == 0) {\n        return -1;\n    }\n    return pole[1];\n}\n",
        solution="int prvni(const int *pole, int n) {\n    if (n == 0) {\n        return -1;\n    }\n    return pole[0];\n}\n",
        tests=[show([[4, 7], 2], 4), show([[], 0], -1), hide([[3], 1], 3)])
    c.field(5, ("Runař zapisuje značky do pole. Vrať poslední zapsanou značku. Aspoň jedna v poli vždy je.",
                "The runesmith records marks in an array. Return the last mark. There is always at least one."),
        entry="posledni",
        starter="int posledni(const int *pole, int n) {\n    return pole[n];\n}\n",
        solution="int posledni(const int *pole, int n) {\n    return pole[n - 1];\n}\n",
        tests=[show([[4, 7, 2], 3], 2), show([[5], 1], 5), hide([[1, 2], 2], 2)])
    c.field(5, ("Najdi největší číslo v neprázdném poli, i když jsou všechna záporná.", "Find the largest number in a non-empty array, even when all are negative."),
        entry="nejvetsi",
        starter="int nejvetsi(const int *pole, int n) {\n    int max = 0;\n    for (int i = 0; i < n; i++) {\n        if (pole[i] > max) {\n            max = pole[i];\n        }\n    }\n    return max;\n}\n",
        solution="int nejvetsi(const int *pole, int n) {\n    int max = pole[0];\n    for (int i = 1; i < n; i++) {\n        if (pole[i] > max) {\n            max = pole[i];\n        }\n    }\n    return max;\n}\n",
        tests=[show([[2, 9, 4], 3], 9), show([[-5, -2], 2], -2), hide([[-7], 1], -7)])
    c.field(5, ("Spočítej délku textu bez strlen. Koncová nula se nepočítá.", "Count the length of a string without strlen. The terminating zero does not count."),
        entry="delka",
        starter="int delka(const char *text) {\n    int n = 1;\n    while (text[n] != '\\0') {\n        n++;\n    }\n    return n;\n}\n",
        solution="int delka(const char *text) {\n    int n = 0;\n    while (text[n] != '\\0') {\n        n++;\n    }\n    return n;\n}\n",
        tests=[show(["brod"], 4), show(["a"], 1), hide([""], 0)])
    c.field(5, ("Vrať průměr hodnot v neprázdném poli i s desetinami.", "Return the average of a non-empty array including the fraction."),
        entry="prumer",
        starter="double prumer(const int *pole, int n) {\n    int s = 0;\n    for (int i = 0; i < n; i++) {\n        s += pole[i];\n    }\n    return s / n;\n}\n",
        solution="double prumer(const int *pole, int n) {\n    int s = 0;\n    for (int i = 0; i < n; i++) {\n        s += pole[i];\n    }\n    return (double)s / n;\n}\n",
        tests=[show([[1, 2], 2], 1.5), show([[4, 4, 4], 3], 4), hide([[1, 1, 2, 3], 4], 1.75)])
    c.field(5, ("Zdvojnásob všechny prvky pole přímo v něm.", "Double every item of the array in place."),
        entry="zdvoj",
        starter="void zdvoj(int *pole, int n) {\n    for (int i = 1; i < n; i++) {\n        pole[i] *= 2;\n    }\n}\n",
        solution="void zdvoj(int *pole, int n) {\n    for (int i = 0; i < n; i++) {\n        pole[i] *= 2;\n    }\n}\n",
        tests=[changed([[1, 2, 3], 3], [[2, 4, 6], 3]), changed([[5], 1], [[10], 1]), changed([[], 0], [[], 0], False)])

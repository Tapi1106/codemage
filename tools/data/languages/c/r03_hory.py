"""C, oblast 3: Smyčkové hory. for, while, do-while, break, continue, vnořené cykly a printf v cyklu."""
from kit import code, hide, show


def fill(c):
    c.demo("r3_d1", "sage", ("Ukázka: tři druhy cyklů", "Demo: three kinds of loops"),
        ("Spusť program. V hlavičce for je počáteční nastavení, podmínka a krok po průchodu. while kontroluje podmínku před tělem cyklu. do-while ji kontroluje až po těle.",
         "Run the program. The for header contains an initialiser, a condition and a step after each iteration. while checks the condition before its body. do-while checks it afterwards."),
        code(r"""
            #include <stdio.h>

            int main(void) {
                for (int i = 1; i <= 3; i++) {
                    printf("krok %d\n", i);
                }
                int kamen = 8;
                while (kamen > 1) {
                    kamen = kamen / 2;
                    printf("%d\n", kamen);
                }
                int pokus = 10;
                do {
                    printf("pokus %d\n", pokus);
                    pokus++;
                } while (pokus < 5);
                return 0;
            }
        """))

    c.predict("r3_q01", "miner", ("Předpověz: sestup do štoly", "Predict: down the shaft"),
        ("Horník slézá po žebříku a na každé zastávce zapíše, kolik sáhů zbývá. Co program vypíše?",
         "The miner climbs down the ladder and notes at each stop how many fathoms are left. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int zastavky = 0;
                for (int sahy = 10; sahy > 0; sahy -= 3) {
                    printf("%d\n", sahy);
                    zastavky++;
                }
                printf("zastavek: %d\n", zastavky);
                return 0;
            }
        """), "10\n7\n4\n1\nzastavek: 4",
        hints=[("Po každém kole se od sahy odečte 3. Kdy podmínka přestane platit?", "After each round 3 is taken from sahy. When does the condition stop holding?"),
               ("Cyklus for nejdřív zkontroluje podmínku a teprve potom provede tělo.", "A for loop checks the condition first and only then runs the body.")])

    c.blanks("r3_q02", "shepherd", ("Doplň: sůl pro ovce", "Fill in: salt for the sheep"),
        ("Pastevkyně dává první ovci jednu hrst soli, druhé dvě, třetí tři a tak dál. Vrať, kolik hrstí rozdá n ovcím. Doplň prázdná místa.",
         "The shepherdess gives the first sheep one handful of salt, the second two, the third three and so on. Return how many handfuls she hands out to n sheep. Fill in the gaps."),
        entry="sul",
        starter=code("""
            int sul(int n) {
                int soucet = 0;
                for (int i = 1; i ____ n; i++) {
                    soucet += ____;
                }
                return soucet;
            }
        """),
        solution=code("""
            int sul(int n) {
                int soucet = 0;
                for (int i = 1; i <= n; i++) {
                    soucet += i;
                }
                return soucet;
            }
        """),
        tests=[show([3], 6), show([5], 15), hide([1], 1, "jediná ovce"), hide([0], 0, "prázdný salaš")],
        hints=[("I poslední ovce musí sůl dostat. A kolik jí dáš záleží na jejím pořadí.",
                "The last sheep needs salt too. How much depends on its place in the queue."),
               ("Sčítač začne na nule a v každém kole k sobě přičte aktuální číslo cyklu.",
                "The accumulator starts at zero and adds the current loop number every round.")],
        scene=("Ovcí bylo {0} a z pytle zmizelo {result} hrstí soli.", "There were {0} sheep and {result} handfuls of salt left the sack.",
               "Rozdáno {result} hrstí a ovce se na pastevkyni tlačí dál.", "{result} handfuls handed out and the sheep are still crowding the shepherdess."),
        similar=(("Kameny na mohyle", "Stones on the cairn"), "int mohyla(int poutniku) {\n    int kamenu = 0;\n    for (int i = 1; i <= poutniku; i++) {\n        kamenu += 2;\n    }\n    return kamenu;\n}",
                 ("Proměnná se součtem je před cyklem, aby se v každém průchodu nezakládala znovu.", "The accumulator survives between rounds because it was created before the loop.")))

    c.fix("r3_q03", "builder", ("Oprav: nosnost trámů", "Fix: the strength of the beams"),
        ("Stavitel mostů klade trámy: první unese 10 liber, druhý 20, třetí 30. Funkce má sečíst, kolik unesou všechny dohromady, ale vrací jen nosnost toho posledního.",
         "The bridge builder lays beams: the first holds 10 pounds, the second 20, the third 30. The function should add up what they hold together but returns only the last beam's strength."),
        entry="nosnost",
        starter=code("""
            int nosnost(int tramy) {
                int celkem = 0;
                for (int i = 1; i <= tramy; i++) {
                    celkem = i * 10;
                }
                return celkem;
            }
        """),
        solution=code("""
            int nosnost(int tramy) {
                int celkem = 0;
                for (int i = 1; i <= tramy; i++) {
                    celkem += i * 10;
                }
                return celkem;
            }
        """),
        tests=[show([3], 60), show([4], 100), hide([1], 10, "jeden trám"), hide([0], 0, "žádný trám")],
        hints=[("Co se stane s dosavadním součtem v proměnné celkem, když do ní zapíšeš nový výsledek?", "What is left of the previous round in celkem when you write to it again?"),
               ("= starou hodnotu přepíše, += k ní přičte.", "= overwrites the old value, += adds to it.")],
        similar=(("Sudy ve sklepě", "Barrels in the cellar"), "int objem(int sudy) {\n    int celkem = 0;\n    for (int i = 0; i < sudy; i++) {\n        celkem += 50;\n    }\n    return celkem;\n}",
                 ("Sčítač vznikne před cyklem a v každém kole se k němu jen přičítá.", "The accumulator is created before the loop and each round only adds to it.")))

    c.fix("r3_q04", "sage", ("Oprav: chladnutí pečetního vosku", "Fix: cooling sealing wax"),
        ("Mudrc Orm čeká, až vosk v misce zchladne na 40 stupňů nebo níž. Každou minutu ztratí vosk 8 stupňů. Vrať počet minut čekání. Funkce se teď zastaví jen při dosažení přesně 40 stupňů.",
         "The sage Orm waits for the wax in his bowl to cool to 40 degrees or below. It cools by 8 degrees each minute. Return how many minutes he waits. The function currently stops only if the temperature reaches exactly 40."),
        entry="kroky",
        starter=code("""
            int kroky(int teplota) {
                int pocet = 0;
                while (teplota != 40) {
                    teplota -= 8;
                    pocet++;
                }
                return pocet;
            }
        """),
        solution=code("""
            int kroky(int teplota) {
                int pocet = 0;
                while (teplota > 40) {
                    teplota -= 8;
                    pocet++;
                }
                return pocet;
            }
        """),
        tests=[show([56], 2), show([57], 3), hide([41], 1, "těsně nad hranicí"), hide([40], 0, "přesně na hranici"),
               hide([33], 0, "vosk už vychladl")],
        hints=[("Vypiš si teploty vosku po jednotlivých minutách, když začíná na 57 stupních.",
                "Write down the temperature after each minute, starting at 57 degrees."),
               ("Podmínka cyklu má platit jen tehdy, když je vosk pořád moc teplý.",
                "The loop condition should be true only while the wax is still too warm.")])

    c.write("r3_q05", "shepherd", ("Napiš: kolik zim?", "Write: how many winters?"),
        ("Stádo každou zimu vyroste o polovinu, zaokrouhlenou na celé ovce dolů. K devíti ovcím tedy přibudou čtyři. Vrať počet zim, po kterých bude ve stádu aspoň cil ovcí. Na začátku jsou nejméně dvě.",
         "Each winter the flock grows by half, rounded down to whole sheep. A flock of nine gains four. Return the number of winters until the flock has at least cil sheep. There are at least two at the start."),
        entry="zimy",
        starter=code("""
            int zimy(int ovci, int cil) {
                int roky = 0;
                return roky;
            }
        """),
        solution=code("""
            int zimy(int ovci, int cil) {
                int roky = 0;
                while (ovci < cil) {
                    ovci += ovci / 2;
                    roky++;
                }
                return roky;
            }
        """),
        tests=[show([10, 20], 2), show([4, 4], 0), show([2, 10], 5), hide([20, 5], 0, "už teď dost"), hide([3, 100], 10, "dlouhé čekání")],
        hints=[("Nevíš dopředu, kolik zim uplyne. Který cyklus se na to hodí?", "You do not know in advance how many winters will pass. Which loop suits that?"),
               ("while opakuje, dokud podmínka platí. V každém kole změň stádo i počítadlo zim.",
                "while repeats as long as the condition holds. Change both the flock and the winter counter every round.")],
        scene=("Po {result} zimách se salaš hemží ovcemi.", "After {result} winters the fold is teeming with sheep.",
               "Pastevkyně počítá zimy, vyšlo jí {result}, a ovce pořád nikde.", "The shepherdess counts {result} winters and the sheep are still nowhere to be seen."),
        similar=(("Úspory horníka", "The miner's savings"), "int tydny(int zlato, int cil) {\n    int tyden = 0;\n    while (zlato < cil) {\n        zlato += 7;\n        tyden++;\n    }\n    return tyden;\n}",
                 ("while běží, dokud se cíl nesplní, a přitom se počítají kola.", "while runs until the goal is reached and counts the rounds as it goes.")))

    c.parsons("r3_q06", "builder", ("Seřaď: prkna přes rokli", "Put in order: planks over the gorge"),
        ("Jedno prkno má 3 lokte. Stavitel je pokládá, dokud nepřeklene rokli nebo dokud mu nedojde zásoba. Vrať počet položených prken. Seřaď řádky, dva jsou navíc.",
         "A plank is 3 ells long. The builder lays them until the gorge is spanned or the stock runs out. Return the number of planks laid. Put the lines in order, two are spare."),
        entry="prkna",
        lines=["int prkna(int sirka, int zasoba) {", "    int pocet = 0;", "    while (pocet < zasoba) {", "        if (pocet * 3 >= sirka) {",
               "            break;", "        }", "        pocet++;", "    }", "    return pocet;", "}"],
        distractors=["    while (pocet <= zasoba) {", "        pocet += 3;"],
        tests=[show([9, 10], 3), show([10, 10], 4), show([30, 2], 2), hide([0, 5], 0, "žádná rokle"), hide([6, 2], 2, "vyjde přesně")],
        hints=[("Smyčka má dvě možnosti, jak skončit: dojde zásoba, nebo je hotovo.", "The loop can end in two ways: the stock runs out or the job is done."),
               ("break okamžitě opustí cyklus. Zkontroluj hotový most dřív, než položíš další prkno.",
                "break leaves the loop at once. Check whether the bridge is finished before laying another plank.")])

    c.modify("r3_q07", "builder", ("Uprav: prasklá prkna", "Modify: cracked planks"),
        ("Funkce sčítá, kolik liber unese most, když každé prkno unese 40. Ukázalo se, že každé třetí (3., 6., 9. …) je prasklé a unese jen 15. Uprav ji.",
         "The function adds up the pounds a bridge can hold when each plank holds 40. It turns out every third one (3rd, 6th, 9th …) is cracked and holds only 15. Change it."),
        entry="unese",
        starter=code("""
            int unese(int prken) {
                int celkem = 0;
                for (int i = 1; i <= prken; i++) {
                    celkem += 40;
                }
                return celkem;
            }
        """),
        solution=code("""
            int unese(int prken) {
                int celkem = 0;
                for (int i = 1; i <= prken; i++) {
                    if (i % 3 == 0) {
                        celkem += 15;
                    } else {
                        celkem += 40;
                    }
                }
                return celkem;
            }
        """),
        tests=[show([2], 80), show([3], 95), show([7], 230), hide([0], 0, "žádné prkno"), hide([9], 285, "tři prasklá")],
        hints=[("Uvnitř cyklu víš, kolikáté prkno právě přidáváš.", "Inside the loop you know which plank you are adding."),
               ("Třetí, šesté a deváté číslo mají po dělení třemi zbytek nula. Rozhoduj o tom uvnitř cyklu.",
                "The third, sixth and ninth numbers leave no remainder when divided by three. Decide that inside the loop.")])

    c.predict("r3_q08", "pass_guard", ("Předpověz: čárky na zdi", "Predict: tally marks on the wall"),
        ("Strážce průsmyku ryje do zdi řádky čárek za hlídky. Vnitřní cyklus kreslí jeden řádek, vnější počítá řádky. Co program vypíše?",
         "The pass guard scratches rows of marks into the wall for the watches. The inner loop draws one row, the outer one counts the rows. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int main(void) {
                for (int radek = 1; radek <= 3; radek++) {
                    for (int znak = 0; znak < radek; znak++) {
                        printf("#");
                    }
                    printf(" %d\n", radek);
                }
                return 0;
            }
        """), "# 1\n## 2\n### 3",
        hints=[("Kolikrát proběhne vnitřní cyklus v prvním, druhém a třetím řádku?", "How many times does the inner loop run in the first, second and third row?"),
               ("Vnitřní cyklus se celý zopakuje v každém kole vnějšího.", "The inner loop runs in full during every round of the outer one.")])

    c.write("r3_q09", "builder", ("Napiš: kamenná pyramida", "Write: the stone pyramid"),
        ("Stavitel skládá pyramidu. Nejvyšší patro má 1 kvádr, patro pod ním 2 krát 2, další 3 krát 3 a tak dál. Vrať, kolik kvádrů potřebuje na daný počet pater.",
         "The builder is stacking a pyramid. The top tier has 1 block, the one below 2 by 2, the next 3 by 3 and so on. Return how many blocks a given number of tiers needs."),
        entry="kvadry",
        starter=code("""
            int kvadry(int pater) {
                return 0;
            }
        """),
        solution=code("""
            int kvadry(int pater) {
                int celkem = 0;
                for (int i = 1; i <= pater; i++) {
                    celkem += i * i;
                }
                return celkem;
            }
        """),
        tests=[show([2], 5), show([3], 14), show([4], 30), hide([0], 0, "nic nestaví"), hide([1], 1, "jen vrchol"), hide([10], 385)],
        hints=[("Spočítej pyramidu o třech patrech na papíře a všimni si, co se opakuje.", "Work out a three-tier pyramid on paper and notice what repeats."),
               ("Projdi patra cyklem a v každém přičti plochu toho patra.", "Walk through the tiers with a loop and add the area of each one.")],
        scene=("Stavitel naskládá pyramidu o {0} patrech z {result} kvádrů.", "The builder stacks a pyramid of {0} tiers from {result} blocks.",
               "Stavitel si objedná {result} kvádrů a pyramida o {0} patrech z nich nevyjde.", "The builder orders {result} blocks and a {0}-tier pyramid does not work out."))

    c.fix("r3_q10", "miner", ("Oprav: šachovnicové pole", "Fix: the chequered floor"),
        ("Horník označuje ve štole políčka jako na šachovnici a chce vědět, kolik jich obarví (to první ano, sousední ne). Smyčka se ale zasekne. Najdi proč.",
         "The miner marks squares in the tunnel like a chessboard and wants to know how many he paints (the first one yes, its neighbour no). The loop gets stuck. Find out why."),
        entry="obarvit",
        starter=code("""
            int obarvit(int radky, int sirka) {
                int pocet = 0;
                for (int i = 0; i < radky; i++) {
                    for (int j = 0; j < sirka; i++) {
                        if ((i + j) % 2 == 0) {
                            pocet++;
                        }
                    }
                }
                return pocet;
            }
        """),
        solution=code("""
            int obarvit(int radky, int sirka) {
                int pocet = 0;
                for (int i = 0; i < radky; i++) {
                    for (int j = 0; j < sirka; j++) {
                        if ((i + j) % 2 == 0) {
                            pocet++;
                        }
                    }
                }
                return pocet;
            }
        """),
        tests=[show([3, 4], 6), show([3, 3], 5), hide([1, 1], 1, "jedno políčko"), hide([0, 5], 0, "žádný řádek"), hide([5, 0], 0, "žádný sloupec")],
        hints=[("Podívej se na tři části vnitřního for. Mění se proměnná, kterou hlídá podmínka?",
                "Look at the three parts of the inner for. Does the variable watched by the condition change?"),
               ("Každý cyklus má zvyšovat své vlastní počítadlo.", "Every loop should advance its own counter.")])

    c.predict("r3_q11", "shepherd", ("Předpověz: svolávání stáda", "Predict: calling the flock"),
        ("Pastevkyně svolává ovce. Cyklus do-while nejdřív provede tělo a až potom se ptá. Co program vypíše?",
         "The shepherdess calls the sheep. A do-while loop runs its body first and asks afterwards. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int ztracene = 0;
                do {
                    printf("volam\n");
                    ztracene--;
                } while (ztracene > 0);

                int baliky = 3;
                do {
                    printf("%d\n", baliky);
                    baliky--;
                } while (baliky > 1);
                return 0;
            }
        """), "volam\n3\n2",
        hints=[("Proběhne první cyklus, i když žádná ovce nechybí?", "Does the first loop run even when no sheep is missing?"),
               ("do-while zkontroluje podmínku až na konci kola.", "do-while checks the condition only at the end of a round.")])

    c.hack("r3_q12", "sage", ("Cvičný hack: lavina", "Practice hack: the avalanche"),
        ("Mudrcova lavina se valí, dokud má kameny, a každý z nich ubírá 4 body. Měnit smíš jen řádek s [EDIT]. Uprav podmínku cyklu, aby se žádný kámen nehnul.",
         "The sage's avalanche rolls while it has stones and each one takes 4 points. You may only change the line marked [EDIT]. Change the loop condition so no stone moves."),
        "lavina",
        code("""
            #include <stdbool.h>

            Spell lavina(Target *t, Target *mudrc) {
                Spell s = {true, 0, ELEMENT_EARTH, t};
                int kameny = 5;
                while (kameny > 0) {   // [EDIT]
                    s.damage += 4;
                    kameny--;
                }
                return s;
            }
        """),
        code("""
            #include <stdbool.h>

            Spell lavina(Target *t, Target *mudrc) {
                Spell s = {true, 0, ELEMENT_EARTH, t};
                int kameny = 5;
                while (kameny > 9) {   // [EDIT]
                    s.damage += 4;
                    kameny--;
                }
                return s;
            }
        """),
        hints=[("Kolik kamenů je na začátku a kdy se cyklus vůbec spustí?", "How many stones are there at the start and when does the loop run at all?"),
               ("while proběhne jen tehdy, když podmínka platí už napoprvé.", "while runs only if the condition holds the very first time.")])

    c.write("r3_grand_ritual", "sage", ("Velký rituál: kruhy run", "The grand ritual: circles of runes"),
        ("Mudrc kreslí kruhy run po řadě: první má 3, druhý 6, třetí 9 a tak dál. Runy se číslují dohromady přes všechny kruhy a každá sedmá vyhasne. Vrať, kolik run svítí po zadaném počtu kruhů.",
         "The sage draws circles of runes one after another: the first has 3, the second 6, the third 9 and so on. Runes are numbered across all circles and every seventh one goes out. Return how many still glow after the given number of circles."),
        entry="sviti",
        starter=code("""
            int sviti(int kruhy) {
                return 0;
            }
        """),
        solution=code("""
            int sviti(int kruhy) {
                int poradi = 0;
                int svetla = 0;
                for (int kruh = 1; kruh <= kruhy; kruh++) {
                    for (int i = 0; i < kruh * 3; i++) {
                        poradi++;
                        if (poradi % 7 == 0) {
                            continue;
                        }
                        svetla++;
                    }
                }
                return svetla;
            }
        """),
        tests=[show([1], 3), show([2], 8), show([3], 16), hide([0], 0, "žádný kruh"), hide([5], 39), hide([7], 72)],
        hints=[("Jedním cyklem projdi kruhy, druhým runy v kruhu a měj jedno pořadové číslo navíc.",
                "Use one loop for the circles, another for the runes inside, and keep one running number as well."),
               ("Pořadí se nesmí s novým kruhem vynulovat. Příkaz continue přeskočí zbytek kola.",
                "The running number must not reset with a new circle. continue skips the rest of the round.")])

    # ---- malé úlohy polních úkolů

    c.field(3, ("Horník dostane za první den jeden groš, za druhý dva a tak dál. Vrať celkový výdělek za n dní. Za nula dní nedostane nic.",
                "The miner earns one groat on day one, two on day two and so on. Return the total for n days. With no days worked, the total is zero."),
        entry="soucet",
        starter="int soucet(int n) {\n    int s = 0;\n    for (int i = 1; i < n; i++) {\n        s += i;\n    }\n    return s;\n}\n",
        solution="int soucet(int n) {\n    int s = 0;\n    for (int i = 1; i <= n; i++) {\n        s += i;\n    }\n    return s;\n}\n",
        tests=[show([3], 6), show([1], 1), hide([0], 0)])
    c.field(3, ("Vrať dvojku umocněnou na n.", "Return two to the power of n."),
        entry="mocnina",
        starter="int mocnina(int n) {\n    int v = 0;\n    for (int i = 0; i < n; i++) {\n        v *= 2;\n    }\n    return v;\n}\n",
        solution="int mocnina(int n) {\n    int v = 1;\n    for (int i = 0; i < n; i++) {\n        v *= 2;\n    }\n    return v;\n}\n",
        tests=[show([3], 8), show([1], 2), hide([0], 1)])
    c.field(3, ("Soumary pouštějí průsmykem ve skupinách po sedmi. Vrať nejmenší násobek sedmi, který je aspoň n, aby se všichni vešli. Platí i nula.",
                "Pack animals pass through in groups of seven. Return the smallest multiple of seven that can hold at least n animals. Zero is also allowed."),
        entry="dalsi",
        starter="int dalsi(int n) {\n    while (n % 7 == 0) {\n        n++;\n    }\n    return n;\n}\n",
        solution="int dalsi(int n) {\n    while (n % 7 != 0) {\n        n++;\n    }\n    return n;\n}\n",
        tests=[show([10], 14), show([14], 14), hide([1], 7)])
    c.field(3, ("Spočítej číslice nezáporného čísla. I nula má jednu číslici.", "Count the digits of a non-negative number. Zero has one digit too."),
        entry="cislic",
        starter="int cislic(int n) {\n    int pocet = 0;\n    while (n > 0) {\n        n /= 10;\n        pocet++;\n    }\n    return pocet;\n}\n",
        solution="int cislic(int n) {\n    int pocet = 0;\n    do {\n        n /= 10;\n        pocet++;\n    } while (n > 0);\n    return pocet;\n}\n",
        tests=[show([347], 3), show([0], 1), hide([1000], 4)])
    c.field(3, ("Kvůli opravě se v sudé dny otevírá jen východní strana průsmyku. Vrať, kolik takových dnů připadne na dobu od prvního do n-tého dne včetně.",
                "During repairs, only the eastern side of the pass opens on even days. Count those days from day one through day n inclusive."),
        entry="sudych",
        starter="int sudych(int n) {\n    int pocet = 0;\n    for (int i = 1; i <= n; i += 2) {\n        pocet++;\n    }\n    return pocet;\n}\n",
        solution="int sudych(int n) {\n    int pocet = 0;\n    for (int i = 2; i <= n; i += 2) {\n        pocet++;\n    }\n    return pocet;\n}\n",
        tests=[show([10], 5), show([7], 3), hide([1], 0)])
    c.field(3, ("Vrať součin čísel od 1 do n.", "Return the product of the numbers from 1 to n."),
        entry="soucin",
        starter="int soucin(int n) {\n    int s = 1;\n    for (int i = 0; i <= n; i++) {\n        s *= i;\n    }\n    return s;\n}\n",
        solution="int soucin(int n) {\n    int s = 1;\n    for (int i = 1; i <= n; i++) {\n        s *= i;\n    }\n    return s;\n}\n",
        tests=[show([3], 6), show([5], 120), hide([0], 1)])

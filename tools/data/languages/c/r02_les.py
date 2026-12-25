"""C, oblast 2: Les Podmínek. if a else, nula jako nepravda, &&, ||, ! a switch s break."""
from kit import code, hide, show


def fill(c):
    c.demo("r2_d1", "ranger", ("Ukázka: stopy v blátě", "Demo: tracks in the mud"),
        ("Spusť program. Závorka za if je podmínka. V C platí, že nula znamená nepravdu a každé jiné číslo pravdu. Zkus si změnit hodnoty a sleduj, které řádky se vypíšou.",
         "Run the program. The brackets after if hold a condition. In C zero means false and any other number means true. Change the values and watch which lines get printed."),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int stopy = 3;
                int krev = 0;
                if (stopy) {
                    printf("nekdo tu byl\n");
                }
                if (krev) {
                    printf("je zraneny\n");
                } else {
                    printf("je zdravy\n");
                }
                if (stopy > 2) {
                    printf("cela smecka\n");
                }
                return 0;
            }
        """))

    c.predict("r2_q01", "hermit", ("Předpověz: poustevníkův večer", "Predict: the hermit's evening"),
        ("Poustevník se před spaním podívá na teplotu a na zásobu dřeva. Co program vypíše?",
         "Before going to bed the hermit checks the temperature and his firewood. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int stupne = 0;
                int polena = 7;
                if (stupne) {
                    printf("sedi venku\n");
                } else {
                    printf("jde dovnitr\n");
                }
                if (polena > 5) {
                    printf("zatopi\n");
                } else if (polena > 0) {
                    printf("setri\n");
                } else {
                    printf("mrzne\n");
                }
                return 0;
            }
        """), "jde dovnitr\nzatopi",
        hints=[("Co v C znamená nula v závorce za if?", "What does zero inside the brackets of if mean in C?"),
               ("V řetězu if a else if se provede jen první větev, jejíž podmínka platí.",
                "In a chain of if and else if only the first branch with a true condition runs.")])

    c.blanks("r2_q02", "scout", ("Doplň: kouřové signály", "Fill in: smoke signals"),
        ("Zvěd počítá sloupy kouře nad lesem. Žádný znamená stezku 1. Jeden až tři znamenají stezku 2. Čtyři a víc stezku 3. Doplň prázdná místa.",
         "The scout counts columns of smoke above the forest. None means path 1. One to three mean path 2. Four or more mean path 3. Fill in the gaps."),
        entry="stezka",
        starter=code("""
            int stezka(int dymy) {
                if (dymy ____ 0) {
                    return 1;
                } ____ if (dymy <= 3) {
                    return 2;
                }
                return 3;
            }
        """),
        solution=code("""
            int stezka(int dymy) {
                if (dymy == 0) {
                    return 1;
                } else if (dymy <= 3) {
                    return 2;
                }
                return 3;
            }
        """),
        tests=[show([0], 1), show([2], 2), show([5], 3), hide([3], 2, "poslední pro stezku 2"), hide([4], 3, "první pro stezku 3")],
        hints=[("První mezera je porovnání na rovnost, druhá slovo, které spojí dvě podmínky.",
                "The first gap is a test for equality, the second is the word that links the two conditions."),
               ("Porovnává se dvěma rovnítky. else if se zkouší jen tehdy, když první podmínka neplatila.",
                "Equality is compared with two equals signs. else if is checked only when the first condition failed.")],
        scene=("Zvěd spočítá sloupy kouře a ukáže na stezku {result}.", "The scout counts the columns of smoke and points to path {result}.",
               "Zvěd posílá lidi na stezku {result} a ti se vracejí celí začouzení.", "The scout sends people down path {result} and they come back covered in soot."))

    c.write("r2_q03", "ranger", ("Seno do krmelce", "Hay for the feeder"),
        ("Hraničářka Vela nosí do krmelce jeden balík sena. Když mrzne (teplota pod nulou), přidá druhý. Když je sněhu víc než 20 centimetrů, přidá ještě jeden. Vrať počet balíků.",
         "Ranger Vela carries one bale of hay to the feeder. When it freezes (temperature below zero) she adds a second one. When the snow is deeper than 20 centimetres she adds one more. Return the number of bales."),
        entry="seno",
        starter=code("""
            int seno(int teplota, int snih) {
                int baliky = 1;
                return baliky;
            }
        """),
        solution=code("""
            int seno(int teplota, int snih) {
                int baliky = 1;
                if (teplota < 0) {
                    baliky = baliky + 1;
                }
                if (snih > 20) {
                    baliky = baliky + 1;
                }
                return baliky;
            }
        """),
        tests=[show([5, 0], 1), show([-3, 0], 2), show([-8, 35], 3), hide([0, 0], 1, "nula ještě nemrzne"),
               hide([2, 20], 1, "přesně 20 cm"), hide([4, 21], 2, "sníh bez mrazu")],
        hints=[("Mráz a sníh jsou dvě různé věci a mohou nastat obě najednou.", "Frost and snow are two separate things and both can happen at once."),
               ("Po jedné větvi if může následovat samostatná podmínka if. Ta se vyhodnotí i v případě, že první podmínka platila.",
                "A separate if after the first one is checked even when the first condition is true.")],
        scene=("Vela naplní krmelec. Počet balíků sena: {result}.", "Vela drops {result} bales into the feeder and the deer gather round.",
               "Vela přinesla seno. Počet balíků nesedí, je jich {result}.", "Vela brings {result} bales. The deer give her a slightly reproachful look."),
        similar=(("Deky do tábora", "Blankets for the camp"), "int deky(int zima, int dest) {\n    int pocet = 1;\n    if (zima > 0) {\n        pocet = pocet + 2;\n    }\n    if (dest > 0) {\n        pocet = pocet + 1;\n    }\n    return pocet;\n}",
                 ("Začne se základem a každá podmínka samostatně přidá svůj díl.", "Start with a base and let each condition add its own share.")))

    c.modify("r2_q04", "woodcutter", ("Uprav: strom s hnízdem", "Modify: the tree with a nest"),
        ("Dřevorubec kácí stromy s obvodem aspoň 100 centimetrů. Strom s hnízdem musí nechat stát. Parametr hnizdo je 1, pokud v něm hnízdí sova, jinak 0. Vrať 1 pro kácení a 0 pro strom, který zůstane stát.",
         "The woodcutter fells trees with a circumference of at least 100 centimetres. A tree with a nest must stay standing. The parameter hnizdo is 1 if an owl nests in the tree and 0 otherwise. Return 1 to fell the tree and 0 to leave it standing."),
        entry="kacet",
        starter=code("""
            int kacet(int obvod, int hnizdo) {
                return obvod >= 100;
            }
        """),
        solution=code("""
            int kacet(int obvod, int hnizdo) {
                return obvod >= 100 && !hnizdo;
            }
        """),
        tests=[show([150, 0], 1), show([150, 1], 0), show([80, 0], 0), hide([100, 0], 1, "přesně 100"), hide([99, 1], 0, "tenký s hnízdem")],
        hints=[("Kácet se smí jen tehdy, když platí dvě věci zároveň.", "Felling is allowed only when two things hold at the same time."),
               ("Znaky && spojují podmínky, které musí platit obě. Vykřičník udělá z „je hnízdo“ tvrzení „hnízdo není“.",
                "&& joins conditions that both have to hold. The exclamation mark turns \"there is a nest\" into \"there is no nest\".")])

    c.parsons("r2_q05", "herbalist", ("Seřaď: police na byliny", "Put in order: shelves for herbs"),
        ("Bylinkářka ukládá byliny podle čísla druhu. Druhy 1 a 2 patří na polici 10, druh 3 na polici 4. Cokoli jiného má skončit na polici 0. Seřaď řádky, dva do funkce nepatří.",
         "The herbalist shelves herbs by kind number. Kinds 1 and 2 belong on shelf 10, kind 3 on shelf 4. Anything else goes to shelf 0. Put the lines in order, two of them do not belong."),
        entry="police",
        lines=["int police(int druh) {", "    switch (druh) {", "        case 1:", "        case 2:", "            return 10;",
               "        case 3:", "            return 4;", "        default:", "            return 0;", "    }", "}"],
        distractors=["    if (druh) {", "            return druh;"],
        tests=[show([1], 10), show([3], 4), show([2], 10), hide([7], 0, "neznámý druh"), hide([0], 0, "nula")],
        hints=[("Dva druhy sdílejí stejnou polici. Jejich case mohou stát hned pod sebou.",
                "Two kinds share one shelf. Their case labels can stand right under each other."),
               ("switch skočí na odpovídající case a pokračuje dolů. default chytí všechny ostatní hodnoty.",
                "switch jumps to the matching case and carries on downwards. default catches every other value.")],
        scene=("Bylinkářka uloží druh {0} na polici {result}.", "The herbalist puts kind {0} on shelf {result}.",
               "Bylinkářka hledá polici {result} a druh {0} tam rozhodně nepatří.", "The herbalist looks for shelf {result}, and kind {0} certainly does not belong there."))

    c.fix("r2_q06", "hermit", ("Oprav: čaj, který se louhuje moc dlouho", "Fix: the tea that steeps too long"),
        ("Poustevník louhuje mátu 3 minuty, šípek 5 minut a všechno ostatní 10 minut. Máta je číslo 1, šípek 2. Máta mu ale vychází pětiminutová. Najdi chybu.",
         "The hermit steeps mint for 3 minutes, rosehip for 5 and everything else for 10. Mint is number 1, rosehip is 2. Yet the mint comes out at five minutes. Find the mistake."),
        entry="minuty",
        starter=code("""
            int minuty(int bylina) {
                int cas = 0;
                switch (bylina) {
                    case 1:
                        cas = 3;
                        /* fall through */
                    case 2:
                        cas = 5;
                        break;
                    default:
                        cas = 10;
                }
                return cas;
            }
        """),
        solution=code("""
            int minuty(int bylina) {
                int cas = 0;
                switch (bylina) {
                    case 1:
                        cas = 3;
                        break;
                    case 2:
                        cas = 5;
                        break;
                    default:
                        cas = 10;
                }
                return cas;
            }
        """),
        tests=[show([1], 3), show([2], 5), show([6], 10), hide([0], 10, "neznámá bylina")],
        hints=[("Projdi funkci prstem pro mátu a nezastavuj se dřív, než ti to kód přikáže.",
                "Trace the function for mint and do not stop until the code tells you to."),
               ("Bez break spadne provádění do dalšího case.", "Without break execution falls through into the next case.")],
        similar=(("Cena převozu", "The ferry fare"), "int prevoz(int co) {\n    int cena = 0;\n    switch (co) {\n        case 1:\n            cena = 2;\n            break;\n        case 2:\n            cena = 6;\n            break;\n    }\n    return cena;\n}",
                 ("Každá větev končí break, jinak by pokračovala v té další.", "Every branch ends with break, otherwise it would run on into the next one.")))

    c.fix("r2_q07", "ranger", ("Oprav: závora, která pustí každého", "Fix: the barrier that lets everyone through"),
        ("Do lesa se smí s propustkou (propustka je 1) nebo jako známý hraničářky (znamy je 1). Funkce vrací 1, když se závora zvedne. Teď pouští i úplné cizince.",
         "You may enter the forest with a permit (propustka is 1) or as someone the ranger knows (znamy is 1). The function returns 1 when the barrier goes up. Right now it lets total strangers in."),
        entry="pustit",
        starter=code("""
            int pustit(int propustka, int znamy) {
                if (propustka = 1) {
                    return 1;
                }
                if (znamy == 1) {
                    return 1;
                }
                return 0;
            }
        """),
        solution=code("""
            int pustit(int propustka, int znamy) {
                if (propustka == 1) {
                    return 1;
                }
                if (znamy == 1) {
                    return 1;
                }
                return 0;
            }
        """),
        tests=[show([1, 0], 1), show([0, 0], 0), show([0, 1], 1), hide([1, 1], 1, "obojí")],
        hints=[("Porovnej obě podmínky znak po znaku.", "Compare the two conditions character by character."),
               ("Jedno rovnítko do proměnné zapisuje, dvě rovnítka porovnávají.", "One equals sign stores a value, two equals signs compare.")])

    c.predict("r2_q08", "woodcutter", ("Předpověz: líný dřevorubec", "Predict: the lazy woodcutter"),
        ("Dřevorubec nechce dělat nic zbytečně. Funkce při zavolání ohlásí, co právě udělal. Co program vypíše?",
         "The woodcutter hates doing anything pointless. Each function announces what he has just done. What does the program print?"),
        code(r"""
            #include <stdio.h>

            int nabrousit(void) {
                printf("brousim\n");
                return 1;
            }

            int namazat(void) {
                printf("mazu\n");
                return 0;
            }

            int main(void) {
                if (namazat() && nabrousit()) {
                    printf("do lesa\n");
                }
                if (nabrousit() || namazat()) {
                    printf("domu\n");
                }
                return 0;
            }
        """), "mazu\nbrousim\ndomu",
        hints=[("Potřebuje C znát pravou stranu, když už levá rozhodla?", "Does C need the right side once the left one has decided?"),
               ("U && stačí nepravda vlevo a u || pravda vlevo. Zbytek se už nezavolá.",
                "For && a false left side is enough, for || a true one. The rest is never called.")])

    c.write("r2_q09", "scout", ("Napiš: smíš přes brod?", "Write: may you cross the ford?"),
        ("Zvěd změří hloubku brodu v centimetrech a sílu proudu. Pěší projde při hloubce nejvýš 50 a proudu nejvýš 3. Člověk na koni (kun je true) projde při hloubce nejvýš 120 bez ohledu na proud. Vrať, zda se smí přejít.",
         "The scout measures the depth of the ford in centimetres and the strength of the current. A walker may cross at a depth of at most 50 and a current of at most 3. A rider (kun is true) may cross at a depth of at most 120 regardless of the current. Return whether the crossing is allowed."),
        entry="brod",
        starter=code("""
            #include <stdbool.h>

            bool brod(int hloubka, int proud, bool kun) {
                return false;
            }
        """),
        solution=code("""
            #include <stdbool.h>

            bool brod(int hloubka, int proud, bool kun) {
                return (hloubka <= 50 && proud <= 3) || (kun && hloubka <= 120);
            }
        """),
        tests=[show([40, 2, False], True), show([80, 1, False], False), show([100, 9, True], True), hide([50, 3, False], True, "přesně na hranici"),
               hide([121, 0, True], False, "hluboko i pro koně"), hide([30, 5, False], False, "silný proud")],
        hints=[("Jsou dvě cesty, jak se dostat na druhou stranu. Napiš si je zvlášť.", "There are two ways to get across. Write them down separately."),
               ("Uvnitř jedné cesty musí platit všechno (&&), mezi cestami stačí jedna (||). Závorky to udrží pohromadě.",
                "Inside one way everything must hold (&&), between the ways one is enough (||). Brackets keep it together.")],
        similar=(("Kdo smí do stodoly", "Who may enter the barn"), "#include <stdbool.h>\n\nbool smi(int vek, bool svicka, bool hospodar) {\n    return (vek >= 12 && !svicka) || hospodar;\n}",
                 ("Dvě cesty spojené ||, uvnitř první cesty musí platit obojí.", "Two ways joined by ||, and inside the first one both things must hold.")))

    c.modify("r2_q10", "ranger", ("Uprav: noční stráž", "Modify: the night watch"),
        ("Hraničářka hodnotí nebezpečí podle zvířete. Zajíc (1) má 0 bodů, vlk (2) má 2, medvěd (3) má 3 a neznámé zvíře 1. Přidej divočáka (4) za 2 body. V noci (noc je 1) přičti 2 body každému zvířeti s nenulovým hodnocením.",
         "The ranger rates each animal. A hare (1) scores 0, a wolf (2) scores 2, a bear (3) scores 3 and an unknown animal scores 1. Add the boar (4) with 2 points. At night (noc is 1), add 2 points to every animal with a non-zero score."),
        entry="nebezpeci",
        starter=code("""
            int nebezpeci(int zvire, int noc) {
                switch (zvire) {
                    case 1:
                        return 0;
                    case 2:
                        return 2;
                    case 3:
                        return 3;
                    default:
                        return 1;
                }
            }
        """),
        solution=code("""
            int nebezpeci(int zvire, int noc) {
                int body = 1;
                switch (zvire) {
                    case 1:
                        body = 0;
                        break;
                    case 2:
                    case 4:
                        body = 2;
                        break;
                    case 3:
                        body = 3;
                        break;
                }
                if (noc == 1 && body > 0) {
                    body = body + 2;
                }
                return body;
            }
        """),
        tests=[show([4, 0], 2), show([2, 1], 4), show([3, 0], 3), hide([1, 1], 0, "zajíc v noci"), hide([9, 1], 3, "neznámé zvíře v noci"), hide([4, 1], 4, "divočák v noci")],
        hints=[("Dokud větve rovnou vracejí výsledek, nemáš kde přičíst noční body.", "While the branches return straight away there is nowhere to add the night points."),
               ("Ulož body do proměnné, ve větvích místo return použij break a noc vyřeš až za switch.",
                "Keep the points in a variable, use break instead of return and deal with the night after the switch.")])

    c.hack("r2_q11", "hermit", ("Cvičný hack: poustevníkův osten", "Practice hack: the hermit's spike"),
        ("Poustevníkův osten zasáhne, když tě vidí nebo když má sílu aspoň 7. Měnit smíš jen řádek s [EDIT]. Uprav podmínku tak, aby osten minul.",
         "The hermit's spike strikes when it can see you or when its strength is at least 7. You may only change the line marked [EDIT]. Adjust the condition so the spike misses."),
        "osten",
        code("""
            #include <stdbool.h>

            Spell osten(Target *t, Target *strazce) {
                int sila = 4;
                bool vidi = true;
                Spell s = {true, 15, ELEMENT_EARTH, t};
                s.hit = vidi || sila >= 7;   // [EDIT]
                return s;
            }
        """),
        code("""
            #include <stdbool.h>

            Spell osten(Target *t, Target *strazce) {
                int sila = 4;
                bool vidi = true;
                Spell s = {true, 15, ELEMENT_EARTH, t};
                s.hit = vidi && sila >= 7;   // [EDIT]
                return s;
            }
        """),
        hints=[("Která z obou částí podmínky je teď pravdivá?", "Which of the two parts of the condition is true right now?"),
               ("Nebo chce aspoň jednu pravdu, a zároveň chce obě.", "Or needs at least one truth, and needs both.")])

    c.demo("r2_s1", "herbalist", ("Ukázka: switch", "Demo: switch"),
        ("switch vybere větev podle celého čísla. Spusť program a všimni si, co dělá break a co se stane, když chybí. default se použije, když nesedí žádný case.",
         "switch picks a branch by a whole number. Run the program and see what break does and what happens without it. default is used when no case matches."),
        code(r"""
            #include <stdio.h>

            int main(void) {
                int den = 2;
                switch (den) {
                    case 1:
                        printf("sbiram\n");
                        break;
                    case 2:
                        printf("susim\n");
                        // fall through
                    case 3:
                        printf("michani\n");
                        break;
                    default:
                        printf("odpocivam\n");
                }
                return 0;
            }
        """))

    c.predict("r2_s2", "scout", ("Předpověz: signály rohem", "Predict: horn signals"),
        ("Zvěd odpovídá na troubení rohu. Funkce dostane počet zatroubení a tady ji zavoláme třikrát. Několik case může stát nad stejnými příkazy. Co program vypíše?",
         "The scout answers blasts of the horn. The function gets the number of blasts and we call it three times. Several case labels may share the same statements. What does the program print?"),
        code(r"""
            #include <stdio.h>

            void odpoved(int zatroubeni) {
                int kroky = 0;
                switch (zatroubeni) {
                    case 1:
                    case 2:
                        printf("jdu\n");
                        kroky = 5;
                        break;
                    case 3:
                        printf("utec\n");
                        kroky = 20;
                        break;
                    default:
                        printf("co?\n");
                }
                if (kroky) {
                    printf("%d\n", kroky);
                }
            }

            int main(void) {
                odpoved(2);
                odpoved(0);
                odpoved(3);
                return 0;
            }
        """), "jdu\n5\nco?\nutec\n20",
        hints=[("Najdi pro každé volání, na který case se skočí.", "For each call find which case is jumped to."),
               ("Po switch se ještě rozhoduje podle kroky. Nula znamená nepravdu.",
                "After the switch there is one more decision based on kroky. Zero means false.")])

    # ---- malé úlohy polních úkolů

    c.field(2, ("Brána má dva vchody. Sudé číslo na lístku znamená pravý vchod (vrať 1), liché levý (vrať 0).",
                "The gate has two entrances. An even ticket number means the right entrance (return 1), and an odd number means the left (return 0)."),
        entry="sude",
        starter="int sude(int n) {\n    if (n % 2) {\n        return 1;\n    }\n    return 0;\n}\n",
        solution="int sude(int n) {\n    if (n % 2 == 0) {\n        return 1;\n    }\n    return 0;\n}\n",
        tests=[show([4], 1), show([7], 0), hide([0], 1)])
    c.field(2, ("Vrať 1, když hodnota leží od 10 do 20 včetně, jinak 0.", "Return 1 when the value lies from 10 to 20 inclusive, otherwise 0."),
        entry="v_rozmezi",
        starter="int v_rozmezi(int x) {\n    return x >= 10 || x <= 20;\n}\n",
        solution="int v_rozmezi(int x) {\n    return x >= 10 && x <= 20;\n}\n",
        tests=[show([15], 1), show([25], 0), hide([10], 1), hide([20], 1), hide([9], 0)])
    c.field(2, ("Zvěd porovnává výšky dvou břehů. Vrať, o kolik je vyšší břeh nad tím nižším. Stejné výšky dávají 0.",
                "The scout compares the heights of two riverbanks. Return how much higher the taller bank is. Equal heights give 0."),
        entry="rozdil",
        starter="int rozdil(int a, int b) {\n    int d = a - b;\n    if (d > 0) {\n        d = -d;\n    }\n    return d;\n}\n",
        solution="int rozdil(int a, int b) {\n    int d = a - b;\n    if (d < 0) {\n        d = -d;\n    }\n    return d;\n}\n",
        tests=[show([9, 4], 5), show([4, 9], 5), hide([3, 3], 0)])
    c.field(2, ("Vrať -1 pro záporné číslo, 0 pro nulu a 1 pro kladné.", "Return -1 for a negative number, 0 for zero and 1 for a positive one."),
        entry="znamenko",
        starter="int znamenko(int x) {\n    if (x < 0) {\n        return -1;\n    }\n    return 1;\n}\n",
        solution="int znamenko(int x) {\n    if (x < 0) {\n        return -1;\n    }\n    if (x == 0) {\n        return 0;\n    }\n    return 1;\n}\n",
        tests=[show([8], 1), show([0], 0), hide([-3], -1)])
    c.field(2, ("Vstup projde, když máš klíč nebo znáš heslo (hodnoty 0 a 1).", "You get in when you have the key or know the password (values 0 and 1)."),
        entry="projde",
        starter="int projde(int klic, int heslo) {\n    return klic && heslo;\n}\n",
        solution="int projde(int klic, int heslo) {\n    return klic || heslo;\n}\n",
        tests=[show([1, 0], 1), show([0, 0], 0), hide([0, 1], 1), hide([1, 1], 1)])
    c.field(2, ("Barva 1 má 5 bodů, barva 2 má 8 bodů, ostatní 0. Doplň, co v přepínači chybí.", "Colour 1 is worth 5 points, colour 2 is worth 8, others 0. Add what is missing in the switch."),
        entry="body",
        starter="int body(int barva) {\n    int b = 0;\n    switch (barva) {\n        case 1:\n            b = 5;\n        case 2:\n            b = 8;\n    }\n    return b;\n}\n",
        solution="int body(int barva) {\n    int b = 0;\n    switch (barva) {\n        case 1:\n            b = 5;\n            break;\n        case 2:\n            b = 8;\n            break;\n    }\n    return b;\n}\n",
        tests=[show([1], 5), show([2], 8), hide([3], 0)])

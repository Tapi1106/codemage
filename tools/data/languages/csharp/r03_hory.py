"""C#, oblast 3: Smyčkové hory. for, while, foreach a vnořené cykly."""
from kit import code, hide, show


def fill(cs):
    cs.demo("r3_d1", "sage", ("Ukázka: ozvěna ve štítech", "Demo: the echo between the peaks"),
        ("Spusť program. Cyklus for opakuje blok s počítadlem, foreach projde po řadě všechny prvky řady. int[] je řada celých čísel.",
         "Run the program. A for loop repeats a block with a counter, foreach visits every item of a row one by one. int[] is a row of whole numbers."),
        code("""
            for (int i = 1; i <= 3; i++)
            {
                Console.WriteLine($"Hej! po {i}.");
            }

            int[] vrcholy = new[] { 900, 1250, 1100 };
            foreach (int metry in vrcholy)
            {
                Console.WriteLine($"Ozvěna od štítu {metry} m");
            }
        """))

    cs.predict("r3_q01", "miner", ("Předpověz: klec v šachtě", "Predict: the cage in the shaft"),
        ("Klec sjíždí šachtou po třech sázích. Sleduj počítadlo cyklu i to, co se vypíše po něm. Co program vypíše?",
         "The cage goes down the shaft three fathoms at a time. Watch the loop counter and what gets printed after the loop. What does the program print?"),
        code("""
            int hloubka = 0;
            for (int i = 0; i < 4; i++)
            {
                hloubka += 3;
                if (i % 2 == 0)
                {
                    Console.WriteLine($"zazvoní v {hloubka}");
                }
            }
            Console.WriteLine($"dole {hloubka}");
        """), "zazvoní v 3\nzazvoní v 9\ndole 12",
        hints=[("Napiš si pro každé kolo hodnoty i a hloubka.", "Write down the values of i and hloubka for every round."),
               ("Počítadlo začíná nulou a tělo cyklu proběhne, jen dokud platí podmínka.", "The counter starts at zero and the body runs only while the condition holds.")])

    cs.blanks("r3_q02", "builder", ("Doplň: kameny pro pilíře", "Fill in: stones for the piers"),
        ("Most má pilíře číslované od 1. Na první padne jeden kámen, na druhý dva, na třetí tři a tak dál. Doplň, ať funkce vrátí počet kamenů pro všechny pilíře.",
         "The bridge has piers numbered from 1. The first takes one stone, the second two, the third three and so on. Fill in so the function returns the number of stones for all the piers."),
        entry="Kameny",
        starter=code("""
            int Kameny(int pilire)
            {
                int celkem = 0;
                for (int i = 1; i ____ pilire; i++)
                {
                    celkem ____ i;
                }
                return celkem;
            }
        """),
        solution=code("""
            int Kameny(int pilire)
            {
                int celkem = 0;
                for (int i = 1; i <= pilire; i++)
                {
                    celkem += i;
                }
                return celkem;
            }
        """),
        tests=[show([3], 6), show([5], 15), hide([1], 1, "jediný pilíř"), hide([0], 0, "žádný pilíř"), hide([10], 55)],
        hints=[("Poslední pilíř se musí počítat také. A kámen se k celku přidává, nepřepisuje ho.", "The last pier must be counted too. And stones are added to the total, not written over it."),
               ("Cyklus s i <= n projde i samotné n. Sbírání do jedné proměnné dělá +=.", "A loop with i <= n includes n itself. Collecting into one variable is done with +=.")],
        scene=("Stavitel naveze {result} kamenů a pro {0} pilířů to vyjde akorát.", "The builder carts in {result} stones, exactly right for {0} piers.",
               "Stavitel naveze {result} kamenů a poslední pilíř je nedostavěný.", "The builder carts in {result} stones and the last pier stays unfinished."),
        similar=(("Sudy v pyramidě", "Barrels in a pyramid"), "int Sudy(int vrstvy)\n{\n    int celkem = 0;\n    for (int v = 1; v <= vrstvy; v++)\n    {\n        celkem += v * 2;\n    }\n    return celkem;\n}",
                 ("Proměnná založená před cyklem si nese součet z kola do kola.", "A variable created before the loop carries the sum from round to round.")))

    cs.fix("r3_q03", "shepherd", ("Oprav: počítání jehňat", "Fix: counting the lambs"),
        ("Pastevkyně má zapsané váhy ovcí v kilech. Kdo váží méně než 20, je ještě jehně, a ona chce vědět, kolik jehňat ve stádě je. Funkce ale vrací nanejvýš jedničku. Oprav ji.",
         "The shepherdess has written down the weights of her sheep in kilos. Anything lighter than 20 is still a lamb, and she wants to know how many lambs there are. The function never returns more than one. Fix it."),
        entry="Jehnata",
        starter=code("""
            int Jehnata(int[] vahy)
            {
                int pocet = 0;
                foreach (int vaha in vahy)
                {
                    pocet = 0;
                    if (vaha < 20)
                    {
                        pocet++;
                    }
                }
                return pocet;
            }
        """),
        solution=code("""
            int Jehnata(int[] vahy)
            {
                int pocet = 0;
                foreach (int vaha in vahy)
                {
                    if (vaha < 20)
                    {
                        pocet++;
                    }
                }
                return pocet;
            }
        """),
        tests=[show([[12, 45, 18]], 2), show([[8, 9, 10, 60]], 3), hide([[]], 0, "prázdné stádo"), hide([[20]], 0, "přesně 20 kg"), hide([[19, 19]], 2)],
        hints=[("Co se s počítadlem stane na začátku každého kola?", "What happens to the counter at the start of every round?"),
               ("Sbírací proměnná se zakládá a nuluje jen jednou, před cyklem.", "A collecting variable is created and zeroed only once, before the loop.")],
        scene=("Pastevkyně odvede {result} jehňat do závětří.", "The shepherdess takes {result} lambs into shelter.",
               "Pastevkyně odvede jen {result} a ostatní jehňata bečí ve vánici.", "The shepherdess takes only {result} and the other lambs bleat in the blizzard."))

    cs.fix("r3_q04", "builder", ("Oprav: olej v lampě na lešení", "Fix: lamp oil on the scaffold"),
        ("Lampa na lešení spálí za hodinu danou dávku oleje. Hodina se počítá jen tehdy, když na ni olej vystačí, klidně úplně přesně. Funkce vrací o hodinu méně, když olej vyjde beze zbytku. Oprav ji.",
         "The lamp on the scaffold burns a set amount of oil every hour. An hour counts only if there is enough oil for it, exactly enough included. The function returns one hour too few when the oil comes out even. Fix it."),
        entry="Hodiny",
        starter=code("""
            int Hodiny(int olej, int davka)
            {
                int hodiny = 0;
                while (olej > davka)
                {
                    olej -= davka;
                    hodiny++;
                }
                return hodiny;
            }
        """),
        solution=code("""
            int Hodiny(int olej, int davka)
            {
                int hodiny = 0;
                while (olej >= davka)
                {
                    olej -= davka;
                    hodiny++;
                }
                return hodiny;
            }
        """),
        tests=[show([10, 3], 3), show([12, 4], 3), hide([2, 5], 0, "olej nestačí ani na hodinu"), hide([5, 5], 1, "právě na jednu"), hide([0, 2], 0)],
        hints=[("Sleduj olej v posledním kole, když je ho přesně na jednu dávku.", "Follow the oil in the last round, when there is exactly one portion."),
               ("Podmínka cyklu říká, kdy se ještě pokračuje. Patří sem i rovnost.", "The loop condition says when to keep going. Equality belongs there too.")])

    cs.write("r3_q05", "miner", ("Napiš: unavený kopáč", "Write: the tiring digger"),
        ("Horník první den prokope tolik sáhů, kolik udává tempo, a každý další den o jeden méně, nejméně však jeden. Vrať, za kolik dní prokope chodbu dané délky.",
         "On the first day the miner digs as many fathoms as tempo says, and one fathom fewer on each following day, but never fewer than one. Return how many days it takes to dig a tunnel of the given length (delka)."),
        entry="Dny",
        starter=code("""
            int Dny(int delka, int tempo)
            {
                return 0;
            }
        """),
        solution=code("""
            int Dny(int delka, int tempo)
            {
                int dny = 0;
                while (delka > 0)
                {
                    delka -= tempo;
                    dny++;
                    if (tempo > 1)
                    {
                        tempo--;
                    }
                }
                return dny;
            }
        """),
        tests=[show([12, 5], 3), show([4, 1], 4), hide([0, 3], 0, "není co kopat"), hide([3, 10], 1, "hotovo první den"), hide([10, 3], 7, "tempo se zastaví na jedničce")],
        hints=[("Nevíš předem, kolik kol bude potřeba. Který cyklus běží, dokud něco zbývá?", "You do not know the number of rounds in advance. Which loop runs while something remains?"),
               ("V každém kole uber z délky, přičti den a teprve potom sniž tempo.", "In every round take away from the length, add a day and only then lower the pace.")],
        similar=(("Sníh na střeše", "Snow on the roof"), "int Lopaty(int snih)\n{\n    int lopaty = 0;\n    while (snih > 0)\n    {\n        snih -= 7;\n        lopaty++;\n    }\n    return lopaty;\n}",
                 ("Cyklus while běží, dokud zbývá práce, a počítá kola.", "A while loop runs as long as there is work left and counts the rounds.")))

    cs.parsons("r3_q06", "pass_guard", ("Seřaď: první tmavá věž", "Put in order: the first dark tower"),
        ("Na věžích mají hořet strážné ohně. V řadě čísel znamená 1 hořící oheň a 0 vyhaslý. Funkce vrátí pořadové číslo první vyhaslé věže počítané od 1, nebo -1, když hoří všechny. Seřaď řádky, dva nepatří nikam.",
         "Watch fires should burn on the towers. In the row of numbers 1 means a burning fire and 0 a dead one. The function returns the number of the first dead tower counted from 1, or -1 when all are burning. Order the lines, two belong nowhere."),
        entry="Tmava",
        lines=["int Tmava(int[] ohne)", "{", "    int cislo = 0;", "    foreach (int ohen in ohne)", "    {", "        cislo++;", "        if (ohen == 0)", "        {", "            return cislo;", "        }", "    }", "    return -1;", "}"],
        distractors=["            break;", "        return -1;"],
        tests=[show([[1, 0, 1]], 2), show([[1, 1]], -1), hide([[0]], 1, "hned první"), hide([[]], -1, "žádné věže"), hide([[1, 1, 0, 0]], 3)],
        hints=[("Kdy smíš říct, že jsou všechny věže rozsvícené?", "When can you say that all towers are lit?"),
               ("Odpověď „žádná“ patří až za cyklus. Return uvnitř cyklu ukončí celou funkci.", "The \"none\" answer belongs after the loop. A return inside the loop ends the whole function.")])

    cs.modify("r3_q07", "shepherd", ("Uprav: vědro na mléko", "Modify: the milk pail"),
        ("Funkce sčítá mléko od ovcí jednu po druhé. Do vědra se ale vejde jen daný počet hrnků. Uprav ji, aby skončila, jakmile je vědro plné, a vrátila nejvýš jeho obsah. Cyklus se přeruší slovem break.",
         "The function adds up the milk of the sheep one by one. The pail only holds a given number of mugs. Change it so that it stops as soon as the pail is full and returns at most its capacity. The word break leaves a loop."),
        entry="Mleko",
        starter=code("""
            int Mleko(int[] davky, int vedro)
            {
                int celkem = 0;
                foreach (int davka in davky)
                {
                    celkem += davka;
                }
                return celkem;
            }
        """),
        solution=code("""
            int Mleko(int[] davky, int vedro)
            {
                int celkem = 0;
                foreach (int davka in davky)
                {
                    celkem += davka;
                    if (celkem >= vedro)
                    {
                        celkem = vedro;
                        break;
                    }
                }
                return celkem;
            }
        """),
        tests=[show([[2, 3, 4], 20], 9), show([[5, 6, 7], 10], 10), hide([[], 5], 0, "žádné ovce"), hide([[4, 4], 8], 8, "přesně plné"), hide([[9], 4], 4, "první ovce přelije")],
        hints=[("Zkontroluj vědro hned po přičtení každé dávky.", "Check the pail right after adding each amount."),
               ("Když součet dosáhne obsahu, srovnej ho na obsah a cyklus ukonči.", "When the total reaches the capacity, cap it there and end the loop.")],
        scene=("Ve vědru je {result} hrnků mléka a nic neteče na zem.", "The pail holds {result} mugs of milk and nothing spills.",
               "Vědro přetéká, pastevkyně počítá {result} hrnků.", "The pail overflows while the shepherdess counts {result} mugs."),
        similar=(("Vozík s uhlím", "A coal cart"), "int Uhli(int[] lopaty)\n{\n    int vozik = 0;\n    foreach (int lopata in lopaty)\n    {\n        if (vozik >= 30)\n        {\n            break;\n        }\n        vozik += lopata;\n    }\n    return vozik;\n}",
                 ("Slovo break opustí cyklus dřív, než projde celá řada.", "The word break leaves the loop before the whole row is walked.")))

    cs.predict("r3_q08", "sage", ("Předpověz: mudrcovy kamínky", "Predict: the sage's pebbles"),
        ("Mudrc skládá kamínky do řad cyklem v cyklu. Vnitřní cyklus běží celý pro každé kolo vnějšího. Co program vypíše?",
         "The sage lays pebbles in rows with a loop inside a loop. The inner loop runs completely for every round of the outer one. What does the program print?"),
        code("""
            for (int rada = 1; rada <= 3; rada++)
            {
                string kaminky = "";
                for (int i = rada; i <= 3; i++)
                {
                    kaminky += "o";
                }
                Console.WriteLine($"{rada}: {kaminky}");
            }
        """), "1: ooo\n2: oo\n3: o",
        hints=[("Kde vnitřní cyklus začíná v první a kde ve třetí řadě?", "Where does the inner loop start in the first row and where in the third?"),
               ("Proměnná kaminky se zakládá uvnitř vnějšího cyklu, v každé řadě znovu prázdná.", "The variable kaminky is created inside the outer loop, empty again in every row.")])

    cs.write("r3_q09", "builder", ("Napiš: kolik schodů vyjde", "Write: how many steps come out"),
        ("Schodiště má první schod z 1 kamene, druhý ze 2, třetí ze 3 a tak dál. Vrať, kolik celých schodů postavíme z daného počtu kamenů.",
         "A staircase takes 1 stone for the first step, 2 for the second, 3 for the third and so on. Return how many whole steps we can build from the given number of stones."),
        entry="Schody",
        starter=code("""
            int Schody(int kameny)
            {
                return 0;
            }
        """),
        solution=code("""
            int Schody(int kameny)
            {
                int schod = 0;
                while (kameny >= schod + 1)
                {
                    schod++;
                    kameny -= schod;
                }
                return schod;
            }
        """),
        tests=[show([6], 3), show([9], 3), hide([0], 0, "žádné kameny"), hide([1], 1), hide([10], 4, "přesně čtyři")],
        hints=[("Spočítej si na papíře, na co stačí 9 kamenů.", "Work out on paper what 9 stones are enough for."),
               ("Stav další schod, jen dokud na něj zbývá dost kamenů, a ty použité odečti.", "Build the next step only while enough stones remain for it, and take the used ones away.")])

    cs.fix("r3_q10", "pass_guard", ("Oprav: dvojice k ohni", "Fix: pairs by the fire"),
        ("U ohně se vystřídají vždy dva strážní, jejichž hodiny služby dají dohromady 8. Funkce má spočítat, kolik různých dvojic jde sestavit. Každou dvojici ale počítá dvakrát a někdy spáruje muže se sebou samým. Oprav ji.",
         "Two guards share the fire when their hours of duty add up to 8. The function should count how many different pairs can be made. It counts every pair twice and sometimes pairs a man with himself. Fix it."),
        entry="Dvojice",
        starter=code("""
            int Dvojice(int[] hodiny)
            {
                int pocet = 0;
                for (int i = 0; i < hodiny.Length; i++)
                {
                    for (int j = 0; j < hodiny.Length; j++)
                    {
                        if (hodiny[i] + hodiny[j] == 8)
                        {
                            pocet++;
                        }
                    }
                }
                return pocet;
            }
        """),
        solution=code("""
            int Dvojice(int[] hodiny)
            {
                int pocet = 0;
                for (int i = 0; i < hodiny.Length; i++)
                {
                    for (int j = i + 1; j < hodiny.Length; j++)
                    {
                        if (hodiny[i] + hodiny[j] == 8)
                        {
                            pocet++;
                        }
                    }
                }
                return pocet;
            }
        """),
        tests=[show([[3, 5, 6, 2]], 2), show([[4, 4]], 1), hide([[4]], 0, "jediný strážný"), hide([[]], 0, "prázdný rozpis"), hide([[4, 4, 4]], 3)],
        hints=[("Vypiš si na papíře, které dvojice i a j cykly projdou.", "Write down which pairs of i and j the loops visit."),
               ("Vnitřní cyklus má začínat až za prvkem vnějšího cyklu.", "The inner loop should start only after the item of the outer loop.")])

    cs.predict("r3_q11", "miner", ("Předpověz: nejdřív kopni, pak se ptej", "Predict: dig first, ask later"),
        ("Cyklus do while nejdřív provede tělo a teprve potom zkontroluje podmínku. Obyčejný while se ptá předem. Co program vypíše?",
         "A do while loop runs its body first and checks the condition afterwards. A plain while asks beforehand. What does the program print?"),
        code("""
            int ruda = 0;

            while (ruda > 0)
            {
                Console.WriteLine("while kope");
                ruda--;
            }

            do
            {
                Console.WriteLine($"do kope {ruda}");
                ruda--;
            }
            while (ruda > 0);

            Console.WriteLine($"ruda {ruda}");
        """), "do kope 0\nruda -1",
        hints=[("Splní se vůbec někdy podmínka prvního cyklu?", "Is the condition of the first loop ever true?"),
               ("Tělo do while proběhne aspoň jednou, i když podmínka neplatí od začátku.", "The body of do while runs at least once, even when the condition is false from the start.")])

    cs.hack("r3_q12", "sage", ("Cvičný hack: mudrcova lavina", "Practice hack: the sage's avalanche"),
        ("Mudrc posílá dolů lavinu, která sílí v cyklu. Přepsat smíš jen řádky s [EDIT]. Zařiď, aby ti lavina neublížila.",
         "The sage sends down an avalanche that grows in a loop. You may rewrite only the lines marked [EDIT]. Make sure the avalanche does not hurt you."),
        "Lavina",
        code("""
            Spell Lavina(Target t, Target mudrc)
            {
                int sila = 0;
                for (int i = 0; i < 4; i++)   // [EDIT]
                {
                    sila += 5;                // [EDIT]
                }
                return new Spell { Hit = true, Damage = sila, Element = Element.Ice, Target = t };
            }
        """),
        code("""
            Spell Lavina(Target t, Target mudrc)
            {
                int sila = 0;
                for (int i = 0; i < 0; i++)   // [EDIT]
                {
                    sila += 5;                // [EDIT]
                }
                return new Spell { Hit = true, Damage = sila, Element = Element.Ice, Target = t };
            }
        """),
        hints=[("Kolikrát cyklus proběhne a kolik pokaždé přidá?", "How many times does the loop run and how much does it add each time?"),
               ("Sílu jde zastavit dvěma způsoby: cyklus se nespustí, nebo nebude nic přičítat.", "There are two ways to stop the strength: the loop never runs, or it adds nothing.")])

    cs.write("r3_grand_ritual", "pass_guard", ("Velký rituál: runové řady", "The grand ritual: rows of runes"),
        ("Rituál chce pro každé číslo v řadě jeden řádek run, dlouhý tolik znaků, kolik číslo udává. Runa je „o“, jen každá třetí v řádku je „*“. Vrať řádky spojené znakem \\n, bez něj na konci. Pro [4, 2] tedy „oo*o“ a „oo“.",
         "For every number in the row the ritual wants one line of runes, as many characters long as the number says. A rune is \"o\", except that every third one in a line is \"*\". Return the rows joined by \\n, with none at the end. For [4, 2] that is \"oo*o\" and \"oo\"."),
        entry="Runy",
        starter=code("""
            string Runy(int[] delky)
            {
                return "";
            }
        """),
        solution=code("""
            string Runy(int[] delky)
            {
                string vysledek = "";
                foreach (int delka in delky)
                {
                    if (vysledek != "")
                    {
                        vysledek += "\\n";
                    }
                    for (int i = 1; i <= delka; i++)
                    {
                        vysledek += i % 3 == 0 ? "*" : "o";
                    }
                }
                return vysledek;
            }
        """),
        tests=[show([[4, 2]], "oo*o\noo"), show([[3]], "oo*"), hide([[]], "", "žádné řádky"), hide([[1, 6]], "o\noo*oo*"), hide([[2, 2, 2]], "oo\noo\noo")],
        hints=[("Vnější cyklus projde čísla, vnitřní vyrobí runy jednoho řádku.", "The outer loop walks the numbers, the inner one makes the runes of one row."),
               ("Třetí runu pozná zbytek po dělení třemi. Oddělovač přidávej jen mezi řádky, ne za poslední.", "The remainder after dividing by three spots the third rune. Add the separator only between rows, not after the last one.")])

    # ---- malé úlohy polních úkolů

    cs.field(3, ("Vrať součet všech celých čísel od 1 do n včetně.", "Return the sum of all whole numbers from 1 to n inclusive."),
        entry="Soucet",
        starter="int Soucet(int n)\n{\n    int s = 0;\n    for (int i = 1; i < n; i++) { s += i; }\n    return s;\n}\n",
        solution="int Soucet(int n)\n{\n    int s = 0;\n    for (int i = 1; i <= n; i++) { s += i; }\n    return s;\n}\n",
        tests=[show([3], 6), show([5], 15), hide([0], 0)])
    cs.field(3, ("Sečti všechna čísla v řadě.", "Add up all the numbers in the row."),
        entry="Celkem",
        starter="int Celkem(int[] cisla)\n{\n    int s = 0;\n    foreach (int x in cisla) { s = x; }\n    return s;\n}\n",
        solution="int Celkem(int[] cisla)\n{\n    int s = 0;\n    foreach (int x in cisla) { s += x; }\n    return s;\n}\n",
        tests=[show([[2, 5]], 7), show([[1, 1, 1]], 3), hide([[]], 0)])
    cs.field(3, ("Spočítej, kolik čísel v řadě je sudých.", "Count how many numbers in the row are even."),
        entry="Suda",
        starter="int Suda(int[] cisla)\n{\n    int pocet = 0;\n    foreach (int x in cisla)\n    {\n        if (x % 2 == 1) { pocet++; }\n    }\n    return pocet;\n}\n",
        solution="int Suda(int[] cisla)\n{\n    int pocet = 0;\n    foreach (int x in cisla)\n    {\n        if (x % 2 == 0) { pocet++; }\n    }\n    return pocet;\n}\n",
        tests=[show([[2, 3, 4]], 2), show([[1, 5]], 0), hide([[0, 8, 10]], 3)])
    cs.field(3, ("Vrať, kolikrát jde číslo n půlit celočíselně, než z něj bude 1.", "Return how many times n can be halved, whole numbers only, before it becomes 1."),
        entry="Puleni",
        starter="int Puleni(int n)\n{\n    int kroky = 0;\n    while (n > 0)\n    {\n        n /= 2;\n        kroky++;\n    }\n    return kroky;\n}\n",
        solution="int Puleni(int n)\n{\n    int kroky = 0;\n    while (n > 1)\n    {\n        n /= 2;\n        kroky++;\n    }\n    return kroky;\n}\n",
        tests=[show([8], 3), show([5], 2), hide([1], 0)])
    cs.field(3, ("Záporná čísla přeskoč a zbytek sečti.", "Skip negative numbers and add up the rest."),
        entry="Kladna",
        starter="int Kladna(int[] cisla)\n{\n    int s = 0;\n    foreach (int x in cisla)\n    {\n        if (x < 0) { break; }\n        s += x;\n    }\n    return s;\n}\n",
        solution="int Kladna(int[] cisla)\n{\n    int s = 0;\n    foreach (int x in cisla)\n    {\n        if (x < 0) { continue; }\n        s += x;\n    }\n    return s;\n}\n",
        tests=[show([[3, -1, 4]], 7), show([[5, 5]], 10), hide([[-2, 6]], 6)])

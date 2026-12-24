"""C#, oblast 10: Brána Překladače. Celé programy: Console.ReadLine, int.Parse a Split."""
from kit import code, hide, io, show


def fill(cs):
    cs.program("r10_kovarna", "forgemaster", ("Zkouška nové výhně", "Trying the new forge"),
        ("Výheň má poprvé přijmout celý program. Přečti z prvního řádku jméno a vypiš jediný řádek „Výheň poznala: JMÉNO“. "
         "Řádek vstupu přečteš zápisem string jmeno = Console.ReadLine();",
         "The forge is about to take its first whole program. Read a name from the first line and print a single line "
         "‘Výheň poznala: NAME’ (the forge recognised NAME). A line of input is read by string jmeno = Console.ReadLine();"),
        starter=code("""
            string jmeno = Console.ReadLine();
            Console.WriteLine("Výheň poznala:");
        """),
        solution=code("""
            string jmeno = Console.ReadLine();
            Console.WriteLine($"Výheň poznala: {jmeno}");
        """),
        tests=[io("Ada\n", "Výheň poznala: Ada\n"), io("Kovář Jan\n", "Výheň poznala: Kovář Jan\n"), io("X\n", "Výheň poznala: X\n", False)],
        hints=[("Jméno už program přečetl. Ve výpisu ale chybí.", "The program already reads the name. It is missing from the output."),
               ("Do textu začínajícího $ se hodnota vkládá ve složených závorkách.", "Inside a text starting with $ a value goes in braces.")])

    cs.predict("r10_q01", "gatekeeper", ("Předpověz: čísla na propustce", "Predict: numbers on the pass"),
        ("Strážkyně dostala propustku s čísly v jednom textu. Split(' ') ho rozdělí na kousky a int.Parse udělá z textu číslo. "
         "Co program vypíše?",
         "The gatekeeper got a pass with numbers in one text. Split(' ') cuts it into pieces and int.Parse turns text into a number. "
         "What does the program print?"),
        code("""
            string radek = "3 14 5";
            string[] casti = radek.Split(' ');
            Console.WriteLine(casti.Length);
            Console.WriteLine(casti[0] + casti[1]);
            Console.WriteLine(int.Parse(casti[0]) + int.Parse(casti[1]));
        """), "3\n314\n17",
        hints=[("Sleduj, jestli se sčítá text, nebo číslo.", "Watch whether text or numbers are being added."),
               ("Plus mezi dvěma texty je slepí za sebe.", "Plus between two texts glues them together.")])

    cs.program("r10_q02", "translator", ("Staré míry", "Old measures"),
        ("Tlumočnice přepisuje staré kupní listy. Na prvním řádku jsou dvě celá čísla oddělená mezerou: sáhy a lokty. "
         "Sáh má 180 cm a loket 60 cm. Vypiš jediné číslo, délku v centimetrech.",
         "The translator is copying old bills of sale. The first line holds two whole numbers separated by a space: fathoms and cubits. "
         "A fathom is 180 cm and a cubit 60 cm. Print a single number, the length in centimetres."),
        starter=code("""
            string[] casti = Console.ReadLine().Split(' ');
            int sahy = int.Parse(casti[0]);
            Console.WriteLine(sahy);
        """),
        solution=code("""
            string[] casti = Console.ReadLine().Split(' ');
            int sahy = int.Parse(casti[0]);
            int lokty = int.Parse(casti[1]);
            Console.WriteLine(sahy * 180 + lokty * 60);
        """),
        tests=[io("2 1\n", "420\n"), io("0 3\n", "180\n"), io("0 0\n", "0\n", False), io("10 0\n", "1800\n", False)],
        hints=[("Druhé číslo z řádku zatím nikdo nepřečetl.", "Nobody reads the second number of the line yet."),
               ("Každou míru převeď zvlášť a centimetry sečti.", "Convert each measure separately and add the centimetres.")])

    cs.program("r10_q03", "courier", ("Štítek na zásilku", "A label for the parcel"),
        ("Kurýr dostává dva řádky: jméno příjemce a obec. Lidé kolem nich rádi nechávají mezery, takže ty na začátku a na konci odstraň "
         "metodou Trim(). Vypiš „Zásilka pro JMÉNO do obce OBEC“.",
         "The courier gets two lines: the name of the recipient and the village. People like to leave spaces around them, so remove "
         "the ones at the start and end with Trim(). Print ‘Zásilka pro NAME do obce VILLAGE’ (parcel for NAME to the village of VILLAGE)."),
        starter=code("""
            string jmeno = Console.ReadLine();
            Console.WriteLine($"Zásilka pro {jmeno}");
        """),
        solution=code("""
            string jmeno = Console.ReadLine().Trim();
            string obec = Console.ReadLine().Trim();
            Console.WriteLine($"Zásilka pro {jmeno} do obce {obec}");
        """),
        tests=[io("Jan Dub\nLhota\n", "Zásilka pro Jan Dub do obce Lhota\n"), io("  Eva \n Velká Ves\n", "Zásilka pro Eva do obce Velká Ves\n"),
               io("Ota\n   Brod   \n", "Zásilka pro Ota do obce Brod\n", False)],
        hints=[("Vstup má dva řádky, každý čte jedno volání ReadLine.", "The input has two lines, each one is read by one ReadLine call."),
               ("Trim vrací nový text bez okrajových mezer, proto ho musíš uložit.", "Trim returns a new text without outer spaces, so you have to keep it.")])

    cs.program("r10_q04", "forgemaster", ("Vozík s rudou", "The ore cart"),
        ("Na každém řádku vstupu je váha jednoho kusu rudy. Kolik řádků přijde, nikdo neví. Vypiš na první řádek počet kusů a na druhý "
         "jejich celkovou váhu. Vozík může být i prázdný. Na konci vstupu vrací Console.ReadLine() hodnotu null.",
         "Every line of input is the weight of one piece of ore. Nobody knows how many lines will come. Print the number of pieces on the "
         "first line and their total weight on the second. The cart may be empty. At the end of input Console.ReadLine() returns null."),
        starter=code("""
            int pocet = 0;
            int vaha = 0;
            string radek = Console.ReadLine();
            pocet++;
            vaha += int.Parse(radek);
            Console.WriteLine(pocet);
            Console.WriteLine(vaha);
        """),
        solution=code("""
            int pocet = 0;
            int vaha = 0;
            string radek;
            while ((radek = Console.ReadLine()) != null)
            {
                pocet++;
                vaha += int.Parse(radek);
            }
            Console.WriteLine(pocet);
            Console.WriteLine(vaha);
        """),
        tests=[io("5\n7\n", "2\n12\n"), io("3\n3\n3\n10\n", "4\n19\n"), io("", "0\n0\n", False), io("42\n", "1\n42\n", False)],
        hints=[("Šablona přečte jen jeden řádek. Čtení patří do cyklu.", "The template reads only one line. Reading belongs in a loop."),
               ("Cyklus while běží, dokud přečtený řádek není null.", "A while loop runs as long as the line just read is not null.")])

    cs.fix("r10_q05", "translator", ("Sčítání, které lepí", "Adding that glues"),
        ("Funkce Soucet má sečíst čísla oddělená mezerami, ale z „3 4“ udělá 34. Oprav ji. Čísel je vždy aspoň jedno.",
         "The function Soucet should add up numbers separated by spaces, but it turns ‘3 4’ into 34. Fix it. There is always at least one number."),
        entry="Soucet",
        starter=code("""
            int Soucet(string radek)
            {
                string soucet = "";
                foreach (var kus in radek.Split(' '))
                {
                    soucet += kus;
                }
                return int.Parse(soucet);
            }
        """),
        solution=code("""
            int Soucet(string radek)
            {
                int soucet = 0;
                foreach (var kus in radek.Split(' '))
                {
                    soucet += int.Parse(kus);
                }
                return soucet;
            }
        """),
        tests=[show(["3 4"], 7), show(["10 20 30"], 60), hide(["8"], 8), hide(["0 0 5"], 5)],
        hints=[("Jaký typ má proměnná, do které se sčítá?", "What type is the variable that collects the sum?"),
               ("Převod na číslo musí přijít před sčítáním, ne až po něm.", "The conversion to a number has to happen before adding, not after.")])

    cs.program("r10_q06", "linker", ("Seznam dílů", "The parts list"),
        ("Spojovač dostane na prvním řádku názvy dílů oddělené čárkou a na druhém stejný počet kusů oddělený mezerou. "
         "Pro každý díl vypiš řádek „NÁZEV: KUSY“ ve stejném pořadí. Díly s nulou kusů vynech a na konec vypiš „chybí: N“, "
         "kde N je jejich počet.",
         "The linker gets part names separated by commas on the first line and the same number of amounts separated by spaces on the second. "
         "For every part print a line ‘NAME: AMOUNT’ in the same order. Leave out parts with zero pieces and finish with ‘chybí: N’ (missing), "
         "where N is how many of them there were."),
        starter=code("""
            string[] nazvy = Console.ReadLine().Split(',');
            string[] kusy = Console.ReadLine().Split(' ');
            for (int i = 0; i < nazvy.Length; i++)
            {
                Console.WriteLine($"{nazvy[i]}: {kusy[i]}");
            }
        """),
        solution=code("""
            string[] nazvy = Console.ReadLine().Split(',');
            string[] kusy = Console.ReadLine().Split(' ');
            int chybi = 0;
            for (int i = 0; i < nazvy.Length; i++)
            {
                if (int.Parse(kusy[i]) == 0)
                {
                    chybi++;
                    continue;
                }
                Console.WriteLine($"{nazvy[i]}: {kusy[i]}");
            }
            Console.WriteLine($"chybí: {chybi}");
        """),
        tests=[io("kladka,lano,hák\n2 0 5\n", "kladka: 2\nhák: 5\nchybí: 1\n"), io("klín\n3\n", "klín: 3\nchybí: 0\n"),
               io("a,b\n0 0\n", "chybí: 2\n", False), io("osa,kolo\n10 20\n", "osa: 10\nkolo: 20\nchybí: 0\n", False)],
        hints=[("Šablona vypisuje všechno. Které řádky mají zmizet a co přibude na konci?", "The template prints everything. Which lines should go and what comes at the end?"),
               ("Počítadlo založ před cyklem, zvyšuj v podmínce a vypiš až po něm.", "Create a counter before the loop, raise it inside the condition and print it after.")])

    cs.program("r10_q07", "linker", ("Kabel od brány k věži", "A cable from gate to tower"),
        ("Spojovač natahuje kabel z bodu 0 0 postupně přes zadané body. Vede ho jen vodorovně a svisle, takže úsek mezi body "
         "měří rozdíl x plus rozdíl y, obojí kladně. První řádek je počet bodů N, dalších N řádků má tvar „x y“. Vypiš délku kabelu. "
         "Kladnou hodnotu rozdílu vrací Math.Abs.",
         "The linker runs a cable from point 0 0 through the given points in order. It only goes across and up or down, so a stretch "
         "between two points is the difference in x plus the difference in y, both taken as positive. The first line is the number of points N, "
         "the next N lines look like „x y“. Print the cable length. Math.Abs gives the positive value of a difference."),
        starter=code("""
            int n = int.Parse(Console.ReadLine());
            int delka = 0;
            for (int i = 0; i < n; i++)
            {
                string[] casti = Console.ReadLine().Split(' ');
                int x = int.Parse(casti[0]);
                int y = int.Parse(casti[1]);
                delka += x + y;
            }
            Console.WriteLine(delka);
        """),
        solution=code("""
            int Usek(int ax, int ay, int bx, int by) => Math.Abs(bx - ax) + Math.Abs(by - ay);

            int n = int.Parse(Console.ReadLine());
            int delka = 0, staryX = 0;
            int staryY = 0;
            for (int i = 0; i < n; i++)
            {
                string[] casti = Console.ReadLine().Split(' ');
                int x = int.Parse(casti[0]);
                int y = int.Parse(casti[1]);
                delka += Usek(staryX, staryY, x, y);
                staryX = x;
                staryY = y;
            }
            Console.WriteLine(delka);
        """),
        tests=[io("2\n3 4\n3 0\n", "11\n"), io("1\n2 2\n", "4\n"), io("3\n5 0\n0 0\n-2 -3\n", "15\n", False), io("0\n", "0\n", False)],
        hints=[("Úsek začíná v předchozím bodě, ne pokaždé v nule.", "A stretch starts at the previous point, not at zero every time."),
               ("Pamatuj si poslední bod a po každém úseku ho přepiš.", "Keep the last point and overwrite it after each stretch.")])

    cs.program("r10_q08", "courier", ("Kurýrova pokladna", "The courier's cash box"),
        ("Kurýr si zapisuje pohyby po řádcích ve tvaru „+ 5“ nebo „- 3“ a zápis končí řádkem „konec“. Program umí jen příjmy. "
         "Doplň výdaje. U jiného znaku Z než + a - vypiš „neznámý znak: Z“ a ten řádek nepočítej. Nakonec vypiš „v pokladně: S“.",
         "The courier writes down movements line by line as ‘+ 5’ or ‘- 3’ and the notes end with the line ‘konec’ (end). The program only "
         "knows income. Add expenses. For a sign Z other than + or - print ‘neznámý znak: Z’ (unknown sign) and do not count the line. "
         "At the end print ‘v pokladně: S’ (in the box: S)."),
        starter=code("""
            int stav = 0;
            string radek = Console.ReadLine();
            while (radek != "konec")
            {
                string[] casti = radek.Split(' ');
                if (casti[0] == "+")
                {
                    stav += int.Parse(casti[1]);
                }
                radek = Console.ReadLine();
            }
            Console.WriteLine($"v pokladně: {stav}");
        """),
        solution=code("""
            int stav = 0;
            string radek = Console.ReadLine();
            while (radek != "konec")
            {
                string[] casti = radek.Split(' ');
                if (casti[0] == "+")
                {
                    stav += int.Parse(casti[1]);
                }
                else if (casti[0] == "-")
                {
                    stav -= int.Parse(casti[1]);
                }
                else
                {
                    Console.WriteLine($"neznámý znak: {casti[0]}");
                }
                radek = Console.ReadLine();
            }
            Console.WriteLine($"v pokladně: {stav}");
        """),
        tests=[io("+ 10\n- 3\nkonec\n", "v pokladně: 7\n"), io("+ 4\n* 2\n+ 1\nkonec\n", "neznámý znak: *\nv pokladně: 5\n"),
               io("konec\n", "v pokladně: 0\n", False), io("- 8\nkonec\n", "v pokladně: -8\n", False)],
        hints=[("Podmínka zná jen jeden znak. Co se stane s ostatními?", "The condition knows just one sign. What happens to the others?"),
               ("Za if přidej větev else if a nakonec else.", "After if add an else if branch and finally else.")])

    cs.program("r10_boss", "gatekeeper", ("Zkouška Brány: kniha příchozích", "The Gate trial: the book of arrivals"),
        ("Brána vede knihu o tom, kdo je uvnitř. Řádky mají tvar „IN jméno“ nebo „OUT jméno“ a zápis končí řádkem „konec“. "
         "Odchází-li někdo, kdo uvnitř není, hned vypiš „chyba: jméno“. Druhý příchod téhož člověka nic nemění. Na konci vypiš "
         "„uvnitř: N“ a pod to jména přítomných podle abecedy, každé na řádek.",
         "The Gate keeps a book of who is inside. Lines look like ‘IN name’ or ‘OUT name’ and the book ends with the line ‘konec’ (end). "
         "If somebody leaves who is not inside, print ‘chyba: name’ (error) right away. A second arrival of the same person changes nothing. "
         "At the end print ‘uvnitř: N’ (inside: N) followed by the names of those present in alphabetical order, one per line."),
        starter=code("""
            var uvnitr = new List<string>();
            string radek = Console.ReadLine();
            while (radek != "konec")
            {
                string[] casti = radek.Split(' ');
                uvnitr.Add(casti[1]);
                radek = Console.ReadLine();
            }
            Console.WriteLine($"uvnitř: {uvnitr.Count}");
        """),
        solution=code("""
            var uvnitr = new List<string>();
            string radek = Console.ReadLine();
            while (radek != "konec")
            {
                string[] casti = radek.Split(' ');
                string jmeno = casti[1];
                if (casti[0] == "IN")
                {
                    if (!uvnitr.Contains(jmeno)) uvnitr.Add(jmeno);
                }
                else if (!uvnitr.Remove(jmeno))
                {
                    Console.WriteLine($"chyba: {jmeno}");
                }
                radek = Console.ReadLine();
            }
            uvnitr.Sort();
            Console.WriteLine($"uvnitř: {uvnitr.Count}");
            foreach (var jmeno in uvnitr) Console.WriteLine(jmeno);
        """),
        tests=[io("IN Dita\nIN Ada\nOUT Dita\nIN Cyril\nkonec\n", "uvnitř: 2\nAda\nCyril\n"),
               io("OUT Bor\nIN Bor\nIN Bor\nkonec\n", "chyba: Bor\nuvnitř: 1\nBor\n"),
               io("konec\n", "uvnitř: 0\n", False), io("IN Eva\nOUT Eva\nOUT Eva\nkonec\n", "chyba: Eva\nuvnitř: 0\n", False),
               io("IN Zora\nIN Adam\nIN Ada\nOUT Ota\nkonec\n", "chyba: Ota\nuvnitř: 3\nAda\nAdam\nZora\n", False)],
        hints=[("Projdi si, co se má stát u IN a co u OUT. Šablona je nerozlišuje.", "Think through what IN and OUT should do. The template does not tell them apart."),
               ("Contains zjistí, jestli tam někdo je, a Remove vrací false, když nebylo co smazat.", "Contains tells whether somebody is there and Remove returns false when there was nothing to delete.")])

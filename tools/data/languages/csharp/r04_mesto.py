"""C#, oblast 4: Město Funkcí. Metody, ref, out, přetížení a rekurze."""
from kit import code, hide, io, show


def fill(cs):
    cs.demo("r4_d1", "librarian", ("Ukázka: vlastní metody", "Demo: your own methods"),
        ("Spusť program. Metoda má návratový typ, jméno a parametry. Ta s void nic nevrací. Zápis => je zkratka pro metodu s jediným výrazem.",
         "Run the program. A method has a return type, a name and parameters. One marked void returns nothing. The => form is a shortcut for a method with a single expression."),
        code("""
            int Regaly(int knihy)
            {
                return (knihy + 19) / 20;
            }

            int Svicky(int stoly) => stoly * 2;

            void Ohlas(string co, int kolik)
            {
                Console.WriteLine($"{co}: {kolik}");
            }

            Ohlas("regálů", Regaly(45));
            Ohlas("svíček", Svicky(3));
        """))

    cs.program("r4_program", None, ("Kouzlo bez magie", "A spell without magic"),
        ("Napiš celý program. Načte dvě celá čísla, každé na svém řádku: počet polic a počet knih na polici. Vypíše, kolik knih se vejde dohromady. Řádek vstupu přečte Console.ReadLine() a int.Parse z něj udělá číslo.",
         "Write a whole program. It reads two whole numbers, each on its own line: the number of shelves and the number of books per shelf. It prints how many books fit altogether. Console.ReadLine() reads one input line and int.Parse turns it into a number."),
        starter=code("""
            int police = int.Parse(Console.ReadLine());
            // druhé číslo a výpis doplň sám
        """),
        solution=code("""
            int police = int.Parse(Console.ReadLine());
            int knihy = int.Parse(Console.ReadLine());
            Console.WriteLine(police * knihy);
        """),
        tests=[io("3\n4\n", "12\n"), io("10\n25\n", "250\n"), io("0\n7\n", "0\n", False), io("1\n1\n", "1\n", False)],
        hints=[("Druhé číslo se čte stejně jako první.", "The second number is read the same way as the first."),
               ("Každé zavolání ReadLine vezme další řádek. Výsledek vypíše Console.WriteLine.", "Each call of ReadLine takes the next line. Console.WriteLine prints the result.")])

    cs.predict("r4_q01", "scribe", ("Předpověz: opis, nebo originál", "Predict: copy or original"),
        ("Metoda dostane obyčejně jen kopii hodnoty. Slovo ref u parametru i u volání znamená, že pracuje přímo s tvou proměnnou. Co program vypíše?",
         "A method normally gets only a copy of a value. The word ref on the parameter and at the call means it works directly with your variable. What does the program print?"),
        code("""
            void Skrtni(int stranky)
            {
                stranky -= 10;
            }

            void Vytrhni(ref int stranky)
            {
                stranky -= 3;
            }

            int kronika = 50;
            Skrtni(kronika);
            Console.WriteLine(kronika);
            Vytrhni(ref kronika);
            Console.WriteLine(kronika);
        """), "50\n47",
        hints=[("U každé metody se ptej, jestli dostala kopii, nebo samotnou proměnnou.", "For each method ask whether it got a copy or the variable itself."),
               ("Bez ref se změna ztratí po návratu z metody.", "Without ref the change is lost when the method returns.")])

    cs.write("r4_q02", "architect", ("Napiš: dlaždice do dvou síní", "Write: tiles for two halls"),
        ("Stavíme dvě obdélníkové síně a dlaždice má 1 krát 1 metr. K celkovému počtu přidej deset náhradních. Spočítej plochu jednou metodou Plocha(sirka, delka) a zavolej ji dvakrát.",
         "We are building two rectangular halls and a tile is 1 by 1 metre. Add ten spares to the total. Work out the area with one method Plocha(width, length) and call it twice."),
        entry="Dlazdice",
        starter=code("""
            int Plocha(int sirka, int delka)
            {
                return 0;
            }

            int Dlazdice(int s1, int d1, int s2, int d2)
            {
                return 0;
            }
        """),
        solution=code("""
            int Plocha(int sirka, int delka)
            {
                return sirka * delka;
            }

            int Dlazdice(int s1, int d1, int s2, int d2)
            {
                return Plocha(s1, d1) + Plocha(s2, d2) + 10;
            }
        """),
        tests=[show([4, 5, 3, 3], 39), show([10, 2, 1, 1], 31), hide([0, 0, 0, 0], 10, "jen náhradní"), hide([6, 7, 0, 3], 52)],
        hints=[("Obě síně se počítají stejně. Liší se jen čísla, která metodě předáš.", "Both halls are worked out the same way. Only the numbers you pass differ."),
               ("Volání metody je hodnota, kterou jde rovnou sečíst s jinou.", "A method call is a value that can be added to another straight away.")])

    cs.fix("r4_q03", "alchemist", ("Oprav: baňka, která neubývá", "Fix: the flask that never empties"),
        ("Alchymistka z baňky odlévá dávky. Funkce vrací, kolik zbyde po dvou odlitích, jenže baňka zůstává pořád plná. Oprav metodu Odlij a její volání.",
         "The alchemist pours doses out of a flask. The function returns what is left after two pours, but the flask stays full. Fix the Odlij method and the way it is called."),
        entry="Zbude",
        starter=code("""
            void Odlij(int banka, int davka)
            {
                banka -= davka;
            }

            int Zbude(int banka, int davka)
            {
                Odlij(banka, davka);
                Odlij(banka, davka);
                return banka;
            }
        """),
        solution=code("""
            void Odlij(ref int banka, int davka)
            {
                banka -= davka;
            }

            int Zbude(int banka, int davka)
            {
                Odlij(ref banka, davka);
                Odlij(ref banka, davka);
                return banka;
            }
        """),
        tests=[show([50, 10], 30), show([20, 3], 14), hide([8, 4], 0, "vylije se do dna"), hide([9, 0], 9, "nulová dávka")],
        hints=[("Co metoda Odlij skutečně mění, svou kopii, nebo tvou baňku?", "What does Odlij actually change, its copy or your flask?"),
               ("Slovo ref musí stát u parametru i u každého volání.", "The word ref must appear on the parameter and at every call.")])

    cs.predict("r4_q04", "librarian", ("Předpověz: dva lístky se stejným jménem", "Predict: two cards with the same name"),
        ("Proměnná žije jen v metodě, kde vznikla. Dvě metody mohou mít proměnnou stejného jména a nic o sobě nevědí. Co program vypíše?",
         "A variable lives only in the method that created it. Two methods may have variables with the same name and know nothing of each other. What does the program print?"),
        code("""
            int Police()
            {
                int cislo = 7;
                cislo *= 2;
                return cislo;
            }

            int Sklep()
            {
                int cislo = 1;
                cislo += Police();
                return cislo;
            }

            int listek = 100;
            Console.WriteLine(Sklep());
            Console.WriteLine(Police());
            Console.WriteLine(listek);
        """), "15\n14\n100",
        hints=[("Projdi volání Sklep krok za krokem a u každé proměnné cislo si zapiš, komu patří.", "Walk through Sklep step by step and note whose variable cislo is each time."),
               ("Volaná metoda si vytvoří vlastní proměnné. Po návratu zůstane jen vrácená hodnota.", "A called method makes its own variables. Only the returned value remains after it.")])

    cs.blanks("r4_q05", "messenger", ("Doplň: prohozené zásilky", "Fill in: swapped parcels"),
        ("Posel spletl dvě čísla zásilek. Doplň slovo, díky kterému metoda Prohod změní obě proměnné volajícího. Výsledek vrací zásilky jako text ve správném pořadí.",
         "The messenger mixed up two parcel numbers. Fill in the word that lets Prohod change both of the caller's variables. The result returns the parcels as text in the right order."),
        entry="Zasilky",
        starter=code("""
            void Prohod(____ int a, ____ int b)
            {
                int pomocna = a;
                a = b;
                b = pomocna;
            }

            string Zasilky(int prvni, int druha)
            {
                Prohod(____ prvni, ____ druha);
                return $"{prvni} {druha}";
            }
        """),
        solution=code("""
            void Prohod(ref int a, ref int b)
            {
                int pomocna = a;
                a = b;
                b = pomocna;
            }

            string Zasilky(int prvni, int druha)
            {
                Prohod(ref prvni, ref druha);
                return $"{prvni} {druha}";
            }
        """),
        tests=[show([3, 8], "8 3"), show([12, 5], "5 12"), hide([4, 4], "4 4", "stejná čísla"), hide([0, -1], "-1 0", "záporné číslo")],
        hints=[("Bez toho slova by se prohodily jen kopie.", "Without that word only the copies would swap."),
               ("Parametr i argument musí nést stejné slovo, jinak překladač odmítne.", "Parameter and argument must carry the same word, or the compiler refuses.")])

    cs.blanks("r4_q06", "scribe", ("Doplň: dva výsledky najednou", "Fill in: two results at once"),
        ("Písař váže stránky do svazků po 32. Metoda má vrátit počet svazků i zbylé listy přes dva výstupní parametry. Doplň slovo, které metodě dovolí výsledky do proměnných zapsat.",
         "The scribe binds pages into volumes of 32. The method should hand back both the number of volumes and the leftover leaves through two output parameters. Fill in the word that lets the method write results into variables."),
        entry="Vazba",
        starter=code("""
            void Rozdel(int stranky, ____ int svazky, ____ int zbytek)
            {
                svazky = stranky / 32;
                zbytek = stranky % 32;
            }

            string Vazba(int stranky)
            {
                Rozdel(stranky, ____ int s, ____ int z);
                return $"{s} svazků a {z} listů";
            }
        """),
        solution=code("""
            void Rozdel(int stranky, out int svazky, out int zbytek)
            {
                svazky = stranky / 32;
                zbytek = stranky % 32;
            }

            string Vazba(int stranky)
            {
                Rozdel(stranky, out int s, out int z);
                return $"{s} svazků a {z} listů";
            }
        """),
        tests=[show([70], "2 svazků a 6 listů"), show([64], "2 svazků a 0 listů"), hide([5], "0 svazků a 5 listů", "ani jeden svazek"), hide([0], "0 svazků a 0 listů", "nic nepsáno")],
        hints=[("Proměnné s a z vznikají přímo ve volání. Hodnotu jim dá metoda.", "The variables s and z are born right in the call. The method gives them their value."),
               ("Výstupní parametr má klíčové slovo out a metoda do něj musí zapsat.", "An output parameter is marked out and the method must write into it.")])

    cs.write("r4_q07", "alchemist", ("Napiš: odměrka podle dvou receptů", "Write: a measure for two recipes"),
        ("Staré recepty udávají dávku jen v kapkách, nové ve lžících a kapkách. Jedna lžíce je 20 kapek. Napiš dvě metody Kapky se stejným jménem a jiným počtem parametrů. Recept vrátí součet obou dávek.",
         "Old recipes give the dose in drops only, new ones in spoons and drops. One spoon is 20 drops. Write two methods named Kapky with different numbers of parameters. Recept returns the sum of both doses."),
        entry="Recept",
        starter=code("""
            int Kapky(int kapky)
            {
                return 0;
            }

            int Recept(int stare, int lzice, int kapky)
            {
                return 0;
            }
        """),
        solution=code("""
            int Kapky(int kapky)
            {
                return kapky;
            }

            int Kapky(int lzice, int kapky)
            {
                return lzice * 20 + kapky;
            }

            int Recept(int stare, int lzice, int kapky)
            {
                return Kapky(stare) + Kapky(lzice, kapky);
            }
        """),
        tests=[show([5, 1, 3], 28), show([0, 2, 0], 40), hide([0, 0, 0], 0, "prázdný recept"), hide([7, 0, 9], 16), hide([1, 5, 1], 102)],
        hints=[("Dvě metody stejného jména se liší tím, kolik hodnot jim předáš.", "Two methods with the same name differ in how many values you pass."),
               ("Přidej druhou metodu Kapky se dvěma parametry a překladač si vybere podle volání.", "Add a second Kapky with two parameters and the compiler picks by the call.")])

    cs.predict("r4_q08", "architect", ("Předpověz: která váha se použije", "Predict: which scale gets used"),
        ("Architekt má ve třídě Vaha dvě metody se stejným jménem, jednu pro celá čísla a druhou pro desetinná. Překladač vybere podle typu toho, co předáš. Co program vypíše?",
         "Inside the class Vaha the architect has two methods with the same name, one for whole numbers and one for decimals. The compiler picks by the type of what you pass. What does the program print?"),
        code("""
            Console.WriteLine(Vaha.Zvaz(7));
            Console.WriteLine(Vaha.Zvaz(7.0));
            Console.WriteLine(Vaha.Zvaz(7 / 2));

            static class Vaha
            {
                public static string Zvaz(int kila) => $"celé {kila}";
                public static string Zvaz(double kila) => $"desetinné {kila / 2}";
            }
        """), "celé 7\ndesetinné 3.5\ncelé 3",
        hints=[("U každého volání urči typ argumentu dřív, než se podíváš dovnitř.", "Decide the type of the argument before looking inside the method."),
               ("7 / 2 je dělení dvou celých čísel, takže jde o int.", "7 / 2 divides two whole numbers, so it is an int.")])

    cs.write("r4_q09", "librarian", ("Napiš: součet číslic signatury", "Write: the digit sum of a shelf mark"),
        ("Knihovnice kontroluje signatury součtem číslic. Číslo je vždy nezáporné. Napiš rekurzivní metodu: metoda volá sama sebe s menším číslem. Pro 4072 vrátí 13.",
         "The librarian checks shelf marks by the sum of their digits. The number is never negative. Write a recursive method, one that calls itself with a smaller number. For 4072 it returns 13."),
        entry="Cislice",
        starter=code("""
            int Cislice(int cislo)
            {
                return 0;
            }
        """),
        solution=code("""
            int Cislice(int cislo)
            {
                if (cislo < 10)
                {
                    return cislo;
                }
                return cislo % 10 + Cislice(cislo / 10);
            }
        """),
        tests=[show([4072], 13), show([999], 27), hide([7], 7, "jediná číslice"), hide([0], 0, "nula"), hide([100001], 2)],
        hints=[("Poslední číslici dostaneš zbytkem po dělení deseti. Co zůstane?", "The last digit is the remainder after dividing by ten. What is left?"),
               ("Urči nejdřív případ, kdy už není co dělit, a teprve pak volej sebe.", "First settle the case where nothing is left to split, only then call yourself.")])

    cs.fix("r4_q10", "messenger", ("Oprav: posel, který zapomíná", "Fix: the forgetful messenger"),
        ("Posel nese zprávu přes řadu vesnic a v každé vybere jeden groš za každou vesnici, která ho ještě čeká, včetně té, kde stojí. Funkce má vrátit, kolik vybere, ale vrací vždycky nulu. Oprav ji.",
         "The messenger carries a letter through a row of villages and in each collects one groat for every village still ahead, this one included. The function should return the total but it always returns zero. Fix it."),
        entry="Vyber",
        starter=code("""
            int Vyber(int vesnice)
            {
                if (vesnice == 0)
                {
                    return 0;
                }
                return Vyber(vesnice - 1);
            }
        """),
        solution=code("""
            int Vyber(int vesnice)
            {
                if (vesnice == 0)
                {
                    return 0;
                }
                return vesnice + Vyber(vesnice - 1);
            }
        """),
        tests=[show([3], 6), show([5], 15), hide([1], 1, "jediná vesnice"), hide([0], 0, "nikam nejde"), hide([10], 55)],
        hints=[("Co každá úroveň přidá k tomu, co vrátí menší úroveň?", "What does each level add to what the smaller level returns?"),
               ("Rekurze potřebuje nejen zarážku, ale i vlastní příspěvek aktuálního kroku.", "Recursion needs not only a stop but also the contribution of the current step.")])

    cs.write("r4_q11", "alchemist", ("Napiš: největší společná odměrka", "Write: the largest common measure"),
        ("Alchymistka chce jednu odměrku, kterou beze zbytku naplní obě baňky. Vrať největší možnou. Když je druhá baňka prázdná, je to první číslo, jinak stejná úloha pro druhou baňku a zbytek po dělení první druhou. Vyřeš to rekurzí.",
         "The alchemist wants one measure that fills both flasks with nothing over. Return the largest possible. If the second flask is empty it is the first number, otherwise it is the same task for the second flask and the remainder of the first divided by the second. Solve it with recursion."),
        entry="Odmerka",
        starter=code("""
            int Odmerka(int a, int b)
            {
                return 0;
            }
        """),
        solution=code("""
            int Odmerka(int a, int b)
            {
                if (b == 0)
                {
                    return a;
                }
                return Odmerka(b, a % b);
            }
        """),
        tests=[show([12, 18], 6), show([40, 16], 8), hide([7, 0], 7, "prázdná druhá baňka"), hide([9, 28], 1, "nic společného"), hide([100, 100], 100)],
        hints=[("Zadání popisuje dva případy. Napiš je jako podmínku a volání sebe sama.", "The task describes two cases. Write them as a condition and a call to yourself."),
               ("Zarážka je b == 0. V druhém případě si čísla vymění místa.", "The stop is b == 0. In the other case the numbers swap places.")])

    cs.modify("r4_q12", "messenger", ("Uprav: mýtné na cestě", "Modify: tolls on the road"),
        ("Funkce platí mýtné na každé bráně, i když na to peníze nejsou, a vrací zbytek. Uprav ji. Metoda Plat má vrátit false a nic nebrat, když nestačí. Cesta vrátí, kolika branami posel projde, než mu dojdou peníze.",
         "The function pays the toll at every gate even without the money for it and returns what remains. Change it. Plat should return false and take nothing when the money is not enough. Cesta returns how many gates the messenger gets through before running out."),
        entry="Cesta",
        starter=code("""
            void Plat(ref int mince, int myto)
            {
                mince -= myto;
            }

            int Cesta(int mince, int[] myta)
            {
                foreach (int myto in myta)
                {
                    Plat(ref mince, myto);
                }
                return mince;
            }
        """),
        solution=code("""
            bool Plat(ref int mince, int myto)
            {
                if (mince < myto)
                {
                    return false;
                }
                mince -= myto;
                return true;
            }

            int Cesta(int mince, int[] myta)
            {
                int brany = 0;
                foreach (int myto in myta)
                {
                    if (!Plat(ref mince, myto))
                    {
                        break;
                    }
                    brany++;
                }
                return brany;
            }
        """),
        tests=[show([10, [3, 4, 5]], 2), show([20, [5, 5, 5]], 3), hide([0, [1]], 0, "bez mince"), hide([7, [7, 1]], 1, "přesně na první"), hide([5, []], 0, "žádná brána"), hide([9, [2, 8, 1]], 1)],
        hints=[("Metoda může vrátit hodnotu a přes ref zároveň měnit proměnnou.", "A method can return a value and change a variable through ref at the same time."),
               ("Jakmile Plat vrátí false, cyklus ukonči a vrať počet prošlých bran.", "As soon as Plat returns false, end the loop and return the number of gates passed.")])

    cs.hack("r4_q13", "architect", ("Cvičný hack: padající patra", "Practice hack: the falling floors"),
        ("Architekt na tebe shodí věž, která se sčítá rekurzí patro po patru. Přepsat smíš jen řádky s [EDIT]. Zabraň, aby ti ublížila.",
         "The architect drops a tower on you that adds up floor by floor through recursion. You may rewrite only the lines marked [EDIT]. Stop it from hurting you."),
        "Zavaleni",
        code("""
            int Patra(int n)
            {
                if (n <= 0)
                {
                    return 0;
                }
                return 6 + Patra(n - 1);
            }

            Spell Zavaleni(Target t, Target architekt)
            {
                int vyska = 3;                        // [EDIT]
                var cil = t;                          // [EDIT]
                return new Spell { Hit = true, Damage = Patra(vyska), Element = Element.Earth, Target = cil };
            }
        """),
        code("""
            int Patra(int n)
            {
                if (n <= 0)
                {
                    return 0;
                }
                return 6 + Patra(n - 1);
            }

            Spell Zavaleni(Target t, Target architekt)
            {
                int vyska = 0;                        // [EDIT]
                var cil = t;                          // [EDIT]
                return new Spell { Hit = true, Damage = Patra(vyska), Element = Element.Earth, Target = cil };
            }
        """),
        hints=[("Kolik pater se sečte, záleží na čísle, se kterým se začne.", "How many floors get added depends on the number you start with."),
               ("Zarážka rekurze je v Patra. Když ji spustíš hned, nic se nesečte.", "The recursion stop is in Patra. Hit it right away and nothing gets added.")])

    # ---- malé úlohy polních úkolů

    cs.field(4, ("Metoda Dvakrat má číslo zdvojnásobit a vrátit ho.", "The method Dvakrat should double the number and return it."),
        entry="Ctyrikrat",
        starter="int Dvakrat(int x) => x + 2;\nint Ctyrikrat(int x) => Dvakrat(Dvakrat(x));\n",
        solution="int Dvakrat(int x) => x * 2;\nint Ctyrikrat(int x) => Dvakrat(Dvakrat(x));\n",
        tests=[show([3], 12), show([10], 40), hide([0], 0)])
    cs.field(4, ("Metoda Pridej má změnit proměnnou volajícího.", "The method Pridej should change the caller's variable."),
        entry="Po",
        starter="void Pridej(int x)\n{\n    x += 5;\n}\nint Po(int n)\n{\n    Pridej(n);\n    return n;\n}\n",
        solution="void Pridej(ref int x)\n{\n    x += 5;\n}\nint Po(int n)\n{\n    Pridej(ref n);\n    return n;\n}\n",
        tests=[show([1], 6), show([10], 15), hide([-5], 0)])
    cs.field(4, ("Doplň zarážku: Faktorial(0) i Faktorial(1) je 1.", "Fill in the stop: Faktorial(0) and Faktorial(1) are both 1."),
        entry="Faktorial",
        starter="int Faktorial(int n)\n{\n    if (n <= 1) { return 0; }\n    return n * Faktorial(n - 1);\n}\n",
        solution="int Faktorial(int n)\n{\n    if (n <= 1) { return 1; }\n    return n * Faktorial(n - 1);\n}\n",
        tests=[show([3], 6), show([5], 120), hide([0], 1)])
    cs.field(4, ("Metoda Rozdil má odečíst druhé číslo od prvního. Volání ji ale plní obráceně.", "The method Rozdil subtracts the second number from the first. The call fills it the wrong way round."),
        entry="Zbyva",
        starter="int Rozdil(int a, int b) => a - b;\nint Zbyva(int zasoba, int spotreba) => Rozdil(spotreba, zasoba);\n",
        solution="int Rozdil(int a, int b) => a - b;\nint Zbyva(int zasoba, int spotreba) => Rozdil(zasoba, spotreba);\n",
        tests=[show([10, 3], 7), show([5, 5], 0), hide([2, 9], -7)])
    cs.field(4, ("Metoda Minmax zapíše menší číslo do prvního výstupu a větší do druhého.", "Minmax writes the smaller number to the first output and the larger to the second."),
        entry="Rozpeti",
        starter="void Minmax(int a, int b, out int mensi, out int vetsi)\n{\n    mensi = a;\n    vetsi = b;\n}\nint Rozpeti(int a, int b)\n{\n    Minmax(a, b, out int m, out int v);\n    return v - m;\n}\n",
        solution="void Minmax(int a, int b, out int mensi, out int vetsi)\n{\n    mensi = a < b ? a : b;\n    vetsi = a < b ? b : a;\n}\nint Rozpeti(int a, int b)\n{\n    Minmax(a, b, out int m, out int v);\n    return v - m;\n}\n",
        tests=[show([2, 9], 7), show([9, 2], 7), hide([4, 4], 0)])

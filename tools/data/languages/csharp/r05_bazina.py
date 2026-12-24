"""C#, oblast 5: Bažina Polí. int[], List<T>, pole polí a string."""
from kit import code, hide, show


def fill(cs):
    cs.demo("r5_d1", "witch", ("Ukázka: police čarodějnice", "Demo: the witch's shelf"),
        ("Spusť program. Pole int[] má pevnou délku a prvky se číslují od nuly. List<string> umí růst, když do něj přidáváš pomocí Add.",
         "Run the program. An int[] array has a fixed length and its items are numbered from zero. A List<string> can grow when you add to it with Add."),
        code("""
            int[] kapky = new[] { 3, 1, 4 };
            Console.WriteLine($"první: {kapky[0]}, poslední: {kapky[kapky.Length - 1]}");

            var byliny = new List<string> { "kapradí", "rosnatka" };
            byliny.Add("blatouch");
            Console.WriteLine($"bylin: {byliny.Count}");
            Console.WriteLine(string.Join(", ", byliny));
        """))

    cs.predict("r5_q01", "trader", ("Předpověz: přeskládaný pult", "Predict: the rearranged counter"),
        ("Kupec přerovnává zboží na pultu přímo v poli. Indexy začínají nulou. Co program vypíše?",
         "The trader rearranges goods on the counter right inside the array. Indexes start at zero. What does the program print?"),
        code("""
            int[] pult = new[] { 10, 20, 30, 40 };
            pult[1] += pult[2];
            pult[3] = pult[0];
            pult[0] = 5;

            Console.WriteLine(pult[1]);
            Console.WriteLine(pult[3]);
            Console.WriteLine(pult[pult.Length - 2]);
        """), "50\n10\n30",
        hints=[("Po každém řádku si napiš, co je ve všech čtyřech přihrádkách.", "After each line write down what is in all four slots."),
               ("Přiřazení zkopíruje hodnotu v tu chvíli. Pozdější změna zdroje už cíl neovlivní.", "An assignment copies the value at that moment. A later change of the source no longer affects the target.")])

    cs.write("r5_q02", "ferryman", ("Napiš: rozložení nákladu", "Write: balancing the cargo"),
        ("Převozník rozkládá pytle po řadě: první nalevo, druhý napravo, třetí nalevo a tak dál. Vrať pole dvou čísel: součet vah nalevo a součet vah napravo.",
         "The ferryman places the sacks in turn: the first to the left, the second to the right, the third to the left and so on. Return an array of two numbers: the total weight on the left and on the right."),
        entry="Strany",
        starter=code("""
            int[] Strany(int[] pytle)
            {
                return new int[2];
            }
        """),
        solution=code("""
            int[] Strany(int[] pytle)
            {
                int[] strany = new int[2];
                for (int i = 0; i < pytle.Length; i++)
                {
                    strany[i % 2] += pytle[i];
                }
                return strany;
            }
        """),
        tests=[show([[5, 3, 2]], [7, 3]), show([[4, 4, 4, 4]], [8, 8]), hide([[]], [0, 0], "prázdný prám"), hide([[9]], [9, 0], "jediný pytel")],
        hints=[("Strana se pozná podle indexu pytle.", "The side follows from the sack's index."),
               ("Zbytek po dělení indexu dvěma je 0 nebo 1 a to jde použít jako index do pole stran.", "The index's remainder after dividing by two is 0 or 1, usable as an index into the sides array.")])

    cs.write("r5_q03", "witch", ("Napiš: čeho je nejmíň", "Write: what runs lowest"),
        ("V poli jsou zásoby jednotlivých přísad. Vrať index té nejmenší. Když je nejmenších víc, vrať první z nich, a když je pole prázdné, vrať -1.",
         "The array holds the stock of each ingredient. Return the index of the smallest one. When several are smallest return the first of them, and return -1 for an empty array."),
        entry="Nejmene",
        starter=code("""
            int Nejmene(int[] zasoby)
            {
                return 0;
            }
        """),
        solution=code("""
            int Nejmene(int[] zasoby)
            {
                if (zasoby.Length == 0)
                {
                    return -1;
                }
                int nej = 0;
                for (int i = 1; i < zasoby.Length; i++)
                {
                    if (zasoby[i] < zasoby[nej])
                    {
                        nej = i;
                    }
                }
                return nej;
            }
        """),
        tests=[show([[5, 2, 8]], 1), show([[7, 9, 3, 4]], 2), hide([[]], -1, "prázdné police"), hide([[4, 1, 1]], 1, "dvě stejná"), hide([[-3, -1]], 0)],
        hints=[("Zapamatuj si index zatím nejmenšího, ne jeho hodnotu.", "Remember the index of the smallest so far, not its value."),
               ("Začni s indexem 0 a přepiš ho jen u ostře menší hodnoty.", "Start with index 0 and replace it only on a strictly smaller value.")])

    cs.fix("r5_q04", "fisher", ("Oprav: rybářova síť", "Fix: the fisher's net"),
        ("Rybář sčítá váhy ryb v síti. Funkce ale na konci pole spadne. Oprav ji.",
         "The fisher adds up the weights of the fish in the net. The function crashes right at the end of the array. Fix it."),
        entry="Ulovek",
        starter=code("""
            int Ulovek(int[] ryby)
            {
                int celkem = 0;
                for (int i = 0; i <= ryby.Length; i++)
                {
                    celkem += ryby[i];
                }
                return celkem;
            }
        """),
        solution=code("""
            int Ulovek(int[] ryby)
            {
                int celkem = 0;
                for (int i = 0; i < ryby.Length; i++)
                {
                    celkem += ryby[i];
                }
                return celkem;
            }
        """),
        tests=[show([[2, 3, 5]], 10), show([[7]], 7), hide([[]], 0, "prázdná síť"), hide([[1, 1, 1, 1]], 4)],
        hints=[("Jaké indexy má pole o třech prvcích?", "Which indexes does an array of three items have?"),
               ("Poslední index je o jedna menší než Length.", "The last index is one less than Length.")])

    cs.write("r5_q05", "runesmith", ("Napiš: samohlásky ve zaklínadle", "Write: vowels in the incantation"),
        ("Runař počítá samohlásky a, e, i, o, u, y v zaklínadle psaném malými písmeny bez diakritiky. Vrať jejich počet. Řetězec jde projít po znacích pomocí foreach.",
         "The runesmith counts the vowels a, e, i, o, u, y in an incantation written in lower case. Return how many there are. A string can be walked character by character with foreach."),
        entry="Samohlasky",
        starter=code("""
            int Samohlasky(string slovo)
            {
                return 0;
            }
        """),
        solution=code("""
            int Samohlasky(string slovo)
            {
                int pocet = 0;
                foreach (char znak in slovo)
                {
                    if ("aeiouy".Contains(znak))
                    {
                        pocet++;
                    }
                }
                return pocet;
            }
        """),
        tests=[show(["mlha"], 1), show(["ohnivy kruh"], 4), hide([""], 0, "prázdné zaklínadlo"), hide(["brrr"], 0, "samé souhlásky"), hide(["aeiouy"], 6)],
        hints=[("Pro každý znak polož otázku, jestli patří mezi samohlásky.", "For each character ask whether it is one of the vowels."),
               ("Metoda Contains řekne, jestli řetězec daný znak obsahuje.", "The Contains method says whether a string holds the given character.")])

    cs.predict("r5_q06", "witch", ("Předpověz: rozstříhané zaklínadlo", "Predict: the cut-up spell"),
        ("Čarodějnice krájí slovo. Substring(start, delka) vezme kus zadané délky, Split rozdělí text podle znaku. Co program vypíše?",
         "The witch chops up a word. Substring(start, length) takes a piece of the given length, Split breaks a text at a character. What does the program print?"),
        code("""
            string slovo = "bazina";
            Console.WriteLine(slovo.Substring(2, 3));
            Console.WriteLine(slovo[0]);
            Console.WriteLine(slovo.Length);

            string[] casti = "mlha-bahno-kour".Split('-');
            Console.WriteLine(casti.Length);
            Console.WriteLine(casti[1].ToUpper());
        """), "zin\nb\n6\n3\nBAHNO",
        hints=[("Druhé číslo v Substring je délka, ne konec.", "The second number in Substring is a length, not an end."),
               ("Indexy znaků začínají nulou, takže slovo[2] je třetí písmeno.", "Character indexes start at zero, so slovo[2] is the third letter.")])

    cs.write("r5_q07", "fisher", ("Napiš: dlouhá jména ryb", "Write: long fish names"),
        ("Do kroniky se zapisují jen ryby se jménem dlouhým aspoň 5 písmen. Vrať nový seznam s nimi ve stejném pořadí.",
         "Only fish with a name of at least 5 letters are written into the chronicle. Return a new list of them in the same order."),
        entry="Dlouhe",
        starter=code("""
            List<string> Dlouhe(List<string> ryby)
            {
                return new List<string>();
            }
        """),
        solution=code("""
            List<string> Dlouhe(List<string> ryby)
            {
                var vybrane = new List<string>();
                foreach (string ryba in ryby)
                {
                    if (ryba.Length >= 5)
                    {
                        vybrane.Add(ryba);
                    }
                }
                return vybrane;
            }
        """),
        tests=[show([["kapr", "candat", "sumec"]], ["candat", "sumec"]), show([["pstruh", "lin"]], ["pstruh"]), hide([[]], [], "nic neulovil"), hide([["stika", "okoun", "ryba"]], ["stika", "okoun"], "přesně pět písmen")],
        hints=[("Založ prázdný seznam a přidávej do něj jen vyhovující jména.", "Create an empty list and add only the matching names."),
               ("Délku řetězce vrací Length a prvek do seznamu přidá Add.", "Length gives the length of a string and Add puts an item into a list.")])

    cs.fix("r5_q08", "runesmith", ("Oprav: runa, která nezesílila", "Fix: the rune that did not grow"),
        ("Funkce má z runy udělat výkřik: velkými písmeny a s vykřičníkem. Vykřičník se přidá, ale písmena zůstanou malá. Oprav ji.",
         "The function should turn a rune into a shout: in capitals with an exclamation mark. The mark gets added but the letters stay small. Fix it."),
        entry="Vykrik",
        starter=code("""
            string Vykrik(string runa)
            {
                runa.ToUpper();
                return runa + "!";
            }
        """),
        solution=code("""
            string Vykrik(string runa)
            {
                runa = runa.ToUpper();
                return runa + "!";
            }
        """),
        tests=[show(["ohen"], "OHEN!"), show(["led"], "LED!"), hide([""], "!", "prázdná runa"), hide(["Mix"], "MIX!")],
        hints=[("Co metoda ToUpper vrací a kam se to ztrácí?", "What does ToUpper return and where does it get lost?"),
               ("Text v C# nejde změnit na místě. Metody vracejí nový a je potřeba si ho uložit.", "A string in C# cannot be changed in place. Methods return a new one that you must keep.")])

    cs.parsons("r5_q09", "trader", ("Seřaď: poslední tři objednávky", "Put in order: the last three orders"),
        ("Kupec chce vidět poslední tři objednávky, od nejstarší z nich po nejnovější. Když jich je méně než tři, funkce vrátí všechny. Seřaď řádky, jeden nepatří nikam.",
         "The trader wants to see the last three orders, from the oldest of them to the newest. With fewer than three orders the function returns all of them. Order the lines, one belongs nowhere."),
        entry="Posledni",
        lines=["List<int> Posledni(List<int> objednavky)", "{", "    var vybrane = new List<int>();", "    int start = objednavky.Count > 3 ? objednavky.Count - 3 : 0;", "    for (int i = start; i < objednavky.Count; i++)", "    {", "        vybrane.Add(objednavky[i]);", "    }", "    return vybrane;", "}"],
        distractors=["        vybrane.Add(i);"],
        tests=[show([[1, 2, 3, 4, 5]], [3, 4, 5]), show([[8, 9, 7, 6]], [9, 7, 6]), hide([[2]], [2], "jediná"), hide([[]], [], "žádná"), hide([[4, 5, 6]], [4, 5, 6], "přesně tři")],
        hints=[("Nejdřív urči, od kterého indexu začít.", "First settle which index to start from."),
               ("Záporný index neexistuje, proto při krátkém seznamu začíná cyklus od nuly.", "There is no negative index, so with a short list the loop starts at zero.")])

    cs.write("r5_q10", "ferryman", ("Napiš: bezpečný pruh řeky", "Write: a safe lane in the river"),
        ("Řeka je pole pruhů a každý pruh pole hloubek v decimetrech, takže reka[0] je celý první pruh. Vrať index prvního pruhu, kde žádná hloubka nepřesahuje 9. Když takový není, vrať -1.",
         "The river (reka) is an array of lanes and each lane an array of depths in decimetres, so reka[0] is the whole first lane. Return the index of the first lane where no depth is greater than 9. If there is none, return -1."),
        entry="Pruh",
        starter=code("""
            int Pruh(int[][] reka)
            {
                return -1;
            }
        """),
        solution=code("""
            int Pruh(int[][] reka)
            {
                for (int r = 0; r < reka.Length; r++)
                {
                    bool melky = true;
                    foreach (int hloubka in reka[r])
                    {
                        if (hloubka > 9)
                        {
                            melky = false;
                        }
                    }
                    if (melky)
                    {
                        return r;
                    }
                }
                return -1;
            }
        """),
        tests=[show([[[12, 3], [5, 8]]], 1), show([[[4, 4, 4]]], 0), hide([[[10], [11]]], -1, "všude hluboko"), hide([[]], -1, "žádný pruh"), hide([[[2, 15, 1], [9, 9, 9]]], 1, "přesně devět")],
        hints=[("Pro každý pruh zvlášť zjisti, jestli v něm není nic hlubšího.", "For each lane separately find out whether anything in it is deeper."),
               ("Příznak založ pro každý pruh znovu a přepni ho, když narazíš na hloubku nad 9.", "Create a flag anew for every lane and flip it when you meet a depth above 9.")])

    cs.modify("r5_q11", "runesmith", ("Uprav: nápis na meči", "Modify: the inscription on the sword"),
        ("Runař teď spojuje slova mezerami, ale na čepel je chce jinak: každé s velkým prvním písmenem a mezi nimi hvězdičku. Žádné slovo není prázdné. Substring(1) s jediným číslem vrátí všechno od druhého znaku dál.",
         "At the moment the runesmith joins the words with spaces, but he wants them differently on the blade: each with a capital first letter and an asterisk between them. No word is empty. Substring(1) with a single number returns everything from the second character on."),
        entry="Napis",
        starter=code("""
            string Napis(string[] slova)
            {
                return string.Join(" ", slova);
            }
        """),
        solution=code("""
            string Napis(string[] slova)
            {
                var velka = new List<string>();
                foreach (string slovo in slova)
                {
                    velka.Add(slovo.Substring(0, 1).ToUpper() + slovo.Substring(1));
                }
                return string.Join("*", velka);
            }
        """),
        tests=[show([["krev", "ocel"]], "Krev*Ocel"), show([["mec"]], "Mec"), hide([[]], "", "prázdný nápis"), hide([["a", "b", "c"]], "A*B*C", "jednopísmenná"), hide([["Vlk"]], "Vlk")],
        hints=[("Každé slovo si rozděl na první písmeno a zbytek.", "Split every word into its first letter and the rest."),
               ("Nová slova posbírej do seznamu a spoj je pomocí string.Join.", "Collect the new words into a list and join them with string.Join.")])

    cs.hack("r5_q12", "witch", ("Cvičný hack: tři bahenní bubliny", "Practice hack: three swamp bubbles"),
        ("Čarodějnice na tebe pošle bubliny, jejichž síla je uložená v poli. Přepsat smíš jen řádky s [EDIT]. Ať ti neublíží.",
         "The witch sends bubbles whose strength is stored in an array. You may rewrite only the lines marked [EDIT]. Make sure they do not hurt you."),
        "Bubliny",
        code("""
            Spell Bubliny(Target t, Target carodejnice)
            {
                int[] sily = new[] { 0, 6, 9 };
                int index = 2;                        // [EDIT]
                var cil = t;                          // [EDIT]
                return new Spell { Hit = true, Damage = sily[index], Element = Element.Poison, Target = cil };
            }
        """),
        code("""
            Spell Bubliny(Target t, Target carodejnice)
            {
                int[] sily = new[] { 0, 6, 9 };
                int index = 0;                        // [EDIT]
                var cil = t;                          // [EDIT]
                return new Spell { Hit = true, Damage = sily[index], Element = Element.Poison, Target = cil };
            }
        """),
        hints=[("Která přihrádka v poli sily nikomu neublíží?", "Which slot of the sily array hurts nobody?"),
               ("Pole se čísluje od nuly. Index určuje, která bublina vyletí.", "Arrays are numbered from zero. The index decides which bubble flies.")])

    cs.predict("r5_q13", "ferryman", ("Předpověz: mapa mělčin", "Predict: the map of the shallows"),
        ("Pole polí int[][] je mapa: první index vybírá řádek, druhý místo v řádku. Řádky mohou být různě dlouhé. Co program vypíše?",
         "An int[][] array of arrays is a map: the first index picks the row, the second the spot in that row. Rows may differ in length. What does the program print?"),
        code("""
            int[][] mapa = new int[][]
            {
                new[] { 1, 2, 3 },
                new[] { 4, 5 },
                new[] { 6 }
            };

            Console.WriteLine(mapa.Length);
            Console.WriteLine(mapa[0].Length);
            Console.WriteLine(mapa[1][1]);
            Console.WriteLine(mapa[2][0] + mapa[0][2]);
        """), "3\n3\n5\n9",
        hints=[("mapa.Length počítá řádky, ne všechna čísla.", "mapa.Length counts rows, not all the numbers."),
               ("Dvojitý index čti zleva: nejdřív řádek, potom sloupec.", "Read a double index from the left: row first, then column.")])

    # ---- malé úlohy polních úkolů

    cs.field(5, ("Sečti první a poslední prvek řady. Řada má aspoň jeden prvek.", "Add the first and last item of the row. The row has at least one item."),
        entry="Kraje",
        starter="int Kraje(int[] a)\n{\n    return a[0] + a[a.Length];\n}\n",
        solution="int Kraje(int[] a)\n{\n    return a[0] + a[a.Length - 1];\n}\n",
        tests=[show([[1, 2, 3]], 4), show([[5, 5]], 10), hide([[4]], 8)])
    cs.field(5, ("Spočítej, kolikrát se v řadě objeví hledané číslo.", "Count how many times the wanted number appears in the row."),
        entry="Kolikrat",
        starter="int Kolikrat(int[] a, int x)\n{\n    int n = 0;\n    foreach (int v in a) { if (v != x) { n++; } }\n    return n;\n}\n",
        solution="int Kolikrat(int[] a, int x)\n{\n    int n = 0;\n    foreach (int v in a) { if (v == x) { n++; } }\n    return n;\n}\n",
        tests=[show([[1, 2, 1], 1], 2), show([[5, 5], 3], 0), hide([[], 1], 0)])
    cs.field(5, ("Vrať slovo pozpátku.", "Return the word backwards."),
        entry="Pozpatku",
        starter="string Pozpatku(string s)\n{\n    string r = \"\";\n    for (int i = s.Length - 1; i > 0; i--) { r += s[i]; }\n    return r;\n}\n",
        solution="string Pozpatku(string s)\n{\n    string r = \"\";\n    for (int i = s.Length - 1; i >= 0; i--) { r += s[i]; }\n    return r;\n}\n",
        tests=[show(["les"], "sel"), show(["ab"], "ba"), hide([""], "")])
    cs.field(5, ("Vrať nový seznam, kde je každé číslo dvojnásobné.", "Return a new list with every number doubled."),
        entry="Zdvoj",
        starter="List<int> Zdvoj(List<int> a)\n{\n    var r = new List<int>();\n    foreach (int v in a) { r.Add(v); }\n    return r;\n}\n",
        solution="List<int> Zdvoj(List<int> a)\n{\n    var r = new List<int>();\n    foreach (int v in a) { r.Add(v * 2); }\n    return r;\n}\n",
        tests=[show([[1, 4]], [2, 8]), show([[10]], [20]), hide([[]], [])])
    cs.field(5, ("Z jména a příjmení udělej iniciály, třeba „J.K.“.", "Make initials such as \"J.K.\" from the first and last name."),
        entry="Inicialy",
        starter="string Inicialy(string jmeno, string prijmeni)\n{\n    return jmeno + \".\" + prijmeni + \".\";\n}\n",
        solution="string Inicialy(string jmeno, string prijmeni)\n{\n    return $\"{jmeno[0]}.{prijmeni[0]}.\";\n}\n",
        tests=[show(["Jan", "Kos"], "J.K."), show(["Eva", "Mala"], "E.M."), hide(["A", "B"], "A.B.")])

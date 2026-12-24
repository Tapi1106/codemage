"""C#, oblast 8: Věž Algoritmů. Generika, lambdy a LINQ."""
from kit import changed, code, hide, rule, show


def fill(cs):
    cs.demo("r8_d1", "archmage", ("Ukázka: krabice na cokoli", "Demo: a box for anything"),
        ("Spusť program. Třída Krabice<T> funguje s libovolným typem T. Lambda x => výraz je malá funkce zapsaná na místě. Where propustí jen vyhovující prvky.",
         "Run the program. The class Krabice<T> works with any type T. A lambda x => expression is a small function written on the spot. Where lets through only the matching items."),
        code("""
            var cisla = new Krabice<int>(7);
            var slova = new Krabice<string>("runa");
            Console.WriteLine($"{cisla.Obsah} a {slova.Obsah}");

            var sily = new List<int> { 3, 12, 8, 15 };
            var silne = sily.Where(s => s >= 10);
            Console.WriteLine(string.Join(" ", silne));
            Console.WriteLine(sily.Sum());

            class Krabice<T>
            {
                public T Obsah;

                public Krabice(T obsah)
                {
                    Obsah = obsah;
                }
            }
        """))

    cs.predict("r8_q01", "apprentice", ("Předpověz: druhý z dvojice", "Predict: the second of a pair"),
        ("Metoda Druhy<T> si typ T vybere podle toho, co jí pošleš. Vrací druhý argument, ať je to číslo nebo text. Co program vypíše?",
         "The method Druhy<T> picks its type T from what you pass in. It returns the second argument, whether a number or text. What does the program print?"),
        code("""
            Console.WriteLine(Druhy(4, 9));
            Console.WriteLine(Druhy("oheň", "led"));
            Console.WriteLine(Druhy(1, 2) + Druhy(3, 4));
            Console.WriteLine(Druhy("1", "2") + Druhy("3", "4"));

            T Druhy<T>(T prvni, T druhy)
            {
                return druhy;
            }
        """), "9\nled\n6\n24",
        hints=[("U každého volání urči, jaký typ T je.", "For each call work out which type T is."),
               ("Sečíst čísla je něco jiného než slepit texty.", "Adding numbers is not the same as gluing strings together.")])

    cs.write("r8_q02", "enchanter", ("Napiš: obrácená dvojice", "Write: the reversed pair"),
        ("Zaklínačka chce třídu Dvojice<T>, která si drží Prvni a Druhy a umí je vrátit obráceně. Doplň metodu Obracene: vrátí text, ve kterém je nejdřív Druhy, pak mezera a Prvni. Fungovat má pro jakýkoli typ T.",
         "The enchantress wants a class Dvojice<T> that keeps Prvni and Druhy and can give them back reversed. Add the method Obracene: it returns a text with Druhy first, then a space, then Prvni. It should work for any type T."),
        entry="Obrat",
        starter=code("""
            class Dvojice<T>
            {
                public T Prvni;
                public T Druhy;

                public string Obracene()
                {
                    return "";
                }
            }

            string Obrat(string a, string b)
            {
                var d = new Dvojice<string> { Prvni = a, Druhy = b };
                return d.Obracene();
            }
        """),
        solution=code("""
            class Dvojice<T>
            {
                public T Prvni;
                public T Druhy;

                public string Obracene()
                {
                    return $"{Druhy} {Prvni}";
                }
            }

            string Obrat(string a, string b)
            {
                var d = new Dvojice<string> { Prvni = a, Druhy = b };
                return d.Obracene();
            }
        """),
        uses=[rule(r"class\s+Dvojice\s*<", "Nech třídu Dvojice<T> obecnou.", "Keep the class Dvojice<T> generic.")],
        tests=[show(["oheň", "led"], "led oheň"), show(["a", "b"], "b a"), hide(["", "x"], "x ", "prázdný první"), hide(["7", "7"], "7 7")],
        hints=[("Uvnitř třídy máš Prvni i Druhy po ruce.", "Inside the class both Prvni and Druhy are at hand."),
               ("Text se znakem $ poskládá obě hodnoty bez ohledu na typ T.", "A $ text assembles both values whatever type T is.")])

    cs.fix("r8_q03", "golemsmith", ("Oprav: golem, který dostane první součástku", "Fix: the golem given the first part"),
        ("Sklad součástek Sklad<T> má vydat tu, která přišla naposledy. Vydává ale první. Když je sklad prázdný, ať vrátí předanou náhradu. Oprav metodu Posledni.",
         "The part store Sklad<T> should hand out the one that arrived last. It hands out the first instead. When the store is empty it returns the stand-in it was given. Fix the Posledni method."),
        entry="Vydej",
        starter=code("""
            class Sklad<T>
            {
                private List<T> veci = new List<T>();

                public void Pridej(T vec)
                {
                    veci.Add(vec);
                }

                public T Posledni(T nahrada)
                {
                    return veci.Count == 0 ? nahrada : veci[0];
                }
            }

            string Vydej(string[] dodavky)
            {
                var sklad = new Sklad<string>();
                foreach (string d in dodavky)
                {
                    sklad.Pridej(d);
                }
                return sklad.Posledni("nic");
            }
        """),
        solution=code("""
            class Sklad<T>
            {
                private List<T> veci = new List<T>();

                public void Pridej(T vec)
                {
                    veci.Add(vec);
                }

                public T Posledni(T nahrada)
                {
                    return veci.Count == 0 ? nahrada : veci[veci.Count - 1];
                }
            }

            string Vydej(string[] dodavky)
            {
                var sklad = new Sklad<string>();
                foreach (string d in dodavky)
                {
                    sklad.Pridej(d);
                }
                return sklad.Posledni("nic");
            }
        """),
        tests=[show([["šroub", "pero"]], "pero"), show([["a", "b", "c"]], "c"), hide([[]], "nic", "prázdný sklad"), hide([["jediná"]], "jediná")],
        hints=[("Který index má poslední prvek seznamu?", "Which index does the last item of a list have?"),
               ("Poslední index je Count minus jedna. Generický typ na tom nic nemění.", "The last index is Count minus one. A generic type changes nothing about that.")])

    cs.predict("r8_q04", "oracle", ("Předpověz: co si lambda pamatuje", "Predict: what the lambda remembers"),
        ("Lambda si nedrží opis čísla, ale samotnou proměnnou. Věštkyně proměnnou po sestavení lambdy změní. Co program vypíše?",
         "A lambda does not keep a copy of a number but the variable itself. The oracle changes the variable after building the lambda. What does the program print?"),
        code("""
            int mez = 10;
            Func<int, bool> jeSilny = sila => sila > mez;

            Console.WriteLine(jeSilny(8));
            mez = 5;
            Console.WriteLine(jeSilny(8));

            Func<int, int> dvakrat = x => x * 2;
            Console.WriteLine(dvakrat(dvakrat(mez)));
        """), "False\nTrue\n20",
        hints=[("S jakou hodnotou mez se porovnává při každém volání?", "Which value of mez is compared at each call?"),
               ("Lambda čte proměnnou v okamžiku volání, ne v okamžiku vytvoření.", "A lambda reads the variable when it is called, not when it was created.")])

    cs.write("r8_q05", "apprentice", ("Napiš: kouzla nad mez", "Write: spells above the limit"),
        ("Učeň vybírá ze seznamu sil kouzel ty, které dosáhly meze, a chce je v novém seznamu ve stejném pořadí. Vyřeš to pomocí Where a ToList.",
         "The apprentice picks from a list the spell strengths that reach a limit and wants them as a list in the same order. Solve it with Where and ToList."),
        entry="Silna",
        starter=code("""
            List<int> Silna(List<int> sily, int mez)
            {
                return new List<int>();
            }
        """),
        solution=code("""
            List<int> Silna(List<int> sily, int mez)
            {
                return sily.Where(s => s >= mez).ToList();
            }
        """),
        uses=[rule(r"\.Where\s*\(", "Vyber prvky pomocí Where.", "Pick the items with Where.")],
        tests=[show([[3, 12, 8, 15], 10], [12, 15]), show([[1, 2], 5], []), hide([[5, 4, 5], 5], [5, 5], "rovnost stačí"), hide([[], 1], [], "nic k výběru")],
        hints=[("Podmínku vyjádři lambdou.", "Express the condition with a lambda."),
               ("Where vrací jen vyhovující, ToList z nich udělá seznam.", "Where returns only the matching ones, ToList turns them into a list.")])

    cs.blanks("r8_q06", "golemsmith", ("Doplň: nejsilnější golemové", "Fill in: the strongest golems"),
        ("Kovář golemů chce síly seřazené od největší. Doplň metodu LINQ, která řadí sestupně, a lambdu, která jako klíč vrátí sám prvek.",
         "The golemsmith wants the strengths from the largest down. Fill in the LINQ method that sorts descending and the lambda that returns the item itself as the key."),
        entry="Sestupne",
        starter=code("""
            int[] Sestupne(int[] sily)
            {
                return sily.____(x => ____).ToArray();
            }
        """),
        solution=code("""
            int[] Sestupne(int[] sily)
            {
                return sily.OrderByDescending(x => x).ToArray();
            }
        """),
        tests=[show([[2, 9, 4]], [9, 4, 2]), show([[5, 5, 1]], [5, 5, 1]), hide([[]], [], "žádný golem"), changed([[1, 3]], [[1, 3]])],
        hints=[("Jméno metody začíná Order a říká, že jde od konce.", "The method name starts with Order and says it goes from the end."),
               ("Klíč řazení je to, podle čeho se prvky porovnávají.", "The sort key is what items are compared by.")])

    cs.predict("r8_q07", "archmage", ("Předpověz: dotaz, který čeká", "Predict: the query that waits"),
        ("Where se nevykoná hned. Dotaz projde seznam, až když na výsledek sáhneš. Arcimág do seznamu po sestavení dotazu přidá. Co program vypíše?",
         "Where does not run at once. The query walks the list only when you touch the result. The archmage adds to the list after building the query. What does the program print?"),
        code("""
            var ruda = new List<int> { 4, 9 };
            var tezka = ruda.Where(v => v > 5);

            Console.WriteLine(tezka.Count());
            ruda.Add(7);
            ruda.Add(2);
            Console.WriteLine(tezka.Count());
            Console.WriteLine(tezka.Sum());
        """), "1\n2\n16",
        hints=[("Kdy se dotaz vlastně ptá seznamu?", "When does the query actually ask the list?"),
               ("Při každém Count nebo Sum projde seznam znovu i s novými prvky.", "Every Count or Sum walks the list again, new items included.")])

    cs.write("r8_q08", "oracle", ("Napiš: nejdelší jméno ve věštbě", "Write: the longest name in the prophecy"),
        ("Věštkyně chce ze jmen to nejdelší. Když je jich víc stejně dlouhých, vyhraje první v pořadí, a pro prázdné pole vrať prázdný text. Vyzkoušej OrderByDescending a First.",
         "The oracle wants the longest of the names. If several are equally long, the first in order wins, and for an empty array return an empty string. Try OrderByDescending and First."),
        entry="Nejdelsi",
        starter=code("""
            string Nejdelsi(string[] jmena)
            {
                return "";
            }
        """),
        solution=code("""
            string Nejdelsi(string[] jmena)
            {
                if (jmena.Length == 0)
                {
                    return "";
                }
                return jmena.OrderByDescending(j => j.Length).First();
            }
        """),
        tests=[show([["Aron", "Bet", "Kristof"]], "Kristof"), show([["Eva", "Ivo"]], "Eva"), hide([[]], "", "žádné jméno"), hide([["a"]], "a"), hide([["ab", "cde", "fgh"]], "cde", "stejná délka")],
        hints=[("Nejdelší je první po seřazení podle délky od největší.", "The longest comes first after sorting by length from the largest."),
               ("Na prázdném poli First spadne, proto se ptej předem. Řazení stejně dlouhých nechává jejich pořadí.", "First fails on an empty array, so check beforehand. Sorting keeps equal ones in their order.")])

    cs.parsons("r8_q09", "enchanter", ("Seřaď: prohlídka run", "Put in order: checking the runes"),
        ("Zaklínačka chce hlášení ve tvaru „silných: 3, poplach: False“. Silná runa má sílu nad 5, poplach znamená aspoň jednu runu nad 20. Seřaď řádky, dva nepatří nikam.",
         "The enchantress wants a report shaped like \"silných: 3, poplach: False\" (strong: 3, alarm: False). A strong rune has strength above 5, an alarm means at least one rune above 20. Order the lines, two belong nowhere."),
        entry="Hlaseni",
        lines=["string Hlaseni(int[] runy)", "{", "    int silne = runy.Count(r => r > 5);", "    bool poplach = runy.Any(r => r > 20);", "    return $\"silných: {silne}, poplach: {poplach}\";", "}"],
        distractors=["    bool poplach = runy.All(r => r > 20);", "    int silne = runy.Sum(r => r > 5);"],
        tests=[show([[6, 30, 2]], "silných: 2, poplach: True"), show([[5, 4]], "silných: 0, poplach: False"), hide([[]], "silných: 0, poplach: False", "žádné runy"), hide([[20, 6]], "silných: 2, poplach: False", "přesně dvacet")],
        hints=[("Jedna metoda počítá, jiná se ptá, jestli existuje aspoň jeden.", "One method counts, another asks whether at least one exists."),
               ("Count bere podmínku, Any také. All by chtěl, aby podmínku splnily všechny.", "Count takes a condition and so does Any. All would want every one to satisfy it.")])

    cs.fix("r8_q10", "archmage", ("Oprav: hotový kruh", "Fix: the finished circle"),
        ("Rituál smí začít, jen když svítí všechny runy v kruhu, tedy má každá sílu nad nulu. V prázdném kruhu žádná zhaslá není, tam začít smí. Funkce ale rituál pustí už s jedinou svítící runou. Oprav ji.",
         "The ritual may begin only when every rune in the circle is lit, that is when each has strength above zero. An empty circle holds no dead rune, so there it may begin. The function lets the ritual start with just one lit rune. Fix it."),
        entry="Hotovo",
        starter=code("""
            bool Hotovo(int[] kruh)
            {
                return kruh.Any(r => r > 0);
            }
        """),
        solution=code("""
            bool Hotovo(int[] kruh)
            {
                return kruh.All(r => r > 0);
            }
        """),
        tests=[show([[3, 2, 1]], True), show([[0, 5]], False), hide([[]], True, "prázdnému kruhu nic nebrání"), hide([[1, -1]], False), hide([[0, 0]], False)],
        hints=[("Stačí arcimágovi jedna svítící runa, nebo je chce všechny?", "Is one lit rune enough for the archmage, or does he want all of them?"),
               ("Any se ptá na aspoň jeden prvek, All na každý.", "Any asks about at least one item, All about every one.")])

    cs.modify("r8_q11", "oracle", ("Uprav: součet sudých čtverců", "Modify: the sum of even squares"),
        ("Funkce sčítá čtverce všech čísel. Věštkyně chce teď jen čtverce sudých. Použij Where a Select, pak Sum.",
         "The function adds up the squares of all numbers. The oracle now wants only the squares of the even ones. Use Where and Select, then Sum."),
        entry="Vestba",
        starter=code("""
            int Vestba(int[] cisla)
            {
                return cisla.Sum(x => x * x);
            }
        """),
        solution=code("""
            int Vestba(int[] cisla)
            {
                return cisla.Where(x => x % 2 == 0).Select(x => x * x).Sum();
            }
        """),
        uses=[rule(r"\.Where\s*\(", "Vyfiltruj čísla pomocí Where.", "Filter the numbers with Where.")],
        tests=[show([[1, 2, 3, 4]], 20), show([[6]], 36), hide([[1, 3, 5]], 0, "žádné sudé"), hide([[]], 0, "prázdno"), hide([[-2, 0]], 4)],
        hints=[("Nejdřív vyber, které prvky do součtu vůbec patří.", "First decide which items belong in the sum at all."),
               ("Where filtruje, Select proměňuje, Sum sečte.", "Where filters, Select transforms, Sum adds up.")])

    cs.hack("r8_q12", "enchanter", ("Cvičný hack: zesilovací lambda", "Practice hack: the amplifying lambda"),
        ("Zaklínačka na tebe sešle paprsek, jehož sílu upraví lambda. Přepsat smíš jen řádky s [EDIT]. Zařiď, ať tě nezraní.",
         "The enchantress casts a ray whose strength is shaped by a lambda. You may rewrite only the lines marked [EDIT]. Make sure it does not wound you."),
        "Zesileni",
        code("""
            Spell Zesileni(Target t, Target zaklinacka)
            {
                Func<int, int> zesil = x => x * 3;     // [EDIT]
                return new Spell { Hit = true, Damage = zesil(5), Element = Element.Fire, Target = t };
            }
        """),
        code("""
            Spell Zesileni(Target t, Target zaklinacka)
            {
                Func<int, int> zesil = x => x * 0;     // [EDIT]
                return new Spell { Hit = true, Damage = zesil(5), Element = Element.Fire, Target = t };
            }
        """),
        hints=[("Síla je výsledek volání zesil(5). Co ta lambda počítá?", "The strength is the result of zesil(5). What does the lambda compute?"),
               ("Lambdu jde přepsat tak, aby z pětky udělala nulu.", "A lambda can be rewritten to turn five into zero.")])

    # ---- malé úlohy polních úkolů

    cs.field(8, ("Vrať z pole jen kladná čísla.", "Return only the positive numbers of the array."),
        entry="Kladna",
        starter="int[] Kladna(int[] a)\n{\n    return a.Where(x => x >= 0).ToArray();\n}\n",
        solution="int[] Kladna(int[] a)\n{\n    return a.Where(x => x > 0).ToArray();\n}\n",
        tests=[show([[-1, 0, 2]], [2]), show([[3, 4]], [3, 4]), hide([[0]], [])])
    cs.field(8, ("Vrať pole, kde je každé číslo o jedna větší.", "Return an array where every number is one larger."),
        entry="Vetsi",
        starter="int[] Vetsi(int[] a)\n{\n    return a.Where(x => x + 1 > 0).ToArray();\n}\n",
        solution="int[] Vetsi(int[] a)\n{\n    return a.Select(x => x + 1).ToArray();\n}\n",
        tests=[show([[1, 2]], [2, 3]), show([[-5]], [-4]), hide([[]], [])])
    cs.field(8, ("Spočítej, kolik slov je delších než tři písmena.", "Count the words longer than three letters."),
        entry="Dlouha",
        starter="int Dlouha(string[] a)\n{\n    return a.Count();\n}\n",
        solution="int Dlouha(string[] a)\n{\n    return a.Count(s => s.Length > 3);\n}\n",
        tests=[show([["had", "drak"]], 1), show([["sova", "vlk", "medved"]], 2), hide([[]], 0)])
    cs.field(8, ("Vrať čísla od nejmenšího.", "Return the numbers from the smallest up."),
        entry="Seradit",
        starter="int[] Seradit(int[] a)\n{\n    return a.OrderByDescending(x => x).ToArray();\n}\n",
        solution="int[] Seradit(int[] a)\n{\n    return a.OrderBy(x => x).ToArray();\n}\n",
        tests=[show([[3, 1, 2]], [1, 2, 3]), show([[5, -5]], [-5, 5]), hide([[]], [])])
    cs.field(8, ("Vrať, zda je v poli aspoň jedna nula.", "Return whether there is at least one zero in the array."),
        entry="MaNulu",
        starter="bool MaNulu(int[] a)\n{\n    return a.All(x => x == 0);\n}\n",
        solution="bool MaNulu(int[] a)\n{\n    return a.Any(x => x == 0);\n}\n",
        tests=[show([[1, 0]], True), show([[1, 2]], False), hide([[]], False)])

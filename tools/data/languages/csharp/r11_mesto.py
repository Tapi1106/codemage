"""C#, oblast 11: Město. Statické třídy, rozhraní jako smlouva a record."""
from kit import code, hide, io, rule, show

STATIC = rule(r"static\s+class\s+\w+", "Úkol chce statickou třídu (static class).", "The task asks for a static class.")


def fill(cs):
    cs.write("r11_q01", "mayor", ("Městská pokladna", "The town treasury"),
        ("Starostka chce všechno kolem peněz na jednom místě. Napiš funkci Vybrat(castky). Z každé částky se do pokladny odvede desetina, "
         "počítaná celočíselně zvlášť, a funkce vrátí součet odvodů. Výpočet desetiny patří do statické třídy Pokladna. "
         "Statická třída se píše static class Pokladna a její metoda se volá Pokladna.Odvod(c).",
         "The mayor wants everything about money in one place. Write the function Vybrat(castky). A tenth of every amount goes to the "
         "treasury, computed with whole numbers for each one separately, and the function returns the sum of these dues. The tenth is "
         "computed in a static class Pokladna. A static class is written static class Pokladna and its method is called Pokladna.Odvod(c)."),
        entry="Vybrat",
        starter=code("""
            int Vybrat(List<int> castky)
            {
                return 0;
            }
        """),
        solution=code("""
            int Vybrat(List<int> castky)
            {
                int celkem = 0;
                foreach (var c in castky) celkem += Pokladna.Odvod(c);
                return celkem;
            }

            static class Pokladna
            {
                public static int Odvod(int castka) => castka / 10;
            }
        """),
        tests=[show([[100, 250]], 35), show([[19, 19]], 2), hide([[]], 0), hide([[9, 9, 9]], 0)],
        uses=[STATIC],
        hints=[("Sleduj, kde se desetina počítá: jednou ze součtu, nebo u každé částky zvlášť?", "Watch where the tenth is taken: once from the total, or from each amount?"),
               ("Metoda uvnitř statické třídy je public static a volá se přes jméno třídy.", "A method inside a static class is public static and is called through the class name.")])

    cs.fix("r11_q02", "notary", ("Číslování listin", "Numbering the deeds"),
        ("Notářka dává každé listině další číslo, první má 1. Funkce Razitka(pocet) vrací čísla spojená čárkou, pro 3 tedy „1,2,3“. "
         "Teď ale začíná od nuly. Oprav počítadlo ve třídě Cislovac.",
         "The notary gives every deed the next number, the first one is 1. The function Razitka(pocet) returns the numbers joined by "
         "commas, so ‘1,2,3’ for 3. Right now it starts from zero. Fix the counter in the class Cislovac."),
        entry="Razitka",
        starter=code("""
            string Razitka(int pocet)
            {
                var cisla = new List<int>();
                for (int i = 0; i < pocet; i++) cisla.Add(Cislovac.Dalsi());
                return string.Join(",", cisla);
            }

            static class Cislovac
            {
                private static int posledni = 0;
                public static int Dalsi() { return posledni++; }
            }
        """),
        solution=code("""
            string Razitka(int pocet)
            {
                var cisla = new List<int>();
                for (int i = 0; i < pocet; i++) cisla.Add(Cislovac.Dalsi());
                return string.Join(",", cisla);
            }

            static class Cislovac
            {
                private static int posledni = 0;
                public static int Dalsi() { return ++posledni; }
            }
        """),
        tests=[show([3], "1,2,3"), show([1], "1"), hide([0], ""), hide([5], "1,2,3,4,5")],
        hints=[("Co přesně vrací metoda Dalsi při prvním zavolání?", "What exactly does Dalsi return the first time it is called?"),
               ("posledni++ vrátí starou hodnotu a teprve potom přičte. ++posledni to dělá obráceně.", "posledni++ gives back the old value and only then adds. ++posledni does it the other way round.")])

    cs.modify("r11_q03", "watchman", ("Noční hlídka přes půlnoc", "The night watch past midnight"),
        ("Funkce KdoHlida(hodina) vrací jméno strážného, který má službu v danou hodinu od 0 do 23. Služba začíná v hodinu Od a končí "
         "před hodinou Do. Benova nová noční služba trvá od 22 do 6, takže přechází přes půlnoc a funkce ji neumí. Uprav ji.",
         "The function KdoHlida(hodina) returns the name of the guard on duty in the given hour from 0 to 23. A shift starts at hour Od "
         "and ends before hour Do. Ben's new night shift runs from 22 to 6, so it crosses midnight and the function cannot handle it. "
         "Change it."),
        entry="KdoHlida",
        starter=code("""
            string KdoHlida(int hodina)
            {
                var sluzby = new List<Sluzba> { new Sluzba("Ada", 6, 14), new Sluzba("Cyril", 14, 22), new Sluzba("Ben", 22, 6) };
                foreach (var s in sluzby)
                {
                    if (hodina >= s.Od && hodina < s.Do) return s.Jmeno;
                }
                return "nikdo";
            }

            record Sluzba(string Jmeno, int Od, int Do);
        """),
        solution=code("""
            string KdoHlida(int hodina)
            {
                var sluzby = new List<Sluzba> { new Sluzba("Ada", 6, 14), new Sluzba("Cyril", 14, 22), new Sluzba("Ben", 22, 6) };
                foreach (var s in sluzby)
                {
                    bool uvnitr = s.Od < s.Do ? hodina >= s.Od && hodina < s.Do : hodina >= s.Od || hodina < s.Do;
                    if (uvnitr) return s.Jmeno;
                }
                return "nikdo";
            }

            record Sluzba(string Jmeno, int Od, int Do);
        """),
        tests=[show([23], "Ben"), show([8], "Ada"), show([3], "Ben"), hide([6], "Ada"), hide([22], "Ben"), hide([0], "Ben"), hide([14], "Cyril")],
        hints=[("Kterou službu poznáš podle toho, že Od je větší než Do?", "Which shift can you tell by Od being larger than Do?"),
               ("U služby přes půlnoc stačí, aby hodina splnila jen jednu z obou mezí.", "For a shift over midnight it is enough that the hour meets just one of the two limits.")])

    cs.blanks("r11_q04", "bridgekeeper", ("Smlouva o mostech", "The bridge contract"),
        ("Mostař chce, aby každý most uměl říct svou nosnost. Rozhraní IMost je smlouva a třídy Kamenny a Dreveny ji plní. "
         "Funkce Prejde(vaha) má vrátit, kolik mostů danou váhu unese. Váhu přesně rovnou nosnosti most ještě unese. Doplň tři prázdná místa.",
         "The bridgekeeper wants every bridge to tell its load limit. The interface IMost is a contract and the classes Kamenny and Dreveny "
         "fulfil it. The function Prejde(vaha) should return how many bridges carry the given weight, including a weight equal to the limit. "
         "Fill in the three blanks."),
        entry="Prejde",
        starter=code("""
            int Prejde(int vaha)
            {
                var mosty = new List<IMost> { new Kamenny(), new Dreveny(), new Kamenny() };
                int pocet = 0;
                foreach (var most in mosty)
                {
                    if (vaha ____ most.Nosnost()) pocet++;
                }
                return pocet;
            }

            ____ IMost
            {
                int Nosnost();
            }

            class Kamenny ____ IMost
            {
                public int Nosnost() => 500;
            }

            class Dreveny : IMost
            {
                public int Nosnost() => 200;
            }
        """),
        solution=code("""
            int Prejde(int vaha)
            {
                var mosty = new List<IMost> { new Kamenny(), new Dreveny(), new Kamenny() };
                int pocet = 0;
                foreach (var most in mosty)
                {
                    if (vaha <= most.Nosnost()) pocet++;
                }
                return pocet;
            }

            interface IMost
            {
                int Nosnost();
            }

            class Kamenny : IMost
            {
                public int Nosnost() => 500;
            }

            class Dreveny : IMost
            {
                public int Nosnost() => 200;
            }
        """),
        tests=[show([100], 3), show([200], 3), show([300], 2), hide([500], 2), hide([501], 0)],
        hints=[("Rozhraní má vlastní klíčové slovo, třída ho jen splňuje.", "An interface has its own keyword, a class only fulfils it."),
               ("Plnění smlouvy se píše dvojtečkou za jménem třídy.", "Fulfilling a contract is written with a colon after the class name.")])

    cs.program("r11_q05", "surveyor", ("Dvě daně, jedno jméno", "Two taxes, one name"),
        ("Zeměměřička počítá dvě daně z pozemku a obě se v listinách jmenují Dan. Městská je 2 groše za metr, královská 5 grošů za každých "
         "celých 100 metrů. Vstup má na každém řádku výměru jednoho pozemku. Vypiš „městu: M“ a „králi: K“, obě jako součty přes všechny pozemky. "
         "Každá daň patří do své statické třídy, Mesto.Dan a Kral.Dan.",
         "The surveyor computes two taxes on a plot and the deeds call both of them Dan. The town tax is 2 coins per metre, the royal tax is "
         "5 coins for every full 100 metres. Each input line holds the area of one plot. Print ‘městu: M’ (to the town) and ‘králi: K’ (to the king), both as sums over all "
         "plots. Each tax belongs to its own static class, Mesto.Dan and Kral.Dan."),
        starter=code("""
            int mestu = 0;
            int krali = 0;
            string radek;
            while ((radek = Console.ReadLine()) != null)
            {
                int metry = int.Parse(radek);
                mestu += Mesto.Dan(metry);
            }
            Console.WriteLine($"městu: {mestu}");
            Console.WriteLine($"králi: {krali}");

            static class Mesto
            {
                public static int Dan(int metry) => metry * 2;
            }
        """),
        solution=code("""
            int mestu = 0;
            int krali = 0;
            string radek;
            while ((radek = Console.ReadLine()) != null)
            {
                int metry = int.Parse(radek);
                mestu += Mesto.Dan(metry);
                krali += Kral.Dan(metry);
            }
            Console.WriteLine($"městu: {mestu}");
            Console.WriteLine($"králi: {krali}");

            static class Mesto
            {
                public static int Dan(int metry) => metry * 2;
            }

            static class Kral
            {
                public static int Dan(int metry) => metry / 100 * 5;
            }
        """),
        tests=[io("150\n250\n", "městu: 800\nkráli: 15\n"), io("99\n", "městu: 198\nkráli: 0\n"), io("", "městu: 0\nkráli: 0\n", False),
               io("60\n60\n", "městu: 240\nkráli: 0\n", False), io("100\n", "městu: 200\nkráli: 5\n", False)],
        hints=[("Celé stovky se počítají u každého pozemku zvlášť.", "Full hundreds are counted for each plot separately."),
               ("Dvě metody stejného jména se v jiných třídách nepletou.", "Two methods with the same name do not clash when they are in different classes.")])

    cs.predict("r11_q06", "notary", ("Předpověz: dvě stejné pečeti", "Predict: two identical seals"),
        ("Notářka porovnává pečeti jako záznamy (record). Záznamy se porovnávají podle obsahu a výpis ukáže všechny vlastnosti. "
         "Zápis with vytvoří upravenou kopii. Co program vypíše?",
         "The notary compares seals as records. Records are compared by their content and printing one shows all its properties. "
         "The with form makes an altered copy. What does the program print?"),
        code("""
            var prvni = new Pecet("modrá", 7);
            var druha = new Pecet("modrá", 7);
            var treti = prvni with { Cislo = 8 };
            Console.WriteLine(prvni == druha);
            Console.WriteLine(prvni == treti);
            Console.WriteLine(treti);

            record Pecet(string Barva, int Cislo);
        """), "True\nFalse\nPecet { Barva = modrá, Cislo = 8 }",
        hints=[("with udělá kopii a změní jen to, co stojí ve složených závorkách.", "with makes a copy and changes only what is inside the braces."),
               ("Výpis záznamu má tvar Jméno { Vlastnost = hodnota, … }.", "A record prints as Name { Property = value, … }.")])

    cs.write("r11_q07", "watchman", ("Hlásná služba", "The town criers"),
        ("Strážný má pro každou událost hlásiče. Funkce Hlaseni(udalosti) dostane slova oddělená čárkou a vrátí hlášky spojené „ | “. "
         "Na „pozar“ se volá „Hoří!“, na „vlk“ se volá „Vlk!“, jiná slova se vynechají. Každý hlásič je třída, která plní rozhraní IHlasic.",
         "The watchman has a crier for every event. The function Hlaseni(udalosti) gets words separated by commas and returns the calls "
         "joined with ‘ | ’. For ‘pozar’ (fire) the call is ‘Hoří!’, for ‘vlk’ (wolf) it is ‘Vlk!’, other words are left out. Every crier is a class "
         "that fulfils the interface IHlasic."),
        entry="Hlaseni",
        starter=code("""
            string Hlaseni(string udalosti)
            {
                return "";
            }

            interface IHlasic
            {
                string Volej();
            }
        """),
        solution=code("""
            string Hlaseni(string udalosti)
            {
                var hlasky = new List<string>();
                foreach (var u in udalosti.Split(','))
                {
                    IHlasic h = null;
                    if (u == "pozar") h = new Pozar();
                    else if (u == "vlk") h = new Vlk();
                    if (h != null) hlasky.Add(h.Volej());
                }
                return string.Join(" | ", hlasky);
            }

            interface IHlasic
            {
                string Volej();
            }

            class Pozar : IHlasic
            {
                public string Volej() => "Hoří!";
            }

            class Vlk : IHlasic
            {
                public string Volej() => "Vlk!";
            }
        """),
        tests=[show(["pozar,vlk"], "Hoří! | Vlk!"), show(["vlk"], "Vlk!"), show(["kocka,pozar,pozar"], "Hoří! | Hoří!"), hide(["mlha"], ""), hide([""], "")],
        uses=[rule(r"class\s+\w+\s*:\s*IHlasic", "Hlásič má být třída, která plní IHlasic.", "A crier should be a class that fulfils IHlasic.")],
        hints=[("Napiš dvě třídy, každá umí jednu hlášku.", "Write two classes, each knowing one call."),
               ("Proměnná typu rozhraní přijme kteroukoli třídu, která smlouvu plní.", "A variable of the interface type accepts any class that fulfils the contract.")])

    cs.program("r11_boss", "mayor", ("Zkouška Města: sčítání lidu", "The Town trial: the census"),
        ("Starostka dostává řádky „ulice počet“ (název bez mezer) a seznam končí řádkem „konec“. Vypiš tři řádky: „lidí: N“, „nejvíc: ULICE“ "
         "(při shodě ta dřívější) a „nad průměrem: K“, kde K je počet ulic s víc lidmi, než je průměr. Bez ulic vypiš „lidí: 0“, "
         "„nejvíc: -“ a „nad průměrem: 0“. Data drž v záznamu Ulice a výpočty ve statické třídě Statistika.",
         "The mayor gets lines ‘street count’ (the name has no spaces) ending with the line ‘konec’ (end). Print three lines: ‘lidí: N’ (people), "
         "‘nejvíc: STREET’ (the most populous, the earlier one on a tie) and ‘nad průměrem: K’ (above average), where K is the number of streets with more people than the "
         "average. With no streets print ‘lidí: 0’, ‘nejvíc: -’ and ‘nad průměrem: 0’. Keep the data in a record Ulice and the "
         "computations in a static class Statistika."),
        starter=code("""
            var ulice = new List<Ulice>();
            string radek = Console.ReadLine();
            while (radek != "konec")
            {
                string[] casti = radek.Split(' ');
                ulice.Add(new Ulice(casti[0], int.Parse(casti[1])));
                radek = Console.ReadLine();
            }
            Console.WriteLine($"lidí: {Statistika.Soucet(ulice)}");

            record Ulice(string Nazev, int Lidi);

            static class Statistika
            {
                public static int Soucet(List<Ulice> ulice)
                {
                    return ulice.Count;
                }
            }
        """),
        solution=code("""
            var ulice = new List<Ulice>();
            string radek = Console.ReadLine();
            while (radek != "konec")
            {
                string[] casti = radek.Split(' ');
                ulice.Add(new Ulice(casti[0], int.Parse(casti[1])));
                radek = Console.ReadLine();
            }
            Console.WriteLine($"lidí: {Statistika.Soucet(ulice)}");
            Console.WriteLine($"nejvíc: {Statistika.Nejvetsi(ulice)}");
            Console.WriteLine($"nad průměrem: {Statistika.NadPrumerem(ulice)}");

            record Ulice(string Nazev, int Lidi);

            static class Statistika
            {
                public static int Soucet(List<Ulice> ulice)
                {
                    int s = 0;
                    foreach (var u in ulice) s += u.Lidi;
                    return s;
                }

                public static string Nejvetsi(List<Ulice> ulice)
                {
                    string jmeno = "-";
                    int nejvic = -1;
                    foreach (var u in ulice)
                    {
                        if (u.Lidi > nejvic)
                        {
                            nejvic = u.Lidi;
                            jmeno = u.Nazev;
                        }
                    }
                    return jmeno;
                }

                public static int NadPrumerem(List<Ulice> ulice)
                {
                    int soucet = Soucet(ulice);
                    return ulice.Count(u => u.Lidi * ulice.Count > soucet);
                }
            }
        """),
        tests=[io("Dlouhá 40\nKrátká 10\nMlýnská 10\nkonec\n", "lidí: 60\nnejvíc: Dlouhá\nnad průměrem: 1\n"),
               io("A 5\nB 5\nkonec\n", "lidí: 10\nnejvíc: A\nnad průměrem: 0\n"),
               io("konec\n", "lidí: 0\nnejvíc: -\nnad průměrem: 0\n", False),
               io("X 1\nY 2\nZ 2\nkonec\n", "lidí: 5\nnejvíc: Y\nnad průměrem: 2\n", False),
               io("Sama 0\nkonec\n", "lidí: 0\nnejvíc: Sama\nnad průměrem: 0\n", False)],
        max_steps=15000,
        hints=[("Šablona sčítá ulice, ne lidi. A pak chybí dva výsledky.", "The template counts streets, not people. And two results are missing."),
               ("Průměr porovnáš bez dělení: lidí v ulici krát počet ulic proti součtu.", "You can compare with the average without dividing: people in the street times the number of streets against the total.")])

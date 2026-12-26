"""C#: další dvě úlohy k tématům oblastí 7 až 12 (nástěnka a zkoušky)."""
from kit import code, hide, show


def fill(lang):
    def uloha(topic, title, task, starter, solution, tests=None, params=None):
        lang.practice(topic, title, task, code(starter), code(solution), entry="Cviceni", tests=tests, params=params)

    def t(*args):
        return show(list(args), None)

    def h(*args):
        return hide(list(args), None)

    # ---- oblast 7
    uloha("cs_classes", ("Oprav dolévání lampy", "Fix refilling the lamp"),
        ("Lampa má po každém dolití hlídat, kolik má oleje. Metoda Dolij ale mění jen svůj parametr. Oprav ji. Cviceni dolije dvakrát n a vrátí olej.",
         "The lamp should keep track of its oil after every refill. The method Dolij only changes its own parameter. Fix it. Cviceni refills n twice and returns the oil."),
        """
            int Cviceni(int n) {
                var lampa = new Lampa();
                lampa.Dolij(n);
                lampa.Dolij(n);
                return lampa.Olej;
            }

            class Lampa {
                public int Olej { get; private set; } = 1;
                public void Dolij(int davka) {
                    davka += Olej;
                }
            }
        """, """
            int Cviceni(int n) {
                var lampa = new Lampa();
                lampa.Dolij(n);
                lampa.Dolij(n);
                return lampa.Olej;
            }

            class Lampa {
                public int Olej { get; private set; } = 1;
                public void Dolij(int davka) {
                    Olej += davka;
                }
            }
        """)
    uloha("cs_classes", ("Vzácný druh zboží", "The rarer goods"),
        ("Třída Zbozi má základ a metodu Cena(). Potomek Vzacne má Cena() o polovinu větší (celočíselně). Vrať součet ceny obyčejného a vzácného kusu se základem n.",
         "Class Zbozi has a base and a method Cena(). The child class Vzacne has a Cena() half as much again (integer division). Return the price of an ordinary plus a rare item with base n."),
        """
            int Cviceni(int n) {
                Zbozi obycejne = new Zbozi(n);
                Zbozi vzacne = new Vzacne(n);
                return obycejne.Cena() + vzacne.Cena();
            }

            class Zbozi {
                protected int zaklad;
                public Zbozi(int zaklad) { this.zaklad = zaklad; }
                public virtual int Cena() { return zaklad; }
            }

            class Vzacne : Zbozi {
                public Vzacne(int zaklad) : base(zaklad) { }
            }
        """, """
            int Cviceni(int n) {
                Zbozi obycejne = new Zbozi(n);
                Zbozi vzacne = new Vzacne(n);
                return obycejne.Cena() + vzacne.Cena();
            }

            class Zbozi {
                protected int zaklad;
                public Zbozi(int zaklad) { this.zaklad = zaklad; }
                public virtual int Cena() { return zaklad; }
            }

            class Vzacne : Zbozi {
                public Vzacne(int zaklad) : base(zaklad) { }
                public override int Cena() { return base.Cena() + base.Cena() / 2; }
            }
        """)

    uloha("familiar", ("Oprav paměť sovy", "Fix the owl's memory"),
        ("Sova počítá, kolikrát ji kdo zavolal. Paměť je ze začátku prázdná a první zápis spadne. Oprav Zapis, aby chybějící hodnota začala na nule.",
         "The owl counts how often she has been called. Her memory starts empty and the first entry crashes. Fix Zapis so that a missing value starts at zero."),
        """
            int Cviceni(int n) {
                var stav = new Dictionary<string, int>();
                for (int i = 0; i < n; i++) {
                    Zapis(stav);
                }
                return stav.ContainsKey("volani") ? stav["volani"] : 0;
            }

            void Zapis(Dictionary<string, int> s) {
                s["volani"] = s["volani"] + 1;
            }
        """, """
            int Cviceni(int n) {
                var stav = new Dictionary<string, int>();
                for (int i = 0; i < n; i++) {
                    Zapis(stav);
                }
                return stav.ContainsKey("volani") ? stav["volani"] : 0;
            }

            void Zapis(Dictionary<string, int> s) {
                s.TryGetValue("volani", out int dosud);
                s["volani"] = dosud + 1;
            }
        """, tests=[t("{a}"), t("{b}"), h(0)])
    uloha("familiar", ("Nabíjení mezi voláními", "Charging between calls"),
        ("Sova se nabíjí: Update přidá do paměti jeden dílek. Při třetím dílku vystřelí, vrátí true a začne znovu od nuly, jinak vrátí false. Cviceni ji zavolá n-krát a vrátí počet výstřelů.",
         "The owl charges up: Update adds one unit to her memory. On the third unit she fires, returns true and starts again from zero, otherwise returns false. Cviceni calls her n times and returns the number of shots."),
        """
            int Cviceni(int n) {
                var stav = new Dictionary<string, int>();
                int strely = 0;
                for (int i = 0; i < n; i++) {
                    if (Update(stav)) {
                        strely++;
                    }
                }
                return strely;
            }

            bool Update(Dictionary<string, int> stav) {
                return false;
            }
        """, """
            int Cviceni(int n) {
                var stav = new Dictionary<string, int>();
                int strely = 0;
                for (int i = 0; i < n; i++) {
                    if (Update(stav)) {
                        strely++;
                    }
                }
                return strely;
            }

            bool Update(Dictionary<string, int> stav) {
                stav.TryGetValue("dilky", out int dilky);
                dilky++;
                if (dilky == 3) {
                    stav["dilky"] = 0;
                    return true;
                }
                stav["dilky"] = dilky;
                return false;
            }
        """, tests=[t("{b}"), t(3), h(2), h(0)])

    # ---- oblast 8
    uloha("cs_linq", ("Oprav řazení vah", "Fix the sorting of weights"),
        ("Funkce má vrátit váhy od nejtěžší po nejlehčí, ale řadí obráceně. Oprav ji.",
         "The function should return the weights from heaviest to lightest, but it sorts the other way round. Fix it."),
        """
            int[] Cviceni(int[] vahy) {
                return vahy.OrderBy(v => v).ToArray();
            }
        """, """
            int[] Cviceni(int[] vahy) {
                return vahy.OrderByDescending(v => v).ToArray();
            }
        """, tests=[t([3, 10, 2]), t([1, 1, 5]), h([]), h([7, 8, 9])])
    uloha("cs_linq", ("Body nad mezí", "Scores above the bar"),
        ("Dostaneš body hráčů a mez. Vrať dvě čísla: kolik bodů dosáhlo meze a jejich součet. Bez cyklů.",
         "You get players' scores and a bar. Return two numbers: how many scores reach it and their total. No loops."),
        """
            int[] Cviceni(int[] body, int mez) {
                return new int[2];
            }
        """, """
            int[] Cviceni(int[] body, int mez) {
                var dobre = body.Where(x => x >= mez).ToList();
                return new[] { dobre.Count, dobre.Sum() };
            }
        """, tests=[t([60, 40, 90], 50), t([5, 5], "{a}"), h([], 1), h([50], 50)])

    # ---- oblast 9
    uloha("cs_exceptions", ("Oprav chytání chyby", "Fix the catch"),
        ("Funkce má vrátit 100 děleno n a pro dělení nulou -1, ale program pro nulu spadne. Oprav ji.",
         "The function should return 100 divided by n and -1 for division by zero, but the program crashes on zero. Fix it."),
        """
            int Cviceni(int n) {
                try {
                    return 100 / n;
                } catch (FormatException) {
                    return -1;
                }
            }
        """, """
            int Cviceni(int n) {
                try {
                    return 100 / n;
                } catch (DivideByZeroException) {
                    return -1;
                }
            }
        """, tests=[t("{a}"), t("{b}"), h(0)])
    uloha("cs_exceptions", ("Odmítnutý odběr", "A refused withdrawal"),
        ("Napiš Odeber(stav, kolik): vyhodí InvalidOperationException, když je odběr větší než stav. Cviceni sečte, kolik zůstane po každém odběru, a u odmítnutého stav nechá beze změny. Vrací [zůstatek, odmítnuté].",
         "Write Odeber(stav, kolik): it throws InvalidOperationException when the withdrawal is larger than the stock. Cviceni applies the withdrawals in order and leaves the stock alone for a refused one. It returns [left, refused]."),
        """
            int[] Cviceni(int stav, int[] odbery) {
                int odmitnuto = 0;
                foreach (int kolik in odbery) {
                    try {
                        stav = Odeber(stav, kolik);
                    } catch (InvalidOperationException) {
                        odmitnuto++;
                    }
                }
                return new[] { stav, odmitnuto };
            }

            int Odeber(int stav, int kolik) {
                return stav;
            }
        """, """
            int[] Cviceni(int stav, int[] odbery) {
                int odmitnuto = 0;
                foreach (int kolik in odbery) {
                    try {
                        stav = Odeber(stav, kolik);
                    } catch (InvalidOperationException) {
                        odmitnuto++;
                    }
                }
                return new[] { stav, odmitnuto };
            }

            int Odeber(int stav, int kolik) {
                if (kolik > stav) {
                    throw new InvalidOperationException("málo");
                }
                return stav - kolik;
            }
        """, tests=[t(10, [3, 8, 4]), t(5, [5, 1]), h(0, []), h("{b}", [100])])

    # ---- oblast 10
    uloha("cs_console", ("Oprav sčítání řádků", "Fix the adding of lines"),
        ("Program dostal řádky s čísly jako texty. Funkce je má sečíst, ale spojuje je za sebou. Oprav ji. Pro prázdné pole vrať nulu.",
         "The program got lines with numbers as text. The function should add them but glues them together. Fix it. Return zero for an empty array."),
        """
            int Cviceni(string[] radky) {
                string soucet = "";
                foreach (string radek in radky) {
                    soucet += radek;
                }
                return soucet.Length == 0 ? 0 : int.Parse(soucet);
            }
        """, """
            int Cviceni(string[] radky) {
                int soucet = 0;
                foreach (string radek in radky) {
                    soucet += int.Parse(radek);
                }
                return soucet;
            }
        """, tests=[t(["2", "3"]), t(["10"]), h([]), h(["0", "5", "7"])])
    uloha("cs_console", ("Řádek o zásobě", "A stock line"),
        ("Každý řádek má tvar „název kusy“ (název bez mezer, kusy celé číslo). Vrať název, kterého je nejvíc, při shodě první. Pro prázdné pole vrať „nic“.",
         "Each line looks like “name pieces” (a name without spaces, a whole number). Return the name with the most pieces, the first one on a tie. For an empty array return “nic” (nothing)."),
        """
            string Cviceni(string[] radky) {
                return "nic";
            }
        """, """
            string Cviceni(string[] radky) {
                string nejvic = "nic";
                int kusu = -1;
                foreach (string radek in radky) {
                    string[] casti = radek.Split(' ');
                    int pocet = int.Parse(casti[1]);
                    if (pocet > kusu) {
                        nejvic = casti[0];
                        kusu = pocet;
                    }
                }
                return nejvic;
            }
        """, tests=[t(["sul 3", "med 12", "caj 5"]), t(["lano 1"]), h([]), h(["a 9", "b 10"]), h(["x 0", "y 0"])])

    # ---- oblast 11
    uloha("cs_records", ("Oprav porovnání pečetí", "Fix comparing seals"),
        ("Dvě pečeti jsou stejné, když mají stejnou barvu i číslo. Funkce porovná jen číslo. Oprav ji. Vrací true nebo false.",
         "Two seals are equal when both colour and number match. The function compares the number only. Fix it. It returns true or false."),
        """
            bool Cviceni(int prvni, int druhy) {
                var x = new Pecet("rudá", prvni);
                var y = new Pecet(druhy > 5 ? "modrá" : "rudá", prvni);
                return x.Cislo == y.Cislo;
            }

            record Pecet(string Barva, int Cislo);
        """, """
            bool Cviceni(int prvni, int druhy) {
                var x = new Pecet("rudá", prvni);
                var y = new Pecet(druhy > 5 ? "modrá" : "rudá", prvni);
                return x == y;
            }

            record Pecet(string Barva, int Cislo);
        """, tests=[t("{a}", 3), t("{a}", 8), h(1, 5), h(1, 6)])
    uloha("cs_records", ("Nejdražší doklad", "The most expensive receipt"),
        ("Ceny dokladů dostaneš v poli, číslo dokladu je jeho pořadí od 1. Udělej z nich záznamy Doklad(Cislo, Cena) a vrať dvě čísla: číslo a cenu nejdražšího, při shodě toho dřívějšího. Pro prázdné pole vrať [0, 0].",
         "You get receipt prices in an array; a receipt's number is its position from 1. Make records Doklad(Cislo, Cena) from them and return two numbers: the number and price of the most expensive one, the earlier on a tie. For an empty array return [0, 0]."),
        """
            int[] Cviceni(int[] ceny) {
                return new int[2];
            }

            record Doklad(int Cislo, int Cena);
        """, """
            int[] Cviceni(int[] ceny) {
                var nej = new Doklad(0, 0);
                for (int i = 0; i < ceny.Length; i++) {
                    var doklad = new Doklad(i + 1, ceny[i]);
                    if (i == 0 || doklad.Cena > nej.Cena) {
                        nej = doklad;
                    }
                }
                return new[] { nej.Cislo, nej.Cena };
            }

            record Doklad(int Cislo, int Cena);
        """, tests=[t([3, 9, 4]), t([5, 5]), h([]), h([-2, -8])])

    # ---- oblast 12
    uloha("cs_dictionary", ("Oprav počítání hlasů", "Fix the vote counting"),
        ("Funkce má spočítat hlasy pro jména a vrátit počet pro „eva“, ale první hlas spadne na chybějícím klíči. Oprav ji. Pro jméno bez hlasů vrať nulu.",
         "The function should count votes per name and return the count for “eva”, but the first vote crashes on a missing key. Fix it. Return zero for a name without votes."),
        """
            int Cviceni(string[] hlasy) {
                var pocty = new Dictionary<string, int>();
                foreach (string jmeno in hlasy) {
                    pocty[jmeno] += 1;
                }
                return pocty.ContainsKey("eva") ? pocty["eva"] : 0;
            }
        """, """
            int Cviceni(string[] hlasy) {
                var pocty = new Dictionary<string, int>();
                foreach (string jmeno in hlasy) {
                    pocty.TryGetValue(jmeno, out int dosud);
                    pocty[jmeno] = dosud + 1;
                }
                return pocty.ContainsKey("eva") ? pocty["eva"] : 0;
            }
        """, tests=[t(["eva", "ota", "eva"]), t(["ota"]), h([]), h(["eva"])])
    uloha("cs_dictionary", ("Společné znaky", "Shared marks"),
        ("Dostaneš dvě pole značek. Vrať značky, které jsou v obou, každou jen jednou, v pořadí prvního pole. Použij HashSet.",
         "You get two arrays of marks. Return the marks found in both, each once, in the order of the first array. Use a HashSet."),
        """
            string[] Cviceni(string[] prvni, string[] druhy) {
                return new string[0];
            }
        """, """
            string[] Cviceni(string[] prvni, string[] druhy) {
                var vDruhem = new HashSet<string>(druhy);
                var uzMame = new HashSet<string>();
                var spolecne = new List<string>();
                foreach (string znacka in prvni) {
                    if (vDruhem.Contains(znacka) && uzMame.Add(znacka)) {
                        spolecne.Add(znacka);
                    }
                }
                return spolecne.ToArray();
            }
        """, tests=[t(["a", "b", "c"], ["c", "a"]), t(["x"], ["y"]), h([], ["a"]), h(["a", "a", "b"], ["a", "b"])])

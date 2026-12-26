"""C#: další dvě úlohy k tématům oblastí 1 až 6 (nástěnka a zkoušky).

U každého tématu je jedna oprava chyby a jedna nová funkce v jiné situaci, než má ukázka. Nástěnka bere samostatný
textový vstup jako číslo, proto texty chodí jen v polích.
"""
from kit import code, hide, show


def fill(lang):
    def uloha(topic, title, task, starter, solution, tests=None, params=None):
        lang.practice(topic, title, task, code(starter), code(solution), entry="Cviceni", tests=tests, params=params)

    def t(*args):
        return show(list(args), None)

    def h(*args):
        return hide(list(args), None)

    # ---- oblast 1
    uloha("variables", ("Oprav pokladničku", "Fix the till"),
        ("V pokladně je 20 mincí. Kupec zaplatí n mincí a pak si vezme zpátky 3. Funkce má vrátit, kolik mincí v pokladně zůstane, ale vrací starý stav. Oprav ji.",
         "The till holds 20 coins. A merchant pays n coins and then takes 3 back. The function should return how many coins the till holds, but it returns the old amount. Fix it."),
        """
            int Cviceni(int n) {
                int pokladna = 20;
                int po = pokladna + n;
                po = po - 3;
                return pokladna;
            }
        """, """
            int Cviceni(int n) {
                int pokladna = 20;
                int po = pokladna + n;
                po = po - 3;
                return po;
            }
        """)
    uloha("variables", ("Balík s poplatkem", "A parcel with a fee"),
        ("Balík stojí počet kusů krát cena za kus a posel si připlácí 2 mince. Vrať celkovou částku. První číslo je počet kusů, druhé cena za kus.",
         "A parcel costs the number of pieces times the price per piece, and the courier charges 2 more coins. Return the total. The first number is the piece count, the second the price per piece."),
        """
            int Cviceni(int kusy, int cena) {
                return 0;
            }
        """, """
            int Cviceni(int kusy, int cena) {
                int balik = kusy * cena;
                int celkem = balik + 2;
                return celkem;
            }
        """, tests=[t("{a}", "{b}"), t(4, 5), h(0, 9), h("{b}", "{a}")])

    uloha("integer_division", ("Oprav podíl na hlavu", "Fix the share per head"),
        ("Družina si dělí kořist a chce znát i zlomky mincí. Funkce je ale odřízne. Oprav ji. První číslo je kořist, druhé počet členů.",
         "The party splits the loot and wants the fractions of coins too. The function cuts them off. Fix it. The first number is the loot, the second the number of members."),
        """
            double Cviceni(int koristi, int clenu) {
                double podil = koristi / clenu;
                return podil;
            }
        """, """
            double Cviceni(int koristi, int clenu) {
                double podil = (double)koristi / clenu;
                return podil;
            }
        """, tests=[t(7, 2), t("{b}", "{a}"), h(9, 4), h(0, 3)])
    uloha("integer_division", ("Celé bedny z vozu", "Whole crates from the cart"),
        ("Na vozu je n jablek a 4 jablka navíc spadlá z vršku. Do bedny se jich vejde 8. Vrať, kolik beden bude úplně plných.",
         "A cart carries n apples plus 4 that fell off the top. A crate holds 8. Return how many crates will be completely full."),
        """
            int Cviceni(int n) {
                return 0;
            }
        """, """
            int Cviceni(int n) {
                return (n + 4) / 8;
            }
        """, tests=[t("{b}"), t(12), h(3), h(20)])

    uloha("modulo", ("Oprav zbytek na poličce", "Fix the leftover shelf"),
        ("Jablka se dávají po 7 do košů. Funkce má vrátit, kolik jablek zůstane mimo koše, ale vrací počet košů. Oprav ji.",
         "Apples go into baskets of 7. The function should return how many apples are left out of the baskets, but it returns the number of baskets. Fix it."),
        """
            int Cviceni(int jablka) {
                return jablka / 7;
            }
        """, """
            int Cviceni(int jablka) {
                return jablka % 7;
            }
        """, tests=[t(10), t("{b}"), h(14), h(6)])
    uloha("modulo", ("Hodiny na ciferníku", "Hours on the dial"),
        ("Ciferník má 12 dílků očíslovaných od 0 do 11. Ručička stojí na dílku start a posune se o n dílků dopředu. Vrať, na kterém dílku skončí.",
         "A dial has 12 marks numbered 0 to 11. The hand stands on mark start and moves n marks forward. Return the mark where it ends."),
        """
            int Cviceni(int start, int n) {
                return 0;
            }
        """, """
            int Cviceni(int start, int n) {
                return (start + n) % 12;
            }
        """, tests=[t(10, "{a}"), t(0, "{b}"), h(11, 1), h(5, 24)])

    uloha("cs_interpolation", ("Oprav cenovku", "Fix the price tag"),
        ("Cenovka má znít například „3 ks za 12“. Funkce ale píše jména v závorkách místo hodnot. Oprav ji. Cena za kus je 4 mince.",
         "The price tag should read like “3 ks za 12”. The function shows names in braces instead of values. Fix it. One piece costs 4 coins."),
        """
            string Cviceni(int kusy) {
                int cena = kusy * 4;
                return "{kusy} ks za {cena}";
            }
        """, """
            string Cviceni(int kusy) {
                int cena = kusy * 4;
                return $"{kusy} ks za {cena}";
            }
        """, tests=[t("{a}"), t(10), h(0), h(1)])
    uloha("cs_interpolation", ("Vizitka bedny", "A crate label"),
        ("Na bednu patří štítek ve tvaru „Bedna 7: 2 řady, zbývá 1“, kde první číslo je počet kusů n, řady mají po 3 kusech a zbytek je, co se do řad nevešlo.",
         "A crate needs a label shaped like “Bedna 7: 2 řady, zbývá 1” (crate, rows, left), where the first number is the piece count n, a row holds 3 and the rest is what did not fit."),
        """
            string Cviceni(int n) {
                return "";
            }
        """, """
            string Cviceni(int n) {
                return $"Bedna {n}: {n / 3} řady, zbývá {n % 3}";
            }
        """, tests=[t("{b}"), t(7), h(0), h(3)])

    # ---- oblast 2
    uloha("conditions", ("Oprav strážní mez", "Fix the guard's limit"),
        ("Do brány smí jen poutník s nejméně 10 mincemi. Funkce vrací 1 pro vstup a 0 pro odmítnutí, ale toho s přesně deseti mincemi pouští špatně. Oprav ji.",
         "Only a traveller with at least 10 coins may enter. The function returns 1 for entry and 0 for refusal, but it treats exactly ten coins wrongly. Fix it."),
        """
            int Cviceni(int mince) {
                if (mince > 10) {
                    return 1;
                }
                return 0;
            }
        """, """
            int Cviceni(int mince) {
                if (mince >= 10) {
                    return 1;
                }
                return 0;
            }
        """, tests=[t(10), t("{b}"), h(9), h(11)])
    uloha("conditions", ("Cena podle váhy", "Price by weight"),
        ("Posel účtuje podle váhy: do 5 kg včetně stojí 3 mince, do 15 kg včetně 7 mincí a těžší zásilka 12 mincí. Vrať cenu.",
         "The courier charges by weight: up to 5 kg inclusive costs 3 coins, up to 15 kg inclusive 7 coins and anything heavier 12 coins. Return the price."),
        """
            int Cviceni(int kg) {
                return 0;
            }
        """, """
            int Cviceni(int kg) {
                if (kg <= 5) {
                    return 3;
                }
                if (kg <= 15) {
                    return 7;
                }
                return 12;
            }
        """, tests=[t("{b}"), t(5), t(15), h(16), h(6)])

    uloha("short_circuit", ("Oprav klíč i mince", "Fix the key and coins"),
        ("Truhlu otevře jen ten, kdo má klíč i aspoň 5 mincí. Funkci ale stačí jedno z toho. Oprav ji.",
         "Only someone with a key and at least 5 coins can open the chest. For the function, either one is enough. Fix it."),
        """
            bool Cviceni(bool klic, int mince) {
                return klic || mince >= 5;
            }
        """, """
            bool Cviceni(bool klic, int mince) {
                return klic && mince >= 5;
            }
        """, tests=[t(True, "{b}"), t(False, 20), h(True, 4), h(True, 5)])
    uloha("short_circuit", ("Bezpečné dělení do řad", "Safe division into rows"),
        ("Vrať true, když se kusy dají rozdělit do řad po rady beze zbytku a řady nejsou prázdné. Pro rady rovné nule vrať false a nesmíš dělit nulou.",
         "Return true if the pieces split into rows of size rady with nothing left over and the rows are not empty. When rady is zero return false without dividing by zero."),
        """
            bool Cviceni(int kusy, int rady) {
                return false;
            }
        """, """
            bool Cviceni(int kusy, int rady) {
                return rady != 0 && kusy % rady == 0 && kusy > 0;
            }
        """, tests=[t(12, 3), t("{b}", "{a}"), h(5, 0), h(0, 4), h(7, 7)])

    uloha("cs_switch", ("Oprav přehozené pásmo", "Fix the swapped band"),
        ("Zámek podle čísla klíče vrací komnatu: 1 je sklad (4), 2 věž (9), jinak sklep (1). Dvě větve jsou prohozené. Oprav je.",
         "A lock returns a room by key number: 1 is the store (4), 2 the tower (9), otherwise the cellar (1). Two arms are swapped. Fix them."),
        """
            int Cviceni(int klic) {
                return klic switch { 1 => 9, 2 => 4, _ => 1 };
            }
        """, """
            int Cviceni(int klic) {
                return klic switch { 1 => 4, 2 => 9, _ => 1 };
            }
        """, tests=[t(1), t(2), h(3), h("{b}")])
    uloha("cs_switch", ("Název dne směny", "The shift name"),
        ("Podle čísla směny vrať její jméno: 1 „ranní“, 2 „odpolední“, 3 „noční“, cokoli jiného „volno“. Použij výraz switch.",
         "Return the shift name by number: 1 “ranní” (morning), 2 “odpolední” (afternoon), 3 “noční” (night), anything else “volno” (off). Use a switch expression."),
        """
            string Cviceni(int smena) {
                return "";
            }
        """, """
            string Cviceni(int smena) {
                return smena switch { 1 => "ranní", 2 => "odpolední", 3 => "noční", _ => "volno" };
            }
        """, tests=[t(1), t(3), h(2), h(0), h("{b}")])

    # ---- oblast 3
    uloha("loops", ("Oprav sčítání beden", "Fix the crate count"),
        ("Sklad sčítá bedny čísla 1 až n, každá váží tolik kilogramů, kolik má číslo. Funkce vynechá poslední. Oprav ji. Pro nulu vyjde nula.",
         "The warehouse adds up crates numbered 1 to n, each weighing as many kilograms as its number. The function misses the last one. Fix it. Zero crates weigh zero."),
        """
            int Cviceni(int n) {
                int vaha = 0;
                for (int i = 1; i < n; i++) {
                    vaha += i;
                }
                return vaha;
            }
        """, """
            int Cviceni(int n) {
                int vaha = 0;
                for (int i = 1; i <= n; i++) {
                    vaha += i;
                }
                return vaha;
            }
        """)
    uloha("loops", ("Kolikrát půlit", "How many halvings"),
        ("Lano se půlí, dokud není kratší než 2 metry. Vrať, kolikrát se muselo půlit. Zbytek metru se zahazuje.",
         "A rope is halved until it is shorter than 2 metres. Return how many halvings were needed. The leftover part of a metre is discarded."),
        """
            int Cviceni(int delka) {
                return 0;
            }
        """, """
            int Cviceni(int delka) {
                int pocet = 0;
                while (delka >= 2) {
                    delka /= 2;
                    pocet++;
                }
                return pocet;
            }
        """, tests=[t("{b}"), t(16), h(1), h(2)])

    # ---- oblast 4
    uloha("functions", ("Oprav předání zpět", "Fix the value coming back"),
        ("Metoda Prida má zvětšit počitadlo o n, ale změna se ven nedostane. Oprav ji tak, aby se počitadlo předalo odkazem. cviceni zavolá Prida dvakrát.",
         "The method Prida should raise the counter by n, but the change does not come out. Fix it so the counter is passed by reference. cviceni calls Prida twice."),
        """
            int Cviceni(int n) {
                int pocitadlo = 1;
                Prida(pocitadlo, n);
                Prida(pocitadlo, n);
                return pocitadlo;
            }

            void Prida(int cil, int o) {
                cil += o;
            }
        """, """
            int Cviceni(int n) {
                int pocitadlo = 1;
                Prida(ref pocitadlo, n);
                Prida(ref pocitadlo, n);
                return pocitadlo;
            }

            void Prida(ref int cil, int o) {
                cil += o;
            }
        """)
    uloha("functions", ("Sleva s výchozí hodnotou", "A discount with a default"),
        ("Napiš metodu Cena(zaklad, sleva), kde sleva je ve výchozím stavu 2 a cena nikdy neklesne pod nulu. Cviceni vrátí součet ceny bez uvedené slevy a ceny se slevou d.",
         "Write Cena(zaklad, sleva), where sleva defaults to 2 and the price never drops below zero. Cviceni returns the price with no discount given plus the price with discount d."),
        """
            int Cviceni(int n, int d) {
                return Cena(n) + Cena(n, d);
            }

            int Cena(int zaklad, int sleva = 2) {
                return 0;
            }
        """, """
            int Cviceni(int n, int d) {
                return Cena(n) + Cena(n, d);
            }

            int Cena(int zaklad, int sleva = 2) {
                return zaklad > sleva ? zaklad - sleva : 0;
            }
        """, tests=[t("{b}", "{a}"), t(10, 3), h(1, 5), h(2, 0)])

    uloha("recursion", ("Oprav odpočet", "Fix the countdown"),
        ("Metoda má rekurzí sečíst schody n až 1, ale běží donekonečna. Doplň správný konec. Pro nulu vyjde nula.",
         "The method should use recursion to add the steps n down to 1, but it runs forever. Add the correct stopping case. Zero gives zero."),
        """
            int Cviceni(int n) {
                if (n == 1) {
                    return 1;
                }
                return n + Cviceni(n - 2);
            }
        """, """
            int Cviceni(int n) {
                if (n <= 0) {
                    return 0;
                }
                return n + Cviceni(n - 1);
            }
        """, tests=[t("{b}"), t("{a}"), h(0), h(1)])
    uloha("recursion", ("Číslice pozpátku", "Digits backwards"),
        ("Rekurzí otoč číslice nezáporného čísla: z 1230 bude 321 (úvodní nuly zmizí). Pro nulu vrať nulu.",
         "Use recursion to reverse the digits of a nonnegative number: 1230 becomes 321 (leading zeroes vanish). Return zero for zero."),
        """
            int Cviceni(int n) {
                return Otoc(n, 0);
            }

            int Otoc(int n, int zatim) {
                return 0;
            }
        """, """
            int Cviceni(int n) {
                return Otoc(n, 0);
            }

            int Otoc(int n, int zatim) {
                if (n == 0) {
                    return zatim;
                }
                return Otoc(n / 10, zatim * 10 + n % 10);
            }
        """, tests=[t(1230), t("{b}"), h(0), h(907)])

    # ---- oblast 5
    uloha("arrays", ("Oprav poslední kus", "Fix the last item"),
        ("Funkce má vrátit poslední prvek pole, ale spadne na indexu. Pro prázdné pole vrať -1.",
         "The function should return the last item of the array, but it crashes on the index. For an empty array return -1."),
        """
            int Cviceni(int[] vahy) {
                if (vahy.Length == 0) {
                    return -1;
                }
                return vahy[vahy.Length];
            }
        """, """
            int Cviceni(int[] vahy) {
                if (vahy.Length == 0) {
                    return -1;
                }
                return vahy[vahy.Length - 1];
            }
        """, tests=[t([4, 9, 2]), t([7]), h([]), h([1, 8])])
    uloha("arrays", ("Jen dost těžké", "Only the heavy ones"),
        ("Vrať nové pole s vahami, které jsou aspoň tak velké jako mez. Pořadí zůstane. Když žádná nevyhoví, vrať prázdné pole.",
         "Return a new array with the weights at least as big as the limit. Keep their order. If none pass, return an empty array."),
        """
            int[] Cviceni(int[] vahy, int mez) {
                return new int[0];
            }
        """, """
            int[] Cviceni(int[] vahy, int mez) {
                var vybrane = new List<int>();
                foreach (int vaha in vahy) {
                    if (vaha >= mez) {
                        vybrane.Add(vaha);
                    }
                }
                return vybrane.ToArray();
            }
        """, tests=[t([4, 9, 2, 7], 7), t([1, 2], "{a}"), h([], 3), h([5, 5], 5)])

    uloha("string", ("Oprav velké písmeno", "Fix the capital letter"),
        ("Funkce má vrátit slova s velkým prvním písmenem, ale první písmeno se nemění. Oprav ji. Slova nejsou prázdná.",
         "The function should return the words with a capital first letter, but the first letter stays as it was. Fix it. No word is empty."),
        """
            string[] Cviceni(string[] slova) {
                var vysledek = new List<string>();
                foreach (string slovo in slova) {
                    slovo.Substring(0, 1).ToUpper();
                    vysledek.Add(slovo);
                }
                return vysledek.ToArray();
            }
        """, """
            string[] Cviceni(string[] slova) {
                var vysledek = new List<string>();
                foreach (string slovo in slova) {
                    vysledek.Add(slovo.Substring(0, 1).ToUpper() + slovo.Substring(1));
                }
                return vysledek.ToArray();
            }
        """, tests=[t(["runa", "led"]), t(["oheň"]), h([]), h(["a", "Bob"])])
    uloha("string", ("Iniciály družiny", "The party's initials"),
        ("Z pole jmen udělej text z jejich prvních písmen, velkých a zakončených tečkou: „eva“ a „ota“ dají „E.O.“. Prázdné jméno vynech, pro prázdné pole vrať prázdný text.",
         "Turn an array of names into their first letters, capitalised and each followed by a dot: “eva” and “ota” give “E.O.”. Skip empty names; an empty array gives an empty text."),
        """
            string Cviceni(string[] jmena) {
                return "";
            }
        """, """
            string Cviceni(string[] jmena) {
                string zkratka = "";
                foreach (string jmeno in jmena) {
                    if (jmeno.Length > 0) {
                        zkratka += jmeno.Substring(0, 1).ToUpper() + ".";
                    }
                }
                return zkratka;
            }
        """, tests=[t(["eva", "ota"]), t(["Jan"]), h([]), h(["", "bo", ""])])

    # ---- oblast 6
    uloha("cs_nullable", ("Oprav výchozí výdrž", "Fix the default health"),
        ("Výdrž golema nemusí být zapsaná (null). Chybějící výdrž znamená 10, ale zapsaná nula je platná. Funkce ji přepíše na 10. Oprav ji.",
         "A golem's health may be missing (null). A missing value means 10, but a recorded zero is valid. The function turns it into 10. Fix it."),
        """
            int Cviceni(int? vydrz) {
                if (vydrz > 0) {
                    return vydrz.Value;
                }
                return 10;
            }
        """, """
            int Cviceni(int? vydrz) {
                return vydrz ?? 10;
            }
        """, tests=[t(0), t(7), h(None), h(1)])
    uloha("cs_nullable", ("První platné jméno", "The first present name"),
        ("Kniha přívozu má pole jmen, některá chybějí (null). Vrať první zapsané jméno, nebo „neznámý“, když žádné není.",
         "The ferry book has an array of names and some are missing (null). Return the first name that is present, or “neznámý” (unknown) when there is none."),
        """
            string Cviceni(string[] jmena) {
                return "";
            }
        """, """
            string Cviceni(string[] jmena) {
                string nalez = null;
                foreach (string jmeno in jmena) {
                    nalez ??= jmeno;
                }
                return nalez ?? "neznámý";
            }
        """, tests=[t([None, "Vit", "Ota"]), t(["Eva"]), h([]), h([None, None])])

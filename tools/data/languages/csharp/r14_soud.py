"""Soud výjimek: očekávaný nezdar a úklid."""
from kit import code, hide, rule, show


LEDGER = code("""
    class Pecet : IDisposable {
        public int Zavreno;
        public void Dispose() { Zavreno++; }
    }
""")


def fill(lang):
    lang.demo("r14_q01", "bailiff", ("Pečeť na vypůjčené knize", "A seal on the borrowed book"),
        ("Soudní sluha musí vypůjčenou knihu zapečetit. Blok using po sobě uklidí sám: na konci zavolá metodu Dispose, a ta tady přidá pečeť. Sleduj počítadlo pečetí.",
         "The bailiff must seal the borrowed book. A using block cleans up after itself: at its end it calls the Dispose method, which adds a seal here. Watch the seal counter."),
        code("""
            var stav = new Pecet();
            using (var vypujcena = stav) {
            }
            Console.WriteLine(stav.Zavreno);
        """) + LEDGER, hints=[("Při opuštění bloku se zavolá Dispose.", "Leaving the block calls Dispose.")])

    source = code("""
        int Zapis(string radek) {
            try {
                return int.Parse(radek);
            } catch (DivideByZeroException) {
                return -1;
            }
        }
    """)
    lang.fix("r14_q02", "recorder", ("Číslo, které není číslo", "The number that isn't"),
        ("Zapisovatel čte částku, která není nikdy záporná. Vrať přečtené číslo, pro prázdný nebo nečíselný text vrať -1. Teď ale na takovém textu program spadne. Čísla se vejdou do int.",
         "The recorder reads an amount that is never negative. Return the number, or -1 for empty or nonnumeric text. Right now such a text crashes the program. Numbers fit in an int."),
        "Zapis", source, source.replace("DivideByZeroException", "FormatException"),
        [show(["5"], 5), show(["čtyři"], -1), hide([""], -1), hide(["0"], 0)],
        hints=[("Jakou výjimku int.Parse na nečíselném textu vyhodí?", "Which exception does int.Parse throw on a nonnumeric text?"),
               ("Druh v catch musí odpovídat vyhozené chybě, jinak ji catch nechytí.", "The type in catch must match the exception thrown, otherwise catch lets it through.")])

    lang.write("r14_q03", "advocate", ("Odvolání u okénka", "An appeal at the hatch"),
        ("Platné číslo spisu je jen kladné. Doplň metodu TrySpis ve stylu metod Try: pro platné číslo vrátí true a uloží ho do výstupního parametru, jinak vrátí false a uloží nulu. Hotová metoda Ohlas pak vrací platné číslo, nebo -1.",
         "Only a positive case number is valid. Complete TrySpis in the style of Try methods: for a valid number return true and save it to the out parameter, otherwise return false and assign zero. The supplied Ohlas method then returns the valid number or -1."),
        "Ohlas", code("""
            int Ohlas(int cislo) {
                return TrySpis(cislo, out int platne) ? platne : -1;
            }

            bool TrySpis(int cislo, out int platne) {
                platne = 0;
                return false;
            }
        """), code("""
            int Ohlas(int cislo) {
                return TrySpis(cislo, out int platne) ? platne : -1;
            }

            bool TrySpis(int cislo, out int platne) {
                platne = cislo > 0 ? cislo : 0;
                return cislo > 0;
            }
        """), [show([11], 11), show([-8], -1), hide([0], -1), hide([1], 1)],
        hints=[("Před každým návratem musí mít výstupní parametr hodnotu.", "The out parameter needs a value on every return path."),
               ("Návratová hodnota říká jen ano, nebo ne. Samotné číslo putuje ven přes out.", "The return value only says yes or no. The number itself travels out through out.")])

    source = code("""
        int Uklid(int predchozi, bool vadny) {
            var kniha = new Kniha { Uklidy = predchozi };
            try {
                if (vadny) throw new InvalidOperationException("vadny");
                kniha.Uklidy++;
            } catch (InvalidOperationException) {
            }
            return kniha.Uklidy;
        }
        class Kniha { public int Uklidy; }
    """)
    lang.modify("r14_q04", "judge", ("Kniha se musí zavřít", "The book must close"),
        ("Soud vede u knihy počet úklidů. Když jde všechno hladce, kód knihu uklidí ručně, ale vadný případ skončí výjimkou a kniha zůstane ležet. Nauč knihu uklidit se sama: třída Kniha ať splní IDisposable, v Dispose přičte úklid a půjčka ať je v using. V obou případech se má uklidit právě jednou. Funkce vrací dosavadní počet i s tím novým.",
         "The court counts how many times a book was put away. When everything goes smoothly the code puts it away by hand, but an invalid case ends in an exception and the book is left lying. Teach the book to put itself away: let the class Kniha implement IDisposable, add the cleanup in Dispose and borrow it inside using. In both cases it must be put away exactly once. The function returns the previous count with the new one included."),
        "Uklid", source, code("""
            int Uklid(int predchozi, bool vadny) {
                var kniha = new Kniha { Uklidy = predchozi };
                try {
                    using (var otevrena = kniha) {
                        if (vadny) throw new InvalidOperationException("vadny");
                    }
                } catch (InvalidOperationException) {
                }
                return kniha.Uklidy;
            }
            class Kniha : IDisposable {
                public int Uklidy;
                public void Dispose() { Uklidy++; }
            }
        """), [show([0, True], 1), show([4, False], 5), hide([7, True], 8, "odmítnutý případ")],
        uses=[rule(r"\busing\s*(\(|[\w<>]+\s+\w+\s*=)", "Knihu si vypůjč v using.", "Borrow the book inside using."),
              rule(r"\bIDisposable\b", "Třída Kniha má splnit IDisposable.", "The class Kniha should implement IDisposable.")],
        hints=[("IDisposable chce jedinou metodu: public void Dispose().", "IDisposable asks for a single method: public void Dispose()."),
               ("using zavolá Dispose i při výjimce, takže ruční úklid už nepatří nikam.", "using calls Dispose even on an exception, so the manual cleanup has no place left.")])

    lang.write("r14_q05", "recorder", ("Soupis dlužných poplatků", "A list of fees owed"),
        ("Zapisovatel sčítá dlužné poplatky. Započítej jen čísla od nuly výš. Záporná čísla, prázdné řádky a text, který číslo není, vynech. Čísla i jejich součet se vejdou do int a prázdný soupis dá nulu.",
         "The recorder is adding up the fees owed. Count only numbers from zero up. Skip negative numbers, blank lines and text that is not a number. Numbers and their total fit in an int and an empty register gives zero."),
        "Poplatky", "int Poplatky(string[] radky) {\n    return 0;\n}", code("""
            int Poplatky(string[] radky) {
                int soucet = 0;
                foreach (string radek in radky) {
                    try {
                        int castka = int.Parse(radek);
                        if (castka >= 0) soucet += castka;
                    } catch (FormatException) {
                    }
                }
                return soucet;
            }
        """), [show([["2", "", "7"]], 9), show([["-4", "med", "6"]], 6), hide([[]], 0), hide([["0", "-1", ""]], 0)],
        hints=[("Chyba v jednom řádku nemá přerušit čtení ostatních.", "A bad line must not stop the rest from being read."),
               ("Blok try patří dovnitř cyklu, okolo čtení jediného řádku.", "The try block goes inside the loop, around the reading of a single line.")])

    lang.write("r14_boss", "judge", ("Rozsudek pro ztracené listiny", "A verdict for missing documents"),
        ("V soudní knize smějí být jen částky od nuly výš. Pro každý řádek založ novou Pecet a drž ji v bloku using. Řádek je vadný, když je záporný nebo ho int.Parse nepřečte. Vrať pole tří čísel: součet platných částek, počet vadných řádků a počet úklidů. Čísla i součet se vejdou do int.",
         "The court register may hold only amounts from zero up. Make a new Pecet for each line and keep it in a using block. A line is invalid when negative or unreadable by int.Parse. Return an array of three numbers: the total of valid amounts, the number of invalid lines and the cleanup count. Numbers and the total fit in an int."),
        "Soud", code("""
            int[] Soud(string[] radky) {
                return new int[3];
            }
        """) + LEDGER, code("""
            int[] Soud(string[] radky) {
                int soucet = 0;
                int chyby = 0;
                int uklidy = 0;
                foreach (string radek in radky) {
                    var stav = new Pecet();
                    try {
                        using (var listina = stav) {
                            int castka = int.Parse(radek);
                            if (castka < 0) chyby++;
                            else soucet += castka;
                        }
                    } catch (FormatException) {
                        chyby++;
                    }
                    uklidy += stav.Zavreno;
                }
                return new[] { soucet, chyby, uklidy };
            }
        """) + LEDGER, [show([["5", "x", "4", "-2"]], [9, 2, 4]),
                        show([["", "0"]], [0, 1, 2]), hide([[]], [0, 0, 0]),
                        hide([["-1", "x"]], [0, 2, 2]), hide([["11"]], [11, 0, 1])],
        hints=[("Řádek může být vadný dvěma způsoby, ale Pecet se musí zavřít u každého.",
                "A line can be bad in two ways, but its Pecet must close every time."),
               ("Rozsah using dej dovnitř zpracování jediného řádku.", "Scope using to the processing of a single line.")])

    def field(desc, entry, source, broken, good, tests):
        solution = code(source)
        lang.field(14, desc, entry, solution.replace(good, broken, 1), solution, tests)

    field(("Vrať přečtené číslo, pro text ve špatném tvaru vrať -1.",
           "Return the parsed number, or -1 for a badly formatted text."), "Cislo", """
        int Cislo(string radek) {
            try { return int.Parse(radek); }
            catch (FormatException) { return -1; }
        }
    """, "catch (OverflowException)", "catch (FormatException)", [show(["9"], 9), show(["x"], -1), hide([""], -1)])
    field(("Vrať, kolik je 20 děleno n. Pro n rovné nule vrať -1.",
           "Return 20 divided by n. When n is zero, return -1."), "Podil", """
        int Podil(int n) {
            try { return 20 / n; }
            catch (DivideByZeroException) { return -1; }
        }
    """, "return 0;", "return -1;", [show([5], 4), show([0], -1), hide([21], 0)])
    field(("U záporného čísla zastav zpracování výjimkou a vrať 0, jinak vrať číslo samo.",
           "For a negative number stop processing with an exception and return 0, otherwise return the number itself."), "Mira", """
        int Mira(int n) {
            try { if (n < 0) throw new ArgumentOutOfRangeException("n"); }
            catch (ArgumentOutOfRangeException) { return 0; }
            return n;
        }
    """, "n > 0", "n < 0", [show([-4], 0), show([8], 8), hide([0], 0)])
    field(("Převzetí projde jen aspoň s jedním kusem. Vrať true, když projde, jinak false.",
           "A delivery is accepted only with at least one piece. Return true when it is, otherwise false."), "Zkus", """
        bool Zkus(int n) {
            try { if (n <= 0) throw new InvalidOperationException("prazdno"); }
            catch (InvalidOperationException) { return false; }
            return true;
        }
    """, "n < 0", "n <= 0", [show([0], False), show([1], True), hide([-1], False)])
    field(("Dispose má při odchodu z bloku using přičíst jedničku. Vrať výsledný počet.",
           "Dispose should add one when the using block ends. Return the resulting count."), "Uklid", """
        int Uklid(int n) {
            var pocet = new Pocitadlo { N = n };
            using (var zdroj = pocet) { }
            return pocet.N;
        }
        class Pocitadlo : IDisposable { public int N; public void Dispose() { N++; } }
    """, "N--;", "N++;", [show([2], 3), show([9], 10), hide([0], 1)])


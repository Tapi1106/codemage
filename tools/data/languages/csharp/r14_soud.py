"""Soud výjimek: očekávaný nezdar a úklid."""
from kit import code, hide, show


LEDGER = code("""
    class Pecet : IDisposable {
        public int Zavreno;
        public void Dispose() { Zavreno++; }
    }
""")


def fill(lang):
    lang.demo("r14_q01", "bailiff", ("Pečeť na vypůjčené knize", "A seal on the borrowed book"),
        ("Při odchodu z bloku using musí soudní sluha knihu zapečetit. Sleduj počitadlo pečetí.",
         "The bailiff must seal the borrowed book when leaving the using block. Watch the seal counter."),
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
        ("Písař čte nezápornou částku. Vrať přečtené číslo nebo −1 pro prázdný či nečíselný text. Číselné vstupy se vejdou do int.",
         "The recorder reads a nonnegative amount. Return the number, or −1 for empty or nonnumeric text. Numeric entries fit in an int."),
        "Zapis", source, source.replace("DivideByZeroException", "FormatException"),
        [show(["5"], 5), show(["čtyři"], -1), hide([""], -1), hide(["0"], 0)],
        hints=[("Druh v catch musí odpovídat chybě z int.Parse.", "The exception type in catch must match the failure from int.Parse.")])

    lang.write("r14_q03", "advocate", ("Odvolání u okénka", "An appeal at the hatch"),
        ("Úřednice předá číslo spisu. Kladné číslo je platné. Doplň metodu TrySpis, která pro platné číslo vrátí true a uloží ho do výstupního parametru. Jinak vrátí false a uloží nulu. Hotová metoda Ohlas vrací platné číslo nebo −1.",
         "The clerk hands over a case number. A positive number is valid. Complete TrySpis so that a valid number returns true and is saved to the out parameter. Otherwise return false and assign zero. The supplied Ohlas method returns the valid number or −1."),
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
        hints=[("Před každým návratem musí mít výstupní parametr hodnotu.", "The out parameter needs a value on every return path.")])

    source = code("""
        int Uklid(int predchozi, bool vadny) {
            var stav = new Pecet { Zavreno = predchozi };
            try {
                if (vadny) throw new InvalidOperationException("vadny");
                stav.Dispose();
            } catch (InvalidOperationException) {
            }
            return stav.Zavreno;
        }
    """)
    lang.modify("r14_q04", "judge", ("Kniha se musí zavřít", "The book must close"),
        ("Za dobrého dne se vypůjčená kniha uklidí. Uprav kód tak, aby se uklidila přesně jednou i po odmítnutí vadného případu. K dosavadnímu počtu přičti provedené úklidy a vrať nový počet.",
         "On a good day the borrowed book is put away. Change the code so it is put away exactly once even after an invalid case is rejected. Add the cleanup to the running count and return the new value."),
        "Uklid", source + LEDGER, code("""
            int Uklid(int predchozi, bool vadny) {
                var stav = new Pecet { Zavreno = predchozi };
                try {
                    using (var vypujcena = stav) {
                        if (vadny) throw new InvalidOperationException("vadny");
                    }
                } catch (InvalidOperationException) {
                }
                return stav.Zavreno;
            }
        """) + LEDGER, [show([0, True], 1), show([4, False], 5), hide([7, True], 8, "odmítnutý případ")],
        hints=[("Vypůjčení zapiš do using. Ruční úklid pak zkontroluj, ať není dvojí.",
                "Express the borrowing with using. Check the manual cleanup so it does not happen twice.")])

    lang.write("r14_q05", "recorder", ("Soupis dlužných poplatků", "A list of fees owed"),
        ("Sečti platné nezáporné částky ze záznamů. Záporné číslo, prázdný řádek a nečíselný text vynech. Číselné hodnoty i jejich součet se vejdou do int. Prázdný soupis má součet nula.",
         "Add valid nonnegative amounts from the records. Skip negative numbers, blank lines and nonnumeric text. Numeric values and the total fit in an int. An empty register totals zero."),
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
        hints=[("Chyba v jednom řádku nemá přerušit čtení ostatních.", "A bad line must not stop the rest from being read.")])

    lang.write("r14_boss", "judge", ("Rozsudek pro ztracené listiny", "A verdict for missing documents"),
        ("Soudní kniha má nezáporné částky. Pro každý řádek zvlášť otevři pomůcku Pecet. Řádek je vadný, pokud je záporný nebo ho int.Parse nedokáže přečíst. Vrať pole v pořadí součet platných částek, počet vadných řádků a počet úklidů. Číselné hodnoty i součet se vejdou do int.",
         "The court register contains nonnegative amounts. Open a Pecet resource for each line. A line is invalid if negative or unreadable by int.Parse. Return an array with the total of valid amounts, the number of invalid lines and the cleanup count, in that order. Numeric values and the total fit in an int."),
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
        hints=[("Špatné záznamy mají dvě příčiny, ale oba druhy listin se zavírají.",
                "Invalid records have two causes, but both kinds of documents must close."),
               ("Rozsah using dej dovnitř zpracování jediného řádku.", "Scope using to the processing of a single line.")])

    def field(desc, entry, source, broken, good, tests):
        solution = code(source)
        lang.field(14, desc, entry, solution.replace(good, broken, 1), solution, tests)

    field(("Vrať přečtené číslo, pro špatný formát vrať −1.",
           "Return the parsed number, or −1 for a bad format."), "Cislo", """
        int Cislo(string radek) {
            try { return int.Parse(radek); }
            catch (FormatException) { return -1; }
        }
    """, "catch (OverflowException)", "catch (FormatException)", [show(["9"], 9), show(["x"], -1), hide([""], -1)])
    field(("Vrať podíl 20 a n. Při nulovém děliteli vrať −1.",
           "Return 20 divided by n. Return −1 for a zero divisor."), "Podil", """
        int Podil(int n) {
            try { return 20 / n; }
            catch (DivideByZeroException) { return -1; }
        }
    """, "return 0;", "return -1;", [show([5], 4), show([0], -1), hide([21], 0)])
    field(("Když je číslo záporné, zastav zpracování výjimkou a vrať nulu.",
           "When the number is negative, stop processing with an exception and return zero."), "Mira", """
        int Mira(int n) {
            try { if (n < 0) throw new ArgumentOutOfRangeException("n"); }
            catch (ArgumentOutOfRangeException) { return 0; }
            return n;
        }
    """, "n > 0", "n < 0", [show([-4], 0), show([8], 8), hide([0], 0)])
    field(("Vrať true při převzetí alespoň jednoho kusu.",
           "Return true if at least one piece was accepted."), "Zkus", """
        bool Zkus(int n) {
            try { if (n <= 0) throw new InvalidOperationException("prazdno"); }
            catch (InvalidOperationException) { return false; }
            return true;
        }
    """, "n < 0", "n <= 0", [show([0], False), show([1], True), hide([-1], False)])
    field(("Vrať počáteční počet plus jeden úklid v Dispose.",
           "Return the starting count plus one cleanup in Dispose."), "Uklid", """
        int Uklid(int n) {
            var pocet = new Pocitadlo { N = n };
            using (var zdroj = pocet) { }
            return pocet.N;
        }
        class Pocitadlo : IDisposable { public int N; public void Dispose() { N++; } }
    """, "N--;", "N++;", [show([2], 3), show([9], 10), hide([0], 1)])


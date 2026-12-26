"""C#: další dvě úlohy k tématům oblastí 13 až 17 (nástěnka a zkoušky)."""
from kit import code, hide, show


def fill(lang):
    def uloha(topic, title, task, starter, solution, tests=None, params=None):
        lang.practice(topic, title, task, code(starter), code(solution), entry="Cviceni", tests=tests, params=params)

    def t(*args):
        return show(list(args), None)

    def h(*args):
        return hide(list(args), None)

    # ---- oblast 13
    uloha("cs_with", ("Oprav hodnotu v nové verzi", "Fix the value in the new version"),
        ("Cenik se má zdražit o rozdíl, ale do nové verze jde jen rozdíl sám. Oprav ji. Vrací [stará cena, nová cena].",
         "The price list should rise by the difference, but the new version gets the difference alone. Fix it. It returns [old price, new price]."),
        """
            int[] Cviceni(int cena, int rozdil) {
                var stary = new Cenik(cena, 1);
                var novy = stary with { Cena = rozdil };
                return new[] { stary.Cena, novy.Cena };
            }

            record Cenik(int Cena, int Kusy);
        """, """
            int[] Cviceni(int cena, int rozdil) {
                var stary = new Cenik(cena, 1);
                var novy = stary with { Cena = stary.Cena + rozdil };
                return new[] { stary.Cena, novy.Cena };
            }

            record Cenik(int Cena, int Kusy);
        """, tests=[t(10, "{a}"), t("{b}", 3), h(0, 5), h(4, -4)])
    uloha("cs_with", ("Sleva na celý ceník", "A discount on the whole list"),
        ("Ceny dostaneš v poli, ke každé udělej záznam Polozka(Cena, Kusy) s jedním kusem. Vrať součet cen nových verzí po slevě (nejméně nula) a potom součet původních záznamů, které se nesmí změnit.",
         "You get prices in an array; make a record Polozka(Cena, Kusy) with one piece for each. Return the total of the new discounted versions (at least zero) and then the total of the original records, which must not change."),
        """
            int[] Cviceni(int[] ceny, int sleva) {
                return new int[2];
            }

            record Polozka(int Cena, int Kusy);
        """, """
            int[] Cviceni(int[] ceny, int sleva) {
                var puvodni = ceny.Select(c => new Polozka(c, 1)).ToList();
                var zlevnene = puvodni.Select(p => p with { Cena = Math.Max(0, p.Cena - sleva) }).ToList();
                return new[] { zlevnene.Sum(p => p.Cena), puvodni.Sum(p => p.Cena) };
            }

            record Polozka(int Cena, int Kusy);
        """, tests=[t([10, 4], 3), t([2, 8], "{a}"), h([], 2), h([5], 9)])

    # ---- oblast 14
    uloha("cs_using", ("Oprav pozdní čtení", "Fix reading too early"),
        ("Zdroj při úklidu zapíše, že je zavřený. Funkce ale stav přečte dřív, než úklid proběhne. Oprav ji, aby vrátila počet zavření.",
         "A resource notes that it was closed when it is cleaned up. The function reads the state before the cleanup runs. Fix it to return the number of closings."),
        """
            int Cviceni(int n) {
                var zdroj = new Zdroj(n);
                using (var drzeny = zdroj) {
                    return zdroj.Zavreni;
                }
            }

            class Zdroj : IDisposable {
                public int Zavreni;
                public Zdroj(int n) { Zavreni = n; }
                public void Dispose() { Zavreni++; }
            }
        """, """
            int Cviceni(int n) {
                var zdroj = new Zdroj(n);
                using (var drzeny = zdroj) {
                }
                return zdroj.Zavreni;
            }

            class Zdroj : IDisposable {
                public int Zavreni;
                public Zdroj(int n) { Zavreni = n; }
                public void Dispose() { Zavreni++; }
            }
        """)
    uloha("cs_using", ("Dveře, které se zavřou", "A door that closes itself"),
        ("Napiš třídu Dvere, která implementuje IDisposable a v Dispose zapíše do seznamu „zavřeno“. Cviceni dveře otevře v using, pro kazí = true uvnitř vyhodí výjimku a zachytí ji venku. Vrať seznam událostí spojený čárkou.",
         "Write a class Dvere that implements IDisposable and records “zavřeno” (closed) in a list when disposed. Cviceni opens the door in using, throws an exception inside when kazi is true and catches it outside. Return the events joined with a comma."),
        """
            string Cviceni(bool kazi) {
                var zaznam = new List<string>();
                try {
                    using (var dvere = new Dvere(zaznam)) {
                        if (kazi) {
                            throw new InvalidOperationException("zaseklé");
                        }
                        zaznam.Add("prošel");
                    }
                } catch (InvalidOperationException) {
                    zaznam.Add("chyba");
                }
                return string.Join(",", zaznam);
            }

            class Dvere : IDisposable {
                private List<string> zaznam;
                public Dvere(List<string> zaznam) { this.zaznam = zaznam; }
                public void Dispose() { }
            }
        """, """
            string Cviceni(bool kazi) {
                var zaznam = new List<string>();
                try {
                    using (var dvere = new Dvere(zaznam)) {
                        if (kazi) {
                            throw new InvalidOperationException("zaseklé");
                        }
                        zaznam.Add("prošel");
                    }
                } catch (InvalidOperationException) {
                    zaznam.Add("chyba");
                }
                return string.Join(",", zaznam);
            }

            class Dvere : IDisposable {
                private List<string> zaznam;
                public Dvere(List<string> zaznam) { this.zaznam = zaznam; }
                public void Dispose() { zaznam.Add("zavřeno"); }
            }
        """, tests=[t(False), t(True), h(False), h(True)])

    # ---- oblast 15
    uloha("cs_tests", ("Napiš zkoušky ke slevě", "Write checks for the discount"),
        ("Sleva(cena) má odečíst 10 od ceny 100 a víc, jinak nic. Napiš Kontrola(kandidat), která vyhodí výjimku, když se kandidát chová jinak, i přesně na hranici. Cviceni vrátí „ok“ nebo „chyba“.",
         "Sleva(price) should take 10 off a price of 100 or more and nothing otherwise. Write Kontrola(candidate) that throws an exception when the candidate behaves differently, right on the boundary too. Cviceni returns “ok” or “chyba” (error)."),
        """
            string Cviceni(int cislo) {
                Func<int, int> kandidat = cislo switch {
                    0 => c => c >= 100 ? c - 10 : c,
                    1 => c => c > 100 ? c - 10 : c,
                    _ => c => c - 10,
                };
                try {
                    Kontrola(kandidat);
                    return "ok";
                } catch (InvalidOperationException) {
                    return "chyba";
                }
            }

            void Kontrola(Func<int, int> sleva) {
            }
        """, """
            string Cviceni(int cislo) {
                Func<int, int> kandidat = cislo switch {
                    0 => c => c >= 100 ? c - 10 : c,
                    1 => c => c > 100 ? c - 10 : c,
                    _ => c => c - 10,
                };
                try {
                    Kontrola(kandidat);
                    return "ok";
                } catch (InvalidOperationException) {
                    return "chyba";
                }
            }

            void Kontrola(Func<int, int> sleva) {
                if (sleva(100) != 90 || sleva(50) != 50 || sleva(200) != 190) {
                    throw new InvalidOperationException("špatná sleva");
                }
            }
        """, tests=[t(0), t(1), h(2)])
    uloha("cs_tests", ("Najdi chybu na hranici", "Find the boundary bug"),
        ("Cviceni má vrátit, kolik beden po 4 je potřeba na kusy (nula kusů nula beden). Pro násobek čtyř vrací o jednu víc. Najdi to a oprav.",
         "Cviceni should return how many crates of 4 the pieces need (no pieces, no crates). For a multiple of four it returns one too many. Find it and fix it."),
        """
            int Cviceni(int kusy) {
                return kusy / 4 + 1;
            }
        """, """
            int Cviceni(int kusy) {
                return (kusy + 3) / 4;
            }
        """, tests=[t("{b}"), t(8), h(0), h(4), h(5)])

    # ---- oblast 16
    uloha("cs_enums", ("Oprav stav zásilky", "Fix the parcel state"),
        ("Výčet Stav má Ceka, Jede a Dorazil. Funkce má vrátit 1, 2 a 3, ale u dorazivší zásilky dává 0. Oprav ji. Neznámé číslo dá 0.",
         "The enum Stav has Ceka, Jede and Dorazil. The function should return 1, 2 and 3, but a delivered parcel gets 0. Fix it. An unknown number gives 0."),
        """
            int Cviceni(int n) {
                Stav stav = (Stav)n;
                return stav switch { Stav.Ceka => 1, Stav.Jede => 2, _ => 0 };
            }

            enum Stav { Ceka, Jede, Dorazil }
        """, """
            int Cviceni(int n) {
                Stav stav = (Stav)n;
                return stav switch { Stav.Ceka => 1, Stav.Jede => 2, Stav.Dorazil => 3, _ => 0 };
            }

            enum Stav { Ceka, Jede, Dorazil }
        """, tests=[t(2), t(0), h(1), h("{b}")])
    uloha("cs_enums", ("Počet směn podle druhu", "Shifts by kind"),
        ("Výčet Smena má Ranni, Denni a Nocni. V poli jsou čísla směn (0, 1 nebo 2). Vrať tři počty v pořadí výčtu, neznámá čísla nepočítej.",
         "The enum Smena has Ranni, Denni and Nocni. The array holds shift numbers (0, 1 or 2). Return three counts in enum order and skip unknown numbers."),
        """
            int[] Cviceni(int[] smeny) {
                return new int[3];
            }

            enum Smena { Ranni, Denni, Nocni }
        """, """
            int[] Cviceni(int[] smeny) {
                var pocty = new int[3];
                foreach (int cislo in smeny) {
                    var smena = (Smena)cislo;
                    switch (smena) {
                        case Smena.Ranni:
                        case Smena.Denni:
                        case Smena.Nocni:
                            pocty[(int)smena]++;
                            break;
                    }
                }
                return pocty;
            }

            enum Smena { Ranni, Denni, Nocni }
        """, tests=[t([0, 2, 2]), t([1]), h([]), h([7, -1, 1])])

    # ---- oblast 17
    uloha("cs_ledger", ("Oprav vybrané doklady", "Fix the selected receipts"),
        ("Do součtu patří jen schválené doklady, ale funkce sečte všechny. Oprav ji.",
         "Only approved receipts belong in the total, but the function adds them all. Fix it."),
        """
            int Cviceni(int[] castky, bool[] schvaleno) {
                var doklady = new List<Doklad>();
                for (int i = 0; i < castky.Length; i++) {
                    doklady.Add(new Doklad(castky[i], schvaleno[i]));
                }
                return doklady.Sum(d => d.Castka);
            }

            record Doklad(int Castka, bool Schvaleno);
        """, """
            int Cviceni(int[] castky, bool[] schvaleno) {
                var doklady = new List<Doklad>();
                for (int i = 0; i < castky.Length; i++) {
                    doklady.Add(new Doklad(castky[i], schvaleno[i]));
                }
                return doklady.Where(d => d.Schvaleno).Sum(d => d.Castka);
            }

            record Doklad(int Castka, bool Schvaleno);
        """, tests=[t([5, 9], [True, False]), t([2, 3, 4], [True, True, True]), h([], []), h([7], [False])])
    uloha("cs_ledger", ("Přehled podle cechů", "A report by guild"),
        ("Řádky mají tvar „cech:částka“ (částka je celé kladné číslo). Vrať štítky „cech:součet“ od největšího součtu, při shodě dřív ten cech, který se objevil dřív.",
         "Lines look like “guild:amount” (a positive whole amount). Return labels “guild:total” from the largest total, on a tie the guild seen first."),
        """
            string[] Cviceni(string[] radky) {
                return new string[0];
            }
        """, """
            string[] Cviceni(string[] radky) {
                var soucty = new Dictionary<string, int>();
                var poradi = new List<string>();
                foreach (string radek in radky) {
                    string[] casti = radek.Split(':');
                    if (!soucty.ContainsKey(casti[0])) {
                        soucty[casti[0]] = 0;
                        poradi.Add(casti[0]);
                    }
                    soucty[casti[0]] += int.Parse(casti[1]);
                }
                return poradi.OrderByDescending(c => soucty[c]).Select(c => $"{c}:{soucty[c]}").ToArray();
            }
        """, tests=[t(["a:2", "b:5", "a:1"]), t(["x:4", "y:4"]), h([]), h(["z:1"])])

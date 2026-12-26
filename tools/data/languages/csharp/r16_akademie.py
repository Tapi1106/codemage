"""Akademie C#: výčty, vzory ve switch, Zip a GroupBy."""
from kit import code, hide, rule, show


def fill(lang):
    lang.demo("r16_q01", "student", ("Barevné víčko", "The coloured lid"),
        ("Studentka popisuje vzorky výčtem a hodnotí zkoušky. Větev výrazu switch umí porovnat s hodnotou výčtu i s mezí: vzor >= 50 vezme všechno od padesáti. Sleduj, která větev se vybere.",
         "The student labels samples with an enum and grades tests. An arm of a switch expression can match an enum value or compare with a limit: the pattern >= 50 takes everything from fifty up. Watch which arm is picked."),
        code("""
            var vzorek = Barva.Modra;
            Console.WriteLine(vzorek switch { Barva.Cervena => 7, Barva.Modra => 4, _ => 0 });

            int body = 72;
            Console.WriteLine(body switch { >= 90 => "výtečně", >= 50 => "prošla", _ => "neprošla" });
            enum Barva { Bila, Cervena, Modra }
        """), hints=[("Výraz vrací hodnotu z první odpovídající větve.", "The expression gives the value from the first matching arm.")])

    lang.predict("r16_q02", "examiner", ("Dva sloupce hodnocení", "Two columns of marks"),
        ("Zkoušející sčítá písemnou a ústní část. Metoda Zip spáruje prvky na stejných místech dvou polí a lambda z každé dvojice udělá jednu hodnotu. V jednom poli je záznam navíc. Co program vypíše?",
         "The examiner adds up the written and the oral part. Zip pairs the items in matching positions of two arrays and the lambda turns each pair into one value. One array has an extra entry. What does the program print?"),
        code("""
            int[] pisemne = {5, 3, 8};
            int[] ustni = {4, 6};
            foreach (int soucet in pisemne.Zip(ustni, (p, u) => p + u)) {
                Console.WriteLine(soucet);
            }
        """), "9\n9", hints=[("Kolik úplných dvojic se dá z obou polí sestavit?", "How many complete pairs can be made from the two arrays?"),
               ("Zip skončí u konce kratšího pole, přebytek zahodí.", "Zip stops at the end of the shorter array and drops the rest.")])

    source = code("""
        int[] Soucty(int[] cena, int[] poplatek) {
            var soucty = new List<int>();
            for (int i = 0; i < cena.Length; i++) {
                soucty.Add(cena[i] + poplatek[i]);
            }
            return soucty.ToArray();
        }
    """)
    lang.fix("r16_q03", "lecturer", ("Spárované účty", "Paired accounts"),
        ("Docent klade vedle sebe ceny a poplatky a sčítá je po dvojicích. Když je jedno pole kratší, funkce spadne nebo vrátí nesmysl. Oprav ji: sečti jen položky, které mají na stejném indexu protějšek, a zachovej pořadí.",
         "The lecturer lays prices and fees side by side and adds them in pairs. When one array is shorter, the function crashes. Fix it: add only the entries that have a partner at the same index and keep the order."),
        "Soucty", source, source.replace("i < cena.Length", "i < Math.Min(cena.Length, poplatek.Length)"),
        [show([[8, 3, 9], [2, 1]], [10, 4]), show([[5], [3, 7]], [8]), hide([[], [6]], []), hide([[2], []], [])],
        hints=[("Poslední dvojice existuje jen tehdy, když oba sloupce mají daný index.",
                "The last pair exists only if both columns contain that index."),
               ("Cyklus zastav na kratší délce, nebo nech dvojice sestavit metodu Zip.",
                "Stop the loop at the shorter length, or let Zip build the pairs.")])

    lang.write("r16_q04", "examiner", ("Hlas pro katedru", "A vote for the department"),
        ("Na hlasovacích lístcích je zkratka katedry a každý lístek je jeden hlas. Katedru A píší lidé jako „A“ i „a“, katedru B jako „B“ i „b“. Vrať tři počty: pro A, pro B a pro všechno ostatní. Výčet Katedra skupiny pojmenovává a (int)Katedra.B dá její pořadí, tedy 1. Vzor ve switch umí dvě možnosti spojit slovem or.",
         "Each voting slip carries a department code and counts as one vote. People write department A as ‘A’ or ‘a’ and department B as ‘B’ or ‘b’. Return three counts: for A, for B and for everything else. The enum Katedra (department, Jina means other) names the groups and (int)Katedra.B gives its position, which is 1. A switch pattern can join two options with the word or."),
        "Hlasy", "int[] Hlasy(string[] zkratky) {\n    return new int[3];\n}\n\nenum Katedra { A, B, Jina }\n", code("""
            int[] Hlasy(string[] zkratky) {
                var vysledky = new int[3];
                foreach (string zkratka in zkratky) {
                    Katedra komu = zkratka switch { "A" or "a" => Katedra.A, "B" or "b" => Katedra.B, _ => Katedra.Jina };
                    vysledky[(int)komu]++;
                }
                return vysledky;
            }

            enum Katedra { A, B, Jina }
        """), [show([["A", "B", "A", "C"]], [2, 1, 1]), show([["B", "b", "c"]], [0, 2, 1]),
               hide([[]], [0, 0, 0]), hide([[""]], [0, 0, 1]), hide([["a", "AB"]], [1, 0, 1])],
        hints=[("Výrazem switch převeď zkratku na hodnotu výčtu. Pak přičti hlas na její pořadí.",
                "Use a switch expression to turn the code into an enum value, then add the vote at its position.")])

    source = code("""
        int Soucet(int[] body, int[] stavy) {
            var zapisy = new List<Zapis>();
            for (int i = 0; i < Math.Min(body.Length, stavy.Length); i++) {
                zapisy.Add(new Zapis(body[i], (Stav)stavy[i]));
            }
            return zapisy.Select(z => z.Body).Sum();
        }
        enum Stav { Odevzdano, Pozde, Chybi }
        record Zapis(int Body, Stav Odevzdani);
    """)
    lang.modify("r16_q05", "student", ("Známky s doručenkou", "Marks with receipts"),
        ("Studentka má u bodů i stav práce, zapsaný číslem podle výčtu Stav: 0 odevzdáno, 1 pozdě, 2 chybí. Uprav funkci: odevzdaná práce se počítá celá, pozdní polovinou bodů (celá část) a chybějící nebo neznámý stav ničím. Záznam vzniká z dvojice na stejném indexu a co nemá protějšek, do součtu nepatří.",
         "Next to each mark the student now has the state of the work, written as a number following the enum Stav: 0 handed in, 1 late, 2 missing. Change the function: work handed in counts in full, late work counts half its points (whole part) and missing or unknown states count nothing. A record is made from entries at the same index and unpaired entries do not count."),
        "Soucet", source, source.replace("return zapisy.Select(z => z.Body).Sum();", """return zapisy.Select(z => z.Odevzdani switch {
        Stav.Odevzdano => z.Body,
        Stav.Pozde => z.Body / 2,
        _ => 0
    }).Sum();"""),
        [show([[5, 9, 3], [0, 2, 0]], 8), show([[5, 9], [1, 1]], 6),
         hide([[], []], 0), hide([[7], [0, 0]], 7), hide([[10, 10], [2, 7]], 0, "chybí a neznámý stav")],
        hints=[("Z každého záznamu udělej číslo podle jeho stavu. K tomu se hodí výraz switch.",
                "Turn each record into a number according to its state. A switch expression fits."),
               ("Celočíselné dělení dvěma samo zahodí zbytek. Poslední větev _ chytí všechno ostatní.",
                "Integer division by two drops the remainder. The last arm _ catches everything else.")])

    lang.write("r16_q06", "dean", ("Do výstavní síně", "Into the exhibition hall"),
        ("Děkanka řadí exponáty do vitrín podle prvního písmene názvu. Pro každou vitrínu vrať štítek ve tvaru „m: mec, misa“, vitríny v pořadí, v jakém se jejich písmeno objevilo poprvé, a prázdné názvy vynech. Použij GroupBy: nazvy.GroupBy(n => n[0]) udělá skupiny, každá má klíč Key a dá se projít i spojit přes string.Join.",
         "The dean sorts exhibits into display cases by the first letter of their name. For each case return a label shaped like ‘m: mec, misa’, keep the cases in the order their letter first appeared and leave out empty names. Use GroupBy: nazvy.GroupBy(n => n[0]) makes groups, each with a key called Key, and a group can be walked or joined with string.Join."),
        "Vitriny", "string[] Vitriny(string[] nazvy) {\n    return new string[0];\n}", code("""
            string[] Vitriny(string[] nazvy) {
                return nazvy.Where(n => n.Length > 0)
                            .GroupBy(n => n[0])
                            .Select(skupina => $"{skupina.Key}: {string.Join(", ", skupina)}")
                            .ToArray();
            }
        """), [show([["mec", "stit", "misa"]], ["m: mec, misa", "s: stit"]), show([["stit"]], ["s: stit"]),
               hide([[]], []), hide([["", "a", ""]], ["a: a"]), hide([["b", "a", "b"]], ["b: b, b", "a: a"])],
        uses=[rule(r"\.GroupBy\s*\(", "Rozděl názvy do skupin pomocí GroupBy.", "Split the names into groups with GroupBy.")],
        hints=[("Nejdřív vyřaď prázdné názvy, ty nemají první písmeno.", "Drop the empty names first, they have no first letter."),
               ("Z každé skupiny udělej pomocí Select jeden text: klíč, dvojtečka a spojené názvy.", "Turn each group into one text with Select: the key, a colon and the joined names.")])

    lang.write("r16_boss", "dean", ("Přehled akademických zásilek", "The academy dispatch report"),
        ("Jedno pole nese jména kolejí a druhé počty balíků, záznam tvoří dvojice na stejném indexu a co nemá protějšek, se nepočítá. Vynech prázdná jména a počty, které nejsou kladné, a pro každou kolej balíky sečti. Vrať štítky „jméno:počet“ od nejvyššího součtu, při shodě dřív tu kolej, která měla platný záznam dřív. Hodí se Zip, GroupBy a na skupině Sum.",
         "One array holds college names and the other parcel counts; a record is the pair at the same index and anything without a partner does not count. Skip blank names and counts that are not positive, and total the parcels for each college. Return ‘name:count’ labels, highest total first, and on a tie the college whose first valid record came earlier. Zip, GroupBy and Sum on a group will help."),
        "Prehled", "string[] Prehled(string[] koleje, int[] baliky) {\n    return new string[0];\n}", code("""
            string[] Prehled(string[] koleje, int[] baliky) {
                return koleje.Zip(baliky, (kolej, pocet) => new Zasilka(kolej, pocet))
                             .Where(z => z.Kolej.Length > 0 && z.Pocet > 0)
                             .GroupBy(z => z.Kolej)
                             .Select(g => new Zasilka(g.Key, g.Sum(z => z.Pocet)))
                             .OrderByDescending(z => z.Pocet)
                             .Select(z => $"{z.Kolej}:{z.Pocet}")
                             .ToArray();
            }

            record Zasilka(string Kolej, int Pocet);
        """), [show([["B", "A", "B", "C"], [2, 5, 3, 1]], ["B:5", "A:5", "C:1"]),
               show([["C", "", "D", "C"], [0, 7, 3]], ["D:3"]),
               hide([[], [3]], []), hide([["A", "B", "A"], [0, 2, 2]], ["B:2", "A:2"]),
               hide([["A", "B"], [1, 4, 9]], ["B:4", "A:1"])],
        hints=[("Nejdřív udělej z obou polí dvojice a vyhoď neplatné, teprve pak seskupuj.", "First turn the two arrays into pairs and drop the invalid ones, only then group."),
               ("GroupBy drží skupiny v pořadí prvního výskytu a OrderByDescending shodné součty nepřehází.", "GroupBy keeps groups in order of first appearance and OrderByDescending leaves equal totals in place.")])

    def field(desc, entry, source, broken, good, tests):
        solution = code(source)
        lang.field(16, desc, entry, solution.replace(good, broken, 1), solution, tests)

    field(("Vrať počet dvojic v polích délek a a b.", "Return the number of pairs available in arrays of lengths a and b."), "Dvojice", """
        int Dvojice(int a, int b) {
            return Math.Min(a, b);
        }
    """, "Math.Max", "Math.Min", [show([4, 2], 2), show([1, 5], 1), hide([0, 6], 0)])
    field(("Vrať první číslo po seřazení od největšího. Při prázdném poli vrať nulu.",
           "Return the first number after ordering largest first, or zero for an empty array."), "Vrch", """
        int Vrch(int[] cisla) {
            return cisla.Length == 0 ? 0 : cisla.OrderByDescending(x => x).First();
        }
    """, "OrderBy(", "OrderByDescending(", [show([[2, 8, 1]], 8), show([[-4]], -4), hide([[]], 0)])
    field(("Označení A patří do skupiny 1, B do skupiny 2. Ostatní mají nulu.",
           "Label A belongs to group 1 and B to group 2. All others give zero."), "Skupina", """
        int Skupina(string znak) {
            return znak switch { "A" => 1, "B" => 2, _ => 0 };
        }
    """, '"B" => 1', '"B" => 2', [show(["A"], 1), show(["B"], 2), hide(["b"], 0)])
    field(("Odliš příjem, výdej a neznámou hodnotu. Příjem dává 1, výdej −1, neznámá hodnota 0.",
           "Distinguish receipt, dispatch and unknown values. Return 1, −1 and 0 respectively."), "Smer", """
        int Smer(string text) {
            var smer = text switch { "prijem" => Tok.Dovnitr, "vydej" => Tok.Ven, _ => Tok.Neznamy };
            return smer switch { Tok.Dovnitr => 1, Tok.Ven => -1, _ => 0 };
        }
        enum Tok { Neznamy, Dovnitr, Ven }
    """, "Tok.Ven => 1", "Tok.Ven => -1", [show(["prijem"], 1), show(["vydej"], -1), hide([""], 0)])
    field(("Sečti čísla z pole, která mají alespoň danou hodnotu.",
           "Sum the numbers in the array that meet or exceed the given value."), "Vybrane", """
        int Vybrane(int[] cisla, int mez) {
            return cisla.Where(n => n >= mez).Sum();
        }
    """, "n > mez", "n >= mez", [show([[3, 5, 8], 5], 13), show([[1, 2, 3], 8], 0), hide([[], 0], 0)])
    field(("Podle váhy vrať třídu balíku: od 50 je to 3, od 10 je to 2, jinak 1.",
           "Return the parcel class by weight: 3 from 50 up, 2 from 10 up, otherwise 1."), "Trida", """
        int Trida(int vaha) {
            return vaha switch { >= 50 => 3, >= 10 => 2, _ => 1 };
        }
    """, "> 10 => 2", ">= 10 => 2", [show([80], 3), show([10], 2), hide([9], 1)])

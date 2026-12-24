"""Akademie C#: pojmenované skupiny a spárované záznamy."""
from kit import code, hide, show


def fill(lang):
    lang.demo("r16_q01", "student", ("Barevné víčko", "The coloured lid"),
        ("Student označí vzorky výčtem. Sleduj, jak switch vybere cenu zkoušky podle jména vzorku.",
         "The student labels samples with an enum. See how switch picks the test price by sample name."),
        code("""
            var vzorek = Barva.Modra;
            Console.WriteLine(vzorek switch { Barva.Cervena => 7, Barva.Modra => 4, _ => 0 });
            enum Barva { Bila, Cervena, Modra }
        """), hints=[("Výraz vrací hodnotu z první odpovídající větve.", "The expression gives the value from the first matching arm.")])

    lang.predict("r16_q02", "examiner", ("Dva sloupce hodnocení", "Two columns of marks"),
        ("Zkoušející spáruje členy dvou polí ve stejných pozicích. Co se vypíše, když v jednom sloupci zbude záznam navíc?",
         "The examiner pairs elements in matching positions. What is printed when one column has an extra entry?"),
        code("""
            int[] pisemne = {5, 3, 8};
            int[] ustni = {4, 6};
            for (int i = 0; i < Math.Min(pisemne.Length, ustni.Length); i++) {
                Console.WriteLine(pisemne[i] + ustni[i]);
            }
        """), "9\n9", hints=[("Cyklus skončí s kratším sloupcem.", "The loop stops at the end of the shorter column.")])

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
        ("Přednášející položí vedle sebe ceny a poplatky. Sečti každou existující dvojici na stejném indexu. Vrať součty v pořadí vstupu. Přebytečné položky z delšího pole vynech.",
         "The lecturer places prices and fees side by side. Add each pair at the same index and return the sums in input order. Skip leftover entries in the longer array."),
        "Soucty", source, source.replace("i < cena.Length", "i < Math.Min(cena.Length, poplatek.Length)"),
        [show([[8, 3, 9], [2, 1]], [10, 4]), show([[5], [3, 7]], [8]), hide([[], [6]], []), hide([[2], []], [])],
        hints=[("Poslední dvojice existuje jen tehdy, když oba sloupce mají daný index.",
                "The last pair exists only if both columns contain that index.")])

    lang.write("r16_q04", "examiner", ("Hlas pro katedru", "A vote for the department"),
        ("V archivu jsou zkratky kateder, každá položka je jeden hlas. Vrať počty pro A, B a všechny jiné zkratky, v tomto pořadí. Rozlišuj velikost písmen. Z žádných hlasů vzniknou tři nuly. Skupiny mají jména ve výčtu Katedra a zápis (int)Katedra.B dá její pořadí, tedy 1.",
         "The archive holds one department code per vote. Return counts for A, B and all other codes, in that order. Case matters. No votes gives three zeroes. The enum Katedra (department, Jina means other) names the groups and (int)Katedra.B gives its position, which is 1."),
        "Hlasy", "int[] Hlasy(string[] zkratky) {\n    return new int[3];\n}\n\nenum Katedra { A, B, Jina }\n", code("""
            int[] Hlasy(string[] zkratky) {
                var vysledky = new int[3];
                foreach (string zkratka in zkratky) {
                    Katedra komu = zkratka switch { "A" => Katedra.A, "B" => Katedra.B, _ => Katedra.Jina };
                    vysledky[(int)komu]++;
                }
                return vysledky;
            }

            enum Katedra { A, B, Jina }
        """), [show([["A", "B", "A", "C"]], [2, 1, 1]), show([["B", "b", "B"]], [0, 2, 1]),
               hide([[]], [0, 0, 0]), hide([[""]], [0, 0, 1])],
        hints=[("Výrazem switch převeď zkratku na hodnotu výčtu. Pak přičti hlas na její pořadí.",
                "Use a switch expression to turn the code into an enum value, then add the vote at its position.")])

    source = code("""
        int Soucet(int[] body, bool[] doruceno) {
            var zapisy = new List<Zapis>();
            for (int i = 0; i < Math.Min(body.Length, doruceno.Length); i++) {
                zapisy.Add(new Zapis(body[i], doruceno[i]));
            }
            return zapisy.Select(z => z.Body).Sum();
        }
        record Zapis(int Body, bool Doruceno);
    """)
    lang.modify("r16_q05", "student", ("Známky s doručenkou", "Marks with receipts"),
        ("Zápisy už mají u bodů příznak doručení. Uprav součet, aby počítal jen body z doručených záznamů. Záznam vzniká z dvojice na stejném indexu. Co nemá protějšek, do součtu nepatří.",
         "Records now carry a delivery flag next to their marks. Change the total to include delivered marks only. A record is made from entries at the same index. Unpaired entries do not count."),
        "Soucet", source, source.replace("zapisy.Select", "zapisy.Where(z => z.Doruceno).Select"),
        [show([[5, 9, 3], [True, False, True]], 8), show([[5, 9], [False]], 0),
         hide([[], []], 0), hide([[7], [True, True]], 7)],
        hints=[("Než vybereš číslo z každého záznamu, vyber celé doručené záznamy.",
                "Before selecting the number from each record, select the delivered records themselves.")])

    lang.write("r16_q06", "dean", ("Do výstavní síně", "Into the exhibition hall"),
        ("Vrať z pole názvů jen neprázdné názvy s alespoň daným počtem znaků. Seřaď je od nejkratších. U stejné délky zachovej vstupní pořadí. Opakování ponech.",
         "From the names array, return nonempty names with at least the given number of characters. Order shortest first. For equal lengths keep input order. Keep duplicates."),
        "Vystav", "string[] Vystav(string[] nazvy, int mez) {\n    return new string[0];\n}", code("""
            string[] Vystav(string[] nazvy, int mez) {
                return nazvy.Where(n => n.Length > 0 && n.Length >= mez)
                            .OrderBy(n => n.Length).ToArray();
            }
        """), [show([["brana", "led", "ohe"], 3], ["led", "ohe", "brana"]), show([["", "s"], 0], ["s"]),
               hide([[], 1], []), hide([["a", "med", "med"], 3], ["med", "med"])],
        hints=[("Seřaď podle délky až po výběru platných názvů.", "Order by length after selecting valid names.")])

    lang.write("r16_boss", "dean", ("Přehled akademických zásilek", "The academy dispatch report"),
        ("Dvě pole nesou jména kolejí a počty balíků. Spáruj stejné indexy a ignoruj záznamy bez protějšku. Vynech prázdná jména a nekladné počty. Pro každou kolej sečti balíky. Vrať štítky jméno:počet od nejvyššího součtu. Shody dej v pořadí prvního platného záznamu koleje.",
         "Two arrays hold college names and parcel counts. Pair matching indices and ignore entries without a partner. Skip blank names and nonpositive counts. Total the parcels for each college. Return name:count labels highest total first. Break ties in the order of the colleges' first valid entries."),
        "Prehled", "string[] Prehled(string[] koleje, int[] baliky) {\n    return new string[0];\n}", code("""
            string[] Prehled(string[] koleje, int[] baliky) {
                var pocty = new Dictionary<string, int>();
                var poradi = new List<string>();
                for (int i = 0; i < Math.Min(koleje.Length, baliky.Length); i++) {
                    string kolej = koleje[i];
                    if (kolej.Length == 0 || baliky[i] <= 0) continue;
                    if (!pocty.TryGetValue(kolej, out int pocet)) poradi.Add(kolej);
                    pocty[kolej] = pocet + baliky[i];
                }
                return poradi.OrderByDescending(k => pocty[k])
                             .Select(k => $"{k}:{pocty[k]}").ToArray();
            }
        """), [show([["B", "A", "B", "C"], [2, 5, 3, 1]], ["B:5", "A:5", "C:1"]),
               show([["C", "", "D", "C"], [0, 7, 3]], ["D:3"]),
               hide([[], [3]], []), hide([["A", "B", "A"], [0, 2, 2]], ["B:2", "A:2"]),
               hide([["A", "B"], [1, 4, 9]], ["B:4", "A:1"])],
        hints=[("Slovník drží součty. Samostatný seznam může držet pořadí prvních platných zápisů.",
                "Keep totals in a dictionary. A separate list can track the order of the first valid entries.")])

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


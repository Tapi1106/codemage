"""Kovárna paměti: samostatná pracovní kopie."""
from kit import code, hide, rule, show


def fill(lang):
    lang.demo("r13_q01", "assayer", ("Ryska na zkušebním odlitku", "A mark on the test casting"),
        ("Zkoušeč si zapíše míru do struktury a zkopíruje ji. struct je hodnota, takže přiřazení ji zkopíruje celou. Sleduj, co se po změně kopie stane s původní mírou.",
         "The assayer writes a measurement into a struct and copies it. A struct is a value, so assigning it copies the whole thing. Watch what happens to the original measurement when the copy changes."),
        code("""
            var forma = new Forma();
            forma.Vyska = 9;
            var pokus = forma;
            pokus.Vyska = 11;
            Console.WriteLine(forma.Vyska);
            struct Forma { public int Vyska; }
        """), hints=[("Přiřazením struktury vznikne kopie jejích hodnot.", "Assigning a struct copies its values.")])

    source = code("""
        int Zkouska(int hmotnost, int pokus) {
            var vzor = new Odlitek();
            vzor.Hmotnost = hmotnost;
            var kopie = vzor;
            kopie.Hmotnost = pokus;
            return vzor.Hmotnost;
        }
        class Odlitek { public int Hmotnost; }
    """)
    lang.fix("r13_q02", "jeweler", ("Záznam bez promáčknutí", "An undented record"),
        ("Klenotnice si na kopii vzoru zkouší jinou hmotnost, jenže s ní se mění i sám vzor. Oprav to, aby vzor zůstal, jaký byl, a funkce vrátila jeho původní hmotnost.",
         "The jeweller tries a different weight on a copy of the sample, but the sample itself changes with it. Fix it so that the sample stays as it was and the function returns its original weight."),
        "Zkouska", source, source.replace("class Odlitek", "struct Odlitek"),
        [show([8, 3], 8), show([3, 8], 3), hide([0, 9], 0), hide([6, 0], 6)],
        hints=[("Kolik odlitků po řádku var kopie = vzor vlastně existuje?", "How many castings are there really after var kopie = vzor?"),
               ("U class přiřazení zkopíruje jen odkaz, u struct celé hodnoty.", "For a class assignment copies only the reference, for a struct the values themselves.")])

    source = code("""
        int Rozdil(int cena, int novaCena) {
            var puvodni = new Nausnice(cena, 4);
            var upravena = puvodni with { Velikost = novaCena };
            return upravena.Cena - puvodni.Cena;
        }
        record Nausnice(int Cena, int Velikost);
    """)
    lang.fix("r13_q03", "melter", ("Opravená cenovka", "The corrected price tag"),
        ("Tavič přeceňuje šperk, ale do nové verze se zapisuje jiný údaj. Změň jen cenu a vrať novou cenu minus původní. Stejná cena dává nulu.",
         "The melter changes a jewel's price, but the new version changes the wrong field. Change only the price and return the new price minus the old one. An unchanged price gives zero."),
        "Rozdil", source, source.replace("Velikost = novaCena", "Cena = novaCena"),
        [show([2, 9], 7), show([12, 4], -8), hide([8, 8], 0), hide([0, 2], 2)],
        hints=[("Podívej se, kterou vlastnost mění blok with.", "Check which property the with block changes.")])

    common = code("""
        string[] Vzorky(int[] hmotnosti, int novy) {
            var soupis = hmotnosti.Select((h, i) => new Vzorek(i + 1, h)).ToList();
            var kopie = soupis.ToList();
            kopie.Add(new Vzorek(kopie.Count + 1, novy));
            return new[] { Vypis(kopie), Vypis(soupis) };
        }
        string Vypis(List<Vzorek> vzorky) => string.Join(" ", vzorky.Select(v => $"{v.Poradi}:{v.Hmotnost}"));
        record Vzorek(int Poradi, int Hmotnost);
    """)
    lang.modify("r13_q04", "assayer", ("Vzorek na první místo", "The sample goes first"),
        ("Zkoušeč vede soupis vzorků jako záznamy s pořadím a hmotností. Dřív přidával nový vzorek na konec kopie. Nyní ať v kopii stojí první s pořadím 1 a ostatní se posunou o jedno dál. Posunuté záznamy vytvoř jako nové verze přes with, původní soupis se měnit nesmí. Funkce vrací výpis kopie a výpis původního soupisu.",
         "The assayer keeps a register of samples as records with a position and a weight. He used to add a new sample to the end of the copy. Now let it stand first in the copy with position 1 and move the others one place on. Make the moved records as new versions with with, the original register must not change. The function returns the listing of the copy and of the original register."),
        "Vzorky", common, common.replace("""    var kopie = soupis.ToList();
    kopie.Add(new Vzorek(kopie.Count + 1, novy));
""", """    var kopie = new List<Vzorek> { new Vzorek(1, novy) };
    kopie.AddRange(soupis.Select(v => v with { Poradi = v.Poradi + 1 }));
"""),
        [show([[3, 5], 7], ["1:7 2:3 3:5", "1:3 2:5"]), show([[2], 0], ["1:0 2:2", "1:2"]),
         hide([[], 5], ["1:5", ""], "prázdný soupis"), hide([[4, 4], 4], ["1:4 2:4 3:4", "1:4 2:4"], "stejné hmotnosti")],
        uses=[rule(r"\bwith\s*\{", "Posunuté záznamy vytvoř přes with.", "Make the moved records with with.")],
        hints=[("Zkus rozhodnout pořadí už při sestavování nové kopie: nejdřív nový vzorek, pak ostatní.", "Set the order as you build the new copy: the new sample first, then the others."),
               ("v with { Poradi = v.Poradi + 1 } vytvoří nový záznam a v starém nic nezmění.", "v with { Poradi = v.Poradi + 1 } makes a new record and leaves the old one alone.")])

    lang.write("r13_q05", "jeweler", ("Dvojí vosková tabulka", "Twin wax tablets"),
        ("Klenotnice opisuje rysky z jedné voskové tabulky na druhou a záporné hodnoty přitom nahrazuje nulou. První tabulka se měnit nesmí. Vrať pole dvou čísel: součet původních rysek a součet opsaných. Prázdná řada dá dvě nuly.",
         "The jeweller copies marks from one wax tablet to another and replaces negative values with zero as she goes. The first tablet must not change. Return an array of two numbers: the total of the original marks and the total of the copied ones. An empty row gives two zeroes."),
        "Soucty", "int[] Soucty(int[] rysky) {\n    return new int[2];\n}", code("""
            int[] Soucty(int[] rysky) {
                var kopie = rysky.ToList();
                for (int i = 0; i < kopie.Count; i++) {
                    if (kopie[i] < 0) kopie[i] = 0;
                }
                return new[] { rysky.Sum(), kopie.Sum() };
            }
        """), [show([[4, -1, 6]], [9, 10]), show([[-4]], [-4, 0]), hide([[]], [0, 0]), hide([[0, -3, 2]], [-1, 2])],
        hints=[("Kopie musí mít vlastní úložiště pro čísla.", "The copy needs its own storage for the numbers."),
               ("Prosté přiřazení pole jen přidá druhé jméno. ToList udělá nový seznam se stejnými čísly.", "Plain assignment of an array only adds a second name. ToList makes a new list with the same numbers.")])

    lang.write("r13_boss", "memsmith", ("Nový ceník pro výheň", "A new price list for the forge"),
        ("Mistr kovář chystá nový ceník a starý chce mít vedle něj. Z každé ceny udělej záznam s cenou a pevnou přirážkou a v nové verzi záznamu zlevni o slevu jen cenu, nejméně na nulu. Vrať pole dvou čísel: starý součet a nový součet, oba i s přirážkami. Žádné číslo na vstupu není záporné.",
         "The master smith is preparing a new price list and wants the old one beside it. Make a record with a price and a fixed surcharge from each price, and in a new version of the record discount the price alone, to no less than zero. Return an array of two numbers: the old total and the new total, both with surcharges. No input number is negative."),
        "Ceniky", "int[] Ceniky(int[] ceny, int sleva, int prirazka) {\n    return new int[2];\n}", code("""
            int[] Ceniky(int[] ceny, int sleva, int prirazka) {
                int puvodni = 0;
                int novy = 0;
                foreach (int cena in ceny) {
                    var zaklad = new Polozka(cena, prirazka);
                    var zlevnena = zaklad with { Cena = Math.Max(0, cena - sleva) };
                    puvodni += zaklad.Cena + zaklad.Prirazka;
                    novy += zlevnena.Cena + zlevnena.Prirazka;
                }
                return new[] { puvodni, novy };
            }
            record Polozka(int Cena, int Prirazka);
        """), [show([[10, 4], 3, 2], [18, 12]), show([[2, 6, 0], 5, 1], [11, 4]),
               hide([[], 7, 3], [0, 0]), hide([[5], 5, 0], [5, 0]), hide([[7, 1], 0, 1], [10, 10])],
        hints=[("Sečti oba ceníky zvlášť. I když sleva cenu smaže celou, přirážka zůstává.",
                "Add up the two price lists separately. Even when the discount wipes out a price, the surcharge stays."),
               ("Zlevněnou verzi udělá with a Math.Max nepustí cenu pod nulu.", "A with expression makes the discounted version and Math.Max keeps the price from going below zero.")])

    def field(desc, entry, source, broken, good, tests):
        solution = code(source)
        lang.field(13, desc, entry, solution.replace(good, broken, 1), solution, tests)

    field(("Po změně kopie musí funkce vrátit původní rysku.", "After the copy changes, the function must return the original mark."), "Ryska", """
        int Ryska(int n) {
            var a = new Merka();
            a.Cislo = n;
            var b = a;
            b.Cislo++;
            return a.Cislo;
        }
        struct Merka { public int Cislo; }
    """, "class Merka", "struct Merka", [show([4], 4), show([2], 2), hide([0], 0)])
    field(("V nové verzi záznamu zvětši šířku o dva. Vrať novou šířku.",
           "Widen the record's new version by two. Return the new width."), "Sirka", """
        int Sirka(int n) {
            var kus = new Plisek(n, 5);
            var novy = kus with { Sirka = n + 2 };
            return novy.Sirka;
        }
        record Plisek(int Sirka, int Vyska);
    """, "Vyska = n + 2", "Sirka = n + 2", [show([3], 5), show([10], 12), hide([0], 2)])
    field(("Změna v kopii seznamu nesmí zasáhnout originál. Vrať první číslo z původního seznamu.",
           "A change in the list copy must not reach the original. Return the first number of the original list."), "Puvodni", """
        int Puvodni(int n) {
            var a = new List<int> { n };
            var b = a.ToList();
            b[0] = 0;
            return a[0];
        }
    """, "var b = a;", "var b = a.ToList();", [show([4], 4), show([7], 7), hide([0], 0)])
    field(("Do nové verze vzorku zapiš hmotnost n a číslo pečeti nech být. Vrať součet obou.",
           "Write weight n into the new version of the sample and leave the seal number alone. Return the sum of the two."), "Pecet", """
        int Pecet(int n, int znak) {
            var kus = new Vzorek(1, znak);
            var novy = kus with { Hmotnost = n };
            return novy.Hmotnost + novy.Znak;
        }
        record Vzorek(int Hmotnost, int Znak);
    """, "Znak = n", "Hmotnost = n", [show([6, 2], 8), show([10, 3], 13), hide([0, 0], 0)])
    field(("Dva odkazy mají sdílet stejný objekt. Po zvýšení přes jeden vrať počet přes druhý.",
           "Two references should share one object. Increase the count through one and return it through the other."), "Pridano", """
        int Pridano(int n) {
            var a = new Bedna { Pocet = n };
            var b = a;
            b.Pocet++;
            return a.Pocet;
        }
        class Bedna { public int Pocet; }
    """, "struct Bedna", "class Bedna", [show([6], 7), show([3], 4), hide([0], 1)])


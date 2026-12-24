"""Kovárna paměti: samostatná pracovní kopie."""
from kit import code, hide, show


def fill(lang):
    lang.demo("r13_q01", "assayer", ("Ryska na zkušebním odlitku", "A mark on the test casting"),
        ("Zkoušeč si zapíše míru do struktury a zkopíruje ji. Sleduj starou rysku po změně kopie.",
         "The assayer writes the measurement into a struct and copies it. Watch the original mark after the copy changes."),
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
        ("Klenotnice zkusí v kopii záznamu jinou hmotnost, ale původní údaj se mění s ní. Vrať původní hmotnost. Vzor má po zkoušce zůstat stejný, i když je jedna z hmotností nula.",
         "The jeweller tries a different weight in the copy, but the original changes too. Return the original weight. The original must stay intact even when either weight is zero."),
        "Zkouska", source, source.replace("class Odlitek", "struct Odlitek"),
        [show([8, 3], 8), show([3, 8], 3), hide([0, 9], 0), hide([6, 0], 6)],
        hints=[("Typ záznamu rozhoduje, co přiřazení zkopíruje.", "The record's type determines what assignment copies.")])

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
        int[] Vzorky(int[] puvodni, int novy) {
            var kopie = puvodni.ToList();
            kopie.Add(novy);
            return kopie.ToArray();
        }
    """)
    lang.modify("r13_q04", "assayer", ("Vzorek na první místo", "The sample goes first"),
        ("Zkoušeč přechází na nový soupis. Dřív přidával vzorek na konec kopie. Nyní vrať kopii s novým vzorkem na začátku a původním pořadím zbytku. Prázdný soupis pak bude mít jednu položku.",
         "The assayer is switching to a new register. He used to add a sample to the end of the copy. Return a copy with the new sample first and the other items in their original order. An empty inventory will then hold one item."),
        "Vzorky", common, code("""
            int[] Vzorky(int[] puvodni, int novy) {
                var kopie = new List<int> { novy };
                foreach (int vzorek in puvodni) kopie.Add(vzorek);
                return kopie.ToArray();
            }
        """),
        [show([[3, 5], 7], [7, 3, 5]), show([[2], 0], [0, 2]), hide([[], 5], [5]), hide([[4, 4], 4], [4, 4, 4])],
        hints=[("Zkus rozhodnout pořadí už při sestavování nové kopie.", "Try setting the order as you build the new copy.")])

    lang.write("r13_q05", "jeweler", ("Dvojí vosková tabulka", "Twin wax tablets"),
        ("Do nové kopie seznamu změň všechna záporná čísla na nulu. Vrať součet původního seznamu a součet změněné kopie jako dvouprvkové pole. Prázdný seznam dává dvě nuly.",
         "Make a new list copy and replace every negative value with zero. Return the original sum and the adjusted sum as a two-element array. An empty list gives two zeroes."),
        "Soucty", "int[] Soucty(int[] rysky) {\n    return new int[2];\n}", code("""
            int[] Soucty(int[] rysky) {
                var kopie = rysky.ToList();
                for (int i = 0; i < kopie.Count; i++) {
                    if (kopie[i] < 0) kopie[i] = 0;
                }
                return new[] { rysky.Sum(), kopie.Sum() };
            }
        """), [show([[4, -1, 6]], [9, 10]), show([[-4]], [-4, 0]), hide([[]], [0, 0]), hide([[0, -3, 2]], [-1, 2])],
        hints=[("Kopie musí mít vlastní úložiště pro čísla.", "The copy needs its own storage for the numbers.")])

    lang.write("r13_boss", "memsmith", ("Nový ceník pro výheň", "A new price list for the forge"),
        ("Pro každou původní cenu vytvoř záznam s cenou a pevnou přirážkou. V nové verzi záznamu zlevni jen cenu o slevu. Cena nesmí klesnout pod nulu. Vrať pole obsahující nejprve součet původních částek včetně přirážek a potom nový součet. Ceny, sleva i přirážka jsou nezáporné.",
         "For each original price make a record with its price and a fixed surcharge. In a new version of the record, discount the price alone. It cannot fall below zero. Return an array with the original total including surcharges first and the new total second. Prices, the discount and the surcharge are nonnegative."),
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
        hints=[("Sečti oba ceníky zvlášť. Položka pod hranicí slevy má pořád přirážku.",
                "Add the two price lists separately. An item below the discount threshold still has its surcharge.")])

    def field(desc, entry, source, broken, good, tests):
        solution = code(source)
        lang.field(13, desc, entry, solution.replace(good, broken, 1), solution, tests)

    field(("Vrať původní rysku i po změně kopie.", "Return the original mark after altering the copy."), "Ryska", """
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
    field(("Oprav kopii seznamu a vrať první číslo z původního seznamu.",
           "Change the list copy and return the first number from the original list."), "Puvodni", """
        int Puvodni(int n) {
            var a = new List<int> { n };
            var b = a.ToList();
            b[0] = 0;
            return a[0];
        }
    """, "var b = a;", "var b = a.ToList();", [show([4], 4), show([7], 7), hide([0], 0)])
    field(("Vrať novou hmotnost a zachovej původní číslo pečeti. Sečti tyto dvě hodnoty.",
           "Return the new weight plus the unchanged seal number."), "Pecet", """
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


"""Dílna: opravy hraničních chyb a zkoušky na vadných verzích."""
from kit import check_code, code, hide, show


def fill(lang):
    lang.demo("r15_q01", "tester", ("Zkušební zdvih", "A test lift"),
        ("Při zkoušce zvedáku dosadíš jedno závaží a porovnáš výsledek s očekáváním. Spusť svitek a sleduj hlášení.",
         "To test the jack, try one weight and compare the result with your expectation. Run the scroll and watch the message."),
        code("""
            int Zdvih(int otocky) { return otocky * 3; }
            if (Zdvih(4) != 12) throw new Exception("zdvih");
            Console.WriteLine("OK");
        """), hints=[("Výjimka označí neúspěšnou zkoušku.", "An exception marks a failing check.")])

    source = code("""
        bool Brzda(int metry, int mez) {
            return metry > mez;
        }
    """)
    lang.fix("r15_q02", "inspector", ("Brzda na hranici", "A brake at the boundary"),
        ("Inspektorka chce sepnout brzdu od dané meze včetně. Vrať true při překročení i přesně na mezi. Obě vzdálenosti jsou nezáporné.",
         "The inspector wants the brake to engage at or beyond the given threshold. Return true above and exactly at the threshold. Both distances are nonnegative."),
        "Brzda", source, source.replace("metry > mez", "metry >= mez"),
        [show([8, 8], True), show([6, 8], False), hide([9, 8], True), hide([0, 0], True)],
        hints=[("Zkus vstup, kde obě čísla mají stejnou hodnotu.", "Try an input where both numbers are equal.")])

    source = code("""
        int Zuby(int[] otisky) {
            int soucet = 0;
            for (int i = 0; i < otisky.Length - 1; i++) soucet += otisky[i];
            return soucet;
        }
    """)
    lang.fix("r15_q03", "mechanic", ("Zapomenutý zub", "The missing tooth"),
        ("Mechanik sečte počty zubů na jednotlivých kolech. Jeden otisk se z výpočtu ztrácí. Vrať součet všech položek. Bez kol je součet nula.",
         "The mechanic adds the tooth counts of the gears. One impression is dropped from the calculation. Return the sum of all entries, or zero when there are no gears."),
        "Zuby", source, source.replace("otisky.Length - 1", "otisky.Length"),
        [show([[4, 6, 9]], 19), show([[5]], 5), hide([[]], 0), hide([[0, 3]], 3)],
        hints=[("Který index má poslední otisk? Dostane se k němu tělo cyklu?",
                "What index holds the last impression? Does the loop body reach it?")])

    source = code("""
        int[] Rozmery(int[] kusy) {
            var platne = new List<int>();
            foreach (int kus in kusy) {
                if (kus >= 0) platne.Add(kus);
            }
            return platne.ToArray();
        }
    """)
    lang.modify("r15_q04", "toolmaster", ("Průchod šablonou", "Through the gauge"),
        ("Stará šablona přijímá všechny nezáporné rozměry. Nová propustí jen kladné rozměry nejvýš 12. Vrať je v původním pořadí a zachovej opakování. Prázdný vstup dá prázdné pole.",
         "The old gauge accepts all nonnegative sizes. The new one admits only positive sizes up to 12. Return them in input order and keep duplicates. Empty input gives an empty array."),
        "Rozmery", source, source.replace("kus >= 0", "kus > 0 && kus <= 12"),
        [show([[13, 0, 9, 12]], [9, 12]), show([[8, 8, 1]], [8, 8, 1]), hide([[]], []), hide([[-1, 0, 13]], [])],
        hints=[("Zkouška má dvě různé meze. Zkus číslo přesně na každé z nich.", "The rule has two limits. Try a value right on each one.")])

    source = code("""
        double Otacky(int draha, int sekundy) {
            if (sekundy == 0) return 0;
            return draha / sekundy;
        }
    """)
    lang.fix("r15_q05", "tester", ("Ztracená desetina", "The missing fraction"),
        ("Zkušebna potřebuje rychlost i s desetinnou částí. Vrať dráhu dělenou časem. Při nulovém čase vrať nulu.",
         "The testing bench needs a rate with its fractional part. Return distance divided by time. Return zero when time is zero."),
        "Otacky", source, source.replace("draha / sekundy", "(double)draha / sekundy"),
        [show([11, 4], 2.75), show([8, 2], 4.0), hide([9, 0], 0.0), hide([1, 8], 0.125)],
        hints=[("Typ výsledku metody sám operandy při dělení nezmění.",
                "The method's return type does not change the operand types during division.")])

    def tests(quest, giver, title, story, correct, faulty, checks, hint, *, method, delegate, args, call):
        # Editor překládá šablonu i bez přípravku. Každý test dosadí vlastní verzi dílu.
        empty = "false" if method.startswith("bool ") else "0"
        adapter = (f"\nstatic class Zkusebna {{\n    public static {delegate} Verze = {args} => {empty};\n}}\n"
                   f"{method} {{ return Zkusebna.Verze.Invoke({call}); }}\n")
        jmeno = method.split()[1].split("(")[0]

        def fixture(source):
            return (source.replace(jmeno + "(", "VerzeDilu(")
                    + f"\nZkusebna.Verze = {args} => VerzeDilu({call});\n")

        lang.write(quest, giver, title, story,
            "Zkus", "void Zkus() {\n    // Doplň kontroly.\n}\n" + adapter, code(checks) + adapter,
            [check_code(fixture(correct), False, "správná verze")] + [
                check_code(fixture(source), True, label, visible=index == 0)
                for index, (source, label) in enumerate(faulty)
            ], hints=[hint])

    seal = "bool Zavreno(int mezera) { return mezera <= 2; }"
    tests("r15_q06", "mechanic", ("Zkoušky těsnění", "Seal tests"),
        ("Napiš do Zkus kontroly pro Zavreno. Dostane nezápornou mezeru. Vrací true do dvou milimetrů včetně, nad dva vrací false. Při chybném výsledku vyhoď výjimku. Správný kód musí projít.",
         "Write checks for Zavreno in Zkus. It receives a nonnegative gap. It returns true up to and including two millimetres and false above two. Throw an exception on a wrong result. The correct code must pass."),
        seal, [(seal.replace("<= 2", "< 2"), "hranice dvě"),
               (seal.replace("mezera <= 2", "true"), "nikdy nehlásí mezeru")], """
            void Zkus() {
                if (!Zavreno(2)) throw new Exception("hranice");
                if (Zavreno(3)) throw new Exception("mezera");
            }
        """, ("Zkus obě strany hranice a hodnotu přímo na mezi.",
              "Test both sides of the boundary, including the boundary itself."),
        method="bool Zavreno(int mezera)", delegate="Func<int, bool>", args="mezera", call="mezera")

    amount = code("""
        int Vymet(int[] cisla) {
            return cisla.Where(n => n > 0).Sum();
        }
    """)
    tests("r15_q07", "inspector", ("Čistý popelník", "A clean ash tray"),
        ("Ověř metodu Vymet, která sčítá pouze kladné kusy uhlí. Prázdné pole dává nulu a opakované kladné hodnoty se započítají pokaždé. Chybný výsledek ohlas výjimkou z metody Zkus.",
         "Test Vymet, which adds only positive pieces of coal. An empty array gives zero and repeated positive values count every time. Report a wrong result by throwing from Zkus."),
        amount, [(amount.replace("cisla.Where(n => n > 0).Sum()", "cisla.Sum()"), "záporná položka"),
                 (amount.replace("return cisla.Where(n => n > 0).Sum();",
                                 "return cisla.Length == 0 ? 1 : cisla.Where(n => n > 0).Sum();"), "prázdný vstup")], """
            void Zkus() {
                if (Vymet(new[] { 4, -2, 4 }) != 8) throw new Exception("kladne kusy");
                if (Vymet(new int[0]) != 0) throw new Exception("prazdno");
            }
        """, ("Jedna zkouška by měla mít prázdné pole. Do druhé dej kladná i záporná čísla.",
              "Use an empty array in one check. Include both positive and negative values in another."),
        method="int Vymet(int[] cisla)", delegate="Func<int[], int>", args="cisla", call="cisla")

    fixture = code("""
        int Odpad(int[] kusy, int mez) {
            int hmotnost = 0;
            foreach (int kus in kusy) {
                if (kus > mez) hmotnost += kus - mez;
            }
            return hmotnost;
        }
    """)
    tests("r15_boss", "toolmaster", ("Přejímka hoblovacího stroje", "Acceptance tests for the planer"),
        ("Odpad dostává délky kusů a nezápornou mez. Pro každý kus delší než mez sečte jen část přesahující mez. Kratší a přesně dlouhé kusy nic nepřidají. Prázdné pole dává nulu. Napiš Zkus tak, aby spolehlivě odhalila odlišný výsledek pomocí výjimky.",
         "Odpad receives piece lengths and a nonnegative limit. For each piece longer than the limit, it adds only the excess. Shorter pieces and exact fits add nothing. Empty input gives zero. Write Zkus to detect wrong results by throwing an exception."),
        fixture, [(fixture.replace("hmotnost += kus - mez", "hmotnost += kus"), "počítá celou délku"),
                  (fixture.replace("if (kus > mez) ", ""), "odečítá i kratší kusy"),
                  (fixture.replace("int hmotnost = 0;", "int hmotnost = kusy.Length == 0 ? 1 : 0;"), "prázdný vstup")], """
            void Zkus() {
                if (Odpad(new[] { 7, 4, 2 }, 4) != 3) throw new Exception("presah");
                if (Odpad(new[] { 8, 9 }, 4) != 9) throw new Exception("soucet");
                if (Odpad(new int[0], 4) != 0) throw new Exception("prazdno");
            }
        """, ("Vyzkoušej případ s různými kusy v jednom běhu a případ, kdy není co hoblovat.",
              "Try different kinds of pieces in the same run and a case with nothing to plane."),
        method="int Odpad(int[] kusy, int mez)", delegate="Func<int[], int, int>", args="(kusy, mez)", call="kusy, mez")

    def field(desc, entry, source, broken, good, samples):
        solution = code(source)
        lang.field(15, desc, entry, solution.replace(good, broken, 1), solution, samples)

    field(("Vrať počet sudých zubů v poli.", "Count even teeth in the array."), "Sude", """
        int Sude(int[] zuby) {
            return zuby.Count(zub => zub % 2 == 0);
        }
    """, "== 1", "== 0", [show([[2, 3, 5]], 1), show([[0, 4]], 2), hide([[]], 0)])
    field(("Vrať délku prvního kusu. Bez kusů vrať −1.", "Return the first piece's length, or −1 for no pieces."), "Prvni", """
        int Prvni(int[] kusy) {
            return kusy.Length == 0 ? -1 : kusy[0];
        }
    """, "kusy[1]", "kusy[0]", [show([[7]], 7), show([[2, 4]], 2), hide([[]], -1)])
    field(("Tři kusy tvoří úplný balík. Vrať počet nebalených kusů.",
           "Three pieces make a full pack. Return the unpacked pieces."), "Nepobalene", """
        int Nepobalene(int n) {
            return n % 3;
        }
    """, "n / 3", "n % 3", [show([5], 2), show([6], 0), hide([0], 0)])
    field(("Vrať nejvyšší dovolený zdvih pro vstupní hodnotu. Limit je osm.",
           "Return the supplied lift capped at eight."), "Zdvih", """
        int Zdvih(int n) {
            return Math.Min(n, 8);
        }
    """, "Math.Max", "Math.Min", [show([6], 6), show([12], 8), hide([8], 8)])
    field(("Dvojici měření uznej, právě když se shodují.",
           "Accept the pair of readings exactly when they match."), "Uznej", """
        bool Uznej(int a, int b) {
            return a == b;
        }
    """, "a != b", "a == b", [show([4, 4], True), show([4, 9], False), hide([0, 0], True)])


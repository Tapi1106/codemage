"""Mistrovské dílo: načtení, kontrola a přehled pro Radu."""
from kit import code, hide, show


RECORD = "record Vydaj(string Cech, int Castka);\n"
READ = code("""
    Vydaj Precti(string radek) {
        var pole = radek.Split(':');
        if (pole.Length != 2 || pole[0].Length == 0) throw new FormatException("tvar zapisu");
        int castka = int.Parse(pole[1]);
        if (castka < 0) throw new FormatException("zaporna castka");
        return new Vydaj(pole[0], castka);
    }
""")
APPROVAL = code("""
    interface IPravidlo {
        bool Prijmi(Vydaj vydaj);
    }

    class Limit : IPravidlo {
        private int mez;
        public Limit(int mez) { this.mez = mez; }

        public bool Prijmi(Vydaj vydaj) {
            return vydaj.Castka <= mez;
        }
    }
""")


def fill(lang):
    source = code("""
        string Doklad(string radek) {
            var vydaj = Precti(radek);
            return $"{vydaj.Cech}:{vydaj.Castka}";
        }

        Vydaj Precti(string radek) {
            var pole = radek.Split(':');
            return new Vydaj(pole[0], int.Parse(pole[0]));
        }
    """) + RECORD
    lang.fix("r17_q01", "grandmaster", ("První list evidence", "The first page of the register"),
        ("Rada zapisuje platné řádky ve tvaru cech:částka. Oprav načtení do záznamu Vydaj a vrať stejný štítek s částkou v běžném zápisu bez úvodních nul. Částka je nezáporná a vejde se do int.",
         "The Council records valid lines as guild:amount. Fix the read into Vydaj and return the same label with the amount in ordinary decimal form, without leading zeroes. The amount is nonnegative and fits in an int."),
        "Doklad", source, source.replace("int.Parse(pole[0])", "int.Parse(pole[1])"),
        [show(["kovari:007"], "kovari:7"), show(["pesari:12"], "pesari:12"), hide(["pisari:0"], "pisari:0")],
        hints=[("Podívej se, která část za rozdělením nese číslo.", "Look for the part that contains the number after splitting.")])

    source = code("""
        string Stav(string radek, int mez) {
            try {
                var vydaj = Precti(radek);
                return vydaj.Cech;
            } catch (FormatException) {
                return "CHYBA";
            }
        }
    """)
    lang.modify("r17_q02", "artisan", ("Druhý list evidence", "The second page of the register"),
        ("Předchozí metoda už zpracuje tvar cech:částka a místo vadného záznamu vrátí CHYBA. Rada přidala nezáporný limit. Použij připravené IPravidlo a vrať NAD LIMIT při částce nad mezí. Při shodě s mezí má zůstat jméno cechu. Čísla se vejdou do int.",
         "The existing method reads guild:amount and returns CHYBA for an invalid entry. The Council has added a nonnegative limit. Use the supplied IPravidlo and return NAD LIMIT for amounts above it. At the limit return the guild name. Numbers fit in an int."),
        "Stav", source + READ + RECORD + APPROVAL, code("""
            string Stav(string radek, int mez) {
                try {
                    var vydaj = Precti(radek);
                    IPravidlo pravidlo = new Limit(mez);
                    return pravidlo.Prijmi(vydaj) ? vydaj.Cech : "NAD LIMIT";
                } catch (FormatException) {
                    return "CHYBA";
                }
            }
        """) + READ + RECORD + APPROVAL,
        [show(["kovari:12", 8], "NAD LIMIT"), show(["pisari:7", 7], "pisari"),
         hide([":4", 9], "CHYBA"), hide(["kovari:-1", 0], "CHYBA"), hide(["lucistnici:0", 0], "lucistnici")],
        hints=[("Metoda Prijmi v připraveném pravidle už zná přesnou mez.",
                "The supplied rule's Prijmi method already knows the exact cutoff.")])

    lang.write("r17_boss", "grandmaster", ("Přehled vydaný Radě", "The report for the Council"),
        ("Doplň poslední list evidence. Z řádků cech:částka přijmi jen platné nezáporné částky do meze včetně. Vadné řádky a zamítnuté částky spočítej zvlášť. Na první položku výstupního pole dej CHYBY:počet, na druhou ZAMITNUTO:počet. Pak přidej štítky cech:součet pouze pro přijaté cechy. Seřaď je podle součtu od největšího a při shodě zachovej pořadí prvního přijatého záznamu. Čísla i součty se vejdou do int.",
         "Complete the final page. In guild:amount lines, accept only valid nonnegative amounts up to and including the limit. Count invalid lines and rejected amounts separately. Start the output with CHYBY:count, then ZAMITNUTO:count. Add guild:total labels for accepted guilds only, largest total first and with ties in order of first accepted entry. Numbers and totals fit in an int."),
        "Rada", "string[] Rada(string[] radky, int mez) {\n    return new string[0];\n}\n" + READ + RECORD + APPROVAL,
        code("""
            string[] Rada(string[] radky, int mez) {
                var vydaje = new Dictionary<string, int>();
                var cechy = new List<string>();
                IPravidlo pravidlo = new Limit(mez);
                int chyby = 0;
                int zamitnuto = 0;
                foreach (string radek in radky) {
                    try {
                        var vydaj = Precti(radek);
                        if (!pravidlo.Prijmi(vydaj)) {
                            zamitnuto++;
                            continue;
                        }
                        if (!vydaje.TryGetValue(vydaj.Cech, out int castka)) {
                            cechy.Add(vydaj.Cech);
                        }
                        vydaje[vydaj.Cech] = castka + vydaj.Castka;
                    } catch (FormatException) {
                        chyby++;
                    }
                }
                var prehled = new List<string> { $"CHYBY:{chyby}", $"ZAMITNUTO:{zamitnuto}" };
                foreach (string cech in cechy.OrderByDescending(c => vydaje[c])) {
                    prehled.Add($"{cech}:{vydaje[cech]}");
                }
                return prehled.ToArray();
            }
        """) + READ + RECORD + APPROVAL,
        [show([["A:2", "B:5", "A:3", "C:9", "prazdno"], 6], ["CHYBY:1", "ZAMITNUTO:1", "A:5", "B:5"]),
         show([["K:2", "M:3", "K:2"], 3], ["CHYBY:0", "ZAMITNUTO:0", "K:4", "M:3"]),
         hide([[], 0], ["CHYBY:0", "ZAMITNUTO:0"]),
         hide([["A:1", "B:0", "A:0", ":2", "C:-1"], 0], ["CHYBY:2", "ZAMITNUTO:1", "B:0", "A:0"]),
         hide([["C:50", "R:10"], 2], ["CHYBY:0", "ZAMITNUTO:2"])],
        hints=[("Každý řádek musí skončit právě jednou cestou: v součtu, mezi odmítnutými nebo mezi vadnými.",
                "Each line must end up in exactly one place: a total, the rejected count or the invalid count."),
               ("Seznam prvních přijatých cechů zachová pořadí při stejném součtu.",
                "A list of first accepted guilds preserves order when totals tie.")])

    def field(desc, entry, source, broken, good, tests):
        solution = code(source)
        lang.field(17, desc, entry, solution.replace(good, broken, 1), solution, tests)

    field(("Vrať částku z pozičního záznamu. Cech i n mohou být prázdný řetězec a nula.",
           "Return the amount from the positional record. The guild may be empty and n may be zero."), "Vydano", """
        int Vydano(string cech, int n) {
            var vydaj = new Vydaj(cech, n);
            return vydaj.Castka;
        }
        record Vydaj(string Cech, int Castka);
    """, "vydaj.Cech.Length", "vydaj.Castka", [show(["A", 9], 9), show(["B", 2], 2), hide(["", 0], 0)])
    field(("Vrať true pro částku do limitu včetně. Částky i mez jsou nezáporné.",
           "Return true if the amount is at or below the limit. Amounts and limit are nonnegative."), "Vejde", """
        bool Vejde(int castka, int mez) {
            return castka <= mez;
        }
    """, "castka < mez", "castka <= mez", [show([7, 7], True), show([9, 7], False), hide([0, 0], True)])
    field(("Přečti částku. U vadného textu vrať −1.", "Read the amount. Return −1 for invalid text."), "Castka", """
        int Castka(string text) {
            try { return int.Parse(text); }
            catch (FormatException) { return -1; }
        }
    """, "return 0;", "return -1;", [show(["17"], 17), show(["neni"], -1), hide([""], -1)])
    field(("Vrať názvy přijatých cechů, tedy názvy delší než nula znaků.",
           "Return accepted guild names, those with more than zero characters."), "Cechy", """
        string[] Cechy(string[] nazvy) {
            return nazvy.Where(n => n.Length > 0).ToArray();
        }
    """, "n.Length >= 0", "n.Length > 0", [show([["A", ""]], ["A"]), show([["B", "C"]], ["B", "C"]), hide([[""]], [])])
    field(("Vrať štítek se součtem dvou částek, například K:9.",
           "Return a label with the sum of two amounts, for example K:9."), "Stitek", """
        string Stitek(string cech, int a, int b) {
            return $"{cech}:{a + b}";
        }
    """, "{a - b}", "{a + b}", [show(["K", 4, 5], "K:9"), show(["M", 8, 2], "M:10"), hide(["A", 0, 0], "A:0")])


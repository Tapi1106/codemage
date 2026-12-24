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
        ("Rada vede výdaje na řádcích ve tvaru cech:částka a ty všechny jsou platné. Načítání do záznamu Vydaj ale čte částku ze špatného místa. Oprav ho, ať funkce vrátí stejný řádek, jen s částkou bez úvodních nul. Částka není záporná a vejde se do int.",
         "The Council keeps expenses as lines shaped guild:amount, all of them valid. Reading into the record Vydaj takes the amount from the wrong place. Fix it so the function returns the same line, only with no leading zeroes in the amount. The amount is not negative and fits in an int."),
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
        ("Metoda Stav už přečte řádek cech:částka, vrátí jméno cechu a pro vadný řádek CHYBA. Rada teď zavedla limit, který není záporný. Použij připravené rozhraní IPravidlo s třídou Limit: pro částku nad mezí vrať NAD LIMIT, částka přesně na mezi ještě projde. Čísla se vejdou do int.",
         "The method Stav already reads a guild:amount line, returns the guild name and CHYBA (error) for an invalid line. The Council has now set a limit, which is not negative. Use the supplied IPravidlo interface with its Limit class: return NAD LIMIT (over limit) for an amount above it, while an amount exactly at the limit still passes. Numbers fit in an int."),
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
        ("Zbývá poslední list evidence. Z řádků cech:částka přijmi ty, které jdou přečíst a jejichž částka je nejvýš mez. Zvlášť spočítej vadné řádky a zvlášť zamítnuté částky. Výsledkem je pole textů: nejdřív CHYBY:počet, potom ZAMITNUTO:počet a za nimi cech:součet pro každý cech, který má aspoň jednu přijatou částku. Cechy seřaď od největšího součtu, při shodě dřív ten, který byl přijat dřív. Čísla i součty se vejdou do int.",
         "One page of the register remains. From the guild:amount lines accept those that can be read and whose amount is at most the limit. Count invalid lines and rejected amounts separately. The result is an array of texts: first CHYBY:count (errors), then ZAMITNUTO:count (rejected) and after them guild:total for every guild with at least one accepted amount. Order the guilds by total, largest first, and on a tie the one accepted earlier. Numbers and totals fit in an int."),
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

    field(("Vrať částku ze záznamu Vydaj. Cech může být prázdný text a částka nula.",
           "Return the amount from the record Vydaj. The guild may be an empty text and the amount zero."), "Vydano", """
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
    field(("Přečti částku z textu. Když v něm číslo není, vrať -1.", "Read the amount from the text. When it holds no number, return -1."), "Castka", """
        int Castka(string text) {
            try { return int.Parse(text); }
            catch (FormatException) { return -1; }
        }
    """, "return 0;", "return -1;", [show(["17"], 17), show(["neni"], -1), hide([""], -1)])
    field(("Z názvů cechů vrať jen ty, které nejsou prázdné.",
           "From the guild names return only those that are not empty."), "Cechy", """
        string[] Cechy(string[] nazvy) {
            return nazvy.Where(n => n.Length > 0).ToArray();
        }
    """, "n.Length >= 0", "n.Length > 0", [show([["A", ""]], ["A"]), show([["B", "C"]], ["B", "C"]), hide([[""]], [])])
    field(("Vrať štítek ve tvaru cech:součet obou částek, například K:9.",
           "Return a label shaped like guild:sum of the two amounts, for example K:9."), "Stitek", """
        string Stitek(string cech, int a, int b) {
            return $"{cech}:{a + b}";
        }
    """, "{a - b}", "{a + b}", [show(["K", 4, 5], "K:9"), show(["M", 8, 2], "M:10"), hide(["A", 0, 0], "A:0")])


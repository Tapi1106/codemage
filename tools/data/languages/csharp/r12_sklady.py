"""Sklady: podle pořadí a podle značky."""
from kit import code, hide, show


def fill(lang):
    lang.demo("r12_q01", "dispatcher", ("Vozíky podle příchodu", "Carts in arrival order"),
        ("Dispečer připíše dva vozíky do fronty. Sleduj, který vyjede první.",
         "The dispatcher puts two carts in the queue. Watch which one leaves first."),
        code("""
            var fronta = new Queue<int>();
            fronta.Enqueue(31);
            fronta.Enqueue(24);
            Console.WriteLine(fronta.Dequeue());
        """), hints=[("Dequeue odebere nejstarší položku.", "Dequeue removes the oldest item.")])

    lang.fix("r12_q02", "accountant", ("Pečeti do inventury", "Seals for the stocktake"),
        ("Účetní počítá různé pečeti. Vrať počet různých čísel v poli. Prázdný soupis má nulu.",
         "The accountant counts distinct seals. Return the number of different integers in the array. An empty inventory gives zero."),
        "Peceti", code("""
            int Peceti(int[] cisla) {
                var peceti = new HashSet<int>();
                foreach (int cislo in cisla) peceti.Add(cislo);
                return cisla.Length;
            }
        """), code("""
            int Peceti(int[] cisla) {
                var peceti = new HashSet<int>();
                foreach (int cislo in cisla) peceti.Add(cislo);
                return peceti.Count;
            }
        """), [show([[8, 8, 3]], 2), show([[9, 2, 1]], 3), hide([[]], 0), hide([[0, 0]], 1)],
        hints=[("Která proměnná už neobsahuje opakované pečeti?", "Which variable already holds the seals without repeats?")])

    lang.write("r12_q03", "clerk", ("Otisk na bedně", "A stamp on the crate"),
        ("Písař hledá konkrétní značku. Vrať počet jejích výskytů v poli, při absenci vrať nulu. Metoda TryGetValue přečte hodnotu do parametru out a oznámí, zda klíč existuje.",
         "The clerk is looking for a particular mark. Count its occurrences in the array, returning zero if absent. TryGetValue reads a value into an out parameter and reports whether the key exists."),
        "Cetnost", "int Cetnost(int[] znacky, int hledana) {\n    return 0;\n}", code("""
            int Cetnost(int[] znacky, int hledana) {
                var pocty = new Dictionary<int, int>();
                foreach (int znacka in znacky) {
                    pocty.TryGetValue(znacka, out int pocet);
                    pocty[znacka] = pocet + 1;
                }
                pocty.TryGetValue(hledana, out int vysledek);
                return vysledek;
            }
        """), [show([[2, 4, 2, 8], 2], 2), show([[3, 5], 8], 0), hide([[], 0], 0), hide([[0, 3, 3, 0], 3], 2)],
        hints=[("Klíč je značka, hodnota je její dosavadní počet.", "Use the mark as the key and its running count as the value.")])

    lang.modify("r12_q04", "dispatcher", ("Vrácený lístek", "The returned ticket"),
        ("Dispečer ukládal lístky na hromádku. Teď je musí odbavovat od nejstaršího. Vrať číslo prvního odbaveného lístku. Prázdné pole znamená −1.",
         "The dispatcher used to stack tickets. Now they must be handled oldest first. Return the first ticket served, or −1 for an empty array."),
        "Odbav", code("""
            int Odbav(int[] listky) {
                var hromada = new Stack<int>();
                foreach (int listek in listky) hromada.Push(listek);
                return hromada.Count == 0 ? -1 : hromada.Pop();
            }
        """), code("""
            int Odbav(int[] listky) {
                var fronta = new Queue<int>();
                foreach (int listek in listky) fronta.Enqueue(listek);
                return fronta.Count == 0 ? -1 : fronta.Dequeue();
            }
        """), [show([[41, 5, 6]], 41), show([[7]], 7), hide([[]], -1), hide([[0, 3]], 0)],
        hints=[("Zásobník má nahoře poslední lístek. Která kolekce začíná od nejstaršího?", "A stack keeps the last ticket on top. Which collection begins with the oldest?")])

    lang.write("r12_q05", "quartermaster", ("Složené přepravky", "Nested crates"),
        ("Skladmistr si značí otevření přepravky kladným číslem a její zavření stejným záporným číslem. Zavřít lze jen naposled otevřenou přepravku. Vstup nemá nuly. Vrať, zda jsou nakonec všechny zavřené. Prázdný záznam je v pořádku.",
         "The quartermaster marks opening a crate with a positive number and closing it with its negative. Only the most recently opened crate can close. The input contains no zeroes. Return whether all crates end closed. An empty record is valid."),
        "Uzavreno", "bool Uzavreno(int[] ruch) {\n    return false;\n}", code("""
            bool Uzavreno(int[] ruch) {
                var otevrene = new Stack<int>();
                foreach (int krok in ruch) {
                    if (krok > 0) otevrene.Push(krok);
                    else if (otevrene.Count == 0 || otevrene.Pop() != -krok) return false;
                }
                return otevrene.Count == 0;
            }
        """), [show([[2, 5, -5, -2]], True), show([[2, 5, -2, -5]], False), hide([[]], True), hide([[-1]], False), hide([[3]], False)],
        hints=[("Při zavírání porovnej číslo se značkou nahoře na hromádce.", "When closing, compare the number with the mark at the top of the stack.")])

    lang.write("r12_boss", "quartermaster", ("Vozíky bez dvojí výpravy", "No cart sent twice"),
        ("Vozíky stojí ve frontě v pořadí vstupního pole. Každé číslo vozíku lze vypravit nejvýš jednou. Vrať pole prvních nejvýš limit různých čísel v pořadí příjezdu. Limit je nezáporný. Při nule nebo prázdném vstupu vrať prázdné pole.",
         "Carts queue in input order. Each cart number may be dispatched at most once. Return an array of the first limit distinct numbers in arrival order, or fewer if necessary. The limit is nonnegative. Return an empty array for zero or empty input."),
        "Vyprav", "int[] Vyprav(int[] voziky, int limit) {\n    return new int[0];\n}", code("""
            int[] Vyprav(int[] voziky, int limit) {
                var odeslane = new HashSet<int>();
                var vysledek = new List<int>();
                foreach (int vozik in voziky) {
                    if (vysledek.Count == limit) break;
                    if (odeslane.Add(vozik)) vysledek.Add(vozik);
                }
                return vysledek.ToArray();
            }
        """), [show([[5, 5, 2, 8], 2], [5, 2]), show([[3, 1, 3], 5], [3, 1]),
               hide([[9], 0], []), hide([[], 4], []), hide([[0, 0, 7], 1], [0])],
        hints=[("Po opakovaném čísle nesmí ubýt žádné místo z limitu.", "A repeated number must not use up a place in the limit."),
               ("HashSet.Add oznamuje, zda byl prvek v množině nový.", "HashSet.Add reports whether the element was new to the set.")])

    lang.field(12, ("Přečti hodnotu klíče, chybí-li, vrať nulu.", "Read the value by key, or return zero if absent."),
        "Najdi", 'int Najdi(string klic) {\n    var mapa = new Dictionary<string, int>();\n    mapa["a"] = 8;\n    return mapa[klic];\n}',
        'int Najdi(string klic) {\n    var mapa = new Dictionary<string, int>();\n    mapa["a"] = 8;\n    return mapa.TryGetValue(klic, out int n) ? n : 0;\n}',
        [show(["a"], 8), show(["b"], 0), hide([""], 0)])
    lang.field(12, ("Po vložení dvou čísel vrať dříve vložené.", "Insert both numbers and return the earlier one."),
        "Prvni", "int Prvni(int a, int b) {\n    var q = new Queue<int>();\n    q.Enqueue(b);\n    q.Enqueue(a);\n    return q.Dequeue();\n}",
        "int Prvni(int a, int b) {\n    var q = new Queue<int>();\n    q.Enqueue(a);\n    q.Enqueue(b);\n    return q.Dequeue();\n}",
        [show([2, 7], 2), show([9, 1], 9), hide([0, 4], 0)])
    lang.field(12, ("Po přijetí obou čísel vrať novější.", "After receiving both numbers, return the newer one."),
        "Nove", "int Nove(int a, int b) {\n    var s = new Stack<int>();\n    s.Push(b);\n    s.Push(a);\n    return s.Pop();\n}",
        "int Nove(int a, int b) {\n    var s = new Stack<int>();\n    s.Push(a);\n    s.Push(b);\n    return s.Pop();\n}",
        [show([2, 7], 7), show([9, 1], 1), hide([9, 0], 0)])
    lang.field(12, ("Zjisti, zda jsou dvě čísla různá. Použij výsledek druhého Add.",
                    "Tell whether the numbers differ using the result of the second Add."),
        "Ruzna", "bool Ruzna(int a, int b) {\n    var s = new HashSet<int>();\n    s.Add(a);\n    return !s.Add(b);\n}",
        "bool Ruzna(int a, int b) {\n    var s = new HashSet<int>();\n    s.Add(a);\n    return s.Add(b);\n}",
        [show([3, 3], False), show([2, 3], True), hide([0, 0], False)])
    lang.field(12, ("Vrať cenu jedné položky podle názvu. Při neznámém názvu vrať −1.",
                    "Return the price by name, or −1 for an unknown name."),
        "Cena", 'int Cena(string nazev) {\n    var cenik = new Dictionary<string, int>();\n    cenik["med"] = 4;\n    cenik["sul"] = 2;\n    return cenik.TryGetValue(nazev, out int n) ? -1 : n;\n}',
        'int Cena(string nazev) {\n    var cenik = new Dictionary<string, int>();\n    cenik["med"] = 4;\n    cenik["sul"] = 2;\n    return cenik.TryGetValue(nazev, out int n) ? n : -1;\n}',
        [show(["med"], 4), show(["sklo"], -1), hide(["sul"], 2)])

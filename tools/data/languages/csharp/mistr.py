"""Osm výzev Tabule Mistrů se společnými zadáními a výsledky."""
from kit import code


def fill(lang):
    def challenge(key, entry, story, signature, empty, body, samples, helper=""):
        starter = f"{signature} {{\n    return {empty};\n}}\n"
        solution = (f"{signature} {{\n"
                    + "".join(f"    {line}\n" if line else "\n" for line in code(body).splitlines())
                    + "}\n")
        if helper:
            solution += "\n" + code(helper)
        lang.challenge(key, entry, story, starter, solution, samples)

    challenge("m_primes", "Prvocisla",
        ("Vrať počet prvočísel od a do b včetně obou mezí. Čísla menší než 2 se nepočítají.",
         "Count primes from a through b, inclusive. Numbers below 2 do not count."),
        "int Prvocisla(int a, int b)", "0", """
            int pocet = 0;
            for (int n = Math.Max(a, 2); n <= b; n++) {
                if (JePrvocislo(n)) pocet++;
            }
            return pocet;
        """, [[1, 10], [14, 16]], """
            bool JePrvocislo(int n) {
                for (int delitel = 2; delitel <= n / delitel; delitel++) {
                    if (n % delitel == 0) return false;
                }
                return true;
            }
        """)
    challenge("m_run", "Usek",
        ("Vrať délku nejdelšího souvislého ostře rostoucího úseku. Pro prázdné pole vrať nulu.",
         "Return the longest strictly increasing contiguous run's length. Return zero for an empty array."),
        "int Usek(int[] cisla)", "0", """
            int nejdelsi = 0;
            int delka = 0;
            for (int i = 0; i < cisla.Length; i++) {
                delka = i > 0 && cisla[i] > cisla[i - 1] ? delka + 1 : 1;
                nejdelsi = Math.Max(nejdelsi, delka);
            }
            return nejdelsi;
        """, [[[1, 2, 2, 3, 4]], [[]]])
    challenge("m_brackets", "Zavorky",
        ("Vrať true, když jsou závorky (), [] a {} správně spárované a vnořené. Vstup obsahuje jen závorky. Prázdný text je v pořádku.",
         "Return true if the brackets (), [] and {} are correctly matched and nested. The input contains only brackets. An empty string is valid."),
        "bool Zavorky(string text)", "false", """
            var konce = new Stack<char>();
            foreach (char znak in text) {
                char konec = znak switch { '(' => ')', '[' => ']', '{' => '}', _ => ' ' };
                if (konec != ' ') {
                    konce.Push(konec);
                } else if (konce.Count == 0 || konce.Pop() != znak) {
                    return false;
                }
            }
            return konce.Count == 0;
        """, [["{([])}"], ["([)]"]])
    challenge("m_pairs", "Dvojice",
        ("Spočítej dvojice různých indexů i < j, jejichž hodnoty dávají dohromady soucet. Stejné hodnoty se mohou opakovat.",
         "Count pairs of distinct indices i < j whose values add up to soucet, the target sum. Values may repeat."),
        "int Dvojice(int[] cisla, int soucet)", "0", """
            var cetnosti = new Dictionary<int, int>();
            int pocet = 0;
            foreach (int cislo in cisla) {
                if (cetnosti.TryGetValue(soucet - cislo, out int doplnky)) pocet += doplnky;
                cetnosti.TryGetValue(cislo, out int cetnost);
                cetnosti[cislo] = cetnost + 1;
            }
            return pocet;
        """, [[[2, 2, 2], 4], [[-1, 2, 5], 4]])
    challenge("m_islands", "Ostrovy",
        ("Vrať počet ostrovů. Ostrov tvoří políčka '1', která spolu sousedí stranou, rohem to nestačí. Mapa je neprázdný obdélník.",
         "Return the number of islands. An island is made of '1' cells that share a side; touching at a corner is not enough. The grid is a nonempty rectangle."),
        "int Ostrovy(string[] mapa)", "0", """
            int sirka = mapa[0].Length;
            var navstiveno = new HashSet<int>();
            int pocet = 0;
            for (int radek = 0; radek < mapa.Length; radek++) {
                for (int sloupec = 0; sloupec < sirka; sloupec++) {
                    if (mapa[radek][sloupec] == '1' && !navstiveno.Contains(radek * sirka + sloupec)) {
                        Projdi(mapa, navstiveno, radek, sloupec, sirka);
                        pocet++;
                    }
                }
            }
            return pocet;
        """, [[["100", "001", "011"]], [["11", "11"]]], """
            void Projdi(string[] mapa, HashSet<int> navstiveno, int radek, int sloupec, int sirka) {
                if (radek < 0 || radek >= mapa.Length || sloupec < 0 || sloupec >= sirka) return;
                if (mapa[radek][sloupec] != '1' || !navstiveno.Add(radek * sirka + sloupec)) return;
                Projdi(mapa, navstiveno, radek - 1, sloupec, sirka);
                Projdi(mapa, navstiveno, radek + 1, sloupec, sirka);
                Projdi(mapa, navstiveno, radek, sloupec - 1, sirka);
                Projdi(mapa, navstiveno, radek, sloupec + 1, sirka);
            }
        """)
    challenge("m_maze", "Cesta",
        ("Vrať nejmenší počet kroků po '.' z levého horního do pravého dolního rohu. Chodit se dá jen nahoru, dolů, doleva a doprava. Když cesta neexistuje, vrať −1.",
         "Return the fewest steps on '.' from top left to bottom right. You may only move up, down, left and right. If no path exists, return −1."),
        "int Cesta(string[] mapa)", "0", """
            int sirka = mapa[0].Length;
            int cil = mapa.Length * sirka - 1;
            var fronta = new Queue<int>();
            var vzdalenost = new Dictionary<int, int>();
            fronta.Enqueue(0);
            vzdalenost[0] = 0;
            while (fronta.Count > 0) {
                int klic = fronta.Dequeue();
                if (klic == cil) return vzdalenost[klic];
                int radek = klic / sirka;
                int sloupec = klic % sirka;
                int delka = vzdalenost[klic] + 1;
                Pridej(mapa, fronta, vzdalenost, radek + 1, sloupec, delka);
                Pridej(mapa, fronta, vzdalenost, radek - 1, sloupec, delka);
                Pridej(mapa, fronta, vzdalenost, radek, sloupec + 1, delka);
                Pridej(mapa, fronta, vzdalenost, radek, sloupec - 1, delka);
            }
            return -1;
        """, [[["...", ".#.", "..."]], [[".#", "#."]]], """
            void Pridej(string[] mapa, Queue<int> fronta, Dictionary<int, int> vzdalenost,
                        int radek, int sloupec, int delka) {
                int sirka = mapa[0].Length;
                if (radek < 0 || radek >= mapa.Length || sloupec < 0 || sloupec >= sirka) return;
                int klic = radek * sirka + sloupec;
                if (mapa[radek][sloupec] == '.' && !vzdalenost.ContainsKey(klic)) {
                    vzdalenost[klic] = delka;
                    fronta.Enqueue(klic);
                }
            }
        """)
    challenge("m_knapsack", "Batoh",
        ("Vyber každý předmět nejvýš jednou. Vrať nejvyšší hodnotu, jejíž celková hmotnost nepřekročí kapacitu.",
         "Choose each item at most once. Return the greatest value whose total weight stays within capacity."),
        "int Batoh(int[] vahy, int[] hodnoty, int kapacita)", "0", """
            var nejlepsi = new int[kapacita + 1];
            for (int i = 0; i < vahy.Length; i++) {
                for (int volno = kapacita; volno >= vahy[i]; volno--) {
                    nejlepsi[volno] = Math.Max(nejlepsi[volno], nejlepsi[volno - vahy[i]] + hodnoty[i]);
                }
            }
            return nejlepsi[kapacita];
        """, [[[2, 3], [3, 7], 3], [[4], [9], 2]])
    challenge("m_lis", "Podposloupnost",
        ("Vrať délku nejdelší ostře rostoucí podposloupnosti. Hodnoty nemusejí sousedit. Prázdné pole má délku nula.",
         "Return the longest strictly increasing subsequence's length. Values need not be adjacent. An empty array gives zero."),
        "int Podposloupnost(int[] cisla)", "0", """
            var delky = new int[cisla.Length];
            int nejdelsi = 0;
            for (int i = 0; i < cisla.Length; i++) {
                delky[i] = 1;
                for (int j = 0; j < i; j++) {
                    if (cisla[j] < cisla[i]) delky[i] = Math.Max(delky[i], delky[j] + 1);
                }
                nejdelsi = Math.Max(nejdelsi, delky[i]);
            }
            return nejdelsi;
        """, [[[3, 1, 7, 2, 9]], [[]]])


"""Osm výzev Tabule Mistrů se společnými zadáními a výsledky."""
from kit import code


def fill(lang):
    vyzva(lang, "m_primes", "int prvocisla(int a, int b)", "0",
          ("Vrať, kolik prvočísel je od `a` do `b` včetně.",
           "Return how many primes there are from `a` through `b`, inclusive."),
          [[1, 10], [14, 16]], """
        int pocet = 0;
        for (int n = Math.max(a, 2); n <= b; n++) {
            boolean prvni = true;
            for (int delitel = 2; delitel <= n / delitel; delitel++) {
                if (n % delitel == 0) {
                    prvni = false;
                    break;
                }
            }
            if (prvni) {
                pocet++;
            }
        }
        return pocet;
    """)

    vyzva(lang, "m_run", "int usek(int[] cisla)", "0",
          ("Vrať délku nejdelšího souvislého ostře rostoucího úseku. Prázdné pole má délku 0.",
           "Return the length of the longest strictly increasing contiguous run. An empty array gives 0."),
          [[[1, 2, 2, 3, 4]], [[]]], """
        int nejdelsi = 0;
        int delka = 0;
        for (int i = 0; i < cisla.length; i++) {
            delka = i > 0 && cisla[i] > cisla[i - 1] ? delka + 1 : 1;
            nejdelsi = Math.max(nejdelsi, delka);
        }
        return nejdelsi;
    """)

    vyzva(lang, "m_brackets", "boolean zavorky(String text)", "false",
          ("Ověř, že jsou závorky (), [] a {} správně spárované a vnořené. Vstup obsahuje jen závorky.",
           "Validate pairing and nesting of (), [] and {}. Input only contains brackets."),
          [["{([])}"], ["([)]"]], """
        ArrayDeque<Character> zasobnik = new ArrayDeque<>();
        for (int i = 0; i < text.length(); i++) {
            char znak = text.charAt(i);
            switch (znak) {
                case '(' -> zasobnik.push(')');
                case '[' -> zasobnik.push(']');
                case '{' -> zasobnik.push('}');
                default -> {
                    if (zasobnik.isEmpty() || zasobnik.pop() != znak) {
                        return false;
                    }
                }
            }
        }
        return zasobnik.isEmpty();
    """)

    vyzva(lang, "m_pairs", "int dvojice(int[] cisla, int soucet)", "0",
          ("Spočítej dvojice indexů i < j, jejichž hodnoty dají dohromady `soucet`.",
           "Count distinct pairs of indices i < j whose values sum to the target."),
          [[[2, 2, 2], 4], [[-1, 2, 5], 4]], """
        Map<Integer, Integer> videne = new HashMap<>();
        int pocet = 0;
        for (int cislo : cisla) {
            pocet += videne.getOrDefault(soucet - cislo, 0);
            videne.merge(cislo, 1, Integer::sum);
        }
        return pocet;
    """)

    vyzva(lang, "m_islands", "int ostrovy(String[] mapa)", "0",
          ("Mapa je neprázdný obdélník ze znaků '0' a '1'. Spočítej ostrovy, tedy skupiny polí '1' spojených hranami.",
           "The grid is a nonempty rectangle of '0' and '1'. Count the islands, that is, groups of '1' cells joined by edges."),
          [[["100", "001", "011"]], [["11", "11"]]], """
        int sirka = mapa[0].length();
        boolean[] videne = new boolean[mapa.length * sirka];
        int pocet = 0;
        for (int radek = 0; radek < mapa.length; radek++) {
            for (int sloupec = 0; sloupec < sirka; sloupec++) {
                if (mapa[radek].charAt(sloupec) == '1' && !videne[radek * sirka + sloupec]) {
                    pocet++;
                    prohledej(mapa, videne, radek, sloupec, sirka);
                }
            }
        }
        return pocet;
    """, """
        void prohledej(String[] mapa, boolean[] videne, int radek, int sloupec, int sirka) {
            if (radek < 0 || radek >= mapa.length || sloupec < 0 || sloupec >= sirka) {
                return;
            }
            int pozice = radek * sirka + sloupec;
            if (videne[pozice] || mapa[radek].charAt(sloupec) != '1') {
                return;
            }
            videne[pozice] = true;
            prohledej(mapa, videne, radek + 1, sloupec, sirka);
            prohledej(mapa, videne, radek - 1, sloupec, sirka);
            prohledej(mapa, videne, radek, sloupec + 1, sirka);
            prohledej(mapa, videne, radek, sloupec - 1, sirka);
        }
    """)

    vyzva(lang, "m_maze", "int cesta(String[] mapa)", "0",
          ("Mapa je obdélník, kde '.' je volné pole a '#' zeď. Vrať, kolik kroků má nejkratší cesta z levého horního do pravého dolního rohu, když se chodí jen nahoru, dolů, doleva a doprava. Když cesta neexistuje, vrať -1.",
           "The grid is a rectangle where '.' is open ground and '#' a wall. Return the number of steps of the shortest path from top left to bottom right, moving only up, down, left and right. Return -1 when no path exists."),
          [[["...", ".#.", "..."]], [[".#", "#."]]], """
        int sirka = mapa[0].length();
        int cil = mapa.length * sirka - 1;
        int[] vzdalenost = new int[cil + 1];
        for (int i = 0; i < vzdalenost.length; i++) {
            vzdalenost[i] = -1;
        }
        ArrayDeque<Integer> fronta = new ArrayDeque<>();
        pridej(mapa, sirka, fronta, vzdalenost, 0, 0, 0);
        while (!fronta.isEmpty()) {
            int pozice = fronta.removeFirst();
            if (pozice == cil) {
                return vzdalenost[pozice];
            }
            int radek = pozice / sirka;
            int sloupec = pozice % sirka;
            int kroky = vzdalenost[pozice] + 1;
            pridej(mapa, sirka, fronta, vzdalenost, radek + 1, sloupec, kroky);
            pridej(mapa, sirka, fronta, vzdalenost, radek - 1, sloupec, kroky);
            pridej(mapa, sirka, fronta, vzdalenost, radek, sloupec + 1, kroky);
            pridej(mapa, sirka, fronta, vzdalenost, radek, sloupec - 1, kroky);
        }
        return -1;
    """, """
        void pridej(String[] mapa, int sirka, ArrayDeque<Integer> fronta, int[] vzdalenost,
                    int radek, int sloupec, int kroky) {
            if (radek < 0 || radek >= mapa.length || sloupec < 0 || sloupec >= sirka) {
                return;
            }
            int pozice = radek * sirka + sloupec;
            if (vzdalenost[pozice] < 0 && mapa[radek].charAt(sloupec) == '.') {
                vzdalenost[pozice] = kroky;
                fronta.add(pozice);
            }
        }
    """)

    vyzva(lang, "m_knapsack", "int batoh(int[] vahy, int[] hodnoty, int kapacita)", "0",
          ("Každý předmět má váhu a hodnotu a vzít ho můžeš nejvýš jednou. Vrať nejvyšší celkovou hodnotu, jejíž váha nepřekročí kapacitu.",
           "Each item has a weight and a value and can be taken at most once. Return the greatest total value whose weight fits the capacity."),
          [[[2, 3], [3, 7], 3], [[4], [9], 2]], """
        int[] nejlepsi = new int[kapacita + 1];
        for (int i = 0; i < vahy.length; i++) {
            for (int zbyva = kapacita; zbyva >= vahy[i]; zbyva--) {
                int sPredmetem = nejlepsi[zbyva - vahy[i]] + hodnoty[i];
                nejlepsi[zbyva] = Math.max(nejlepsi[zbyva], sPredmetem);
            }
        }
        return nejlepsi[kapacita];
    """)

    vyzva(lang, "m_lis", "int podposloupnost(int[] cisla)", "0",
          ("Vrať délku nejdelší ostře rostoucí podposloupnosti. Hodnoty nemusejí sousedit.",
           "Return the length of the longest strictly increasing subsequence. Values need not be adjacent."),
          [[[3, 1, 7, 2, 9]], [[]]], """
        int[] delky = new int[cisla.length];
        int nejlepsi = 0;
        for (int i = 0; i < cisla.length; i++) {
            delky[i] = 1;
            for (int j = 0; j < i; j++) {
                if (cisla[j] < cisla[i]) {
                    delky[i] = Math.max(delky[i], delky[j] + 1);
                }
            }
            nejlepsi = Math.max(nejlepsi, delky[i]);
        }
        return nejlepsi;
    """)


def vyzva(lang, challenge_id, signature, empty, story, samples, body, extra=""):
    entry = signature.split("(", 1)[0].split()[-1]
    starter = f"{signature} {{\n    return {empty};\n}}\n"
    indent = "".join("    " + line + "\n" for line in code(body).splitlines())
    solution = signature + " {\n" + indent + "}\n"
    if extra:
        solution += "\n" + code(extra)
    lang.challenge(challenge_id, entry, story, starter, solution, samples)

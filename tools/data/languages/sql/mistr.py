"""SQL: osm výzev Tabule Mistrů. Seznam je tabulka (poradi, hodnota), jednotlivá čísla a texty jsou v tabulce vstup."""
from kit import code


def fill(s):
    def challenge(challenge_id, entry, inputs, cs, en, body, samples):
        note = "-- " + ", ".join("tabulka %s (poradi, hodnota)" % n if isinstance(v, list) else "vstup.%s" % n
                                 for n, v in zip(inputs, samples[0]))
        s.challenge(challenge_id, entry, (cs, en), note + "\nSELECT 0;\n", code(body), samples, inputs)

    challenge("m_primes", "prvocisla", ["a", "b"],
        "Tabulka vstup má sloupce a a b. Vypiš jedno číslo, počet prvočísel od a do b včetně obou mezí.",
        "The table vstup has the columns a and b. Print one number, the count of primes from a through b inclusive.",
        """
            WITH RECURSIVE cisla(x) AS (
                SELECT a FROM vstup
                UNION ALL
                SELECT x + 1 FROM cisla, vstup WHERE x < b
            ),
            delitele(k) AS (
                SELECT 2
                UNION ALL
                SELECT k + 1 FROM delitele, vstup WHERE (k + 1) * (k + 1) <= b
            )
            SELECT COUNT(*)
            FROM cisla
            WHERE x >= 2
              AND NOT EXISTS (SELECT 1 FROM delitele WHERE k * k <= x AND x % k = 0);
        """, [[1, 10], [14, 16]])

    challenge("m_run", "usek", ["cisla"],
        "Tabulka cisla má sloupce poradi a hodnota. Vypiš délku nejdelšího souvislého úseku, kde je každé číslo ostře větší než předchozí. Prázdná tabulka dá 0.",
        "The table cisla has the columns poradi (position) and hodnota (value). Print the length of the longest contiguous run where every number is strictly greater than the previous. An empty table gives 0.",
        """
            WITH zacatky AS (
                SELECT poradi,
                       CASE WHEN hodnota > LAG(hodnota) OVER (ORDER BY poradi) THEN 0 ELSE 1 END AS novy
                FROM cisla
            ),
            useky AS (
                SELECT SUM(novy) OVER (ORDER BY poradi) AS usek FROM zacatky
            )
            SELECT COALESCE(MAX(delka), 0)
            FROM (SELECT COUNT(*) AS delka FROM useky GROUP BY usek);
        """, [[[1, 2, 2, 3, 4]], [[]]])

    challenge("m_brackets", "zavorky", ["text"],
        "Sloupec text v tabulce vstup obsahuje jen závorky (), [] a {}. Vypiš 1, když jsou správně spárované a vnořené, jinak 0.",
        "The column text in the table vstup holds only the brackets (), [] and {}. Print 1 when they are properly paired and nested, otherwise 0.",
        """
            WITH RECURSIVE zbytek(s) AS (
                SELECT text FROM vstup
                UNION ALL
                SELECT REPLACE(REPLACE(REPLACE(s, '()', ''), '[]', ''), '{}', '')
                FROM zbytek
                WHERE s <> REPLACE(REPLACE(REPLACE(s, '()', ''), '[]', ''), '{}', '')
            )
            SELECT EXISTS (SELECT 1 FROM zbytek WHERE s = '');
        """, [["{([])}"], ["([)]"]])

    challenge("m_pairs", "dvojice", ["cisla", "soucet"],
        "Tabulka cisla má sloupce poradi a hodnota a sloupec soucet v tabulce vstup udává cílový součet. Vypiš, u kolika dvojic různých řádků dávají hodnoty v součtu právě tolik. Každou dvojici počítej jen jednou.",
        "The table cisla has the columns poradi and hodnota, the column soucet in the table vstup holds the target. Print how many pairs of different rows (each counted once) have values adding up to soucet.",
        """
            SELECT COUNT(*)
            FROM cisla AS a
            JOIN cisla AS b ON a.poradi < b.poradi
            CROSS JOIN vstup
            WHERE a.hodnota + b.hodnota = soucet;
        """, [[[2, 2, 2], 4], [[-1, 2, 5], 4]])

    challenge("m_islands", "ostrovy", ["mapa"],
        "Tabulka mapa má sloupce poradi a hodnota, každá hodnota je řádek mapy ze znaků 1 (země) a 0 (voda). Vypiš počet ostrovů, tedy skupin jedniček spojených stranami.",
        "The table mapa has the columns poradi and hodnota, each value is a map row of the characters 1 (land) and 0 (water). Print the number of islands, groups of ones connected by edges.",
        """
            WITH RECURSIVE pozice(p) AS (
                SELECT 1
                UNION ALL
                SELECT p + 1 FROM pozice WHERE p < (SELECT MAX(LENGTH(hodnota)) FROM mapa)
            ),
            tvar(w) AS (
                SELECT MAX(LENGTH(hodnota)) FROM mapa
            ),
            maska(volno, leva, prava) AS (
                SELECT COALESCE(SUM(CASE WHEN SUBSTR(m.hodnota, p.p, 1) = '1' THEN 1 << ((m.poradi - 1) * w + p.p - 1) END), 0),
                       SUM(CASE WHEN p.p = 1 THEN 1 << ((m.poradi - 1) * w) END),
                       SUM(CASE WHEN p.p = w THEN 1 << (m.poradi * w - 1) END)
                FROM mapa AS m
                CROSS JOIN tvar
                JOIN pozice AS p ON p.p <= w
            ),
            plnit(zbyva, ostrov, pocet) AS (
                SELECT volno, 0, 0 FROM maska
                UNION ALL
                SELECT CASE WHEN ((ostrov | (ostrov << w) | (ostrov >> w) | ((ostrov & ~prava) << 1) | ((ostrov & ~leva) >> 1)) & zbyva) = ostrov THEN zbyva - ostrov ELSE zbyva END,
                       CASE WHEN ostrov = 0 THEN zbyva & -zbyva
                            WHEN ((ostrov | (ostrov << w) | (ostrov >> w) | ((ostrov & ~prava) << 1) | ((ostrov & ~leva) >> 1)) & zbyva) = ostrov THEN 0
                            ELSE ((ostrov | (ostrov << w) | (ostrov >> w) | ((ostrov & ~prava) << 1) | ((ostrov & ~leva) >> 1)) & zbyva) END,
                       pocet + (ostrov = 0)
                FROM plnit
                CROSS JOIN maska
                CROSS JOIN tvar
                WHERE zbyva <> 0
            )
            SELECT MAX(pocet) FROM plnit;
        """, [[["100", "001", "011"]], [["11", "11"]]])

    challenge("m_maze", "cesta", ["mapa"],
        "Tabulka mapa má sloupce poradi a hodnota, každá hodnota je řádek ze znaků . (volno) a # (zeď). Chodí se nahoru, dolů, doleva a doprava. Vypiš nejmenší počet kroků z levého horního do pravého dolního rohu, nebo -1, když cesta není.",
        "The table mapa has the columns poradi and hodnota, each value is a row of the characters . (free) and # (wall). You move up, down, left and right. Print the minimum number of steps from the top left to the bottom right corner, or -1 when there is no path.",
        """
            WITH RECURSIVE pozice(p) AS (
                SELECT 1
                UNION ALL
                SELECT p + 1 FROM pozice WHERE p < (SELECT MAX(LENGTH(hodnota)) FROM mapa)
            ),
            tvar(w) AS (
                SELECT MAX(LENGTH(hodnota)) FROM mapa
            ),
            maska(volno, leva, prava) AS (
                SELECT COALESCE(SUM(CASE WHEN SUBSTR(m.hodnota, p.p, 1) = '.' THEN 1 << ((m.poradi - 1) * w + p.p - 1) END), 0),
                       SUM(CASE WHEN p.p = 1 THEN 1 << ((m.poradi - 1) * w) END),
                       SUM(CASE WHEN p.p = w THEN 1 << (m.poradi * w - 1) END)
                FROM mapa AS m
                CROSS JOIN tvar
                JOIN pozice AS p ON p.p <= w
            ),
            vlna(videno, kroky) AS (
                SELECT 1, 0
                UNION ALL
                SELECT (videno | (videno << w) | (videno >> w) | ((videno & ~prava) << 1) | ((videno & ~leva) >> 1)) & volno, kroky + 1
                FROM vlna
                CROSS JOIN maska
                CROSS JOIN tvar
                WHERE ((videno | (videno << w) | (videno >> w) | ((videno & ~prava) << 1) | ((videno & ~leva) >> 1)) & volno) <> videno
            )
            SELECT COALESCE(MIN(kroky), -1)
            FROM vlna
            CROSS JOIN tvar
            WHERE videno & (1 << (w * (SELECT MAX(poradi) FROM mapa) - 1)) <> 0;
        """, [[["...", ".#.", "..."]], [[".#", "#."]]])

    challenge("m_knapsack", "batoh", ["vahy", "hodnoty", "kapacita"],
        "Tabulky vahy a hodnoty mají sloupce poradi a hodnota a stejné poradi patří ke stejnému předmětu. Sloupec kapacita v tabulce vstup je nosnost. Každý předmět vezmeš nejvýš jednou. Vypiš nejvyšší možnou cenu.",
        "The tables vahy (weights) and hodnoty (values) have the columns poradi and hodnota, and the same poradi belongs to the same item. The column kapacita in the table vstup is the capacity. Take each item at most once. Print the highest possible value.",
        """
            WITH RECURSIVE volby(i, vaha, cena) AS (
                SELECT 0, 0, 0
                UNION
                SELECT v.i + 1, v.vaha + w.hodnota * t.x, v.cena + c.hodnota * t.x
                FROM volby AS v
                JOIN vahy AS w ON w.poradi = v.i + 1
                JOIN hodnoty AS c ON c.poradi = w.poradi
                CROSS JOIN (SELECT 0 AS x UNION ALL SELECT 1) AS t
                CROSS JOIN vstup
                WHERE v.vaha + w.hodnota * t.x <= vstup.kapacita
            )
            SELECT MAX(cena) FROM volby;
        """, [[[2, 3], [3, 7], 3], [[4], [9], 2]])

    challenge("m_lis", "podposloupnost", ["cisla"],
        "Tabulka cisla má sloupce poradi a hodnota. Vypiš délku nejdelší ostře rostoucí podposloupnosti, prvky nemusejí ležet vedle sebe. Prázdná tabulka dá 0.",
        "The table cisla has the columns poradi and hodnota. Print the length of the longest strictly increasing subsequence, the elements need not be adjacent. An empty table gives 0.",
        """
            WITH RECURSIVE rada(poradi, hodnota, delka) AS (
                SELECT poradi, hodnota, 1 FROM cisla
                UNION
                SELECT c.poradi, c.hodnota, r.delka + 1
                FROM rada AS r
                JOIN cisla AS c ON c.poradi > r.poradi AND c.hodnota > r.hodnota
            )
            SELECT COALESCE(MAX(delka), 0) FROM rada;
        """, [[[3, 1, 7, 2, 9]], [[]]])

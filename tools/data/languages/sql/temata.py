"""SQL: témata (Kodex, minilekce, Strom Znalostí, výzvy nástěnky) a jména oblastí. Pořadí = pořadí učení."""
from kit import code, hide_rows, show_rows, table


def one(name, columns, *values):
    """Tabulka s jedním řádkem."""
    return {name: table(columns, list(values))}


def tests(build):
    """Tři testy výzvy: build(a) vrátí tabulky. "{a}" a "{b}" dosadí hra, výsledek dopočítá řešením."""
    return [show_rows(build("{a}"), []), show_rows(build(5), []), hide_rows(build("{b}"), [])]


def column(name, column_name, *rows):
    return {name: table(column_name, *[[r] for r in rows])}


def fill(s):
    for region, names in {"5": ("Bažina Skupin", "Swamp of Groups"), "8": ("Věž Dotazů", "Tower of Queries"),
                          "9": ("Brána Skriptů", "Script Gate"), "10": ("Město Tabulek", "City of Tables"),
                          "11": ("Sklady Přehledů", "Report Warehouses"), "12": ("Kovárna Transakcí", "Transaction Forge"),
                          "13": ("Soud Triggerů", "Court of Triggers"), "14": ("Dílna Kontrol", "Workshop of Checks"),
                          "15": ("Akademie Dotazů", "Academy of Queries")}.items():
        s.region(region, names)

    s.topic("variables", 1, ("SELECT a sloupce", "SELECT and columns"),
        ("SELECT vypíše to, co za ním stojí, a FROM říká, ze které tabulky. Se sloupci se počítá jako s čísly a AS dá výsledku jméno. Dotaz se provede pro každý řádek tabulky.",
         "SELECT prints whatever follows it and FROM says which table. You calculate with columns just like with numbers, and AS names the result. The query runs for every row of the table."),
        ("Jméno sloupce se píše bez apostrofů. V apostrofech je to hotový text.", "A column name is written without apostrophes. Inside apostrophes it is a finished text."),
        "SELECT {v} * 3 + 1 AS vysledek;\n", 4, ["13", "12", "15"],
        ("Násobí se dřív než sčítá, proto 4 * 3 + 1 je 13.", "Multiplication goes first, so 4 * 3 + 1 is 13."),
        ("Tabulka vstup má sloupec n. Vypiš jeho dvojnásobek zvětšený o 3.", "The table vstup has the column n. Print twice its value plus 3."),
        "SELECT n\nFROM vstup;\n", "SELECT n * 2 + 3\nFROM vstup;\n",
        tests=tests(lambda v: one("vstup", "n", v)), columns="n")

    s.topic("integer_division", 1, ("Dělení celých čísel", "Dividing whole numbers"),
        ("Když jsou obě čísla celá, SQL zahodí desetinnou část: 7 / 2 je 3. Chceš-li desetiny, aspoň jedno číslo udělej desetinné, třeba 7 / 2.0.",
         "When both numbers are whole, SQL drops the fraction: 7 / 2 is 3. If you want decimals, make at least one number a decimal, such as 7 / 2.0."),
        ("Očekávat půlky tam, kde dělíš dvě celá čísla.", "Expecting halves where you divide two whole numbers."),
        "SELECT {v} / 4;\n", 11, ["2", "2.75", "3"],
        ("11 děleno 4 je 2 a zbytek se zahodí.", "11 divided by 4 is 2 and the rest is dropped."),
        ("Tabulka vstup má sloupec n. Vypiš polovinu n i s desetinami.", "The table vstup has the column n. Print half of n including decimals."),
        "SELECT n / 2\nFROM vstup;\n", "SELECT n / 2.0\nFROM vstup;\n",
        tests=tests(lambda v: one("vstup", "n", v)))

    s.topic("modulo", 1, ("Zbytek po dělení", "The remainder"),
        ("Znak % dá zbytek po dělení: 17 % 5 je 2. Sudé číslo poznáš podle zbytku 0 po dělení dvěma a poslední číslici čísla dá n % 10.",
         "The % sign gives the remainder: 17 % 5 is 2. An even number has remainder 0 after dividing by two and n % 10 gives the last digit of a number."),
        ("Záměna zbytku za podíl: 17 / 5 je 3, 17 % 5 je 2.", "Mixing up the remainder and the quotient: 17 / 5 is 3, 17 % 5 is 2."),
        "SELECT {v} % 6;\n", 20, ["3", "2", "14"],
        ("Do dvaceti se vejdou tři šestky a zbudou 2.", "Three sixes fit into twenty and 2 remain."),
        ("Tabulka vstup má sloupec n. Vypiš, kolik kusů zbude, když je rozdělíš do beden po 4.", "The table vstup has the column n. Print how many pieces are left when you pack them into crates of 4."),
        "SELECT n / 4\nFROM vstup;\n", "SELECT n % 4\nFROM vstup;\n",
        correct=1, tests=tests(lambda v: one("vstup", "n", v)))

    s.topic("conditions", 2, ("Výběr řádků: WHERE", "Picking rows: WHERE"),
        ("WHERE pustí jen řádky, pro které podmínka platí. Porovnává se přes =, <>, <, <=, > a >=. Podmínka patří za FROM.",
         "WHERE lets through only rows for which the condition holds. You compare with =, <>, <, <=, > and >=. The condition goes after FROM."),
        ("Podmínka s NULL: porovnání = NULL nikdy neplatí.", "A condition with NULL: comparing = NULL never holds."),
        "SELECT COUNT(*) FROM (SELECT 3 AS x UNION ALL SELECT 8 UNION ALL SELECT 12) WHERE x > {v};\n", 5, ["3", "2", "1"],
        ("Nad 5 jsou dvě čísla, 8 a 12, a COUNT(*) spočítá, kolik řádků prošlo.", "Two numbers are above 5, 8 and 12, and COUNT(*) counts the rows that passed."),
        ("Tabulka veci má sloupec cena. Vypiš ceny vyšší než mez z tabulky vstup (sloupec n).", "The table veci has the column cena. Print the prices above the limit in the table vstup (column n)."),
        "SELECT cena\nFROM veci;\n", "SELECT cena\nFROM veci\nWHERE cena > (SELECT n FROM vstup);\n",
        correct=1, tests=tests(lambda v: {**column("veci", "cena", 2, 6, 9, 15), **one("vstup", "n", v)}))

    s.topic("short_circuit", 2, ("Spojování podmínek", "Combining conditions"),
        ("AND vyžaduje obě podmínky, u OR stačí jedna z nich a NOT podmínku obrací. BETWEEN a AND b zahrnuje obě meze, IN (…) znamená jedna z hodnot a LIKE porovnává vzor, kde % je cokoli.",
         "AND needs both conditions, OR needs one and NOT flips. BETWEEN a AND b includes both limits, IN (…) means one of the values and LIKE matches a pattern where % is anything."),
        ("AND má přednost před OR. Složenou podmínku dej do závorek.", "AND binds tighter than OR. Put a combined condition in brackets."),
        "SELECT {v} BETWEEN 3 AND 7;\n", 7, ["0", "1", "7"],
        ("Meze patří dovnitř a pravdivá podmínka je 1.", "Limits are included and a true condition is 1."),
        ("Tabulka cisla má sloupec x. Vypiš čísla od n (tabulka vstup) do 10 včetně.", "The table cisla has the column x. Print numbers from n (table vstup) up to 10 inclusive."),
        "SELECT x\nFROM cisla;\n", "SELECT x\nFROM cisla\nWHERE x BETWEEN (SELECT n FROM vstup) AND 10;\n",
        correct=1, tests=tests(lambda v: {**column("cisla", "x", 1, 4, 7, 10, 13), **one("vstup", "n", v)}))

    s.topic("loops", 3, ("Řazení a omezení", "Sorting and limiting"),
        ("ORDER BY řadí řádky vzestupně, DESC sestupně. LIMIT pustí jen prvních pár a OFFSET nějaké přeskočí. Bez ORDER BY není pořadí zaručené.",
         "ORDER BY sorts rows ascending, DESC descending. LIMIT lets through only the first few and OFFSET skips some. Without ORDER BY the order is not guaranteed."),
        ("Spoléhat na pořadí bez ORDER BY.", "Relying on the order without ORDER BY."),
        "SELECT x FROM (SELECT 4 AS x UNION ALL SELECT 9 UNION ALL SELECT 2) ORDER BY x DESC LIMIT 1 OFFSET {v};\n", 1, ["9", "4", "2"],
        ("Od nejvyššího je to 9, 4, 2. Jedno přeskočení nechá 4.", "From the highest it is 9, 4, 2. Skipping one leaves 4."),
        ("Tabulka body má sloupec skore. Vypiš nejvyšších n hodnot, n je v tabulce vstup.", "The table body has the column skore. Print the n highest values, n is in the table vstup."),
        "SELECT skore\nFROM body;\n", "SELECT skore\nFROM body\nORDER BY skore DESC\nLIMIT (SELECT n FROM vstup);\n",
        correct=1, tests=tests(lambda v: {**column("body", "skore", 12, 3, 30, 8, 21, 5, 17, 25), **one("vstup", "n", v)}))

    s.topic("sql_aggregates", 3, ("Počítání řádků", "Counting rows"),
        ("COUNT spočítá řádky, SUM sečte hodnoty, MIN a MAX najdou nejmenší a největší. Z mnoha řádků vznikne jeden. DISTINCT vypustí opakované hodnoty.",
         "COUNT counts rows, SUM adds them up, MIN and MAX find the ends. Many rows become one. DISTINCT drops repeated values."),
        ("SUM z prázdné tabulky je NULL, COUNT je 0.", "SUM of an empty table is NULL, COUNT is 0."),
        "SELECT COUNT(DISTINCT x) FROM (SELECT 1 AS x UNION ALL SELECT {v} UNION ALL SELECT 2);\n", 1, ["2", "3", "1"],
        ("Hodnoty 1, 1, 2 jsou jen dvě různé.", "The values 1, 1, 2 are only two different ones."),
        ("Tabulka mince má sloupec hodnota. Vypiš součet mincí vyšších než n z tabulky vstup, prázdný součet nahraď nulou.", "The table mince has the column hodnota. Print the sum of coins above n from the table vstup, replace an empty sum with zero."),
        "SELECT SUM(hodnota)\nFROM mince;\n", "SELECT COALESCE(SUM(hodnota), 0)\nFROM mince\nWHERE hodnota > (SELECT n FROM vstup);\n",
        tests=tests(lambda v: {**column("mince", "hodnota", 1, 2, 5, 10, 20), **one("vstup", "n", v)}))

    s.topic("functions", 4, ("Funkce", "Functions"),
        ("Funkce vezme hodnotu a vrátí jinou. ABS dá absolutní hodnotu, ROUND zaokrouhlí a CAST převede typ. Funkce se dají vnořit do sebe.",
         "A function takes a value and returns another. ABS gives the absolute value, ROUND rounds and CAST converts the type. Functions can be nested."),
        ("CAST na celé číslo desetiny usekne, ROUND zaokrouhlí.", "CAST to a whole number cuts the decimals off, ROUND rounds."),
        "SELECT ABS({v} - 10);\n", 7, ["-3", "3", "17"],
        ("Rozdíl 7 minus 10 je -3 a ABS znaménko zahodí.", "7 minus 10 is -3 and ABS drops the sign."),
        ("Tabulka vstup má sloupec n. Vypiš, jak daleko je n od dvanácti (vždy kladně).", "The table vstup has the column n. Print how far n is from twelve (always positive)."),
        "SELECT n - 12\nFROM vstup;\n", "SELECT ABS(n - 12)\nFROM vstup;\n",
        correct=1, tests=tests(lambda v: one("vstup", "n", v)))

    s.topic("string", 4, ("Práce s textem", "Working with text"),
        ("LENGTH dá délku, UPPER velká písmena, SUBSTR(text, od, kolik) vyřízne kus a REPLACE nahradí. Pozice znaků se počítají od 1.",
         "LENGTH gives the length, UPPER capitals, SUBSTR(text, from, count) cuts a piece out and REPLACE swaps. Positions count from 1."),
        ("První znak má pozici 1, ne 0.", "The first character is at position 1, not 0."),
        "SELECT SUBSTR('kouzelnik', 1, {v});\n", 5, ["kouz", "kouzel", "kouze"],
        ("Od prvního znaku vezme 5 znaků.", "It takes 5 characters starting at the first."),
        ("Tabulka slova má sloupec s. Vypiš prvních n písmen každého slova, n je v tabulce vstup.", "The table slova has the column s. Print the first n letters of each word, n is in the table vstup."),
        "SELECT s\nFROM slova;\n", "SELECT SUBSTR(s, 1, (SELECT n FROM vstup))\nFROM slova;\n",
        correct=2, tests=tests(lambda v: {**column("slova", "s", "kovadlina", "brána", "lektvar"), **one("vstup", "n", v)}))

    s.topic("sql_case", 4, ("CASE: větvení v dotazu", "CASE: branching in a query"),
        ("CASE WHEN podmínka THEN hodnota ELSE jiná END vybere hodnotu pro každý řádek. Podmínky se zkoušejí shora a platí první pravdivá.",
         "CASE WHEN condition THEN value ELSE other END chooses a value for every row. Conditions are tried from the top and the first true one wins."),
        ("Chybí END, nebo je širší podmínka nahoře a užší se nikdy neuplatní.", "END is missing, or a broader condition stands first and the narrower one never applies."),
        "SELECT CASE WHEN {v} > 10 THEN 'velké' WHEN {v} > 5 THEN 'střední' ELSE 'malé' END;\n", 8, ["střední", "velké", "malé"],
        ("8 není nad 10, ale nad 5 je.", "8 is not above 10 but it is above 5."),
        ("Tabulka vstup má sloupec n. Vypiš dost, když je n aspoň 10, jinak málo.", "The table vstup has the column n. Print dost (enough) when n is at least 10, otherwise málo (little)."),
        "SELECT 'dost'\nFROM vstup;\n", "SELECT CASE WHEN n >= 10 THEN 'dost' ELSE 'málo' END\nFROM vstup;\n",
        tests=tests(lambda v: one("vstup", "n", v)))

    s.topic("arrays", 5, ("Skupiny: GROUP BY", "Groups: GROUP BY"),
        ("GROUP BY rozdělí řádky do skupin podle hodnoty a agregace pak běží pro každou skupinu zvlášť. GROUP_CONCAT slepí texty ze skupiny.",
         "GROUP BY splits rows into groups by a value and aggregates then run for each group. GROUP_CONCAT glues the texts of a group together."),
        ("Sloupec bez agregace patří do GROUP BY.", "A column without an aggregate belongs in GROUP BY."),
        "SELECT SUM(x) FROM (SELECT 'a' AS k, 2 AS x UNION ALL SELECT 'a', {v} UNION ALL SELECT 'b', 9) GROUP BY k HAVING k = 'a';\n", 5, ["7", "16", "5"],
        ("Ve skupině a jsou 2 a 5.", "Group a holds 2 and 5."),
        ("Tabulka prodeje má sloupce druh a kusy. Vypiš každý druh a k němu součet jeho kusů zvětšený o n z tabulky vstup.", "The table prodeje has the columns druh and kusy. Print every druh with the sum of its kusy plus n from the table vstup."),
        "SELECT druh, kusy\nFROM prodeje;\n", "SELECT druh, SUM(kusy) + (SELECT n FROM vstup)\nFROM prodeje\nGROUP BY druh;\n",
        tests=tests(lambda v: {"prodeje": table("druh kusy", ["lano", 2], ["sůl", 5], ["lano", 3]), **one("vstup", "n", v)}))

    s.topic("sql_having", 5, ("Výběr skupin: HAVING", "Picking groups: HAVING"),
        ("WHERE vybírá řádky před seskupením, HAVING vybírá celé skupiny po něm. Podmínku na součet, počet nebo průměr dej do HAVING.",
         "WHERE picks rows before grouping, HAVING picks whole groups after it. A condition on a sum, count or average goes into HAVING."),
        ("Agregace ve WHERE skončí chybou.", "An aggregate in WHERE ends in an error."),
        "SELECT COUNT(*) FROM (SELECT k FROM (SELECT 'a' AS k UNION ALL SELECT 'a' UNION ALL SELECT 'b' UNION ALL SELECT 'a') GROUP BY k HAVING COUNT(*) >= {v});\n", 2, ["2", "3", "1"],
        ("Skupina a má 3 řádky, b jen 1. Aspoň 2 má jen jedna.", "Group a has 3 rows, b just 1. Only one has at least 2."),
        ("Tabulka prodeje má sloupce druh a kusy. Vypiš druhy, jejichž součet kusů je aspoň n z tabulky vstup.", "The table prodeje has the columns druh and kusy. Print the druh whose sum of kusy is at least n from the table vstup."),
        "SELECT druh\nFROM prodeje\nGROUP BY druh;\n", "SELECT druh\nFROM prodeje\nGROUP BY druh\nHAVING SUM(kusy) >= (SELECT n FROM vstup);\n",
        correct=2, tests=tests(lambda v: {"prodeje": table("druh kusy", ["lano", 2], ["sůl", 9], ["lano", 4], ["med", 3]), **one("vstup", "n", v)}))

    s.topic("sql_join", 6, ("Spojení tabulek: JOIN", "Joining tables: JOIN"),
        ("JOIN spojí řádky dvou tabulek, které spolu souvisí. Za ON napiš, podle čeho. Sloupce z obou tabulek rozlišíš jménem tabulky nebo zkratkou po AS.",
         "JOIN pairs rows of two tables that belong together. After ON write by what. Tell columns of the two tables apart by the table name or a short alias after AS."),
        ("JOIN bez ON spojí každý řádek s každým.", "A JOIN without ON pairs every row with every row."),
        "SELECT COUNT(*) FROM (SELECT 1 AS id UNION ALL SELECT 2) AS a JOIN (SELECT {v} AS id) AS b ON a.id = b.id;\n", 2, ["0", "1", "2"],
        ("V první tabulce je právě jeden řádek s id 2.", "The first table has exactly one row with id 2."),
        ("Tabulky lide (id, jmeno) a mince (clovek, pocet). Vypiš jméno a počet jen u těch, kdo mají víc mincí než n z tabulky vstup.", "Tables lide (id, jmeno) and mince (clovek, pocet). Print name and count only for those with more coins than n from the table vstup."),
        "SELECT jmeno, 0\nFROM lide;\n", "SELECT l.jmeno, m.pocet\nFROM lide AS l\nJOIN mince AS m ON m.clovek = l.id\nWHERE m.pocet > (SELECT n FROM vstup);\n",
        correct=1, tests=tests(lambda v: {"lide": table("id jmeno", [1, "Ida"], [2, "Lex"], [3, "Ota"]), "mince": table("clovek pocet", [1, 4], [2, 9], [3, 15]), **one("vstup", "n", v)}))

    s.topic("sql_null", 6, ("Prázdné místo: NULL", "The empty spot: NULL"),
        ("NULL znamená, že hodnota chybí. Hledá se přes IS NULL, COALESCE ji nahradí a LEFT JOIN ji dosadí řádkům, kterým se vpravo nic nenašlo.",
         "NULL means a value is missing. Find it with IS NULL, replace it with COALESCE, and LEFT JOIN fills it in for rows that found nothing on the right."),
        ("Podmínka = NULL nikdy neplatí.", "The condition = NULL never holds."),
        "SELECT COALESCE(NULLIF({v}, 0), 99);\n", 0, ["0", "NULL", "99"],
        ("NULLIF udělá z nuly NULL a COALESCE ho nahradí.", "NULLIF turns zero into NULL and COALESCE replaces it."),
        ("Tabulka sklad má sloupec kusy, někde prázdný. Vypiš kusy a prázdné nahraď číslem n z tabulky vstup.", "The table sklad has the column kusy, sometimes empty. Print kusy and replace empty ones with n from the table vstup."),
        "SELECT kusy\nFROM sklad;\n", "SELECT COALESCE(kusy, (SELECT n FROM vstup))\nFROM sklad;\n",
        correct=2, tests=tests(lambda v: {**column("sklad", "kusy", 4, None, 0), **one("vstup", "n", v)}))

    s.topic("sql_create", 7, ("Tvorba tabulek", "Creating tables"),
        ("CREATE TABLE založí tabulku. PRIMARY KEY dává řádku jedinečné id, NOT NULL a UNIQUE hlídají hodnoty, DEFAULT doplní chybějící a CHECK zkontroluje rozsah.",
         "CREATE TABLE makes a table. PRIMARY KEY gives a row a unique id, NOT NULL and UNIQUE guard values, DEFAULT fills in a missing one and CHECK verifies a range."),
        ("Vložit hodnotu, která porušuje pravidlo: skript skončí chybou.", "Inserting a value that breaks a rule ends the script with an error."),
        "CREATE TABLE t (x INTEGER, y INTEGER DEFAULT 4);\nINSERT INTO t (x) VALUES ({v});\nSELECT x + y FROM t;\n", 3, ["7", "3", "NULL"],
        ("y se nezadalo, dostalo výchozí 4.", "y was not given, so it got the default 4."),
        ("Založ tabulku t se sloupcem x, vlož do ní číslo n z tabulky vstup a vypiš jeho dvojnásobek.", "Create a table t with a column x, insert n from the table vstup into it and print twice its value."),
        "SELECT n\nFROM vstup;\n", "CREATE TABLE t (x INTEGER NOT NULL);\nINSERT INTO t SELECT n FROM vstup;\nSELECT x * 2 FROM t;\n",
        tests=tests(lambda v: one("vstup", "n", v)))

    s.topic("familiar", 7, ("Paměť mezi voláními", "Memory between calls"),
        ("Tabulka zůstává mezi příkazy, takže si v ní můžeš pamatovat stav. Pomocník tak ukládá, co už udělal: jeden řádek upravuje pořád dokola.",
         "A table stays between statements, so you can remember state in it. A familiar stores what it has already done this way, updating one row again and again."),
        ("Nezapomeň na počáteční řádek, UPDATE prázdné tabulky nic neudělá.", "Do not forget the first row, an UPDATE of an empty table does nothing."),
        "CREATE TABLE s (n INTEGER);\nINSERT INTO s VALUES (0);\nUPDATE s SET n = n + {v};\nUPDATE s SET n = n + {v};\nSELECT n FROM s;\n", 3, ["3", "6", "0"],
        ("Obě změny se sčítají do stejného řádku.", "Both changes add up in the same row."),
        ("Tabulka s (n) má jeden řádek. Přičti k němu číslo z tabulky vstup (sloupec n) a vypiš nový stav.", "The table s (n) has one row. Add the number from the table vstup (column n) to it and print the new state."),
        "SELECT n FROM s;\n", "UPDATE s SET n = n + (SELECT n FROM vstup);\nSELECT n FROM s;\n",
        correct=1, tests=tests(lambda v: {**one("s", "n", 10), **one("vstup", "n", v)}))

    s.topic("sql_subquery", 8, ("Poddotazy a EXISTS", "Subqueries and EXISTS"),
        ("Dotaz v závorce může stát tam, kde hodnota nebo seznam. EXISTS se ptá, jestli poddotaz vrátil aspoň jeden řádek, a smí se odkazovat na řádek vnějšího dotazu.",
         "A query in brackets can stand where a value or a list goes. EXISTS asks whether the subquery returned at least one row and may refer to the outer row."),
        ("NOT IN se seznamem, ve kterém je NULL, nepustí nic.", "NOT IN with a list containing NULL lets nothing through."),
        "SELECT EXISTS (SELECT 1 FROM (SELECT 2 AS x UNION ALL SELECT 5) WHERE x > {v});\n", 4, ["0", "5", "1"],
        ("Číslo 5 je větší než 4, takže existuje.", "5 is greater than 4, so one exists."),
        ("Tabulka cisla má sloupec x. Vypiš čísla větší než průměr zmenšený o n z tabulky vstup.", "The table cisla has the column x. Print numbers above the average minus n from the table vstup."),
        "SELECT x\nFROM cisla;\n", "SELECT x\nFROM cisla\nWHERE x > (SELECT AVG(x) FROM cisla) - (SELECT n FROM vstup);\n",
        correct=2, tests=tests(lambda v: {**column("cisla", "x", 2, 8, 20, 30), **one("vstup", "n", v)}))

    s.topic("sql_sets", 8, ("Sjednocení a rozdíl", "Union and difference"),
        ("UNION spojí dva výsledky a shodné řádky vypustí, UNION ALL je nechá. INTERSECT nechá společné a EXCEPT ty z prvního, které v druhém nejsou.",
         "UNION joins two results and drops duplicates, UNION ALL keeps them. INTERSECT keeps the shared rows and EXCEPT those of the first that are missing in the second."),
        ("Oba dotazy musí mít stejný počet sloupců.", "Both queries need the same number of columns."),
        "SELECT COUNT(*) FROM (SELECT 1 UNION SELECT 2 UNION SELECT {v});\n", 2, ["2", "3", "1"],
        ("Dvojka se v UNION objeví jen jednou.", "The two appears only once in a UNION."),
        ("Tabulky a (x) a b (x). Vypiš čísla z a, která v b nejsou a jsou menší než n z tabulky vstup.", "Tables a (x) and b (x). Print numbers of a that are not in b and are smaller than n from the table vstup."),
        "SELECT x\nFROM a;\n", "SELECT x FROM a WHERE x < (SELECT n FROM vstup)\nEXCEPT\nSELECT x FROM b;\n",
        tests=tests(lambda v: {**column("a", "x", 1, 3, 4, 6, 8, 12), **column("b", "x", 3, 6), **one("vstup", "n", v)}))

    s.topic("sql_modify", 9, ("Změny dat", "Changing data"),
        ("INSERT přidává, UPDATE mění a DELETE maže. Bez WHERE se UPDATE i DELETE týkají všech řádků. INSERT … SELECT vloží výsledek dotazu.",
         "INSERT adds, UPDATE changes and DELETE removes. Without WHERE both UPDATE and DELETE touch every row. INSERT … SELECT inserts the result of a query."),
        ("Zapomenuté WHERE přepíše celou tabulku.", "A forgotten WHERE rewrites the whole table."),
        "CREATE TABLE t (x INTEGER);\nINSERT INTO t VALUES (1), (5), (9);\nDELETE FROM t WHERE x < {v};\nSELECT COUNT(*) FROM t;\n", 6, ["2", "0", "1"],
        ("Menší než 6 jsou 1 a 5, zbude jediné číslo.", "1 and 5 are below 6, only one number remains."),
        ("Tabulka ceny má sloupec cena. Zdraž každou o n z tabulky vstup a vypiš nové ceny.", "The table ceny has the column cena. Raise every price by n from the table vstup and print the new prices."),
        "SELECT cena FROM ceny;\n", "UPDATE ceny SET cena = cena + (SELECT n FROM vstup);\nSELECT cena FROM ceny;\n",
        correct=2, tests=tests(lambda v: {**column("ceny", "cena", 4, 10), **one("vstup", "n", v)}))

    s.topic("sql_script", 10, ("Celý skript", "A whole script"),
        ("Skript je řada příkazů se středníky: založit, naplnit, upravit a vypsat. Příkazy běží shora dolů a každý vidí, co udělaly ty před ním.",
         "A script is a row of statements separated by semicolons: create, fill, adjust and print. Statements run top to bottom and each sees what the earlier ones did."),
        ("Výpis dřív, než se data naplní.", "Printing before the data is filled in."),
        "CREATE TABLE t (x INTEGER);\nINSERT INTO t VALUES ({v});\nUPDATE t SET x = x * 2;\nINSERT INTO t SELECT x + 1 FROM t;\nSELECT SUM(x) FROM t;\n", 3, ["13", "7", "12"],
        ("Po zdvojení je 6, vloží se 7 a součet je 13.", "After doubling it is 6, 7 is added and the sum is 13."),
        ("Založ tabulku kopie (x) a zkopíruj do ní čísla z tabulky zdroj menší než n z tabulky vstup, potom vypiš jejich součet.", "Create a table kopie (x), copy into it the numbers of the table zdroj smaller than n from the table vstup, then print their sum."),
        "CREATE TABLE kopie (x INTEGER);\nSELECT SUM(x) FROM zdroj;\n",
        "CREATE TABLE kopie (x INTEGER);\nINSERT INTO kopie SELECT x FROM zdroj WHERE x < (SELECT n FROM vstup);\nSELECT COALESCE(SUM(x), 0) FROM kopie;\n",
        tests=tests(lambda v: {**column("zdroj", "x", 1, 4, 7, 11, 19), **one("vstup", "n", v)}))

    s.topic("sql_views", 11, ("Pohledy a odkazy", "Views and references"),
        ("Pohled je uložený dotaz se jménem, čte se jako tabulka a vždycky ukáže aktuální data. REFERENCES hlídá, že odkaz míří na existující řádek.",
         "A view is a stored query with a name. You read it like a table and it always shows current data. REFERENCES makes sure a link points at an existing row."),
        ("Vkládat potomka dřív než rodiče, na kterého odkazuje.", "Inserting a child before the parent it refers to."),
        "CREATE TABLE t (x INTEGER);\nINSERT INTO t VALUES (2);\nCREATE VIEW d AS SELECT x * 2 AS y FROM t;\nUPDATE t SET x = {v};\nSELECT y FROM d;\n", 9, ["4", "18", "9"],
        ("Pohled se počítá z tabulky znovu.", "A view is worked out from the table anew."),
        ("Tabulka cisla (x). Založ pohled velka s čísly většími než n z tabulky vstup a vypiš z něj jejich počet.", "Table cisla (x). Create a view velka with numbers above n from the table vstup and print how many it holds."),
        "SELECT COUNT(*) FROM cisla;\n", "CREATE VIEW velka AS SELECT x FROM cisla WHERE x > (SELECT n FROM vstup);\nSELECT COUNT(*) FROM velka;\n",
        correct=1, tests=tests(lambda v: {**column("cisla", "x", 3, 6, 9, 14, 25), **one("vstup", "n", v)}))

    s.topic("sql_window", 12, ("Okenní funkce", "Window functions"),
        ("Okno počítá přes víc řádků, ale řádky nesloučí. SUM(x) OVER (ORDER BY den) je průběžný součet, PARTITION BY dělí okno po skupinách a LAG sahá na předchozí řádek.",
         "A window computes over several rows without merging them. SUM(x) OVER (ORDER BY den) is a running total, PARTITION BY splits it into groups and LAG reaches to the previous row."),
        ("OVER () bez řazení dá všem stejný součet.", "OVER () without ordering gives everyone the same total."),
        "SELECT SUM(x) OVER (ORDER BY x) FROM (SELECT 1 AS x UNION ALL SELECT {v}) ORDER BY x DESC LIMIT 1;\n", 6, ["6", "7", "1"],
        ("Průběžný součet u posledního řádku je 1 + 6.", "The running total at the last row is 1 + 6."),
        ("Tabulka dny (den, zisk). Vypiš den a průběžný součet zisku zvětšený o n z tabulky vstup.", "Table dny (den, zisk). Print the day and the running total of zisk plus n from the table vstup."),
        "SELECT den, zisk\nFROM dny;\n", "SELECT den, SUM(zisk) OVER (ORDER BY den) + (SELECT n FROM vstup)\nFROM dny;\n",
        correct=1, tests=tests(lambda v: {"dny": table("den zisk", [1, 3], [2, 8], [3, 1]), **one("vstup", "n", v)}))

    s.topic("sql_transaction", 13, ("Transakce", "Transactions"),
        ("BEGIN otevře transakci, COMMIT její změny uloží a ROLLBACK je zahodí. Převod tak proběhne celý, nebo vůbec.",
         "BEGIN opens a transaction, COMMIT saves its changes and ROLLBACK throws them away. A transfer then happens whole or not at all."),
        ("Bez COMMIT se na konci skriptu změny ztratí.", "Without COMMIT the changes are lost at the end of the script."),
        "CREATE TABLE u (x INTEGER);\nINSERT INTO u VALUES (10);\nBEGIN;\nUPDATE u SET x = x - {v};\nROLLBACK;\nSELECT x FROM u;\n", 4, ["6", "10", "4"],
        ("ROLLBACK vrátí stav před BEGIN.", "ROLLBACK restores the state before BEGIN."),
        ("Tabulka ucet (kdo, castka) má A a B. Přesuň n z tabulky vstup z A na B v transakci a vypiš obě částky.", "The table ucet (kdo, castka) has A and B. Move n from the table vstup from A to B in a transaction and print both amounts."),
        "SELECT castka FROM ucet;\n",
        "BEGIN;\nUPDATE ucet SET castka = castka - (SELECT n FROM vstup) WHERE kdo = 'A';\nUPDATE ucet SET castka = castka + (SELECT n FROM vstup) WHERE kdo = 'B';\nCOMMIT;\nSELECT castka FROM ucet;\n",
        correct=1, tests=tests(lambda v: {"ucet": table("kdo castka", ["A", 40], ["B", 1]), **one("vstup", "n", v)}))

    s.topic("sql_trigger", 14, ("Triggery", "Triggers"),
        ("Trigger je kus skriptu, který se spustí sám po INSERT, UPDATE nebo DELETE, případně před nimi. Nový řádek je NEW, starý OLD a WHEN určuje, kdy se má spustit. SELECT RAISE(IGNORE) uvnitř triggeru BEFORE řádek tiše zahodí.",
         "A trigger is a piece of script that runs by itself after, or before, an INSERT, UPDATE or DELETE. The new row is NEW, the old one OLD, and WHEN decides when it runs. SELECT RAISE(IGNORE) inside a BEFORE trigger silently drops the row."),
        ("Trigger založený až po vložení se k dřívějším řádkům nevrátí.", "A trigger created after an insert does not go back to earlier rows."),
        "CREATE TABLE a (x INTEGER);\nCREATE TABLE b (y INTEGER);\nCREATE TRIGGER t AFTER INSERT ON a BEGIN INSERT INTO b VALUES (NEW.x * 2); END;\nINSERT INTO a VALUES ({v});\nSELECT y FROM b;\n", 4, ["4", "2", "8"],
        ("Trigger zapsal dvojnásobek nové hodnoty.", "The trigger wrote twice the new value."),
        ("Tabulka prijato (x) a tabulka denik (z). Trigger má po vložení do prijato zapsat do denik NEW.x zvětšené o n z tabulky vstup. Vlož čísla z tabulky zdroj a vypiš denik.", "Tables prijato (x) and denik (z). After an insert into prijato the trigger should write NEW.x plus n from the table vstup into denik. Insert the numbers of the table zdroj and print denik."),
        "CREATE TABLE prijato (x INTEGER);\nCREATE TABLE denik (z INTEGER);\nINSERT INTO prijato SELECT x FROM zdroj;\nSELECT z FROM denik;\n",
        "CREATE TABLE prijato (x INTEGER);\nCREATE TABLE denik (z INTEGER);\nCREATE TRIGGER t AFTER INSERT ON prijato BEGIN INSERT INTO denik SELECT NEW.x + n FROM vstup; END;\nINSERT INTO prijato SELECT x FROM zdroj;\nSELECT z FROM denik;\n",
        correct=2, tests=tests(lambda v: {**column("zdroj", "x", 2, 7), **one("vstup", "n", v)}))

    s.topic("sql_checks", 15, ("Kontrolní dotazy", "Check queries"),
        ("Kontrolní dotaz má vrátit špatné řádky. Když nevrátí nic, je všechno v pořádku. Hledá duplicity, chybějící vazby a hodnoty mimo rozsah včetně prázdných.",
         "A check query returns the bad rows. When it returns nothing, all is well. It hunts duplicates, missing links and values out of range, empty ones included."),
        ("Zapomenout na NULL: porovnání ho nechytí.", "Forgetting NULL: comparisons do not catch it."),
        "SELECT COUNT(*) FROM (SELECT 5 AS x UNION ALL SELECT NULL UNION ALL SELECT {v}) WHERE x IS NULL OR x > 10;\n", 20, ["2", "1", "3"],
        ("Vadná je prázdná hodnota i číslo 20.", "Both the empty value and 20 are faulty."),
        ("Tabulka mereni (x). Vypiš, kolik měření je prázdných nebo větších než n z tabulky vstup.", "Table mereni (x). Print how many readings are empty or greater than n from the table vstup."),
        "SELECT COUNT(*) FROM mereni WHERE x > (SELECT n FROM vstup);\n", "SELECT COUNT(*)\nFROM mereni\nWHERE x IS NULL OR x > (SELECT n FROM vstup);\n",
        tests=tests(lambda v: {**column("mereni", "x", 3, None, 8, 15), **one("vstup", "n", v)}))

    s.topic("sql_cte", 16, ("WITH: pojmenované mezivýsledky", "WITH: named results"),
        ("WITH jmeno AS (dotaz) pojmenuje mezivýsledek, který pak čteš jako tabulku. Složitý dotaz se tím rozdělí na čitelné kroky.",
         "WITH name AS (query) names an intermediate result which you then read like a table. A complex query splits into readable steps."),
        ("WITH platí jen pro jeden příkaz, za ním už jméno neexistuje.", "WITH lasts for one statement only, after it the name is gone."),
        "WITH dvojky AS (SELECT {v} * 2 AS d) SELECT d + d FROM dvojky;\n", 3, ["6", "9", "12"],
        ("d je 6 a d + d je 12.", "d is 6 and d + d is 12."),
        ("Tabulka platby (kdo, castka). Sečti platby po lidech přes WITH a vypiš jen součty nad n z tabulky vstup.", "Table platby (kdo, castka). Sum payments per person with WITH and print only sums above n from the table vstup."),
        "SELECT kdo, castka\nFROM platby;\n",
        "WITH soucty AS (\n    SELECT kdo, SUM(castka) AS celkem FROM platby GROUP BY kdo\n)\nSELECT kdo, celkem FROM soucty WHERE celkem > (SELECT n FROM vstup);\n",
        correct=2, tests=tests(lambda v: {"platby": table("kdo castka", ["Ida", 3], ["Lex", 9], ["Ida", 4]), **one("vstup", "n", v)}))

    s.topic("recursion", 16, ("Rekurze v dotazu", "Recursion in a query"),
        ("WITH RECURSIVE začne základními řádky a k nim přidává další z těch, které právě vznikly, dokud podmínka nepřestane platit.",
         "WITH RECURSIVE starts with base rows and keeps adding more from the ones just made until the condition stops holding."),
        ("Bez zastavovací podmínky rekurze nikdy neskončí.", "Without a stopping condition the recursion never ends."),
        "WITH RECURSIVE r(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM r WHERE x < {v}) SELECT SUM(x) FROM r;\n", 4, ["4", "10", "5"],
        ("Řada 1, 2, 3, 4 má součet 10.", "The row 1, 2, 3, 4 sums to 10."),
        ("Tabulka vstup má sloupec n. Vypiš rekurzí všechna čísla od 1 do n.", "The table vstup has the column n. Print all numbers from 1 to n with recursion."),
        "SELECT n\nFROM vstup;\n", "WITH RECURSIVE r(x) AS (\n    SELECT 1\n    UNION ALL\n    SELECT x + 1 FROM r, vstup WHERE x < n\n)\nSELECT x FROM r;\n",
        correct=1, tests=tests(lambda v: one("vstup", "n", v)))

    s.topic("sql_design", 17, ("Návrh evidence", "Designing a register"),
        ("Dobrá evidence dělí data do tabulek bez opakování, spojuje je odkazy, hlídá pravidly a přehledy z nich dělá pohledy. Triggery zapisují, co se změnilo.",
         "A good register splits data into tables without repetition, links them with references, guards them with rules and builds overviews as views. Triggers record what changed."),
        ("Všechno v jedné tabulce: jména se pak opakují a rozcházejí.", "Everything in one table: names repeat and drift apart."),
        "CREATE TABLE t (x INTEGER UNIQUE);\nINSERT OR IGNORE INTO t VALUES (1), ({v}), (1);\nSELECT COUNT(*) FROM t;\n", 2, ["3", "1", "2"],
        ("Druhá jednička se přeskočí, protože sloupec je UNIQUE.", "The second one is skipped because the column is UNIQUE."),
        ("Tabulka hlasy (clen, volba) a tabulka vstup (n). Vypiš, kolik členů hlasovalo pro alespoň n-krát.", "Table hlasy (clen, volba) and table vstup (n). Print how many members voted pro at least n times."),
        "SELECT COUNT(*)\nFROM hlasy;\n",
        "SELECT COUNT(*)\nFROM (\n    SELECT clen FROM hlasy WHERE volba = 'pro'\n    GROUP BY clen HAVING COUNT(*) >= (SELECT n FROM vstup)\n);\n",
        correct=2, tests=tests(lambda v: {"hlasy": table("clen volba", ["Ada", "pro"], ["Ada", "pro"], ["Ada", "pro"], ["Orm", "pro"], ["Orm", "proti"], ["Lex", "pro"], ["Lex", "pro"]), **one("vstup", "n", v)}))

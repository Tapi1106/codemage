"""SQL, oblast 15: Dílna nástrojů. Kontrolní dotazy na špatná data, hledání chyb a psaní testů."""
from kit import check_code, code, hide_rows, show_rows, table


def verdikt(formula):
    """Kontrola testů hráče: každý řádek tabulky testy musí sedět s danou verzí vzorce, jinak CHECK shodí skript."""
    return ("CREATE TABLE verdikt (ok INTEGER CHECK (ok));\n"
            "INSERT INTO verdikt SELECT (%s) IS ocekavano FROM testy;\n" % formula)


def trial(correct, *broken):
    versions = [("správná verze", correct, False)] + [("rozbitá verze %d" % n, f, True) for n, f in enumerate(broken, 1)]
    return [check_code(";\n" + verdikt(formula), fails, category) for category, formula, fails in versions]


FLAT = "CASE WHEN kg <= 10 THEN 5 ELSE kg * 2 END"
FEE = "CASE WHEN cech = 1 THEN (%s) / 2 ELSE %s END" % (FLAT, FLAT)


def fill(s):
    s.modify("r15_q01", "inspector", ("Uprav: dvojčata mezi zásilkami", "Modify: twins among the parcels"),
        ("Kontrolor tuší, že některé kódy zásilek jsou zapsané dvakrát. Dotaz zatím počítá všechny kódy z tabulky zasilky (sloupce id a kod). Uprav ho, aby vypsal jen kódy, které se opakují, a k nim počet a nejmenší id.",
         "The inspector suspects that some parcel codes are written twice. The query currently counts every code of the table zasilky (columns id and kod). Change it to print only codes that repeat, with their count and their smallest id."),
        starter=code("""
            SELECT kod, COUNT(*)
            FROM zasilky
            GROUP BY kod;
        """),
        solution=code("""
            SELECT kod, COUNT(*), MIN(id)
            FROM zasilky
            GROUP BY kod
            HAVING COUNT(*) > 1;
        """),
        tests=[show_rows({"zasilky": table("id kod", [1, "A7"], [2, "B2"], [3, "A7"], [4, "C9"])}, [["A7", 2, 1]]),
               show_rows({"zasilky": table("id kod", [5, "D"], [2, "D"], [9, "E"], [4, "E"], [6, "D"])}, [["D", 3, 2], ["E", 2, 4]]),
               hide_rows({"zasilky": table("id kod", [1, "X"], [2, "Y"])}, [], "bez dvojčat")],
        hints=[("Skupina vzniká po kódu. Jak poznáš, že je ve skupině víc než jeden řádek?", "A group forms per code. How do you tell a group holds more than one row?"),
               ("Podmínka nad skupinou patří do HAVING.", "A condition on a group belongs in HAVING.")])

    s.write("r15_q02", "tester", ("Osamělé součástky", "Orphaned parts"),
        ("Zkoušečka strojů hledá součástky, které nepatří k žádnému existujícímu stroji. Tabulka stroje má sloupec id, tabulka soucastky sloupce nazev a stroj_id. Vypiš názvy součástek, které mají stroj_id prázdné nebo v něm číslo stroje, který neexistuje.",
         "The machine tester is looking for parts that belong to no existing machine. The table stroje (machines) has the column id, the table soucastky (parts) has nazev and stroj_id. Print the names of parts whose stroj_id is empty or whose machine does not exist."),
        starter=code("""
            SELECT nazev
            FROM soucastky
            WHERE stroj_id IS NULL;
        """),
        solution=code("""
            SELECT c.nazev
            FROM soucastky AS c
            LEFT JOIN stroje AS s ON s.id = c.stroj_id
            WHERE s.id IS NULL;
        """),
        tests=[show_rows({"stroje": table("id", [1], [2]), "soucastky": table("nazev stroj_id", ["ozubí", 1], ["páka", 5], ["šroub", None])},
                         [["páka"], ["šroub"]]),
               show_rows({"stroje": table("id", [3]), "soucastky": table("nazev stroj_id", ["klika", 3])}, []),
               hide_rows({"stroje": table("id"), "soucastky": table("nazev stroj_id", ["pružina", 7])}, [["pružina"]], "žádné stroje"),
               hide_rows({"stroje": table("id", [1], [2]), "soucastky": table("nazev stroj_id")}, [], "žádné součástky")],
        hints=[("Součástka s číslem stroje, který neexistuje, nemá stroj_id prázdné.", "A part with the number of a machine that does not exist does not have an empty stroj_id."),
               ("Spoj zleva se stroji a ponech řádky, kterým se vpravo nic nenašlo.", "Left join the machines and keep the rows that found nothing on the right.")])

    s.fix("r15_q03", "mechanic", ("Oprav: nikdo nepotřebuje opravu", "Fix: nobody needs a repair"),
        ("Mechanik hledá stroje, které nikdy nebyly v servisu (tabulky stroje se sloupci id a nazev, servis se sloupcem stroj_id). Dotaz ale nevypíše nic, ani když takové stroje jsou. V záznamech servisu je totiž pár řádků bez čísla stroje.",
         "The mechanic looks for machines that have never been serviced (tables stroje with id and nazev, servis with stroj_id). The query prints nothing even when there are such machines. Some service records have no machine number."),
        starter=code("""
            SELECT nazev
            FROM stroje
            WHERE id NOT IN (SELECT stroj_id FROM servis);
        """),
        solution=code("""
            SELECT nazev
            FROM stroje
            WHERE NOT EXISTS (SELECT 1 FROM servis AS v WHERE v.stroj_id = stroje.id);
        """),
        tests=[show_rows({"stroje": table("id nazev", [1, "lis"], [2, "kolo"]), "servis": table("stroj_id", [1])}, [["kolo"]]),
               show_rows({"stroje": table("id nazev", [1, "lis"], [2, "kolo"]), "servis": table("stroj_id", [1], [None])}, [["kolo"]]),
               hide_rows({"stroje": table("id nazev", [3, "pila"]), "servis": table("stroj_id", [None])}, [["pila"]], "jen záznamy bez čísla"),
               hide_rows({"stroje": table("id nazev", [3, "pila"]), "servis": table("stroj_id", [3])}, [], "vše zkontrolováno")],
        hints=[("Porovnání s NULL není ani pravda, ani nepravda.", "A comparison with NULL is neither true nor false."),
               ("NOT IN s prázdnou hodnotou v seznamu nic nepustí. NOT EXISTS tu past nemá.", "NOT IN with an empty value in the list lets nothing through. NOT EXISTS has no such trap.")])

    s.fix("r15_q04", "toolmaster", ("Oprav: čidla, která mlčí", "Fix: sensors that stay silent"),
        ("Mistryně Ida chce seznam vadných měření z tabulky mereni (sloupce cidlo a teplota). Vadné je každé, které neleží mezi 0 a 100 včetně. Dotaz ale přehlíží čidla, která nic nenaměřila.",
         "Master Ida wants a list of faulty readings from the table mereni (columns cidlo, sensor, and teplota, temperature). Anything not between 0 and 100 inclusive is faulty. But the query overlooks sensors that measured nothing."),
        starter=code("""
            SELECT cidlo
            FROM mereni
            WHERE teplota < 0 OR teplota > 100;
        """),
        solution=code("""
            SELECT cidlo
            FROM mereni
            WHERE teplota IS NULL OR teplota < 0 OR teplota > 100;
        """),
        tests=[show_rows({"mereni": table("cidlo teplota", ["a", 50], ["b", None], ["c", 130])}, [["b"], ["c"]]),
               show_rows({"mereni": table("cidlo teplota", ["d", -3], ["e", 20])}, [["d"]]),
               hide_rows({"mereni": table("cidlo teplota", ["f", 0], ["g", 100], ["h", 101])}, [["h"]], "krajní hodnoty"),
               hide_rows({"mereni": table("cidlo teplota", ["i", None])}, [["i"]], "jen mlčící čidlo")],
        hints=[("Kolik dá porovnání prázdné hodnoty s nulou?", "What does comparing an empty value with zero give?"),
               ("Prázdnou hodnotu hlídá zvláštní podmínka IS NULL.", "An empty value is checked by the separate condition IS NULL.")])

    s.write("r15_q05", "mechanic", ("Kontrolní list skladu", "The stockroom checklist"),
        ("Mechanik chce jedním skriptem zkontrolovat tabulku sklad (kod, cena, kusy). Vypiš vždy tři řádky (pravidlo, pocet): bez ceny (řádky s prázdnou cenou), zaporne kusy (řádky se záporným počtem) a duplicita (kolik různých kódů je zapsáno víc než jednou). Řádek se vypíše, i když je počet 0.",
         "The mechanic wants one script to check the table sklad (kod, cena, kusy: code, price, pieces). Always print three rows with pravidlo (the rule) and pocet (the count): bez ceny (rows with an empty price), zaporne kusy (rows with a negative count) and duplicita (how many different codes are listed more than once). A row is printed even when its count is 0."),
        starter=code("""
            SELECT 'bez ceny', COUNT(*) FROM sklad WHERE cena IS NULL;
        """),
        solution=code("""
            SELECT 'bez ceny' AS pravidlo, COUNT(*) AS pocet FROM sklad WHERE cena IS NULL
            UNION ALL
            SELECT 'zaporne kusy', COUNT(*) FROM sklad WHERE kusy < 0
            UNION ALL
            SELECT 'duplicita', COUNT(*)
            FROM (SELECT kod FROM sklad GROUP BY kod HAVING COUNT(*) > 1);
        """),
        tests=[show_rows({"sklad": table("kod cena kusy", ["a", 3, 2], ["b", None, -1], ["a", 5, 0])}, [["bez ceny", 1], ["zaporne kusy", 1], ["duplicita", 1]]),
               show_rows({"sklad": table("kod cena kusy", ["x", 1, 1])}, [["bez ceny", 0], ["zaporne kusy", 0], ["duplicita", 0]]),
               hide_rows({"sklad": table("kod cena kusy")}, [["bez ceny", 0], ["zaporne kusy", 0], ["duplicita", 0]], "prázdný sklad"),
               hide_rows({"sklad": table("kod cena kusy", ["k", None, -2], ["k", None, -3], ["k", 1, 4], ["m", 1, -1], ["m", 2, 1])},
                         [["bez ceny", 2], ["zaporne kusy", 3], ["duplicita", 2]], "trojice se počítá jednou")],
        hints=[("Každé pravidlo je samostatný dotaz, tři dotazy se spojí pod sebe.", "Each rule is a query of its own, three queries are put under each other."),
               ("Počet opakovaných kódů je počet řádků vnitřního dotazu se seskupením a HAVING.", "The number of repeated codes is the number of rows of an inner query with grouping and HAVING.")])

    s.fix("r15_q06", "toolmaster", ("Oprav: tržby, které narostly", "Fix: revenue that grew"),
        ("Ida kontroluje účty: tabulka objednavky (id, zakaznik, cena) a polozky (objednavka_id, nazev). Přehled má pro každého zákazníka vypsat součet cen jeho objednávek a počet všech položek. Součty jsou ale u objednávek s více položkami nafouknuté. Najdi proč.",
         "Ida checks the books: table objednavky (orders: id, zakaznik, customer, cena, price) and polozky (items: objednavka_id, nazev). The report should show, for every customer, the sum of the prices of their orders and the number of all items. But sums are inflated for orders with several items. Find out why."),
        starter=code("""
            SELECT o.zakaznik, SUM(o.cena) AS soucet, COUNT(p.nazev) AS polozek
            FROM objednavky AS o
            LEFT JOIN polozky AS p ON p.objednavka_id = o.id
            GROUP BY o.zakaznik;
        """),
        solution=code("""
            SELECT o.zakaznik, SUM(o.cena) AS soucet,
                   SUM((SELECT COUNT(*) FROM polozky AS p WHERE p.objednavka_id = o.id)) AS polozek
            FROM objednavky AS o
            GROUP BY o.zakaznik;
        """),
        tests=[show_rows({"objednavky": table("id zakaznik cena", [1, "Ota", 10], [2, "Ida", 7]), "polozky": table("objednavka_id nazev", [1, "lano"], [1, "olej"], [2, "sůl"])},
                         [["Ota", 10, 2], ["Ida", 7, 1]]),
               show_rows({"objednavky": table("id zakaznik cena", [1, "Lex", 4], [2, "Lex", 6]), "polozky": table("objednavka_id nazev", [1, "nůž"], [2, "hrnec"], [2, "džbán"])},
                         [["Lex", 10, 3]]),
               hide_rows({"objednavky": table("id zakaznik cena", [3, "Brok", 9]), "polozky": table("objednavka_id nazev")}, [["Brok", 9, 0]], "objednávka bez položek")],
        hints=[("Podívej se, kolikrát se jedna objednávka objeví po spojení s položkami.", "See how many times one order appears after joining it with its items."),
               ("Ceny sčítej před spojením, nebo položky spočítej odděleně pro každou objednávku.", "Add up the prices before joining, or count the items separately for each order.")])

    s.write("r15_q07", "tester", ("Napiš testy pro váhu", "Write tests for the scale"),
        ("Váha zaokrouhluje hmotnost zásilek nahoru na násobek 5 kg (0 zůstane 0, ze 6 kg bude 10 kg). Místo kódu píšeš testy: naplň tabulku testy (kg, ocekavano) řádky se vstupem a správným výsledkem. Zkouška je pustí proti správné váze, kde musí všechny sedět, a proti rozbitým, kde aspoň jeden sedět nesmí. Každý příkaz ukonči středníkem.",
         "The scale rounds the weight of a parcel up to a multiple of 5 kg (0 stays 0, 6 kg becomes 10 kg). Instead of code you write tests: fill the table testy (kg and ocekavano, the expected value) with rows of an input and the correct result. The trial runs them against the correct scale, where all must match, and against broken ones, where at least one must not. End every statement with a semicolon."),
        starter=code("""
            CREATE TABLE testy (kg INTEGER, ocekavano INTEGER);

            INSERT INTO testy VALUES (5, 5);
        """),
        solution=code("""
            CREATE TABLE testy (kg INTEGER, ocekavano INTEGER);

            INSERT INTO testy VALUES (0, 0), (5, 5), (6, 10);
        """),
        tests=trial("(kg + 4) / 5 * 5", "kg / 5 * 5", "(kg / 5 + 1) * 5"),
        hints=[("Vyber vstupy, kde se správná váha od špatné liší. Násobky pěti a čísla mezi nimi.", "Pick inputs where the right scale differs from a wrong one. Multiples of five and numbers in between."),
               ("Jedno číslo přesně na násobku a jedno těsně nad ním odhalí obě rozbité verze.", "One number exactly on a multiple and one just above it expose both broken versions.")])

    s.write("r15_boss", "toolmaster", ("Zkouška: testy pro poplatek", "Trial: tests for the fee"),
        ("Mistryně Ida ti dá jen pravidlo dopravného: zásilka do 10 kg včetně stojí 5 mincí, těžší stojí 2 mince za kilo. Člen cechu (cech je 1, jinak 0) platí polovinu, zaokrouhlenou dolů. Zkouška běží proti správnému výpočtu a proti čtyřem rozbitým. Naplň tabulku testy (kg, cech, ocekavano) tak, aby správný prošel a každý rozbitý spadl. Každý příkaz ukonči středníkem.",
         "Master Ida gives you only the rule for shipping: a parcel up to 10 kg inclusive costs 5 coins, a heavier one 2 coins per kilo. A guild member (cech is 1, otherwise 0) pays half, rounded down. The trial runs against the correct calculation and four broken ones. Fill the table testy (kg, cech and ocekavano, the expected fee) so that the correct one passes and every broken one fails. End every statement with a semicolon."),
        starter=code("""
            CREATE TABLE testy (kg INTEGER, cech INTEGER, ocekavano INTEGER);

            INSERT INTO testy VALUES (3, 0, 5);
        """),
        solution=code("""
            CREATE TABLE testy (kg INTEGER, cech INTEGER, ocekavano INTEGER);

            INSERT INTO testy VALUES
                (10, 0, 5),
                (11, 0, 22),
                (3, 1, 2),
                (20, 1, 20);
        """),
        tests=trial(FEE,
                    "CASE WHEN cech = 1 THEN (CASE WHEN kg < 10 THEN 5 ELSE kg * 2 END) / 2 ELSE CASE WHEN kg < 10 THEN 5 ELSE kg * 2 END END",
                    "CASE WHEN cech = 1 THEN (%s + 1) / 2 ELSE %s END" % (FLAT, FLAT),
                    "CASE WHEN cech = 1 AND kg > 10 THEN (%s) / 2 ELSE %s END" % (FLAT, FLAT),
                    "CASE WHEN cech = 1 THEN (CASE WHEN kg <= 10 THEN 5 ELSE kg * 2 + 5 END) / 2 ELSE CASE WHEN kg <= 10 THEN 5 ELSE kg * 2 + 5 END END"),
        hints=[("Každá rozbitá verze chybí jinde: na hranici 10 kg, v zaokrouhlení, u lehkých zásilek členů a u těžkých.", "Each broken version fails somewhere else: at the 10 kg limit, in the rounding, for light parcels of members and for heavy ones."),
               ("Projdi si čtyři případy: přesně hranice, těsně nad ní, člen s lehkou zásilkou a člen s těžkou.", "Go through four cases: exactly the limit, just above it, a member with a light parcel and a member with a heavy one.")])

    # ---- malé úlohy polních úkolů

    s.field(15, ("Vypiš z tabulky zaznamy (id) ta id, která se opakují, každé jen jednou.", "Print from the table zaznamy (id) the ids that repeat, each only once."),
        starter="SELECT id FROM zaznamy GROUP BY id HAVING COUNT(*) > 0;\n",
        solution="SELECT id FROM zaznamy GROUP BY id HAVING COUNT(*) > 1;\n",
        tests=[show_rows({"zaznamy": table("id", [1], [2], [1])}, [[1]]), show_rows({"zaznamy": table("id", [5])}, []), hide_rows({"zaznamy": table("id", [3], [3], [4], [4])}, [[3], [4]])])
    s.field(15, ("Spočítej v tabulce udaje (jmeno) řádky, kde jméno chybí.", "Count the rows of the table udaje (jmeno) where the name is missing."),
        starter="SELECT COUNT(*) FROM udaje WHERE jmeno = NULL;\n",
        solution="SELECT COUNT(*) FROM udaje WHERE jmeno IS NULL;\n",
        tests=[show_rows({"udaje": table("jmeno", ["Ida"], [None])}, [[1]]), show_rows({"udaje": table("jmeno", [None], [None])}, [[2]]), hide_rows({"udaje": table("jmeno", ["Ota"])}, [[0]])])
    s.field(15, ("Tabulka ceny (vec, cena). Vypiš věci s cenou nula nebo zápornou.", "Table ceny (vec, cena). Print the things priced zero or less."),
        starter="SELECT vec FROM ceny WHERE cena < 0;\n",
        solution="SELECT vec FROM ceny WHERE cena <= 0;\n",
        tests=[show_rows({"ceny": table("vec cena", ["sůl", 0], ["meč", 5])}, [["sůl"]]), show_rows({"ceny": table("vec cena", ["lano", -2])}, [["lano"]]), hide_rows({"ceny": table("vec cena", ["med", 1])}, [])])
    s.field(15, ("Máš tabulky stroje (id) a zaznam (stroj_id). Vypiš čísla strojů bez záznamu.", "You have the tables stroje (id) and zaznam (stroj_id). Print the numbers of the machines with no record."),
        starter="SELECT s.id FROM stroje AS s JOIN zaznam AS z ON z.stroj_id = s.id;\n",
        solution="SELECT s.id FROM stroje AS s LEFT JOIN zaznam AS z ON z.stroj_id = s.id WHERE z.stroj_id IS NULL;\n",
        tests=[show_rows({"stroje": table("id", [1], [2]), "zaznam": table("stroj_id", [1])}, [[2]]), show_rows({"stroje": table("id", [3]), "zaznam": table("stroj_id")}, [[3]]),
               hide_rows({"stroje": table("id", [4]), "zaznam": table("stroj_id", [4])}, [])])
    s.field(15, ("Tabulka pokladna (castka). Vypiš, kolik řádků nemá kladnou částku, řádky s prázdnou částkou počítej také.", "Table pokladna (castka). Print how many rows do not have a positive amount, empty ones included."),
        starter="SELECT COUNT(*) FROM pokladna WHERE castka <= 0;\n",
        solution="SELECT COUNT(*) FROM pokladna WHERE castka IS NULL OR castka <= 0;\n",
        tests=[show_rows({"pokladna": table("castka", [4], [None], [-1])}, [[2]]), show_rows({"pokladna": table("castka", [0])}, [[1]]), hide_rows({"pokladna": table("castka", [8], [3])}, [[0]])])

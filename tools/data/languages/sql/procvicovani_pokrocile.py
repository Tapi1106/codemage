"""SQL: další výzvy k tématům oblastí 9 až 17 (nástěnka a zkoušky ve Stromu Znalostí)."""
from kit import table

from sql.procvicovani_zaklady import checks


def fill(s):
    # ---- oblast 9
    s.practice("sql_modify", ("Oprav: vymetený sklad", "Fix: the emptied store"),
        ("Tabulka sklad má sloupce nazev a kusy. Skript má smazat jen zboží, kterého je 0 kusů, ale smaže všechno.",
         "The table sklad has the columns nazev and kusy. The script should delete only goods with 0 pieces, but it deletes everything."),
        "DELETE FROM sklad;\n", "DELETE FROM sklad WHERE kusy = 0;\n",
        tests=checks(lambda v: {"sklad": table("nazev kusy", ["lano", 0], ["sůl", v], ["med", 0], ["svíčka", 2])}, check="SELECT nazev, kusy FROM sklad"))
    s.practice("sql_modify", ("Hotové do archivu", "Finished ones to the archive"),
        ("Tabulka objednavky (cislo, cena, hotovo) a prázdná tabulka archiv (cislo, cena). Hotové objednávky (hotovo = 1) přesuň do archivu: v archivu přibudou a v objednávkách zmizí.",
         "The table objednavky (cislo, cena, hotovo) and an empty table archiv (cislo, cena). Move the finished orders (hotovo = 1) to the archive: they appear in archiv and disappear from objednavky."),
        "INSERT INTO archiv SELECT cislo, cena FROM objednavky WHERE hotovo = 1;\n",
        "INSERT INTO archiv SELECT cislo, cena FROM objednavky WHERE hotovo = 1;\nDELETE FROM objednavky WHERE hotovo = 1;\n",
        tests=checks(lambda v: {"objednavky": table("cislo cena hotovo", [1, v, 1], [2, 30, 0], [3, 7, 1]), "archiv": table("cislo cena")},
                     check="SELECT 'archiv', cislo, cena FROM archiv UNION ALL SELECT 'ceka', cislo, cena FROM objednavky"))

    # ---- oblast 10
    s.practice("sql_script", ("Oprav: výpis moc brzy", "Fix: printed too early"),
        ("Skript má zkopírovat čísla z tabulky zdroj (x), všechna menší než 10 vynásobit deseti a vypsat součet. Vypsaný součet ale úpravu neobsahuje.",
         "The script should copy the numbers of the table zdroj (x), multiply all below 10 by ten and print the sum. The printed sum does not include the change."),
        "CREATE TABLE t (x INTEGER);\nINSERT INTO t SELECT x FROM zdroj;\nSELECT SUM(x) FROM t;\nUPDATE t SET x = x * 10 WHERE x < 10;\n",
        "CREATE TABLE t (x INTEGER);\nINSERT INTO t SELECT x FROM zdroj;\nUPDATE t SET x = x * 10 WHERE x < 10;\nSELECT SUM(x) FROM t;\n",
        tests=checks(lambda v: {"zdroj": table("x", [v], [3], [12])}))
    s.practice("sql_script", ("Souhrn prodeje", "A sales summary"),
        ("Tabulka prodeje má sloupce druh a kusy. Založ tabulku souhrn (druh, celkem), vlož do ní součet kusů každého druhu a ještě řádek s druhem vše a součtem všeho. Nakonec souhrn vypiš.",
         "The table prodeje has the columns druh and kusy. Create a table souhrn (druh, celkem), insert the total pieces of each kind and one more row with the kind vše (all) and the grand total. Finally print souhrn."),
        "CREATE TABLE souhrn (druh TEXT, celkem INTEGER);\nSELECT druh, kusy FROM prodeje;\n",
        "CREATE TABLE souhrn (druh TEXT, celkem INTEGER);\nINSERT INTO souhrn SELECT druh, SUM(kusy) FROM prodeje GROUP BY druh;\nINSERT INTO souhrn SELECT 'vše', SUM(kusy) FROM prodeje;\nSELECT druh, celkem FROM souhrn;\n",
        tests=checks(lambda v: {"prodeje": table("druh kusy", ["lano", 2], ["sůl", v], ["lano", 3])}))

    # ---- oblast 11
    s.practice("sql_views", ("Oprav: zastaralý přehled", "Fix: the stale overview"),
        ("Tabulka zbozi (nazev, cena). Přehled levne má ukazovat zboží pod 10 grošů i po slevě, ale ukazuje stará data. Udělej z něj pohled.",
         "The table zbozi (nazev, cena). The overview levne should show goods under 10 groats even after the discount, but it shows old data. Turn it into a view."),
        "CREATE TABLE levne (nazev TEXT, cena INTEGER);\nINSERT INTO levne SELECT nazev, cena FROM zbozi WHERE cena < 10;\nUPDATE zbozi SET cena = cena - 5;\nSELECT nazev, cena FROM levne;\n",
        "CREATE VIEW levne AS SELECT nazev, cena FROM zbozi WHERE cena < 10;\nUPDATE zbozi SET cena = cena - 5;\nSELECT nazev, cena FROM levne;\n",
        tests=checks(lambda v: {"zbozi": table("nazev cena", ["lano", 12], ["sůl", v], ["med", 30])}))
    s.practice("sql_views", ("Volná místa ve třídách", "Free seats in classes"),
        ("Tabulky tridy (id, nazev, mista) a zaci (jmeno, trida). Založ pohled volno: název třídy a kolik míst v ní zbývá, i u prázdné třídy. Potom pohled vypiš.",
         "Tables tridy (id, nazev, mista) and zaci (jmeno, trida). Create a view volno: the class name and how many seats remain, empty classes included. Then print the view."),
        "SELECT nazev, mista\nFROM tridy;\n",
        "CREATE VIEW volno AS\nSELECT t.nazev, t.mista - COUNT(z.jmeno) AS zbyva\nFROM tridy AS t\nLEFT JOIN zaci AS z ON z.trida = t.id\nGROUP BY t.id, t.nazev, t.mista;\nSELECT * FROM volno;\n",
        tests=checks(lambda v: {"tridy": table("id nazev mista", [1, "A", v], [2, "B", 20], [3, "C", 15]),
                                "zaci": table("jmeno trida", ["Ida", 1], ["Lex", 2], ["Ota", 2])}))

    # ---- oblast 12
    s.practice("sql_window", ("Oprav: smíchané týmy", "Fix: mixed-up teams"),
        ("Tabulka body (tym, kolo, b). Dotaz má u každého týmu počítat jeho vlastní průběžný součet, ale sčítá oba týmy dohromady.",
         "The table body (tym, kolo, b). The query should keep a running total for each team on its own, but it adds both teams together."),
        "SELECT tym, kolo, SUM(b) OVER (ORDER BY kolo)\nFROM body;\n",
        "SELECT tym, kolo, SUM(b) OVER (PARTITION BY tym ORDER BY kolo)\nFROM body;\n",
        tests=checks(lambda v: {"body": table("tym kolo b", ["sovy", 1, v], ["sovy", 2, 4], ["lišky", 1, 7], ["lišky", 2, 1])}))
    s.practice("sql_window", ("Změna proti včerejšku", "Change since yesterday"),
        ("Tabulka mereni (den, hodnota). Vypiš den a o kolik se hodnota změnila proti předchozímu dni. U prvního dne je změna 0.",
         "The table mereni (den, hodnota). Print the day and how much the value changed since the previous day. The change on the first day is 0."),
        "SELECT den, hodnota\nFROM mereni;\n",
        "SELECT den, hodnota - COALESCE(LAG(hodnota) OVER (ORDER BY den), hodnota)\nFROM mereni;\n",
        tests=checks(lambda v: {"mereni": table("den hodnota", [1, 5], [2, v], [3, 14], [4, 14])}))

    # ---- oblast 13
    move = "UPDATE ucet SET castka = castka - %d WHERE kdo = 'A';\nUPDATE ucet SET castka = castka + %d WHERE kdo = 'B';\n"
    s.practice("sql_transaction", ("Oprav: převod, který zmizel", "Fix: the vanished transfer"),
        ("Tabulka ucet (kdo, castka). Skript má převést 10 grošů z A na B a vypsat stav, ale po něm se nic nezmění.",
         "The table ucet (kdo, castka). The script should move 10 groats from A to B and print the balances, but nothing changes."),
        "BEGIN;\n" + move % (10, 10) + "ROLLBACK;\nSELECT kdo, castka FROM ucet;\n",
        "BEGIN;\n" + move % (10, 10) + "COMMIT;\nSELECT kdo, castka FROM ucet;\n",
        tests=checks(lambda v: {"ucet": table("kdo castka", ["A", 50], ["B", v])}))
    s.practice("sql_transaction", ("Jeden platí, druhý ne", "One stands, one does not"),
        ("Skript dělá dva převody z A na B: první o 10 je v pořádku, druhý o 500 byl omyl. Obal každý převod do transakce tak, aby první zůstal uložený a druhý se zrušil.",
         "The script makes two transfers from A to B: the first one of 10 is fine, the second one of 500 was a mistake. Wrap each transfer in a transaction so the first is saved and the second is thrown away."),
        move % (10, 10) + move % (500, 500) + "SELECT kdo, castka FROM ucet;\n",
        "BEGIN;\n" + move % (10, 10) + "COMMIT;\nBEGIN;\n" + move % (500, 500) + "ROLLBACK;\nSELECT kdo, castka FROM ucet;\n",
        tests=checks(lambda v: {"ucet": table("kdo castka", ["A", 100], ["B", v])}))

    # ---- oblast 14
    head = "CREATE TABLE historie (nazev TEXT, stara INTEGER, nova INTEGER);\nCREATE TRIGGER zmena AFTER UPDATE ON zbozi\nBEGIN\n    INSERT INTO historie VALUES (NEW.nazev, %s, NEW.cena);\nEND;\nUPDATE zbozi SET cena = cena + 3;\n"
    s.practice("sql_trigger", ("Oprav: historie bez minulosti", "Fix: history without a past"),
        ("Trigger má při zdražení zapsat do historie název, starou a novou cenu. Místo staré ceny ale zapisuje novou.",
         "When a price goes up, the trigger should write the name, the old and the new price into historie. It writes the new price in place of the old one."),
        head % "NEW.cena", head % "OLD.cena",
        tests=checks(lambda v: {"zbozi": table("nazev cena", ["lano", v], ["sůl", 8])}, check="SELECT nazev, stara, nova FROM historie"))
    copy = "INSERT INTO sklad SELECT nazev, kusy FROM dodavky;\nSELECT nazev, kusy FROM sklad;\n"
    s.practice("sql_trigger", ("Hlídač dodávek", "The delivery guard"),
        ("Do tabulky sklad nesmí projít dodávka s nulovým nebo záporným počtem kusů. Napiš trigger, který takový řádek před vložením tiše zahodí. Zbytek skriptu nech být.",
         "A delivery with zero or negative pieces must not get into the table sklad. Write a trigger that silently drops such a row before it is inserted. Leave the rest of the script alone."),
        "CREATE TABLE sklad (nazev TEXT, kusy INTEGER);\n" + copy,
        "CREATE TABLE sklad (nazev TEXT, kusy INTEGER);\nCREATE TRIGGER hlidac BEFORE INSERT ON sklad WHEN NEW.kusy <= 0\nBEGIN\n    SELECT RAISE(IGNORE);\nEND;\n" + copy,
        tests=checks(lambda v: {"dodavky": table("nazev kusy", ["lano", v], ["sůl", 0], ["med", -2], ["svíčky", 4])}))

    # ---- oblast 15
    s.practice("sql_checks", ("Oprav: poplach u všech", "Fix: everyone raises the alarm"),
        ("Tabulka pasy má sloupec cislo. Kontrola má vrátit jen čísla, která se opakují, ale vrací všechna.",
         "The table pasy has the column cislo. The check should return only the numbers that repeat, but it returns all of them."),
        "SELECT cislo\nFROM pasy\nGROUP BY cislo\nHAVING COUNT(*) > 0;\n", "SELECT cislo\nFROM pasy\nGROUP BY cislo\nHAVING COUNT(*) > 1;\n",
        tests=checks(lambda v: {"pasy": table("cislo", [v], [11], [v], [12], [13], [13])}))
    s.practice("sql_checks", ("Objednávky bez zákazníka", "Orders without a customer"),
        ("Tabulky zakaznici (id) a objednavky (cislo, zakaznik). Napiš kontrolu, která vrátí číslo a zákazníka u objednávek, jejichž zákazník neexistuje nebo chybí.",
         "Tables zakaznici (id) and objednavky (cislo, zakaznik). Write a check that returns the number and customer of orders whose customer does not exist or is missing."),
        "SELECT cislo, zakaznik\nFROM objednavky;\n",
        "SELECT o.cislo, o.zakaznik\nFROM objednavky AS o\nLEFT JOIN zakaznici AS z ON z.id = o.zakaznik\nWHERE z.id IS NULL;\n",
        tests=checks(lambda v: {"zakaznici": table("id", [1], [2]), "objednavky": table("cislo zakaznik", [10, 1], [11, v], [12, 30], [13, 2], [14, None])}))

    # ---- oblast 16
    sums = "WITH soucty AS (\n    SELECT kdo, SUM(castka) AS celkem FROM platby GROUP BY kdo\n)\nSELECT kdo, celkem FROM soucty\nWHERE celkem > (%s);\n"
    s.practice("sql_cte", ("Oprav: nadprůměrní plátci", "Fix: above-average payers"),
        ("Tabulka platby (kdo, castka). Dotaz má vypsat ty, jejichž součet je vyšší než průměrný součet na člověka. Porovnává ale s průměrnou platbou.",
         "The table platby (kdo, castka). The query should print those whose total is above the average total per person. It compares with the average single payment."),
        sums % "SELECT AVG(castka) FROM platby", sums % "SELECT AVG(celkem) FROM soucty",
        tests=checks(lambda v: {"platby": table("kdo castka", ["Ida", 3], ["Ida", 4], ["Lex", 9], ["Ota", v], ["Ota", 1], ["Ula", 6])}))
    s.practice("sql_cte", ("Nejlepší stánek", "The best stall"),
        ("Tabulka prodeje (stanek, castka). Vypiš stánek s nejvyšší celkovou tržbou a tu tržbu. Když se o první místo dělí víc stánků, vypiš všechny.",
         "The table prodeje (stanek, castka). Print the stall with the highest total takings and the takings. If several stalls share first place, print them all."),
        "SELECT stanek, SUM(castka)\nFROM prodeje\nGROUP BY stanek;\n",
        "WITH trzby AS (\n    SELECT stanek, SUM(castka) AS celkem FROM prodeje GROUP BY stanek\n)\nSELECT stanek, celkem FROM trzby\nWHERE celkem = (SELECT MAX(celkem) FROM trzby);\n",
        tests=checks(lambda v: {"prodeje": table("stanek castka", ["sever", 5], ["jih", 8], ["sever", v], ["jih", 1], ["střed", 10])}))

    squares = "WITH RECURSIVE r(x) AS (\n    SELECT 1\n    UNION ALL\n    SELECT x + 1 FROM r, vstup WHERE x %s n\n)\nSELECT x * x FROM r;\n"
    s.practice("recursion", ("Oprav: jeden čtverec navíc", "Fix: one square too many"),
        ("Tabulka vstup má sloupec n. Dotaz má vypsat druhé mocniny čísel od 1 do n, ale přidá ještě jednu.",
         "The table vstup has the column n. The query should print the squares of the numbers from 1 to n, but it adds one more."),
        squares % "<=", squares % "<",
        tests=checks(lambda v: {"vstup": table("n", [v])}))
    s.practice("recursion", ("Celá družina velitele", "The commander's whole company"),
        ("Tabulka lide (id, jmeno, sef, zold). Vypiš všechny pod velitelem s id 1, přímé i nepřímé: jméno, hloubku (1 = přímý podřízený) a žold.",
         "The table lide (id, jmeno, sef, zold). Print everyone under the commander with id 1, direct and indirect: name, depth (1 = direct report) and pay."),
        "SELECT jmeno, 1, zold\nFROM lide\nWHERE sef = 1;\n",
        "WITH RECURSIVE r(id, jmeno, hloubka, zold) AS (\n    SELECT id, jmeno, 0, zold FROM lide WHERE id = 1\n    UNION ALL\n    SELECT l.id, l.jmeno, r.hloubka + 1, l.zold FROM lide AS l JOIN r ON l.sef = r.id\n)\nSELECT jmeno, hloubka, zold FROM r WHERE hloubka > 0;\n",
        tests=checks(lambda v: {"lide": table("id jmeno sef zold", [1, "Orm", None, 90], [2, "Ida", 1, 50], [3, "Lex", 2, v], [4, "Ota", 3, 20], [5, "Ula", 99, 10])}))

    # ---- oblast 17
    s.practice("sql_design", ("Cechy zvlášť", "Guilds on their own"),
        ("V tabulce zapisy (cislo, cech, mesto) se město cechu opakuje u každého člena. Rozděl ji: založ cechy (id, nazev, mesto), kde se název neopakuje, a clenove (cislo, cech), kde cech je id cechu. Obě tabulky naplň ze zápisů.",
         "In the table zapisy (cislo, cech, mesto) the guild's town repeats for every member. Split it: create cechy (id, nazev, mesto) where the name does not repeat, and clenove (cislo, cech) where cech is the guild's id. Fill both from the records."),
        "SELECT cislo, cech, mesto\nFROM zapisy;\n",
        "CREATE TABLE cechy (id INTEGER PRIMARY KEY, nazev TEXT NOT NULL UNIQUE, mesto TEXT);\nCREATE TABLE clenove (cislo INTEGER PRIMARY KEY, cech INTEGER REFERENCES cechy(id));\nINSERT INTO cechy (nazev, mesto) SELECT DISTINCT cech, mesto FROM zapisy;\nINSERT INTO clenove SELECT z.cislo, c.id FROM zapisy AS z JOIN cechy AS c ON c.nazev = z.cech;\n",
        tests=checks(lambda v: {"zapisy": table("cislo cech mesto", [v, "kováři", "Brod"], [111, "kováři", "Brod"], [112, "tkalci", "Věžná"])},
                     check="SELECT m.cislo, c.nazev, c.mesto, (SELECT COUNT(*) FROM cechy) FROM clenove AS m JOIN cechy AS c ON c.id = m.cech"))
    s.practice("sql_design", ("Žebříček příspěvků", "The dues ranking"),
        ("Tabulky clenove (id, jmeno) a platby (clen, castka). Založ pohled prehled se sloupci jmeno, zaplaceno a poradi. Kdo neplatil, má 0. Nejvyšší součet má pořadí 1 a stejné součty stejné pořadí.",
         "Tables clenove (id, jmeno) and platby (clen, castka). Create a view prehled with the columns jmeno, zaplaceno (paid) and poradi (rank). Those who did not pay have 0. The highest total ranks 1 and equal totals share a rank."),
        "SELECT jmeno, 0, 1\nFROM clenove;\n",
        "CREATE VIEW prehled AS\nSELECT jmeno, zaplaceno, RANK() OVER (ORDER BY zaplaceno DESC) AS poradi\nFROM (\n    SELECT c.jmeno AS jmeno, COALESCE(SUM(p.castka), 0) AS zaplaceno\n    FROM clenove AS c\n    LEFT JOIN platby AS p ON p.clen = c.id\n    GROUP BY c.id, c.jmeno\n);\n",
        tests=checks(lambda v: {"clenove": table("id jmeno", [1, "Ida"], [2, "Lex"], [3, "Ota"], [4, "Ula"]),
                                "platby": table("clen castka", [1, v], [1, 3], [2, 8], [4, 8])},
                     check="SELECT jmeno, zaplaceno, poradi FROM prehled"))
    tail = "INSERT OR IGNORE INTO zapisy SELECT z.student, z.kurz FROM zadosti AS z JOIN studenti AS s ON s.id = z.student;\n"
    s.practice("sql_design", ("Zápis do kurzů", "Course sign-up"),
        ("Tabulky studenti (id, jmeno), kurzy (nazev, mista) a zadosti (student, kurz). Založ zapisy (student, kurz), kde se stejná dvojice neopakuje, a vlož do ní žádosti jen od existujících studentů. Pak založ pohled volno: název kurzu a volná místa.",
         "Tables studenti (id, jmeno), kurzy (nazev, mista) and zadosti (student, kurz). Create zapisy (student, kurz) where the same pair does not repeat and insert the requests of existing students only. Then create a view volno: the course name and its free seats."),
        "CREATE TABLE zapisy (student INTEGER, kurz TEXT);\nINSERT INTO zapisy SELECT student, kurz FROM zadosti;\n",
        "CREATE TABLE zapisy (student INTEGER, kurz TEXT, UNIQUE (student, kurz));\n" + tail +
        "CREATE VIEW volno AS\nSELECT k.nazev, k.mista - COUNT(z.student) AS zbyva\nFROM kurzy AS k\nLEFT JOIN zapisy AS z ON z.kurz = k.nazev\nGROUP BY k.nazev, k.mista;\n",
        tests=checks(lambda v: {"studenti": table("id jmeno", [1, "Ida"], [2, "Lex"]),
                                "kurzy": table("nazev mista", ["runy", v], ["byliny", 12], ["mapy", 6]),
                                "zadosti": table("student kurz", [1, "runy"], [1, "runy"], [2, "runy"], [9, "runy"], [1, "byliny"])},
                     check="SELECT nazev, zbyva FROM volno"))

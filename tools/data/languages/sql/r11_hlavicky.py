"""SQL, oblast 11: Město Hlaviček. Data rozdělená do tabulek, REFERENCES a CREATE VIEW."""
from kit import code, hide_rows, rule, show_rows, table

CHECK_PARCELY = ("SELECT v.jmeno, p.cislo, p.vymera, (SELECT COUNT(*) FROM vlastnici) "
                 "FROM parcely AS p JOIN vlastnici AS v ON v.id = p.vlastnik_id")


def fill(s):
    s.write("r11_q01", "surveyor", ("Rozdělit pozemkovou knihu", "Splitting the land register"),
        ("Zeměměřička má všechno v jedné tabulce parcely_vse se sloupci cislo, vlastnik a vymera a jména se v ní opakují. Skript už zakládá tabulku vlastnici (id, jmeno) a tabulku parcely (cislo, vlastnik_id, vymera), ve které je vlastnik_id zapsaný jako REFERENCES vlastnici (id), tedy odkaz na řádek vlastníka. Naplň je tak, aby v tabulce vlastnici byl každý vlastník jen jednou a každá parcela ukazovala na toho svého.",
         "The surveyor keeps everything in one table parcely_vse with the columns cislo (number), vlastnik (owner) and vymera (area), and the names repeat. The script already creates the table vlastnici (id, jmeno) and the table parcely (cislo, vlastnik_id, vymera), where vlastnik_id is written as REFERENCES vlastnici (id), a link to the owner's row. Fill them so that every owner appears in vlastnici only once and every parcel points at the right one."),
        starter=code("""
            CREATE TABLE vlastnici (id INTEGER PRIMARY KEY, jmeno TEXT UNIQUE);
            CREATE TABLE parcely (
                cislo INTEGER PRIMARY KEY,
                vlastnik_id INTEGER REFERENCES vlastnici (id),
                vymera INTEGER
            );

            -- Nejdřív naplň vlastníky, potom parcely.
        """),
        solution=code("""
            CREATE TABLE vlastnici (id INTEGER PRIMARY KEY, jmeno TEXT UNIQUE);
            CREATE TABLE parcely (
                cislo INTEGER PRIMARY KEY,
                vlastnik_id INTEGER REFERENCES vlastnici (id),
                vymera INTEGER
            );

            INSERT INTO vlastnici (jmeno)
            SELECT DISTINCT vlastnik FROM parcely_vse;

            INSERT INTO parcely
            SELECT p.cislo, v.id, p.vymera
            FROM parcely_vse AS p
            JOIN vlastnici AS v ON v.jmeno = p.vlastnik;
        """),
        tests=[show_rows({"parcely_vse": table("cislo vlastnik vymera", [4, "Ota", 80], [5, "Lex", 40], [6, "Ota", 25])},
                         [["Ota", 4, 80, 2], ["Lex", 5, 40, 2], ["Ota", 6, 25, 2]], check=CHECK_PARCELY),
               show_rows({"parcely_vse": table("cislo vlastnik vymera", [1, "Brok", 10])}, [["Brok", 1, 10, 1]], check=CHECK_PARCELY),
               hide_rows({"parcely_vse": table("cislo vlastnik vymera", [7, "Ida", 0], [8, "Ida", 12], [9, "Ida", 9])},
                         [["Ida", 7, 0, 1], ["Ida", 8, 12, 1], ["Ida", 9, 9, 1]], "jeden vlastník všeho", check=CHECK_PARCELY),
               hide_rows({"parcely_vse": table("cislo vlastnik vymera")}, [], "prázdná kniha", check=CHECK_PARCELY)],
        hints=[("Vlastníků je méně než parcel. Které slovo vybere každé jméno jen jednou?", "There are fewer owners than parcels. Which word keeps each name only once?"),
               ("Parcele dáš id vlastníka spojením staré tabulky s novou tabulkou vlastníků podle jména.", "A parcel gets its owner's id by joining the old table with the new owners table by name.")])

    s.fix("r11_q02", "watchman", ("Oprav: každý strážný u každé brány", "Fix: every guard at every gate"),
        ("Strážný si založil pohled sluzby, aby viděl, kdo stojí u které brány (tabulky straze se sloupci jmeno a brana_id, brany se sloupci id a nazev). Pohled ale tvrdí, že každý stojí u všech bran najednou. Oprav ho.",
         "The watchman made a view sluzby (duties) to see who guards which gate (tables straze with the columns jmeno and brana_id, and brany with id and nazev). But the view claims that everyone guards every gate at once. Fix it."),
        starter=code("""
            CREATE VIEW sluzby AS
            SELECT s.jmeno, b.nazev
            FROM straze AS s
            JOIN brany AS b;

            SELECT jmeno, nazev FROM sluzby;
        """),
        solution=code("""
            CREATE VIEW sluzby AS
            SELECT s.jmeno, b.nazev
            FROM straze AS s
            JOIN brany AS b ON b.id = s.brana_id;

            SELECT jmeno, nazev FROM sluzby;
        """),
        tests=[show_rows({"straze": table("jmeno brana_id", ["Vít", 1], ["Hynek", 2]), "brany": table("id nazev", [1, "Severní"], [2, "Rybí"])},
                         [["Vít", "Severní"], ["Hynek", "Rybí"]]),
               show_rows({"straze": table("jmeno brana_id", ["Radka", 2]), "brany": table("id nazev", [1, "Severní"], [2, "Rybí"])},
                         [["Radka", "Rybí"]]),
               hide_rows({"straze": table("jmeno brana_id", ["Beneš", 5], ["Jitka", 5]), "brany": table("id nazev", [5, "Polní"], [6, "Zadní"])},
                         [["Beneš", "Polní"], ["Jitka", "Polní"]], "dva u jedné brány")],
        hints=[("Dvě tabulky se spojují podle společné hodnoty. Říká ji některý řádek dotazu?", "Two tables are joined on a common value. Does any line of the query say which?"),
               ("JOIN potřebuje podmínku ON, jinak spojí každý řádek s každým.", "A JOIN needs an ON condition, otherwise it pairs every row with every row.")])

    s.fix("r11_q03", "mayor", ("Oprav: domy bez čtvrti", "Fix: houses without a district"),
        ("Starostka ukládá domy do tabulky, která odkazuje na čtvrti. Skript ale spadne s hláškou o cizím klíči, přestože tabulka soupis (sloupce cislo a ctvrt) je v pořádku. Zjisti, co v něm běží moc brzy.",
         "The mayor stores houses in a table that refers to districts. The script stops with a foreign key message, although the list soupis (columns cislo, number, and ctvrt, district) is fine. Find out what runs too early."),
        starter=code("""
            CREATE TABLE ctvrti (nazev TEXT PRIMARY KEY);
            CREATE TABLE domy (cislo INTEGER, ctvrt TEXT REFERENCES ctvrti (nazev));

            INSERT INTO domy SELECT cislo, ctvrt FROM soupis;
            INSERT INTO ctvrti SELECT DISTINCT ctvrt FROM soupis;

            SELECT cislo, ctvrt FROM domy;
        """),
        solution=code("""
            CREATE TABLE ctvrti (nazev TEXT PRIMARY KEY);
            CREATE TABLE domy (cislo INTEGER, ctvrt TEXT REFERENCES ctvrti (nazev));

            INSERT INTO ctvrti SELECT DISTINCT ctvrt FROM soupis;
            INSERT INTO domy SELECT cislo, ctvrt FROM soupis;

            SELECT cislo, ctvrt FROM domy;
        """),
        tests=[show_rows({"soupis": table("cislo ctvrt", [1, "Kovářská"], [2, "Kovářská"], [3, "Rybná"])}, [[1, "Kovářská"], [2, "Kovářská"], [3, "Rybná"]]),
               show_rows({"soupis": table("cislo ctvrt", [12, "Zlatá"])}, [[12, "Zlatá"]]),
               hide_rows({"soupis": table("cislo ctvrt")}, [], "žádný dům")],
        hints=[("Odkaz REFERENCES hlídá, že cílový řádek už existuje ve chvíli vkládání.", "REFERENCES makes sure the target row already exists at the moment of insert."),
               ("Nejdřív rodič, potom potomek.", "The parent first, then the child.")])

    s.write("r11_q04", "notary", ("Napiš: dluhy poplatníků", "Write: what taxpayers owe"),
        ("Notářka si chce pořádně založit daňovou knihu a mít pohled dluh se součtem dlužných částek pro každého, i pro toho, kdo nic nedluží (0). Zdrojem jsou tabulky lide (id, jmeno) a vydaje (poplatnik, castka). Tabulky poplatnici a platby založ tak, aby platba směla patřit jen existujícímu poplatníkovi (REFERENCES). Pohled dluh má sloupce jmeno a celkem. Připravené INSERTy nech být.",
         "The notary wants a proper tax book and a view dluh (debt) with the sum each person owes, including people who owe nothing (0). The sources are the tables lide (id, jmeno) and vydaje (poplatnik, castka). Create the tables poplatnici and platby so that a payment may belong only to an existing taxpayer (REFERENCES). The view dluh has the columns jmeno and celkem. Leave the prepared INSERTs alone."),
        starter=code("""
            CREATE TABLE poplatnici (id INTEGER PRIMARY KEY, jmeno TEXT);
            CREATE TABLE platby (poplatnik INTEGER, castka INTEGER);

            INSERT INTO poplatnici SELECT id, jmeno FROM lide;
            INSERT INTO platby SELECT poplatnik, castka FROM vydaje;
        """),
        solution=code("""
            CREATE TABLE poplatnici (id INTEGER PRIMARY KEY, jmeno TEXT);
            CREATE TABLE platby (poplatnik INTEGER REFERENCES poplatnici (id), castka INTEGER);

            INSERT INTO poplatnici SELECT id, jmeno FROM lide;
            INSERT INTO platby SELECT poplatnik, castka FROM vydaje;

            CREATE VIEW dluh AS
            SELECT p.jmeno, COALESCE(SUM(d.castka), 0) AS celkem
            FROM poplatnici AS p
            LEFT JOIN platby AS d ON d.poplatnik = p.id
            GROUP BY p.id;

            SELECT jmeno, celkem FROM dluh;
        """),
        tests=[show_rows({"lide": table("id jmeno", [1, "Vlasta"], [2, "Kamil"]), "vydaje": table("poplatnik castka", [1, 8], [1, 3])},
                         [["Vlasta", 11], ["Kamil", 0]], check="SELECT jmeno, celkem FROM dluh"),
               show_rows({"lide": table("id jmeno", [3, "Dana"]), "vydaje": table("poplatnik castka", [3, 5])}, [["Dana", 5]], check="SELECT jmeno, celkem FROM dluh"),
               hide_rows({"lide": table("id jmeno", [1, "Eliška"], [2, "Eliška"]), "vydaje": table("poplatnik castka")},
                         [["Eliška", 0], ["Eliška", 0]], "dva stejného jména", check="SELECT jmeno, celkem FROM dluh")],
        uses=[rule(r"(?i)\bREFERENCES\b", "Sloupec poplatnik má mít odkaz REFERENCES na tabulku poplatnici.", "The column poplatnik needs a REFERENCES link to the table poplatnici.")],
        hints=[("Odkaz patří ke sloupci v platbách a lidé bez plateb nesmějí z přehledu vypadnout.", "The reference belongs to the column in the payments and people with no payments must not drop out of the overview."),
               ("Pohled se zakládá jako tabulka, jen místo sloupců napíšeš dotaz.", "A view is made like a table, only you write a query instead of columns.")])

    s.modify("r11_q05", "bridgekeeper", ("Uprav: co vynesly mosty", "Modify: what the bridges earned"),
        ("Mostař má pohled prehled jen se jmény mostů (tabulky mosty se sloupci id a nazev, pruchody se sloupci most_id a mince). Uprav pohled, aby u každého mostu ukazoval i sloupec celkem, tedy součet vybraných mincí. Most bez průchodů má mít 0.",
         "The bridgekeeper has a view prehled that lists only the bridge names (tables mosty with id and nazev, pruchody with most_id and mince, coins). Change the view so that every bridge also shows a column celkem, the sum of coins collected. A bridge with no passages should have 0."),
        starter=code("""
            CREATE VIEW prehled AS
            SELECT nazev FROM mosty;

            SELECT * FROM prehled;
        """),
        solution=code("""
            CREATE VIEW prehled AS
            SELECT m.nazev, COALESCE(SUM(p.mince), 0) AS celkem
            FROM mosty AS m
            LEFT JOIN pruchody AS p ON p.most_id = m.id
            GROUP BY m.id;

            SELECT * FROM prehled;
        """),
        tests=[show_rows({"mosty": table("id nazev", [1, "Kamenný"], [2, "Lávka"]), "pruchody": table("most_id mince", [1, 4], [1, 2])},
                         [["Kamenný", 6], ["Lávka", 0]]),
               show_rows({"mosty": table("id nazev", [3, "Starý"]), "pruchody": table("most_id mince", [3, 9])}, [["Starý", 9]]),
               hide_rows({"mosty": table("id nazev", [1, "Kamenný"], [2, "Kamenný"]), "pruchody": table("most_id mince", [2, 7])},
                         [["Kamenný", 0], ["Kamenný", 7]], "dva mosty stejného jména")],
        hints=[("Most bez jediného průchodu nesmí ze seznamu zmizet.", "A bridge without a single passage must not vanish from the list."),
               ("Potřebuješ spojení, seskupení po mostech a náhradu pro prázdný součet.", "You need a join, grouping by bridge and a replacement for the empty sum.")])

    s.predict("r11_q06", "surveyor", ("Předpověz: okno do tabulky", "Predict: a window into the table"),
        ("Zeměměřička si nad parcelami založila pohled a potom v tabulce ještě přidávala a měnila řádky. Pohled není kopie, je to uložený dotaz. Co skript vypíše?",
         "The surveyor made a view over the parcels and then kept adding and changing rows in the table. A view is not a copy, it is a stored query. What does the script print?"),
        code("""
            CREATE TABLE parcely (cislo INTEGER PRIMARY KEY, vymera INTEGER);
            INSERT INTO parcely VALUES (1, 40), (2, 90);
            CREATE VIEW velke AS SELECT cislo FROM parcely WHERE vymera >= 50;
            SELECT COUNT(*) FROM velke;
            INSERT INTO parcely VALUES (3, 50);
            UPDATE parcely SET vymera = 30 WHERE cislo = 2;
            SELECT cislo FROM velke ORDER BY cislo;
        """), "1\n3",
        hints=[("Po každé změně se pohled počítá znovu z tabulky.", "After every change the view is worked out again from the table."),
               ("Hranice 50 do velkých patří.", "The limit 50 counts as big.")])

    s.write("r11_q07", "watchman", ("Kdo je přepracovaný", "Who is overworked"),
        ("Strážný chce pohled unavene se jménem a součtem hodin všech strážných, kteří odsloužili víc než 10 hodin. Tabulky: straze (id, jmeno) a hlidky (strazny_id, hodin). Jen pohled založ, zkouška si ho přečte sama.",
         "The watchman wants a view unavene (tired) with the name and total hours of every guard who served more than 10 hours. Tables: straze (id, jmeno) and hlidky (strazny_id, hodin, hours). Just create the view, the test reads it itself."),
        starter=code("""
            -- Dokonči pohled.
            CREATE VIEW unavene AS
            SELECT jmeno, 0 AS hodiny
            FROM straze;
        """),
        solution=code("""
            CREATE VIEW unavene AS
            SELECT s.jmeno, SUM(h.hodin) AS hodiny
            FROM straze AS s
            JOIN hlidky AS h ON h.strazny_id = s.id
            GROUP BY s.id
            HAVING SUM(h.hodin) > 10;
        """),
        tests=[show_rows({"straze": table("id jmeno", [1, "Vít"], [2, "Hynek"]), "hlidky": table("strazny_id hodin", [1, 8], [1, 5], [2, 9])},
                         [["Vít", 13]], check="SELECT * FROM unavene"),
               show_rows({"straze": table("id jmeno", [3, "Radka"], [4, "Beneš"]), "hlidky": table("strazny_id hodin", [3, 12], [4, 11])},
                         [["Radka", 12], ["Beneš", 11]], check="SELECT * FROM unavene"),
               hide_rows({"straze": table("id jmeno", [1, "Jitka"], [2, "Ota"]), "hlidky": table("strazny_id hodin", [1, 4], [1, 6])},
                         [], "přesně deset hodin", check="SELECT * FROM unavene")],
        hints=[("Hodiny je potřeba nejdřív sečíst po strážných a teprve potom vybírat.", "Hours have to be added up per guard first, and only then filtered."),
               ("Na podmínku o součtu slouží klauzule za GROUP BY, ne WHERE.", "A condition on a sum goes in the clause after GROUP BY, not in WHERE.")])

    s.write("r11_boss", "mayor", ("Zkouška: čtvrti města", "Trial: the city districts"),
        ("Starostka má jednu velkou tabulku soupis se sloupci ctvrt, ulice a obyvatele (počet obyvatel ulice, u neznámých prázdný). Postav z ní dvě tabulky: ctvrti (id INTEGER PRIMARY KEY, nazev TEXT UNIQUE) a ulice (nazev TEXT, ctvrt_id s odkazem na ctvrti, obyvatele INTEGER). Nad nimi založ pohled statistika se sloupci ctvrt, ulic (kolik ulic) a lidi (součet obyvatel, neznámé jako 0).",
         "The mayor has one big table soupis with the columns ctvrt (district), ulice (street) and obyvatele (number of residents of the street, empty when unknown). Build two tables from it: ctvrti (id INTEGER PRIMARY KEY, nazev TEXT UNIQUE) and ulice (nazev TEXT, ctvrt_id referencing ctvrti, obyvatele INTEGER). On top of them create a view statistika with the columns ctvrt, ulic (number of streets) and lidi (total residents, unknown counts as 0)."),
        starter=code("""
            CREATE TABLE ctvrti (id INTEGER PRIMARY KEY, nazev TEXT UNIQUE);
            CREATE TABLE ulice (nazev TEXT, ctvrt_id INTEGER, obyvatele INTEGER);

            -- Naplň obě tabulky a založ pohled statistika.
        """),
        solution=code("""
            CREATE TABLE ctvrti (id INTEGER PRIMARY KEY, nazev TEXT UNIQUE);
            CREATE TABLE ulice (nazev TEXT, ctvrt_id INTEGER REFERENCES ctvrti (id), obyvatele INTEGER);

            INSERT INTO ctvrti (nazev)
            SELECT DISTINCT ctvrt FROM soupis;

            INSERT INTO ulice
            SELECT s.ulice, c.id, s.obyvatele
            FROM soupis AS s
            JOIN ctvrti AS c ON c.nazev = s.ctvrt;

            CREATE VIEW statistika AS
            SELECT c.nazev AS ctvrt, COUNT(*) AS ulic, COALESCE(SUM(u.obyvatele), 0) AS lidi
            FROM ctvrti AS c
            JOIN ulice AS u ON u.ctvrt_id = c.id
            GROUP BY c.id;
        """),
        uses=[rule(r"(?i)\bREFERENCES\b", "Sloupec ctvrt_id má mít odkaz REFERENCES na tabulku ctvrti.", "The column ctvrt_id needs a REFERENCES link to the table ctvrti.")],
        tests=[show_rows({"soupis": table("ctvrt ulice obyvatele", ["Trh", "Solná", 40], ["Trh", "Pekařská", 25], ["Přístav", "Lodní", 90])},
                         [["Trh", 2, 65, 2], ["Přístav", 1, 90, 2]], check="SELECT ctvrt, ulic, lidi, (SELECT COUNT(*) FROM ctvrti) FROM statistika"),
               show_rows({"soupis": table("ctvrt ulice obyvatele", ["Hradčany", "Zlatá", 7])}, [["Hradčany", 1, 7, 1]], check="SELECT ctvrt, ulic, lidi, (SELECT COUNT(*) FROM ctvrti) FROM statistika"),
               hide_rows({"soupis": table("ctvrt ulice obyvatele", ["Sad", "Jabloňová", None], ["Sad", "Hrušková", None])},
                         [["Sad", 2, 0, 1]], "neznámé počty obyvatel", check="SELECT ctvrt, ulic, lidi, (SELECT COUNT(*) FROM ctvrti) FROM statistika"),
               hide_rows({"soupis": table("ctvrt ulice obyvatele")}, [], "prázdný soupis", check="SELECT ctvrt, ulic, lidi, (SELECT COUNT(*) FROM ctvrti) FROM statistika")],
        hints=[("Postupuj jako stavitel: nejdřív rodiče (čtvrti), pak potomky (ulice), nakonec pohled.", "Work like a builder: parents (districts) first, then children (streets), and the view last."),
               ("Id čtvrti ulice získá spojením soupisu s novou tabulkou čtvrtí podle názvu.", "A street gets its district id by joining the list with the new districts table by name.")])

    # ---- malé úlohy polních úkolů

    s.field(11, ("Pohled levne má vypsat zboží do 10 mincí. Tabulka zbozi: nazev, cena.", "The view levne should list goods up to 10 coins. Table zbozi: nazev, cena."),
        starter="CREATE VIEW levne AS SELECT nazev FROM zbozi WHERE cena > 10;\nSELECT nazev FROM levne;\n",
        solution="CREATE VIEW levne AS SELECT nazev FROM zbozi WHERE cena <= 10;\nSELECT nazev FROM levne;\n",
        tests=[show_rows({"zbozi": table("nazev cena", ["sůl", 3], ["meč", 40])}, [["sůl"]]), show_rows({"zbozi": table("nazev cena", ["chléb", 10])}, [["chléb"]]),
               hide_rows({"zbozi": table("nazev cena", ["zlato", 11])}, [])])
    s.field(11, ("Vypiš ke každé knize název a jméno autora. Tabulky autori (id, jmeno) a knihy (nazev, autor_id).", "Print the title of every book and its author's name. Tables autori (id, jmeno) and knihy (nazev, autor_id)."),
        starter="SELECT k.nazev, a.jmeno FROM knihy AS k JOIN autori AS a ON a.id = k.nazev;\n",
        solution="SELECT k.nazev, a.jmeno FROM knihy AS k JOIN autori AS a ON a.id = k.autor_id;\n",
        tests=[show_rows({"autori": table("id jmeno", [1, "Ota"]), "knihy": table("nazev autor_id", ["Mapy", 1])}, [["Mapy", "Ota"]]),
               show_rows({"autori": table("id jmeno", [2, "Ida"], [3, "Lex"]), "knihy": table("nazev autor_id", ["Stroje", 2], ["Zákony", 3])}, [["Stroje", "Ida"], ["Zákony", "Lex"]]),
               hide_rows({"autori": table("id jmeno", [4, "Brok"]), "knihy": table("nazev autor_id")}, [])])
    s.field(11, ("Skript padá na cizím klíči. Tabulky cechy a clenove, data jsou v tabulce vstup (cech, clen).", "The script fails on a foreign key. Tables cechy and clenove, the data is in the table vstup (cech, clen)."),
        starter="CREATE TABLE cechy (nazev TEXT PRIMARY KEY);\nCREATE TABLE clenove (cech TEXT REFERENCES cechy (nazev), clen TEXT);\nINSERT INTO clenove SELECT cech, clen FROM vstup;\nSELECT cech, clen FROM clenove;\n",
        solution="CREATE TABLE cechy (nazev TEXT PRIMARY KEY);\nCREATE TABLE clenove (cech TEXT REFERENCES cechy (nazev), clen TEXT);\nINSERT INTO cechy SELECT DISTINCT cech FROM vstup;\nINSERT INTO clenove SELECT cech, clen FROM vstup;\nSELECT cech, clen FROM clenove;\n",
        tests=[show_rows({"vstup": table("cech clen", ["Kováři", "Ota"])}, [["Kováři", "Ota"]]), show_rows({"vstup": table("cech clen", ["Tkalci", "Ida"], ["Tkalci", "Lex"])}, [["Tkalci", "Ida"], ["Tkalci", "Lex"]]),
               hide_rows({"vstup": table("cech clen")}, [])])
    s.field(11, ("Pohled pocet má říct, kolik je v tabulce domy domů. Vypiš ho.", "The view pocet should say how many houses there are in the table domy. Print it."),
        starter="CREATE VIEW pocet AS SELECT cislo FROM domy;\nSELECT * FROM pocet;\n",
        solution="CREATE VIEW pocet AS SELECT COUNT(*) FROM domy;\nSELECT * FROM pocet;\n",
        tests=[show_rows({"domy": table("cislo", [4], [9])}, [[2]]), show_rows({"domy": table("cislo", [1])}, [[1]]), hide_rows({"domy": table("cislo")}, [[0]])])
    s.field(11, ("Tabulka mista (id, nazev) a navstevy (misto_id). Vypiš i místa, kde nikdo nebyl, s nulou.", "Tables mista (id, nazev) and navstevy (misto_id). Also print places nobody visited, with zero."),
        starter="SELECT m.nazev, COUNT(n.misto_id) FROM mista AS m JOIN navstevy AS n ON n.misto_id = m.id GROUP BY m.id;\n",
        solution="SELECT m.nazev, COUNT(n.misto_id) FROM mista AS m LEFT JOIN navstevy AS n ON n.misto_id = m.id GROUP BY m.id;\n",
        tests=[show_rows({"mista": table("id nazev", [1, "Trh"], [2, "Sad"]), "navstevy": table("misto_id", [1], [1])}, [["Trh", 2], ["Sad", 0]]),
               show_rows({"mista": table("id nazev", [3, "Věž"]), "navstevy": table("misto_id", [3])}, [["Věž", 1]]),
               hide_rows({"mista": table("id nazev", [1, "Most"]), "navstevy": table("misto_id")}, [["Most", 0]])])

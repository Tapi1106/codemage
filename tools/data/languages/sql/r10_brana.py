"""SQL, oblast 10: Brána Překladače. Celé skripty: založit tabulku, naplnit ji a vypsat přehled."""
from kit import code, hide_rows, show_rows, table


def fill(s):
    s.demo("r10_kovarna", "gatekeeper", ("Ukázka: skript od začátku do konce", "Demo: a script from start to finish"),
        ("Od Brány dál nedostaneš hotové tabulky se vším všudy. Strážkyně ti ukáže celý skript, který si tabulku založí, naplní ji, opraví jeden údaj a nakonec vypíše přehled. Spusť ho a sleduj, které příkazy něco vypisují.",
         "Past the Gate you no longer get tables with everything ready. The Gatekeeper shows you a whole script that creates a table, fills it, corrects one value and finally prints an overview. Run it and watch which statements print anything."),
        code("""
            CREATE TABLE hlidky (brana TEXT, muzu INTEGER);
            INSERT INTO hlidky VALUES ('severní', 3), ('jižní', 2);
            INSERT INTO hlidky VALUES ('vodní', 1);
            -- UPDATE tiše změní data, sám nic nevypíše.
            UPDATE hlidky SET muzu = muzu + 1 WHERE brana = 'vodní';
            SELECT brana, muzu FROM hlidky ORDER BY muzu DESC, brana;
            SELECT SUM(muzu) FROM hlidky;
        """))

    s.write("r10_q01", "courier", ("Kniha mýta", "The toll book"),
        ("Kurýr zapisuje průchody do tabulky pruchody se sloupci kdo a vozy. Za každý vůz se platí 3 groše, pěší poutník bez vozu platí 1 groš. Založ tabulku myto se sloupci kdo a poplatek a ulož do ní jeden řádek pro každý průchod. Novou tabulku naplníš i z dotazu: INSERT INTO myto SELECT ...;",
         "The courier records passages in the table pruchody with the columns kdo (who) and vozy (carts). Every cart costs 3 coins, a walker with no cart pays 1. Create a table myto with the columns kdo and poplatek (fee) and store one row for every passage. A new table can be filled from a query too: INSERT INTO myto SELECT ...;"),
        starter=code("""
            CREATE TABLE myto (kdo TEXT, poplatek INTEGER);

            -- Naplň tabulku myto z tabulky pruchody.
        """),
        solution=code("""
            CREATE TABLE myto (kdo TEXT, poplatek INTEGER);

            INSERT INTO myto
            SELECT kdo, CASE WHEN vozy = 0 THEN 1 ELSE vozy * 3 END
            FROM pruchody;
        """),
        tests=[show_rows({"pruchody": table("kdo vozy", ["Bruno", 2], ["Anna", 0])}, [["Bruno", 6], ["Anna", 1]], check="SELECT kdo, poplatek FROM myto"),
               show_rows({"pruchody": table("kdo vozy", ["Karel", 1])}, [["Karel", 3]], check="SELECT kdo, poplatek FROM myto"),
               hide_rows({"pruchody": table("kdo vozy", ["Ota", 0], ["Ota", 5])}, [["Ota", 1], ["Ota", 15]], "dva průchody téhož", check="SELECT kdo, poplatek FROM myto"),
               hide_rows({"pruchody": table("kdo vozy")}, [], "nikdo neprošel", check="SELECT kdo, poplatek FROM myto")],
        hints=[("Pro každý řádek průchodu vznikne jeden řádek mýta. Poplatek je výpočet.", "Every passage row gives one toll row. The fee is a calculation."),
               ("Dvě různé sazby ve stejném sloupci vybere CASE.", "CASE picks between two different rates in one column.")])

    s.write("r10_q02", "translator", ("Zpráva cizího posla", "The foreign messenger's note"),
        ("Posel mluví cizí řečí. Tabulka zprava má sloupce poradi a slovo, tabulka slovnik sloupce cizi a cesky. Založ tabulku preklad se sloupci poradi a slovo, vlož do ní českou podobu každého slova zprávy a neznámé slovo nahraď textem ?. Nakonec vypiš jen sloupec slovo podle pořadí.",
         "The messenger speaks a foreign tongue. The table zprava has the columns poradi (position) and slovo (word), the table slovnik has cizi (foreign) and cesky (Czech). Create a table preklad with the columns poradi and slovo, put the Czech form of every word of the note into it and replace an unknown word with the text ?. Finally print only the column slovo in order of position."),
        starter=code("""
            CREATE TABLE preklad (poradi INTEGER PRIMARY KEY, slovo TEXT);

            INSERT INTO preklad
            SELECT poradi, slovo FROM zprava;

            SELECT slovo FROM preklad ORDER BY poradi;
        """),
        solution=code("""
            CREATE TABLE preklad (poradi INTEGER PRIMARY KEY, slovo TEXT);

            INSERT INTO preklad
            SELECT z.poradi, COALESCE(s.cesky, '?')
            FROM zprava AS z
            LEFT JOIN slovnik AS s ON s.cizi = z.slovo;

            SELECT slovo FROM preklad ORDER BY poradi;
        """),
        tests=[show_rows({"zprava": table("poradi slovo", [1, "salve"], [2, "porta"]), "slovnik": table("cizi cesky", ["salve", "zdravím"], ["porta", "brána"])},
                         [["zdravím"], ["brána"]], ordered=True),
               show_rows({"zprava": table("poradi slovo", [2, "panis"], [1, "volo"], [3, "nunc"]), "slovnik": table("cizi cesky", ["panis", "chléb"], ["volo", "chci"])},
                         [["chci"], ["chléb"], ["?"]], ordered=True),
               hide_rows({"zprava": table("poradi slovo", [1, "ignis"], [2, "ignis"]), "slovnik": table("cizi cesky", ["aqua", "voda"])},
                         [["?"], ["?"]], "slovník nic nezná", ordered=True)],
        hints=[("Slovo, které ve slovníku chybí, se nesmí ze zprávy ztratit.", "A word missing from the dictionary must not vanish from the note."),
               ("Spojení zachovává všechny řádky zleva a prázdné místo po chybějícím slovu se dá nahradit.", "Use a join that keeps every row on the left, then replace the empty spot of a missing word.")])

    s.fix("r10_q03", "linker", ("Oprav: přehozený sklad", "Fix: the swapped warehouse"),
        ("Spojovač plní tabulku sklad z dodávky (tabulka dodavka se sloupci nazev a pocet) a vypisuje, čeho je aspoň kus. Jenže místo názvů vidí čísla a místo čísel názvy. Najdi, kde se to přehodilo.",
         "The linker fills the table sklad (warehouse) from a delivery (table dodavka with the columns nazev and pocet, name and count) and prints what there is at least one of. Instead of names he sees numbers and instead of numbers names. Find where they got swapped."),
        starter=code("""
            CREATE TABLE sklad (nazev TEXT, kusy INTEGER);

            INSERT INTO sklad
            SELECT pocet, nazev FROM dodavka;

            SELECT nazev, kusy FROM sklad WHERE kusy > 0;
        """),
        solution=code("""
            CREATE TABLE sklad (nazev TEXT, kusy INTEGER);

            INSERT INTO sklad
            SELECT nazev, pocet FROM dodavka;

            SELECT nazev, kusy FROM sklad WHERE kusy > 0;
        """),
        tests=[show_rows({"dodavka": table("nazev pocet", ["lana", 4], ["hřeby", 0])}, [["lana", 4]]),
               show_rows({"dodavka": table("nazev pocet", ["svíce", 7], ["pytle", 2])}, [["svíce", 7], ["pytle", 2]]),
               hide_rows({"dodavka": table("nazev pocet", ["vosk", 0])}, [], "nic skladem")],
        hints=[("INSERT bez seznamu sloupců dává hodnoty po pořadí.", "An INSERT without a column list places values by position."),
               ("Pořadí sloupců za SELECT musí odpovídat pořadí sloupců v tabulce.", "The order of columns after SELECT has to match the order in the table.")])

    s.modify("r10_q04", "gatekeeper", ("Uprav: noclehy se součtem", "Modify: nights with a total"),
        ("Skript vede knihu hostí z tabulky prichozi (sloupce jmeno a dny). Strážkyně chce do knihy zapisovat jen ty, kdo zůstanou aspoň den. Pod seznam přidej řádek celkem s počtem všech noclehů, i když je kniha prázdná. Dva výsledky pod sebou spojí UNION ALL a prázdný součet nahradí COALESCE.",
         "The script keeps a guest book from the table prichozi (columns jmeno and dny, name and days). The Gatekeeper only wants people who stay at least a day in the book. Below the list add a row celkem with the number of all nights, even when the book is empty. UNION ALL puts two results under each other and COALESCE replaces an empty sum."),
        starter=code("""
            CREATE TABLE kniha (jmeno TEXT, dny INTEGER);

            INSERT INTO kniha
            SELECT jmeno, dny FROM prichozi;

            SELECT jmeno, dny FROM kniha;
        """),
        solution=code("""
            CREATE TABLE kniha (jmeno TEXT, dny INTEGER);

            INSERT INTO kniha
            SELECT jmeno, dny FROM prichozi WHERE dny >= 1;

            SELECT jmeno, dny FROM kniha
            UNION ALL
            SELECT 'celkem', COALESCE(SUM(dny), 0) FROM kniha;
        """),
        tests=[show_rows({"prichozi": table("jmeno dny", ["Vilém", 2], ["Jitka", 0], ["Řehoř", 3])}, [["Vilém", 2], ["Řehoř", 3], ["celkem", 5]]),
               show_rows({"prichozi": table("jmeno dny", ["Alena", 1])}, [["Alena", 1], ["celkem", 1]]),
               hide_rows({"prichozi": table("jmeno dny", ["Zuzana", 0])}, [["celkem", 0]], "prázdná kniha")],
        hints=[("Nejdřív rozhodni, kdo se do knihy vůbec dostane.", "First decide who gets into the book at all."),
               ("Součtový řádek je druhý dotaz nad hotovou knihou.", "The total row is a second query over the finished book.")])

    s.write("r10_q05", "forgemaster", ("Napiš: směnový zápis výhně", "Write: the forge shift record"),
        ("Kovář Překladače sčítá odlitky ze směny (tabulka smena se sloupci kov a kusy) po kovech. Tabulka odlitky má po skriptu mít jeden řádek na kov se součtem kusů. Jeden stříbrný kus si hned vezme zkoušeč, takže v tabulce u stříbra chybí. Nakonec tabulku vypiš.",
         "The forgemaster adds up the castings of a shift (table smena with the columns kov, metal, and kusy, pieces) by metal. After the script the table odlitky should hold one row per metal with the total number of pieces. The assayer takes one silver piece right away, so silver is one short in the table. Finally print the table."),
        starter=code("""
            CREATE TABLE odlitky (kov TEXT PRIMARY KEY, kusy INTEGER);

            SELECT kov, kusy FROM odlitky;
        """),
        solution=code("""
            CREATE TABLE odlitky (kov TEXT PRIMARY KEY, kusy INTEGER);

            INSERT INTO odlitky
            SELECT kov, SUM(kusy) FROM smena GROUP BY kov;

            UPDATE odlitky SET kusy = kusy - 1 WHERE kov = 'stříbro';

            SELECT kov, kusy FROM odlitky;
        """),
        tests=[show_rows({"smena": table("kov kusy", ["měď", 3], ["stříbro", 2], ["měď", 4])}, [["měď", 7], ["stříbro", 1]]),
               show_rows({"smena": table("kov kusy", ["cín", 5])}, [["cín", 5]]),
               hide_rows({"smena": table("kov kusy", ["stříbro", 1])}, [["stříbro", 0]], "poslední stříbrný kus")],
        hints=[("Skript má tři kroky: naplnit souhrnem, upravit jeden řádek a vypsat.", "The script has three steps: fill it with totals, change one row and print."),
               ("Do tabulky se dá vložit rovnou výsledek seskupeného dotazu.", "The result of a grouped query can be inserted straight into the table.")])

    s.parsons("r10_q06", "linker", ("Seřaď: cesty bez koleček", "Put in order: paths without loops"),
        ("Spojovač opisuje cesty (tabulka cesty se sloupci odkud a cil) do tabulky spoje a maže z ní ty, které vedou tam, kde začaly. Potom vypíše, co zbylo. Seřaď řádky, dva nepatří nikam.",
         "The linker copies the paths (table cesty with the columns odkud, from, and cil, destination) into the table spoje and removes from it those that lead back to where they began. Then he prints what is left. Order the lines, two do not belong."),
        lines=["CREATE TABLE spoje (od TEXT, kam TEXT);",
               "INSERT INTO spoje SELECT odkud, cil FROM cesty;",
               "DELETE FROM spoje WHERE od = kam;",
               "SELECT od, kam FROM spoje;"],
        distractors=["DELETE FROM cesty WHERE od = kam;", "SELECT odkud, cil FROM spoje;"],
        tests=[show_rows({"cesty": table("odkud cil", ["mlýn", "brána"], ["brána", "brána"], ["les", "mlýn"])}, [["mlýn", "brána"], ["les", "mlýn"]]),
               show_rows({"cesty": table("odkud cil", ["věž", "most"])}, [["věž", "most"]]),
               hide_rows({"cesty": table("odkud cil", ["hrad", "hrad"])}, [], "jen kolečko")],
        hints=[("Nedá se mazat ani vypisovat z tabulky, která ještě neexistuje nebo je prázdná.", "You cannot delete or print from a table that does not exist yet or is still empty."),
               ("Sloupce nové tabulky se jmenují od a kam, ne jako ve zdroji.", "The columns of the new table are od and kam, not the names from the source.")])

    s.predict("r10_q07", "courier", ("Předpověz: balíky na cestě", "Predict: parcels on the way"),
        ("Kurýr si založil tabulku balíků. Sloupec stav má výchozí hodnotu, kterou dostane řádek, když ji nezadáš. COUNT(*) počítá všechny řádky, COUNT(komu) jen ty s vyplněným jménem. Co skript vypíše?",
         "The courier made a parcel table. The column stav (state) has a default value that a row gets when you give none. COUNT(*) counts all rows, COUNT(komu) only those with a name filled in. What does the script print?"),
        code("""
            CREATE TABLE baliky (id INTEGER PRIMARY KEY, komu TEXT, stav TEXT DEFAULT 'čeká');
            INSERT INTO baliky (komu) VALUES ('Ota'), ('Lex');
            INSERT INTO baliky (komu, stav) VALUES ('Ida', 'doručeno'), (NULL, NULL);
            UPDATE baliky SET stav = 'doručeno' WHERE komu = 'Ota';
            SELECT stav, COUNT(*), COUNT(komu) FROM baliky GROUP BY stav ORDER BY stav;
        """), "NULL|1|0\ndoručeno|2|2\nčeká|1|1",
        hints=[("Vypiš si čtyři řádky tabulky po každém příkazu. Který dostal výchozí stav?", "Write out the four rows after each statement. Which one got the default state?"),
               ("Prázdná hodnota tvoří vlastní skupinu a řadí se první.", "The empty value forms a group of its own and sorts first.")])

    s.fix("r10_q08", "translator", ("Oprav: včerejší přehled", "Fix: yesterday's overview"),
        ("Tlumočnice si každý den počítá, kolikrát zaznělo které slovo (tabulka slova se sloupcem slovo). Skript jednou běžel v pořádku, teď ale padá, protože tabulka prehled už od včerejška existuje. Uprav ho tak, aby vždycky začal s čistou tabulkou. Starou tabulku smaže DROP TABLE IF EXISTS jmeno;",
         "Every day the translator counts how often each word was spoken (table slova with the column slovo, word). The script ran fine once, but now it fails because the table prehled (overview) is still there from yesterday. Change it so it always starts with a clean table. DROP TABLE IF EXISTS name; removes an old table."),
        starter=code("""
            CREATE TABLE prehled (slovo TEXT, pocet INTEGER);

            INSERT INTO prehled
            SELECT slovo, COUNT(*) FROM slova GROUP BY slovo;

            SELECT slovo, pocet FROM prehled;
        """),
        solution=code("""
            DROP TABLE IF EXISTS prehled;
            CREATE TABLE prehled (slovo TEXT, pocet INTEGER);

            INSERT INTO prehled
            SELECT slovo, COUNT(*) FROM slova GROUP BY slovo;

            SELECT slovo, pocet FROM prehled;
        """),
        tests=[show_rows({"slova": table("slovo", ["mír"], ["clo"], ["mír"]), "prehled": table("slovo pocet", ["válka", 9])}, [["mír", 2], ["clo", 1]]),
               show_rows({"slova": table("slovo", ["most"])}, [["most", 1]]),
               hide_rows({"slova": table("slovo"), "prehled": table("slovo pocet", ["clo", 1])}, [], "dnes nikdo nemluvil")],
        hints=[("Co se stane, když příkaz CREATE TABLE narazí na tabulku se stejným jménem?", "What happens when CREATE TABLE meets a table of the same name?"),
               ("Staré se musí odklidit dřív, než vznikne nové.", "The old one has to be cleared away before the new one is made.")])

    s.write("r10_boss", "gatekeeper", ("Zkouška: účty Brány", "Trial: the Gate's accounts"),
        ("Poslední zkouška Brány. Tabulka zaznamy má sloupce jmeno a zlato. Některé záznamy jsou vadné: chybí jméno, chybí částka, nebo je částka záporná. Založ tabulku platne jen s dobrými záznamy a vypiš pro každého jeho jméno, počet záznamů a součet zlata, od nejvyššího součtu, při shodě podle jména. Na konec výpisu přidej řádek celkem s počtem a součtem všech platných záznamů (bez záznamů 0 a 0). Když spojíš dva dotazy přes UNION ALL, řadí ORDER BY celek, proto si řádek celkem označ pomocným sloupcem v poddotazu.",
         "The Gate's last trial. The table zaznamy (records) has the columns jmeno (name) and zlato (gold). Some records are faulty: the name is missing, the amount is missing or the amount is negative. Create a table platne (valid) holding only the good records and print each person's name, number of records and total gold, highest total first, ties by name. At the end add a row celkem with the number and sum of all valid records (0 and 0 when there are none). With UNION ALL the ORDER BY sorts the whole result, so mark the celkem row with a helper column inside a subquery."),
        starter=code("""
            CREATE TABLE platne (jmeno TEXT, zlato INTEGER);

            INSERT INTO platne
            SELECT jmeno, zlato FROM zaznamy;

            SELECT jmeno, COUNT(*), SUM(zlato) FROM platne GROUP BY jmeno;
        """),
        solution=code("""
            CREATE TABLE platne (jmeno TEXT, zlato INTEGER);

            INSERT INTO platne
            SELECT jmeno, zlato FROM zaznamy
            WHERE jmeno IS NOT NULL AND zlato IS NOT NULL AND zlato >= 0;

            SELECT jmeno, pocet, soucet
            FROM (
                SELECT jmeno, COUNT(*) AS pocet, SUM(zlato) AS soucet, 0 AS konec
                FROM platne GROUP BY jmeno
                UNION ALL
                SELECT 'celkem', COUNT(*), COALESCE(SUM(zlato), 0), 1
                FROM platne
            )
            ORDER BY konec, soucet DESC, jmeno;
        """),
        tests=[show_rows({"zaznamy": table("jmeno zlato", ["Ida", 5], ["Lex", 9], ["Ida", 6], [None, 4], ["Brok", -2])},
                         [["Ida", 2, 11], ["Lex", 1, 9], ["celkem", 3, 20]], ordered=True),
               show_rows({"zaznamy": table("jmeno zlato", ["Ota", 3], ["Anna", 3])}, [["Anna", 1, 3], ["Ota", 1, 3], ["celkem", 2, 6]], ordered=True),
               hide_rows({"zaznamy": table("jmeno zlato", ["Vít", None], [None, 7], ["Vít", -1])}, [["celkem", 0, 0]], "samé vadné záznamy", ordered=True),
               hide_rows({"zaznamy": table("jmeno zlato", ["Zora", 0], ["Adam", 8], ["Zora", 1])}, [["Adam", 1, 8], ["Zora", 2, 1], ["celkem", 3, 9]], "nula je platná částka", ordered=True)],
        hints=[("Rozděl si to: nejdřív vyčisti data, potom počítej skupiny, nakonec přidej celkový řádek.", "Split it up: clean the data, then count the groups, finally add the total row."),
               ("Pomocný sloupec 0 pro skupiny a 1 pro celek zařadíš jako první kritérium řazení.", "A helper column, 0 for groups and 1 for the total, becomes the first sorting key.")])

    # ---- malé úlohy polních úkolů

    s.field(10, ("Tabulka zasoby má sloupce nazev a kusy. Skript je má opsat do nové tabulky kopie.", "The table zasoby has the columns nazev and kusy. The script should copy it into a new table kopie."),
        starter="CREATE TABLE kopie (nazev TEXT, kusy INTEGER);\nINSERT INTO kopie SELECT kusy, nazev FROM zasoby;\nSELECT nazev, kusy FROM kopie;\n",
        solution="CREATE TABLE kopie (nazev TEXT, kusy INTEGER);\nINSERT INTO kopie SELECT nazev, kusy FROM zasoby;\nSELECT nazev, kusy FROM kopie;\n",
        tests=[show_rows({"zasoby": table("nazev kusy", ["lano", 2])}, [["lano", 2]]), show_rows({"zasoby": table("nazev kusy", ["sůl", 5], ["vosk", 1])}, [["sůl", 5], ["vosk", 1]]),
               hide_rows({"zasoby": table("nazev kusy")}, [])])
    s.field(10, ("Do nové tabulky hodnoty přidej jeden řádek s dvojnásobkem sloupce x z tabulky vstup.", "Add one row with twice the column x of the table vstup to the new table hodnoty."),
        starter="CREATE TABLE hodnoty (h INTEGER);\nSELECT x * 2 FROM vstup;\nSELECT h FROM hodnoty;\n",
        solution="CREATE TABLE hodnoty (h INTEGER);\nINSERT INTO hodnoty SELECT x * 2 FROM vstup;\nSELECT h FROM hodnoty;\n",
        tests=[show_rows({"vstup": table("x", [4])}, [[8]]), show_rows({"vstup": table("x", [7])}, [[14]]), hide_rows({"vstup": table("x", [0])}, [[0]])])
    s.field(10, ("Skript snižuje všechny zásoby v tabulce stav (druh, kusy), ale o 1 má ubýt jen olej.", "The script lowers every stock in the table stav (druh, kusy), but only the oil (olej) should drop by 1."),
        starter="UPDATE stav SET kusy = kusy - 1;\nSELECT druh, kusy FROM stav;\n",
        solution="UPDATE stav SET kusy = kusy - 1 WHERE druh = 'olej';\nSELECT druh, kusy FROM stav;\n",
        tests=[show_rows({"stav": table("druh kusy", ["olej", 3], ["smůla", 2])}, [["olej", 2], ["smůla", 2]]),
               show_rows({"stav": table("druh kusy", ["olej", 1])}, [["olej", 0]]), hide_rows({"stav": table("druh kusy", ["vosk", 4])}, [["vosk", 4]])])
    s.field(10, ("Tabulka pokus má sloupec hodnota. Smaž z ní záporná čísla a vypiš zbytek.", "The table pokus has the column hodnota. Delete the negative numbers and print the rest."),
        starter="DELETE FROM pokus WHERE hodnota > 0;\nSELECT hodnota FROM pokus;\n",
        solution="DELETE FROM pokus WHERE hodnota < 0;\nSELECT hodnota FROM pokus;\n",
        tests=[show_rows({"pokus": table("hodnota", [5], [-1])}, [[5]]), show_rows({"pokus": table("hodnota", [-3], [2], [8])}, [[2], [8]]),
               hide_rows({"pokus": table("hodnota", [0], [-9])}, [[0]])])
    s.field(10, ("Do tabulky pocty má přijít počet hostů z tabulky hoste (sloupec jmeno).", "The guest count from the table hoste (column jmeno) should end up in the table pocty."),
        starter="CREATE TABLE pocty (n INTEGER);\nINSERT INTO pocty SELECT jmeno FROM hoste;\nSELECT n FROM pocty;\n",
        solution="CREATE TABLE pocty (n INTEGER);\nINSERT INTO pocty SELECT COUNT(*) FROM hoste;\nSELECT n FROM pocty;\n",
        tests=[show_rows({"hoste": table("jmeno", ["Iva"], ["Jan"])}, [[2]]), show_rows({"hoste": table("jmeno", ["Ema"])}, [[1]]),
               hide_rows({"hoste": table("jmeno")}, [[0]])])

"""SQL, oblast 8: Věž šablon. Vnořené dotazy, EXISTS, UNION, INTERSECT, EXCEPT."""
from kit import code, hide_rows, show_rows, table


def fill(s):
    s.demo("r8_d1", "archmage", ("Ukázka: dotaz v dotazu", "Demo: a query inside a query"),
        ("Spusť skript. Tobiáš ukazuje, že výsledek jednoho dotazu může posloužit jinému jako číslo, seznam nebo zkouška, jestli něco existuje. Dva výsledky se dají i spojit, protnout a odečíst.",
         "Run the script. Tobias shows that the result of one query can serve another as a number, a list or a test of whether something exists. Two results can also be joined, intersected and subtracted."),
        code("""
            -- Poddotaz jako jediné číslo.
            SELECT jmeno FROM adepti WHERE body > (SELECT AVG(body) FROM adepti);
            -- Poddotaz jako seznam.
            SELECT jmeno FROM adepti WHERE jmeno IN (SELECT kdo FROM zkousky);
            -- EXISTS se ptá, jestli vnitřní dotaz najde aspoň jeden řádek.
            SELECT jmeno FROM adepti AS a WHERE NOT EXISTS (SELECT 1 FROM zkousky AS z WHERE z.kdo = a.jmeno);
            -- Sjednocení, průnik a rozdíl dvou seznamů.
            SELECT kdo FROM zkousky UNION SELECT jmeno FROM adepti;
            SELECT jmeno FROM adepti INTERSECT SELECT kdo FROM zkousky;
            SELECT jmeno FROM adepti EXCEPT SELECT kdo FROM zkousky;
        """),
        tables={"adepti": table("jmeno body", ["Ela", 40], ["Matyáš", 75], ["Vojta", 90]), "zkousky": table("kdo", ["Matyáš"], ["Ela"], ["Host"])})

    s.predict("r8_q01", "golemsmith", ("Předpověz: dva sklady dílů", "Predict: two parts stores"),
        ("Kovář golemů má díly ve dvou skladech. UNION je sloučí a opakované řádky nechá jednou, UNION ALL nechá všechny. Co skript vypíše?",
         "The golemsmith keeps parts in two stores. UNION merges them and keeps repeated rows once, UNION ALL keeps them all. What does the script print?"),
        code("""
            SELECT dil FROM horni UNION SELECT dil FROM dolni ORDER BY dil;
            SELECT COUNT(*) FROM (SELECT dil FROM horni UNION ALL SELECT dil FROM dolni);
        """), "noha\nruka\nsrdce\n5",
        tables={"horni": table("dil", ["ruka"], ["noha"], ["ruka"]), "dolni": table("dil", ["srdce"], ["noha"])},
        hints=[("Nejdřív vypiš všechny díly z obou tabulek pod sebe.", "First write out all parts from both tables one below another."),
               ("UNION vyhodí i opakování uvnitř jedné tabulky.", "UNION also removes repeats within a single table.")])

    s.write("r8_q02", "enchanter", ("Kouzla nad průměrem", "Spells above average"),
        ("Zaklínačka chce vidět jen ta kouzla, která jsou silnější než průměr všech. V tabulce kouzla jsou sloupce nazev a sila. Vypiš jejich názvy a sílu. Kouzlo přesně na průměru nepatří. Do WHERE se dá vložit dotaz v závorce.",
         "The enchantress wants to see only the spells stronger than the average of them all. The table kouzla has the columns nazev and sila (strength). Print their names and strength. A spell exactly at the average does not count. A query in parentheses can be placed inside WHERE."),
        starter=code("""
            SELECT nazev, sila
            FROM kouzla
            WHERE sila > 0;
        """),
        solution=code("""
            SELECT nazev, sila
            FROM kouzla
            WHERE sila > (SELECT AVG(sila) FROM kouzla);
        """),
        tests=[show_rows({"kouzla": table("nazev sila", ["jiskra", 10], ["blesk", 30], ["mráz", 20])}, [["blesk", 30]]),
               show_rows({"kouzla": table("nazev sila", ["vítr", 2], ["žár", 8], ["vlna", 9])}, [["žár", 8], ["vlna", 9]]),
               hide_rows({"kouzla": table("nazev sila", ["a", 5], ["b", 5])}, [], "všechna stejná"),
               hide_rows({"kouzla": table("nazev sila", ["x", 1], ["y", 2])}, [["y", 2]], "průměr je necelý")],
        hints=[("Nejprve potřebuješ jedno číslo za celou tabulku, teprve pak porovnávat.", "First you need one number for the whole table, only then compare."),
               ("Vnitřní dotaz v závorce vrátí průměr a ten se porovná s každým řádkem.", "The inner query in parentheses returns the average and that is compared with each row.")],
        scene=("Zaklínačka kývne: kouzlo o síle {result} je nadprůměrné.", "The enchantress nods: a spell of strength {result} is above average.",
               "Zaklínačka zavrtí hlavou: se silou {result} to do výběru nepatří.", "The enchantress shakes her head: strength {result} does not belong in the selection."))

    s.fix("r8_q03", "oracle", ("Oprav: nepřivolaní duchové", "Fix: spirits nobody summoned"),
        ("Věštkyně hledá duchy, které ještě nikdo nepřivolal. Tabulka duchove má sloupec jmeno, tabulka ritualy sloupec duch, který bývá u nevydařených pokusů NULL. Dotaz s NOT IN ale nevypíše nikoho. Oprav ho.",
         "The oracle looks for spirits nobody has summoned yet. The table duchove has the column jmeno, the table ritualy the column duch, which is often NULL for failed attempts. The query with NOT IN prints no one. Fix it."),
        starter=code("""
            SELECT jmeno
            FROM duchove
            WHERE jmeno NOT IN (SELECT duch FROM ritualy);
        """),
        solution=code("""
            SELECT jmeno
            FROM duchove
            WHERE jmeno NOT IN (SELECT duch FROM ritualy WHERE duch IS NOT NULL);
        """),
        tests=[show_rows({"duchove": table("jmeno", ["Ašer"], ["Belin"], ["Ciron"]), "ritualy": table("duch", ["Belin"], [None])}, [["Ašer"], ["Ciron"]]),
               show_rows({"duchove": table("jmeno", ["Dorn"], ["Elm"]), "ritualy": table("duch", ["Dorn"])}, [["Elm"]]),
               hide_rows({"duchove": table("jmeno", ["Faun"]), "ritualy": table("duch", [None], [None])}, [["Faun"]], "samé nezdary"),
               hide_rows({"duchove": table("jmeno", ["Gaut"]), "ritualy": table("duch", ["Gaut"], [None])}, [], "přivolaný")],
        hints=[("Co se stane, když seznam za NOT IN obsahuje neznámou hodnotu?", "What happens when the list after NOT IN holds an unknown value?"),
               ("Porovnání s NULL nikdy nevyjde pravda, takže NOT IN s NULL v seznamu neprojde nikdo. Vyřaď ji z poddotazu.", "A comparison with NULL never comes out true, so NOT IN with NULL in the list passes nobody. Remove it from the subquery.")])

    s.predict("r8_q04", "apprentice", ("Předpověz: kdo už čaroval", "Predict: who has cast already"),
        ("Učeň zkouší EXISTS. Vnitřní dotaz se pustí zvlášť pro každý řádek venku a EXISTS platí, když najde aspoň jeden řádek. Co skript vypíše?",
         "The apprentice tries out EXISTS. The inner query runs separately for every outer row and EXISTS holds when it finds at least one. What does the script print?"),
        code("""
            SELECT jmeno FROM ucni AS u
            WHERE EXISTS (SELECT 1 FROM kouzla AS k WHERE k.kdo = u.jmeno AND k.sila > 5);
            SELECT COUNT(*) FROM ucni AS u
            WHERE NOT EXISTS (SELECT 1 FROM kouzla AS k WHERE k.kdo = u.jmeno);
        """), "Ben\n1",
        tables={"ucni": table("jmeno", ["Ben"], ["Lea"], ["Ota"]), "kouzla": table("kdo sila", ["Ben", 9], ["Lea", 5], ["Ben", 2])},
        hints=[("Projdi učně po jednom a u každého hledej v tabulce kouzla.", "Go through the apprentices one by one and search the table kouzla for each."),
               ("Stačí jediný vyhovující řádek. Síla 5 není víc než 5.", "A single matching row is enough. Strength 5 is not more than 5.")])

    s.write("r8_q05", "golemsmith", ("Chybějící díly", "Missing parts"),
        ("Kovář golemů má plán golema v tabulce plan (dil) a zásoby v tabulce sklad (dil). Vypiš díly, které plán potřebuje a sklad nemá. Každý jen jednou. Zápis A EXCEPT B vrátí to, co je v A a není v B.",
         "The golemsmith has the golem's plan in the table plan (dil) and his stock in the table sklad (dil). Print the parts the plan needs and the stock does not have. Each once. A EXCEPT B returns what is in A and not in B."),
        starter=code("""
            SELECT dil
            FROM plan;
        """),
        solution=code("""
            SELECT dil FROM plan
            EXCEPT
            SELECT dil FROM sklad;
        """),
        tests=[show_rows({"plan": table("dil", ["hlava"], ["ruka"], ["ruka"], ["srdce"]), "sklad": table("dil", ["hlava"], ["noha"])}, [["ruka"], ["srdce"]]),
               show_rows({"plan": table("dil", ["klíč"]), "sklad": table("dil", ["kolo"])}, [["klíč"]]),
               hide_rows({"plan": table("dil", ["oko"], ["ucho"]), "sklad": table("dil", ["ucho"], ["oko"], ["nos"])}, [], "máme všechno"),
               hide_rows({"plan": table("dil", ["páka"], ["páka"]), "sklad": table("dil")}, [["páka"]], "prázdný sklad")],
        hints=[("Potřebuješ dva seznamy a ten druhý od prvního odečíst.", "You need two lists and subtract the second from the first."),
               ("Na pořadí dvou dotazů kolem EXCEPT záleží.", "The order of the two queries around EXCEPT matters.")])

    s.blanks("r8_q06", "oracle", ("Doplň: společné vize", "Fill in: shared visions"),
        ("Dvě věštkyně zapsaly své vize do tabulek rano (vize) a noc (vize). Za pravdivou se bere jen ta, která je v obou. Doplň, čím se oba dotazy spojí.",
         "Two oracles wrote their visions into the tables rano (vize) and noc (vize). Only a vision present in both is taken as true. Fill in what joins the two queries."),
        starter=code("""
            SELECT vize FROM rano
            ____
            SELECT ____ FROM noc;
        """),
        solution=code("""
            SELECT vize FROM rano
            INTERSECT
            SELECT vize FROM noc;
        """),
        tests=[show_rows({"rano": table("vize", ["oheň"], ["povodeň"], ["sova"]), "noc": table("vize", ["sova"], ["sníh"], ["oheň"])}, [["oheň"], ["sova"]]),
               show_rows({"rano": table("vize", ["most"], ["most"]), "noc": table("vize", ["most"])}, [["most"]]),
               hide_rows({"rano": table("vize", ["a"]), "noc": table("vize", ["b"])}, [], "nic společného")],
        hints=[("První mezera je slovo pro průnik, druhá je sloupec.", "The first gap is the word for an intersection, the second is a column."),
               ("Obě strany musí mít stejný počet sloupců.", "Both sides must have the same number of columns.")])

    s.write("r8_q07", "apprentice", ("Nejtěžší golem každé dílny", "The heaviest golem of each workshop"),
        ("Učeň má v tabulce golemove sloupce jmeno, dilna a vaha. Pro každou dílnu vypiš nejtěžšího golema: jméno, dílnu a váhu. Váhy se v jedné dílně neopakují. Vnitřní dotaz se může odkazovat na řádek vnějšího, třeba podle stejné dílny.",
         "The apprentice keeps the table golemove with the columns jmeno, dilna (workshop) and vaha (weight). For every workshop print its heaviest golem: name, workshop and weight. No two weights in a workshop are equal. An inner query may refer to the row of the outer one, for example to the same workshop."),
        starter=code("""
            SELECT jmeno, dilna, vaha
            FROM golemove
            WHERE vaha = (SELECT MAX(vaha) FROM golemove);
        """),
        solution=code("""
            SELECT g.jmeno, g.dilna, g.vaha
            FROM golemove AS g
            WHERE g.vaha = (SELECT MAX(x.vaha) FROM golemove AS x WHERE x.dilna = g.dilna);
        """),
        tests=[show_rows({"golemove": table("jmeno dilna vaha", ["Grum", "kovárna", 80], ["Pik", "huť", 45], ["Bron", "kovárna", 120], ["Lom", "huť", 30])},
                         [["Bron", "kovárna", 120], ["Pik", "huť", 45]]),
               show_rows({"golemove": table("jmeno dilna vaha", ["Sam", "a", 10])}, [["Sam", "a", 10]]),
               hide_rows({"golemove": table("jmeno dilna vaha", ["X", "p", 50], ["Y", "q", 50], ["Z", "q", 40])}, [["X", "p", 50], ["Y", "q", 50]], "stejná váha v různých dílnách"),
               hide_rows({"golemove": table("jmeno dilna vaha", ["M", "r", 7], ["N", "s", 9], ["O", "t", 8])}, [["M", "r", 7], ["N", "s", 9], ["O", "t", 8]], "po jednom v dílně")],
        hints=[("Šablona najde jen jednoho golema za všechny. Maximum se musí počítat zvlášť pro každou dílnu.", "The template finds only one golem overall. The maximum must be worked out per workshop."),
               ("Dej tabulce dvě zkratky a ve vnitřním dotazu vyber jen golemy ze stejné dílny.", "Give the table two nicknames and in the inner query pick only golems of the same workshop.")])

    s.fix("r8_q08", "enchanter", ("Oprav: jen první učitel", "Fix: only the first teacher"),
        ("Zaklínačka chce jména všech, které učil mistr z Věže. Tabulka mistri má sloupce id a vez (1 ano, 0 ne), tabulka zaci sloupce jmeno a mistr. Když je mistrů z Věže víc, dotaz vypíše jen žáky jednoho z nich. Oprav ho.",
         "The enchantress wants the names of all students taught by a master from the Tower. The table mistri has the columns id and vez (1 yes, 0 no), the table zaci jmeno and mistr. When there are several Tower masters, the query prints only the students of one of them. Fix it."),
        starter=code("""
            SELECT jmeno
            FROM zaci
            WHERE mistr = (SELECT id FROM mistri WHERE vez = 1);
        """),
        solution=code("""
            SELECT jmeno
            FROM zaci
            WHERE mistr IN (SELECT id FROM mistri WHERE vez = 1);
        """),
        tests=[show_rows({"mistri": table("id vez", [1, 1], [2, 0], [3, 1]), "zaci": table("jmeno mistr", ["Adam", 1], ["Běla", 2], ["Cyril", 3])},
                         [["Adam"], ["Cyril"]]),
               show_rows({"mistri": table("id vez", [4, 1], [5, 1]), "zaci": table("jmeno mistr", ["Dan", 5], ["Eva", 4])}, [["Dan"], ["Eva"]]),
               hide_rows({"mistri": table("id vez", [1, 0]), "zaci": table("jmeno mistr", ["Fran", 1])}, [], "žádný z Věže")],
        hints=[("Kolik hodnot vrací poddotaz, když z Věže jsou dva mistři?", "How many values does the subquery return when two masters are from the Tower?"),
               ("Rovnítko bere jen jednu hodnotu, na seznam se ptá jiné slovo.", "The equals sign takes only one value, a different word asks about a list.")])

    s.write("r8_q09", "apprentice", ("Společný seznam úkolů", "One list of tasks"),
        ("Učeň má úkoly ve dvou sešitech: tabulka rano (ukol) a tabulka vecer (ukol). Chce jeden seznam se dvěma sloupci: kdy (slovo ráno nebo večer) a ukol. Má být seřazený podle úkolu, při stejném úkolu nejdřív ráno. UNION ALL spojí dva dotazy pod sebe a ORDER BY stojí až za nimi.",
         "The apprentice keeps tasks in two notebooks: the table rano (ukol) and the table vecer (ukol). He wants a single list with two columns: kdy (the word ráno for morning or večer for evening) and ukol. It should be sorted by task, and for the same task the morning one comes first. UNION ALL stacks two queries and ORDER BY comes only after them."),
        starter=code("""
            SELECT 'ráno' AS kdy, ukol FROM rano;
        """),
        solution=code("""
            SELECT 'ráno' AS kdy, ukol FROM rano
            UNION ALL
            SELECT 'večer', ukol FROM vecer
            ORDER BY ukol, kdy;
        """),
        tests=[show_rows({"rano": table("ukol", ["zametat"], ["brát vodu"]), "vecer": table("ukol", ["psát"])},
                         [["ráno", "brát vodu"], ["večer", "psát"], ["ráno", "zametat"]], ordered=True),
               show_rows({"rano": table("ukol", ["cvičit"]), "vecer": table("ukol", ["cvičit"])}, [["ráno", "cvičit"], ["večer", "cvičit"]], ordered=True),
               hide_rows({"rano": table("ukol"), "vecer": table("ukol", ["sít"], ["mazat"])}, [["večer", "mazat"], ["večer", "sít"]], "jeden sešit prázdný", ordered=True)],
        hints=[("Každý dotaz si vyrobí svůj sloupec s pevným textem.", "Each query produces its own column with a fixed text."),
               ("Řazení píšeš jednou, na konci celého spojení.", "You write the sorting once, at the end of the whole combination.")])

    s.parsons("r8_q10", "golemsmith", ("Seřaď: dílny bez golema", "Put in order: workshops without a golem"),
        ("Kovář golemů chce dílny (tabulka dilny: id, nazev), ve kterých žádný golem (tabulka golemove: jmeno, dilna) nestojí. Seřaď řádky, dva nepatří nikam.",
         "The golemsmith wants the workshops (table dilny: id, nazev) in which no golem stands (table golemove: jmeno, dilna). Put the lines in order, two do not belong."),
        lines=["SELECT d.nazev", "FROM dilny AS d", "WHERE NOT EXISTS (", "    SELECT 1 FROM golemove AS g", "    WHERE g.dilna = d.id", ");"],
        distractors=["WHERE EXISTS (", "    WHERE g.dilna = g.id"],
        tests=[show_rows({"dilny": table("id nazev", [1, "horní"], [2, "dolní"], [3, "boční"]), "golemove": table("jmeno dilna", ["Grum", 1], ["Pik", 1])},
                         [["dolní"], ["boční"]]),
               show_rows({"dilny": table("id nazev", [7, "jedna"]), "golemove": table("jmeno dilna", ["Bron", 3])}, [["jedna"]]),
               hide_rows({"dilny": table("id nazev", [1, "a"], [2, "b"]), "golemove": table("jmeno dilna", ["X", 2], ["Y", 1])}, [], "všude golem")],
        hints=[("Vnitřní dotaz musí poznat, která dílna se právě zkoumá.", "The inner query must know which workshop is being examined."),
               ("Hledáš dílny, u kterých se nenajde ani jeden golem.", "You look for workshops where not a single golem is found.")])

    s.modify("r8_q11", "enchanter", ("Uprav: koš plný opakování", "Modify: a basket full of repeats"),
        ("Dotaz spojuje zboží s prodeji, takže oblíbený kus vypíše několikrát. Zaklínačka chce každý prodávaný kus jednou a jen ty s cenou nad průměr všeho zboží. Uprav dotaz. Tabulky: zbozi (id, nazev, cena) a prodeje (zbozi).",
         "The query joins goods with sales, so a popular item gets printed several times. The enchantress wants every sold item once and only those priced above the average of all goods. Change the query. Tables: zbozi (id, nazev, cena) and prodeje (zbozi)."),
        starter=code("""
            SELECT z.nazev
            FROM zbozi AS z
            JOIN prodeje AS p ON p.zbozi = z.id;
        """),
        solution=code("""
            SELECT z.nazev
            FROM zbozi AS z
            WHERE EXISTS (SELECT 1 FROM prodeje AS p WHERE p.zbozi = z.id)
              AND z.cena > (SELECT AVG(cena) FROM zbozi);
        """),
        tests=[show_rows({"zbozi": table("id nazev cena", [1, "hůl", 50], [2, "plášť", 20], [3, "svitek", 80]), "prodeje": table("zbozi", [1], [3], [3], [2])},
                         [["svitek"]]),
               show_rows({"zbozi": table("id nazev cena", [1, "koule", 100], [2, "brk", 2], [3, "lupa", 90]), "prodeje": table("zbozi", [1], [1], [3])},
                         [["koule"], ["lupa"]]),
               hide_rows({"zbozi": table("id nazev cena", [1, "drahé", 9], [2, "levné", 1]), "prodeje": table("zbozi", [2])}, [], "drahé se neprodalo"),
               hide_rows({"zbozi": table("id nazev cena", [1, "a", 5], [2, "b", 5]), "prodeje": table("zbozi", [1], [2])}, [], "nic nad průměrem")],
        hints=[("Spojení násobí řádky. Potřebuješ jen vědět, jestli nějaký prodej je.", "A join multiplies rows. You only need to know whether there is a sale at all."),
               ("Průměr se počítá ze všeho zboží, ne jen z prodaného.", "The average is over all goods, not just the sold ones.")])

    s.hack("r8_q12", "oracle", ("Cvičný hack: zesilovač", "Practice hack: the amplifier"),
        ("Věštkyně na tebe pustí zesilovač. Kouzlo si založí tabulky zname a odolne a naplní je příkazem INSERT. Zasáhne naplno, jen když existuje živel, na který ještě nejsi odolný. Uprav řádek s [EDIT], aby tě zesilovač neporanil.",
         "The oracle turns an amplifier on you. The spell creates the tables zname and odolne and fills them with INSERT. It strikes at full force only if there is an element you are not yet resistant to. Change the line marked [EDIT] so the amplifier does not hurt you."),
        "zkouska",
        code("""
            CREATE TABLE zname (druh);
            CREATE TABLE odolne (druh);
            INSERT INTO zname VALUES ('fire'), ('ice');
            INSERT INTO odolne VALUES ('ice');
            UPDATE spell SET element = 'fire';
            UPDATE spell SET damage = 18 WHERE EXISTS (SELECT druh FROM zname EXCEPT SELECT druh FROM odolne);   -- [EDIT]
        """),
        code("""
            CREATE TABLE zname (druh);
            CREATE TABLE odolne (druh);
            INSERT INTO zname VALUES ('fire'), ('ice');
            INSERT INTO odolne VALUES ('ice');
            UPDATE spell SET element = 'fire';
            UPDATE spell SET damage = 18 WHERE NOT EXISTS (SELECT druh FROM zname EXCEPT SELECT druh FROM odolne);   -- [EDIT]
        """),
        hints=[("Zjisti, co vrátí rozdíl obou tabulek a co z toho udělá EXISTS.", "Find out what the difference of the two tables returns and what EXISTS makes of it."),
               ("Jedno slovo před EXISTS odpověď obrátí.", "One word before EXISTS turns the answer around.")])

    # ---- malé úlohy polních úkolů

    s.field(8, ("Tabulka skore: vypiš sloupec jmeno u hráčů s body nad průměrem.", "Table skore: print jmeno of players with points above average."),
        starter="SELECT jmeno\nFROM skore\nWHERE body < (SELECT AVG(body) FROM skore);\n",
        solution="SELECT jmeno\nFROM skore\nWHERE body > (SELECT AVG(body) FROM skore);\n",
        tests=[show_rows({"skore": table("jmeno body", ["a", 1], ["b", 5])}, [["b"]]),
               show_rows({"skore": table("jmeno body", ["c", 8], ["d", 2], ["e", 2])}, [["c"]]),
               hide_rows({"skore": table("jmeno body", ["f", 3], ["g", 3])}, [])])
    s.field(8, ("Tabulka zname (runa) a ztracene (runa): vypiš známé runy, které nejsou ztracené.", "Tables zname (runa) and ztracene (runa): print the known runes that are not lost."),
        starter="SELECT runa FROM zname\nINTERSECT\nSELECT runa FROM ztracene;\n",
        solution="SELECT runa FROM zname\nEXCEPT\nSELECT runa FROM ztracene;\n",
        tests=[show_rows({"zname": table("runa", ["Ur"], ["Is"]), "ztracene": table("runa", ["Is"])}, [["Ur"]]),
               show_rows({"zname": table("runa", ["Fa"]), "ztracene": table("runa", ["Gi"])}, [["Fa"]]),
               hide_rows({"zname": table("runa", ["Ha"]), "ztracene": table("runa", ["Ha"])}, [])])
    s.field(8, ("Tabulky hrady (id, nazev) a vlajky (hrad): vypiš názvy hradů, na kterých vlaje aspoň jedna vlajka.", "Tables hrady (id, nazev) and vlajky (hrad): print the names of the castles flying at least one flag."),
        starter="SELECT h.nazev\nFROM hrady AS h\nWHERE NOT EXISTS (SELECT 1 FROM vlajky AS v WHERE v.hrad = h.id);\n",
        solution="SELECT h.nazev\nFROM hrady AS h\nWHERE EXISTS (SELECT 1 FROM vlajky AS v WHERE v.hrad = h.id);\n",
        tests=[show_rows({"hrady": table("id nazev", [1, "sever"], [2, "jih"]), "vlajky": table("hrad", [1], [1])}, [["sever"]]),
               show_rows({"hrady": table("id nazev", [3, "věž"]), "vlajky": table("hrad", [3])}, [["věž"]]),
               hide_rows({"hrady": table("id nazev", [4, "brána"]), "vlajky": table("hrad")}, [])])
    s.field(8, ("Tabulky prvni (jmeno) a druhy (jmeno): vypiš jména z obou dohromady, každé jen jednou.", "Tables prvni (jmeno) and druhy (jmeno): print the names of both together, each once."),
        starter="SELECT jmeno FROM prvni\nUNION ALL\nSELECT jmeno FROM druhy;\n",
        solution="SELECT jmeno FROM prvni\nUNION\nSELECT jmeno FROM druhy;\n",
        tests=[show_rows({"prvni": table("jmeno", ["Ola"], ["Ben"]), "druhy": table("jmeno", ["Ben"])}, [["Ola"], ["Ben"]]),
               show_rows({"prvni": table("jmeno", ["Iva"], ["Iva"]), "druhy": table("jmeno", ["Ota"])}, [["Iva"], ["Ota"]]),
               hide_rows({"prvni": table("jmeno", ["a"]), "druhy": table("jmeno")}, [["a"]])])
    s.field(8, ("Tabulka kameny (druh, vaha): vypiš druh nejtěžšího kamene. Když je stejně těžkých nejtěžších víc, vypiš druh každého z nich.", "Table kameny (druh, vaha): print the druh of the heaviest stone. If several stones share the top weight, print the druh of each."),
        starter="SELECT druh\nFROM kameny\nWHERE vaha = (SELECT MIN(vaha) FROM kameny);\n",
        solution="SELECT druh\nFROM kameny\nWHERE vaha = (SELECT MAX(vaha) FROM kameny);\n",
        tests=[show_rows({"kameny": table("druh vaha", ["žula", 40], ["křemen", 12])}, [["žula"]]),
               show_rows({"kameny": table("druh vaha", ["a", 1], ["b", 7], ["c", 7])}, [["b"], ["c"]]),
               hide_rows({"kameny": table("druh vaha", ["sám", 3])}, [["sám"]])])

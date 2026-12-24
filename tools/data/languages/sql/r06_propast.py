"""SQL, oblast 6: Propast ukazatelů. JOIN, LEFT JOIN, NULL, IS NULL, COALESCE, spojení tabulky se sebou."""
from kit import code, hide_rows, show_rows, table


def fill(s):
    s.demo("r6_d1", "warden", ("Ukázka: lana mezi tabulkami", "Demo: ropes between tables"),
        ("Spusť skript. Vesna ukazuje, jak se řádky dvou tabulek spojí přes společné číslo a co se stane s řádkem, ke kterému nic nepatří.",
         "Run the script. Vesna shows how rows of two tables are tied together by a shared number and what happens to a row nothing belongs to."),
        code("""
            -- JOIN spojí řádky, které k sobě podle ON patří.
            SELECT m.nazev, s.jmeno FROM mosty AS m JOIN strazci AS s ON s.id = m.strazce;
            -- LEFT JOIN nechá všechny mosty, chybějící strážce je NULL.
            SELECT m.nazev, s.jmeno FROM mosty AS m LEFT JOIN strazci AS s ON s.id = m.strazce;
            -- NULL se hledá jen přes IS NULL.
            SELECT nazev FROM mosty WHERE strazce IS NULL;
            -- COALESCE vrátí první hodnotu, která není NULL.
            SELECT m.nazev, COALESCE(s.jmeno, 'nikdo') FROM mosty AS m LEFT JOIN strazci AS s ON s.id = m.strazce;
        """),
        tables={"mosty": table("nazev strazce", ["Dlouhý", 1], ["Kostěný", None], ["Nízký", 2]),
                "strazci": table("id jmeno", [1, "Vesna"], [2, "Zbyněk"])})

    s.predict("r6_q01", "cartographer", ("Předpověz: bílá místa na mapě", "Predict: blank spots on the map"),
        ("Kartograf učí, že NULL znamená nevím. Skoro všechno, co se s ním počítá nebo porovnává, je zase NULL, a ten se vypíše jako NULL. Co skript vypíše?",
         "The cartographer teaches that NULL means I do not know. Almost anything calculated or compared with it is NULL again, and it prints as NULL. What does the script print?"),
        code("""
            SELECT NULL + 5, NULL = NULL;
            SELECT NULL IS NULL, COALESCE(NULL, NULL, 7);
            SELECT COUNT(*), COUNT(vyska), SUM(vyska) FROM body;
        """), "NULL|NULL\n1|7\n3|2|70",
        tables={"body": table("nazev vyska", ["skála", 40], ["mlha", None], ["pata", 30])},
        hints=[("NULL není nula ani prázdný text, je to neznámá hodnota.", "NULL is neither zero nor an empty text, it is an unknown value."),
               ("Souhrnné funkce nad sloupcem neznámé hodnoty přeskakují, COUNT(*) počítá všechny řádky.", "Summary functions over a column skip unknown values, COUNT(*) counts all rows.")])

    s.write("r6_q02", "collector", ("Komu patří poklad", "Who owns the treasure"),
        ("Sběratel má předměty v tabulce predmety (nazev, majitel) a lidi v tabulce lide (id, jmeno). Ve sloupci majitel je číslo člověka. Vypiš u každého předmětu, který má majitele, název a jméno majitele. Tabulky se spojí zápisem FROM predmety JOIN lide ON podmínka.",
         "The collector keeps items in the table predmety (nazev, majitel) and people in the table lide (id, jmeno). The column majitel holds a person's number. For every item that has an owner print its name and the owner's name. Tables are joined by writing FROM predmety JOIN lide ON condition."),
        starter=code("""
            SELECT nazev, majitel
            FROM predmety;
        """),
        solution=code("""
            SELECT predmety.nazev, lide.jmeno
            FROM predmety
            JOIN lide ON lide.id = predmety.majitel;
        """),
        tests=[show_rows({"predmety": table("nazev majitel", ["váza", 2], ["kompas", 1], ["prsten", 2]), "lide": table("id jmeno", [1, "Zora"], [2, "Kryštof"])},
                         [["váza", "Kryštof"], ["kompas", "Zora"], ["prsten", "Kryštof"]]),
               show_rows({"predmety": table("nazev majitel", ["mince", 3]), "lide": table("id jmeno", [3, "Ada"])}, [["mince", "Ada"]]),
               hide_rows({"predmety": table("nazev majitel", ["lampa", None], ["harfa", 1]), "lide": table("id jmeno", [1, "Vít"], [2, "Iva"])},
                         [["harfa", "Vít"]], "věc bez majitele")],
        hints=[("Číslo ve sloupci majitel se musí potkat s číslem v druhé tabulce.", "The number in the column majitel has to meet a number in the other table."),
               ("Podmínka za ON říká, které dva sloupce mají být stejné.", "The condition after ON says which two columns must be equal.")],
        scene=("Sběratel ukáže na {0}: majitelem je {result}.", "The collector points at the {0}: it belongs to {result}.",
               "Sběratel se mračí. {0} a {result}? To k sobě nesedí.", "The collector frowns. {0} and {result}? That does not fit."))

    s.blanks("r6_q03", "forger", ("Doplň: kus ke kovadlině", "Fill in: a piece for the anvil"),
        ("Kovářka má v tabulce kusy sloupce nazev a kov_id a v tabulce kovy sloupce id a kov. Chce u každého kusu vidět, z čeho je. Doplň spojení.",
         "The smith has the columns nazev and kov_id in the table kusy and id and kov (metal) in the table kovy. She wants to see what each piece is made of. Complete the join."),
        starter=code("""
            SELECT k.nazev, m.kov
            FROM kusy AS k
            ____ kovy AS m ____ m.id = k.kov_id;
        """),
        solution=code("""
            SELECT k.nazev, m.kov
            FROM kusy AS k
            JOIN kovy AS m ON m.id = k.kov_id;
        """),
        tests=[show_rows({"kusy": table("nazev kov_id", ["hřeb", 1], ["helma", 2]), "kovy": table("id kov", [1, "železo"], [2, "bronz"])},
                         [["hřeb", "železo"], ["helma", "bronz"]]),
               show_rows({"kusy": table("nazev kov_id", ["kotlík", 2], ["mísa", 2]), "kovy": table("id kov", [1, "železo"], [2, "měď"])},
                         [["kotlík", "měď"], ["mísa", "měď"]]),
               hide_rows({"kusy": table("nazev kov_id", ["cosi", 9], ["meč", 1]), "kovy": table("id kov", [1, "ocel"])}, [["meč", "ocel"]], "neznámý kov")],
        hints=[("Za JOIN stojí druhá tabulka a za ní podmínka spojení.", "After JOIN comes the second table and after it the join condition."),
               ("Podmínku uvádí krátké slovo o dvou písmenech.", "The condition is introduced by a short two-letter word.")])

    s.fix("r6_q04", "warden", ("Oprav: nehlídané mosty", "Fix: unguarded bridges"),
        ("Vesna hledá mosty, které nikdo nehlídá, tedy ve sloupci strazce v tabulce mosty chybí hodnota. Dotaz ale nevypíše nic, ani když takové mosty jsou. Oprav ho.",
         "Vesna looks for bridges nobody guards, meaning the column strazce in the table mosty has no value. But the query prints nothing even when there are such bridges. Fix it."),
        starter=code("""
            SELECT nazev
            FROM mosty
            WHERE strazce = NULL;
        """),
        solution=code("""
            SELECT nazev
            FROM mosty
            WHERE strazce IS NULL;
        """),
        tests=[show_rows({"mosty": table("nazev strazce", ["Kostěný", None], ["Dlouhý", "Jan"], ["Černý", None])}, [["Kostěný"], ["Černý"]]),
               show_rows({"mosty": table("nazev strazce", ["Nízký", None])}, [["Nízký"]]),
               hide_rows({"mosty": table("nazev strazce", ["Vysoký", "Ota"], ["Prázdný", ""])}, [], "prázdný text není NULL")],
        hints=[("Kolik vyjde porovnání, ve kterém je NULL na jedné straně?", "What is the result of a comparison with NULL on one side?"),
               ("Na chybějící hodnotu se ptá zvláštní zápis, ne rovnítko.", "A missing value is asked about with a special phrase, not the equals sign.")])

    s.write("r6_q05", "lamplighter", ("Kdo nese kterou lampu", "Who carries which lamp"),
        ("Lampář má všechny lampy v tabulce lampy (cislo, nosic) a nosiče v tabulce nosici (id, jmeno). Chce seznam všech lamp a u každé jméno nosiče. Lampa bez nosiče, nebo s číslem, které v tabulce nosičů není, má dostat slovo nikdo.",
         "The lamplighter keeps every lamp in the table lampy (cislo, nosic) and the carriers in the table nosici (id, jmeno). He wants a list of all lamps with the carrier's name for each. A lamp without a carrier, or with a number that is not in the carrier table, gets the word nikdo (nobody)."),
        starter=code("""
            SELECT l.cislo, n.jmeno
            FROM lampy AS l
            JOIN nosici AS n ON n.id = l.nosic;
        """),
        solution=code("""
            SELECT l.cislo, COALESCE(n.jmeno, 'nikdo')
            FROM lampy AS l
            LEFT JOIN nosici AS n ON n.id = l.nosic;
        """),
        tests=[show_rows({"lampy": table("cislo nosic", [1, 1], [2, None], [3, 2]), "nosici": table("id jmeno", [1, "Míra"], [2, "Eda"])},
                         [[1, "Míra"], [2, "nikdo"], [3, "Eda"]]),
               show_rows({"lampy": table("cislo nosic", [7, 5]), "nosici": table("id jmeno", [5, "Bea"])}, [[7, "Bea"]]),
               hide_rows({"lampy": table("cislo nosic", [8, 99], [9, None]), "nosici": table("id jmeno", [1, "Ota"])}, [[8, "nikdo"], [9, "nikdo"]], "nikdo u žádné")],
        hints=[("Obyčejný JOIN lampu bez nosiče zahodí. Potřebuješ spojení, které ji nechá.", "A plain JOIN throws away a lamp without a carrier. You need a join that keeps it."),
               ("Chybějící jméno po LEFT JOIN je NULL a ten umí COALESCE nahradit.", "A missing name after LEFT JOIN is NULL and COALESCE can replace it.")])

    s.predict("r6_q06", "forger", ("Předpověz: kdo má kladivo", "Predict: who has a hammer"),
        ("Kovářka spojila dílny s nářadím. Dílna bez nářadí zůstane v LEFT JOIN jedním řádkem s hodnotami NULL. Co skript vypíše?",
         "The smith joined workshops with tools. A workshop without tools stays in a LEFT JOIN as one row with NULL values. What does the script print?"),
        code("""
            SELECT d.nazev, n.vec
            FROM dilny AS d
            LEFT JOIN naradi AS n ON n.dilna = d.id
            ORDER BY d.id, n.vec;
            SELECT COUNT(*), COUNT(n.vec)
            FROM dilny AS d
            LEFT JOIN naradi AS n ON n.dilna = d.id;
        """), "horní|kladivo\nhorní|kleště\nspodní|NULL\n3|2",
        tables={"dilny": table("id nazev", [1, "horní"], [2, "spodní"]), "naradi": table("dilna vec", [1, "kleště"], [1, "kladivo"])},
        hints=[("Nejdřív si napiš spojenou tabulku: kolik řádků má dílna se dvěma kusy a kolik prázdná?", "First write out the joined table: how many rows does a workshop with two tools have and how many an empty one?"),
               ("COUNT s názvem sloupce NULL nepočítá, COUNT(*) ano.", "COUNT with a column name does not count NULL, COUNT(*) does.")])

    s.fix("r6_q07", "cartographer", ("Oprav: nenavštívené osady", "Fix: unvisited hamlets"),
        ("Kartograf počítá, kolikrát byl v každé osadě. Tabulka osady má sloupce id a nazev, tabulka cesty sloupce den a osada (číslo osady). U osady, kde nikdy nebyl, mu ale dotaz hlásí 1 místo 0. Oprav ho.",
         "The cartographer counts how often he visited each hamlet. The table osady has the columns id and nazev, the table cesty has den (day) and osada (hamlet number). For a hamlet he never visited the query reports 1 instead of 0. Fix it."),
        starter=code("""
            SELECT o.nazev, COUNT(*)
            FROM osady AS o
            LEFT JOIN cesty AS c ON c.osada = o.id
            GROUP BY o.id;
        """),
        solution=code("""
            SELECT o.nazev, COUNT(c.osada)
            FROM osady AS o
            LEFT JOIN cesty AS c ON c.osada = o.id
            GROUP BY o.id;
        """),
        tests=[show_rows({"osady": table("id nazev", [1, "Lom"], [2, "Brod"]), "cesty": table("den osada", [1, 1], [5, 1])}, [["Lom", 2], ["Brod", 0]]),
               show_rows({"osady": table("id nazev", [3, "Háj"]), "cesty": table("den osada", [2, 3])}, [["Háj", 1]]),
               hide_rows({"osady": table("id nazev", [1, "Skála"], [2, "Důl"]), "cesty": table("den osada")}, [["Skála", 0], ["Důl", 0]], "ještě nikde nebyl")],
        hints=[("Kolik řádků má po LEFT JOIN osada bez jediné cesty?", "How many rows does a hamlet with no trip have after the LEFT JOIN?"),
               ("COUNT(*) počítá řádky, COUNT(sloupec) jen ty, kde je v něm hodnota.", "COUNT(*) counts rows, COUNT(column) only those where it holds a value.")])

    s.write("r6_q08", "collector", ("Truhly bez klíče", "Chests without a key"),
        ("Sběratel má truhly v tabulce truhly (id, popis) a klíče v tabulce klice (truhla), kde je číslo truhly, kterou klíč otvírá. Vypiš popis každé truhly, ke které klíč nemá.",
         "The collector has chests in the table truhly (id, popis) and keys in the table klice (truhla), holding the number of the chest a key opens. Print the description of every chest he has no key for."),
        starter=code("""
            SELECT t.popis
            FROM truhly AS t
            JOIN klice AS k ON k.truhla = t.id;
        """),
        solution=code("""
            SELECT t.popis
            FROM truhly AS t
            LEFT JOIN klice AS k ON k.truhla = t.id
            WHERE k.truhla IS NULL;
        """),
        tests=[show_rows({"truhly": table("id popis", [1, "dubová"], [2, "okovaná"], [3, "malá"]), "klice": table("truhla", [2])}, [["dubová"], ["malá"]]),
               show_rows({"truhly": table("id popis", [4, "rezavá"]), "klice": table("truhla", [9])}, [["rezavá"]]),
               hide_rows({"truhly": table("id popis", [1, "a"], [2, "b"]), "klice": table("truhla", [1], [1], [2])}, [], "všechny mají klíč"),
               hide_rows({"truhly": table("id popis", [1, "prázdná"]), "klice": table("truhla")}, [["prázdná"]], "žádné klíče")],
        hints=[("Nejdřív spoj truhly s klíči tak, aby žádná truhla nezmizela.", "First join chests with keys so that no chest disappears."),
               ("Truhla bez klíče má ve sloupcích z druhé tabulky NULL.", "A chest without a key has NULL in the columns of the other table.")])

    s.modify("r6_q09", "warden", ("Uprav: hlášení i o nepřidělených", "Modify: report the unassigned too"),
        ("Dotaz vypisuje poutníky a tábor, kde spí. Kdo tábor nemá, z výpisu vypadne. Vesna chce vidět všechny a tam, kde tábor chybí, slovo venku. Uprav dotaz nad tabulkami poutnici (jmeno, tabor) a tabory (id, misto).",
         "The query lists pilgrims and the camp where they sleep. Anyone without a camp drops out. Vesna wants to see everybody, with the word venku (outside) in place of a missing camp. Change the query on the tables poutnici (jmeno, tabor) and tabory (id, misto)."),
        starter=code("""
            SELECT p.jmeno, t.misto
            FROM poutnici AS p
            JOIN tabory AS t ON t.id = p.tabor;
        """),
        solution=code("""
            SELECT p.jmeno, COALESCE(t.misto, 'venku')
            FROM poutnici AS p
            LEFT JOIN tabory AS t ON t.id = p.tabor;
        """),
        tests=[show_rows({"poutnici": table("jmeno tabor", ["Lev", 1], ["Nika", None]), "tabory": table("id misto", [1, "u lana"])},
                         [["Lev", "u lana"], ["Nika", "venku"]]),
               show_rows({"poutnici": table("jmeno tabor", ["Ota", 2], ["Zuza", 2]), "tabory": table("id misto", [2, "pod skalou"])},
                         [["Ota", "pod skalou"], ["Zuza", "pod skalou"]]),
               hide_rows({"poutnici": table("jmeno tabor", ["Ferko", 8]), "tabory": table("id misto", [1, "u brány"])}, [["Ferko", "venku"]], "tábor neexistuje")],
        hints=[("Dvě věci se mění: kdo přežije spojení a co se vypíše místo prázdna.", "Two things change: who survives the join and what is printed instead of nothing."),
               ("LEFT JOIN nechá celou levou tabulku.", "LEFT JOIN keeps the whole left table.")])

    s.write("r6_q10", "lamplighter", ("Dvojice na stejné ulici", "Pairs on the same street"),
        ("Lampy stojící ve stejné ulici se rozsvěcují v páru. Tabulka lampy má sloupce cislo a ulice. Vypiš všechny dvojice čísel lamp ze stejné ulice, menší číslo první a každou dvojici jen jednou. Tabulku lze spojit samu se sebou, stačí jí dát dvě zkratky, třeba FROM lampy AS a JOIN lampy AS b.",
         "Lamps on the same street are lit in pairs. The table lampy has the columns cislo (number) and ulice (street). Print all pairs of lamp numbers from the same street, the smaller number first and every pair only once. A table can be joined with itself, just give it two nicknames, such as FROM lampy AS a JOIN lampy AS b."),
        starter=code("""
            SELECT a.cislo, b.cislo
            FROM lampy AS a
            JOIN lampy AS b ON a.ulice = b.ulice;
        """),
        solution=code("""
            SELECT a.cislo, b.cislo
            FROM lampy AS a
            JOIN lampy AS b ON a.ulice = b.ulice AND a.cislo < b.cislo;
        """),
        tests=[show_rows({"lampy": table("cislo ulice", [1, "Mlýnská"], [2, "Hradní"], [3, "Mlýnská"], [4, "Mlýnská"])}, [[1, 3], [1, 4], [3, 4]]),
               show_rows({"lampy": table("cislo ulice", [7, "Zadní"], [5, "Zadní"])}, [[5, 7]]),
               hide_rows({"lampy": table("cislo ulice", [1, "A"], [2, "B"], [3, "C"])}, [], "každá jinde")],
        hints=[("Spusť šablonu v hlavě: které dvojice tam jsou navíc?", "Run the template in your head: which pairs are extra?"),
               ("Lampa se nesmí spárovat sama se sebou a pár 1,3 je stejný jako 3,1.", "A lamp must not pair with itself and the pair 1,3 is the same as 3,1.")])

    s.parsons("r6_q11", "cartographer", ("Seřaď: kdo kreslil kterou mapu", "Put in order: who drew which map"),
        ("Kartograf má tabulky mapy (nazev, autor), autori (id, jmeno) a oblasti (mapa, oblast), kde mapa je název mapy. Chce název mapy, jméno autora a oblast. Seřaď řádky spojení tří tabulek, dva nepatří nikam.",
         "The cartographer has maps mapy (nazev, autor), authors autori (id, jmeno) and areas oblasti (mapa, oblast), where mapa is the map's name. He wants the map name, the author's name and the area. Put the lines of the three-table join in order, two do not belong."),
        lines=["SELECT m.nazev, a.jmeno, o.oblast", "FROM mapy AS m", "JOIN autori AS a ON a.id = m.autor", "JOIN oblasti AS o ON o.mapa = m.nazev;"],
        distractors=["JOIN autori AS a ON a.id = m.nazev", "JOIN oblasti AS o;"],
        tests=[show_rows({"mapy": table("nazev autor", ["Propast", 1], ["Hory", 2]), "autori": table("id jmeno", [1, "Ilja"], [2, "Sára"]),
                          "oblasti": table("mapa oblast", ["Propast", "jih"], ["Hory", "sever"])}, [["Propast", "Ilja", "jih"], ["Hory", "Sára", "sever"]]),
               show_rows({"mapy": table("nazev autor", ["Les", 3]), "autori": table("id jmeno", [3, "Ota"]), "oblasti": table("mapa oblast", ["Les", "západ"])},
                         [["Les", "Ota", "západ"]]),
               hide_rows({"mapy": table("nazev autor", ["A", 1]), "autori": table("id jmeno", [1, "X"], [2, "Y"]),
                          "oblasti": table("mapa oblast", ["B", "jinde"], ["A", "tady"])}, [["A", "X", "tady"]], "cizí oblast")],
        hints=[("Každé spojení má svou podmínku za ON.", "Every join has its own condition after ON."),
               ("Číslo autora se porovnává s číslem, název mapy s názvem.", "The author number is compared with a number, the map name with a name.")])

    s.hack("r6_q12", "forger", ("Cvičný hack: propad", "Practice hack: the drop"),
        ("Kovářka ti pod nohama otevře propad. Kouzlo si založí tabulky lana a uzly (CREATE TABLE, INSERT), dotazem v závorce si spojením lan a uzlů najde sílu a druhým spočítá, jestli zasáhne. Uprav řádky s [EDIT], aby ti propad neublížil.",
         "The smith opens a drop under your feet. The spell creates the tables lana (ropes) and uzly (knots) with CREATE TABLE and INSERT, a query in parentheses finds its force by joining ropes and knots and another one counts whether it hits. Change the lines marked [EDIT] so the drop does not hurt you."),
        "propad",
        code("""
            CREATE TABLE lana (id, sila);
            CREATE TABLE uzly (lano, kdo);
            INSERT INTO lana VALUES (1, 12), (2, 0);
            INSERT INTO uzly VALUES (1, 'player'), (2, 'guardian');
            UPDATE spell SET element = 'earth';
            UPDATE spell SET damage = (SELECT l.sila FROM uzly AS u JOIN lana AS l ON l.id = u.lano WHERE u.kdo = 'player');  -- [EDIT]
            UPDATE spell SET hit = (SELECT COUNT(*) FROM lana WHERE sila IS NOT NULL);                                        -- [EDIT]
        """),
        code("""
            CREATE TABLE lana (id, sila);
            CREATE TABLE uzly (lano, kdo);
            INSERT INTO lana VALUES (1, 12), (2, 0);
            INSERT INTO uzly VALUES (1, 'player'), (2, 'guardian');
            UPDATE spell SET element = 'earth';
            UPDATE spell SET damage = (SELECT l.sila FROM uzly AS u JOIN lana AS l ON l.id = u.lano WHERE u.kdo = 'player');  -- [EDIT]
            UPDATE spell SET hit = (SELECT COUNT(*) FROM lana WHERE sila IS NULL);                                        -- [EDIT]
        """),
        hints=[("Sleduj, které lano se spojí s kterým uzlem. Jedno lano má sílu a druhé žádnou.", "Follow which rope is joined with which knot. One rope has strength and the other has none."),
               ("Kouzlo se netrefí, když dotaz za hit nenajde jediný řádek.", "The spell misses when the query for hit finds not a single row.")])

    # ---- malé úlohy polních úkolů

    s.field(6, ("Tabulka veci: vypiš sloupec nazev u věcí, které nemají zapsanou cenu.", "Table veci: print nazev of the things with no price recorded."),
        starter="SELECT nazev\nFROM veci\nWHERE cena = NULL;\n", solution="SELECT nazev\nFROM veci\nWHERE cena IS NULL;\n",
        tests=[show_rows({"veci": table("nazev cena", ["lano", None], ["hák", 3])}, [["lano"]]),
               show_rows({"veci": table("nazev cena", ["klín", None], ["skoba", None])}, [["klín"], ["skoba"]]),
               hide_rows({"veci": table("nazev cena", ["nit", 0])}, [])])
    s.field(6, ("Tabulka dluhy: vypiš sloupec castka a tam, kde hodnota chybí, vypiš 0.", "Table dluhy: print castka, and 0 where it is missing."),
        starter="SELECT castka\nFROM dluhy;\n", solution="SELECT COALESCE(castka, 0)\nFROM dluhy;\n",
        tests=[show_rows({"dluhy": table("castka", [5], [None])}, [[5], [0]]), show_rows({"dluhy": table("castka", [None])}, [[0]]),
               hide_rows({"dluhy": table("castka", [-2], [8])}, [[-2], [8]])])
    s.field(6, ("Tabulky koule (barva_id) a barvy (id, barva): vypiš barvu každé koule.", "Tables koule (barva_id) and barvy (id, barva): print the colour of every ball."),
        starter="SELECT b.barva\nFROM koule AS k\nJOIN barvy AS b;\n", solution="SELECT b.barva\nFROM koule AS k\nJOIN barvy AS b ON b.id = k.barva_id;\n",
        tests=[show_rows({"koule": table("barva_id", [2], [1]), "barvy": table("id barva", [1, "rudá"], [2, "bílá"])}, [["bílá"], ["rudá"]]),
               show_rows({"koule": table("barva_id", [3]), "barvy": table("id barva", [3, "modrá"], [4, "černá"])}, [["modrá"]]),
               hide_rows({"koule": table("barva_id"), "barvy": table("id barva", [1, "rudá"])}, [])])
    s.field(6, ("Tabulky domy (cislo) a pochodne (dum): vypiš sloupec cislo u všech domů, i těch bez pochodně, a počet jejich pochodní.", "Tables domy (cislo) and pochodne (dum): print cislo of every house, even without a torch, and its number of torches."),
        starter="SELECT d.cislo, COUNT(p.dum)\nFROM domy AS d\nJOIN pochodne AS p ON p.dum = d.cislo\nGROUP BY d.cislo;\n",
        solution="SELECT d.cislo, COUNT(p.dum)\nFROM domy AS d\nLEFT JOIN pochodne AS p ON p.dum = d.cislo\nGROUP BY d.cislo;\n",
        tests=[show_rows({"domy": table("cislo", [1], [2]), "pochodne": table("dum", [1], [1])}, [[1, 2], [2, 0]]),
               show_rows({"domy": table("cislo", [5]), "pochodne": table("dum", [5])}, [[5, 1]]),
               hide_rows({"domy": table("cislo", [3]), "pochodne": table("dum")}, [[3, 0]])])
    s.field(6, ("Tabulka kruhy (id, spojeny): vypiš id kruhů, které mají nějaké spojení (spojeny není prázdné).", "Table kruhy (id, spojeny): print id of the rings that have a connection (spojeny is not empty)."),
        starter="SELECT id\nFROM kruhy\nWHERE spojeny IS NULL;\n", solution="SELECT id\nFROM kruhy\nWHERE spojeny IS NOT NULL;\n",
        tests=[show_rows({"kruhy": table("id spojeny", [1, 2], [2, None])}, [[1]]),
               show_rows({"kruhy": table("id spojeny", [3, 1], [4, 3])}, [[3], [4]]), hide_rows({"kruhy": table("id spojeny", [5, None])}, [])])

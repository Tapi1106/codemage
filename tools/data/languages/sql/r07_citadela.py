"""SQL, oblast 7: Citadela tříd. CREATE TABLE, PRIMARY KEY, NOT NULL, UNIQUE, DEFAULT, CHECK."""
from kit import code, hide_rows, show_rows, table


def fill(s):
    s.demo("r7_d1", "castellan", ("Ukázka: tabulka s pravidly", "Demo: a table with rules"),
        ("Spusť skript. Ilsa ukazuje, že tabulka si sama hlídá, co do ní smí. OR IGNORE zahodí řádek, který by pravidlo porušil, a skript běží dál.",
         "Run the script. Ilsa shows that a table guards by itself what may go into it. OR IGNORE throws away a row that would break a rule and the script carries on."),
        code("""
            CREATE TABLE rytiri (
                cislo INTEGER PRIMARY KEY,              -- každé číslo jen jednou
                jmeno TEXT NOT NULL,                    -- jméno nesmí chybět
                erb TEXT UNIQUE,                        -- dva stejné erby nejsou
                kone INTEGER DEFAULT 1,                 -- bez udání jeden kůň
                zbroj INTEGER CHECK (zbroj >= 0)        -- zbroj není záporná
            );
            INSERT INTO rytiri (cislo, jmeno, erb, zbroj) VALUES (1, 'Radim', 'lev', 5);
            INSERT OR IGNORE INTO rytiri (cislo, jmeno, erb, zbroj) VALUES (2, 'Oldřich', 'lev', 3);
            INSERT OR IGNORE INTO rytiri (cislo, jmeno, erb, zbroj) VALUES (3, NULL, 'jelen', 3);
            INSERT INTO rytiri (cislo, jmeno, erb, zbroj, kone) VALUES (4, 'Hynek', 'sova', 0, 2);
            SELECT cislo, jmeno, erb, kone FROM rytiri;
        """))

    s.predict("r7_q01", "herald", ("Předpověz: co kdo zapsal", "Predict: who wrote what"),
        ("Hlasatel zapisuje pozvané hosty. Sloupec s DEFAULT dostane náhradní hodnotu, jen když ho INSERT vůbec nezmíní. Zapsané NULL zůstane NULL. Co skript vypíše?",
         "The herald notes the invited guests. A column with DEFAULT gets its stand-in value only when the INSERT does not mention it at all. A written NULL stays NULL. What does the script print?"),
        code("""
            CREATE TABLE hoste (jmeno TEXT, mist INTEGER DEFAULT 1, stul TEXT DEFAULT 'dolní');
            INSERT INTO hoste (jmeno) VALUES ('Bruno');
            INSERT INTO hoste (jmeno, mist) VALUES ('Ida', 3);
            INSERT INTO hoste (jmeno, stul) VALUES ('Vilém', NULL);
            SELECT jmeno, mist, stul FROM hoste ORDER BY jmeno;
        """), "Bruno|1|dolní\nIda|3|dolní\nVilém|1|NULL",
        hints=[("U každého řádku si vypiš, které sloupce INSERT jmenoval.", "For each row write down which columns the INSERT named."),
               ("Náhradní hodnota se použije jen pro vynechaný sloupec, ne pro napsané NULL.", "The stand-in value applies only to an omitted column, not to a written NULL.")])

    s.write("r7_q02", "scholar", ("Katalog rukopisů", "Catalogue of manuscripts"),
        ("Učenec přesypává staré zápisy z tabulky zapisy (cislo, nazev, rok) do nové tabulky katalog. Stejné číslo se v zápisech občas opakuje a platí jen nejstarší zápis, proto je připravený INSERT vkládá podle roku. Vytvoř tabulku katalog se sloupci cislo a nazev tak, aby si to tabulka pohlídala sama. Řádky, které poruší pravidlo tabulky, INSERT zahodí. PRIMARY KEY za sloupcem znamená, že se hodnota nesmí opakovat.",
         "The scholar pours old records from the table zapisy (cislo, nazev, rok) into a new table katalog. The same number sometimes repeats in the records and only the oldest record counts, so the prepared INSERT adds them by year. Create the table katalog with the columns cislo and nazev so that the table itself enforces this. The INSERT throws away rows that break a rule of the table. PRIMARY KEY after a column means the value must not repeat."),
        starter=code("""
            CREATE TABLE katalog (cislo INTEGER, nazev TEXT);
            INSERT OR IGNORE INTO katalog SELECT cislo, nazev FROM zapisy ORDER BY rok;
        """),
        solution=code("""
            CREATE TABLE katalog (cislo INTEGER PRIMARY KEY, nazev TEXT);
            INSERT OR IGNORE INTO katalog SELECT cislo, nazev FROM zapisy ORDER BY rok;
        """),
        tests=[show_rows({"zapisy": table("cislo nazev rok", [1, "Kopie run", 1310], [2, "Hvězdy", 1290], [1, "Runy", 1250])}, [[1, "Runy"], [2, "Hvězdy"]], check="SELECT cislo, nazev FROM katalog"),
               show_rows({"zapisy": table("cislo nazev rok", [7, "Kroniky", 900])}, [[7, "Kroniky"]], check="SELECT cislo, nazev FROM katalog"),
               hide_rows({"zapisy": table("cislo nazev rok", [3, "c", 30], [3, "a", 10], [3, "b", 20], [4, "a", 5])}, [[3, "a"], [4, "a"]], "opakování", check="SELECT cislo, nazev FROM katalog")],
        hints=[("Změní se jen řádek, který tabulku zakládá.", "Only the line that creates the table changes."),
               ("Pravidlo se píše hned za typ sloupce, který se nesmí opakovat.", "The rule is written right after the type of the column that must not repeat.")])

    s.fix("r7_q03", "armorer", ("Oprav: jen jeden klíč na zbrojnici", "Fix: only one key per armoury"),
        ("Zbrojíř vede klíče: ke každé místnosti jich může být víc, ale každý má vlastní číslo, které se nesmí opakovat. Z tabulky prijem (mistnost, cislo) se klíče přesypávají do tabulky klice podle abecedy místností, takže ze dvou klíčů se stejným číslem zůstane ten z dřívější místnosti. Tabulka ale pustí jen jeden klíč na místnost. Oprav pravidlo.",
         "The armourer keeps track of keys: a room may have several, but each has its own number that must not repeat. The keys are poured from the table prijem (mistnost, cislo) into the table klice in the alphabetical order of the rooms, so of two keys with the same number the one from the earlier room stays. But the table lets in only one key per room. Fix the rule."),
        starter=code("""
            CREATE TABLE klice (mistnost TEXT UNIQUE, cislo INTEGER);
            INSERT OR IGNORE INTO klice SELECT mistnost, cislo FROM prijem ORDER BY mistnost;
        """),
        solution=code("""
            CREATE TABLE klice (mistnost TEXT, cislo INTEGER UNIQUE);
            INSERT OR IGNORE INTO klice SELECT mistnost, cislo FROM prijem ORDER BY mistnost;
        """),
        tests=[show_rows({"prijem": table("mistnost cislo", ["věž", 1], ["věž", 2], ["sklep", 3])}, [["věž", 1], ["věž", 2], ["sklep", 3]], check="SELECT mistnost, cislo FROM klice"),
               show_rows({"prijem": table("mistnost cislo", ["brána", 5], ["stáj", 5])}, [["brána", 5]], check="SELECT mistnost, cislo FROM klice"),
               hide_rows({"prijem": table("mistnost cislo", ["věž", 8], ["věž", 8], ["věž", 9])}, [["věž", 8], ["věž", 9]], "stejný klíč dvakrát", check="SELECT mistnost, cislo FROM klice")],
        hints=[("Podle zadání se smí opakovat jeden sloupec a druhý ne. Na kterém pravidlo teď stojí?", "According to the task one column may repeat and the other may not. Which one holds the rule now?"),
               ("UNIQUE patří za ten sloupec, jehož hodnoty musí být každá jiná.", "UNIQUE belongs after the column whose values must all differ.")])

    s.blanks("r7_q04", "squire", ("Doplň: čistá zbroj", "Fill in: clean armour"),
        ("Panoš vede tabulku zbroje. Když u kusu neuvede stav, má platit špinavá. Číslo kusu se nesmí opakovat, a když přijdou dva kusy se stejným číslem, zapíše se ten, který je v abecedě dřív. Data se berou z tabulky prijem (cislo, kus). Doplň obě slova.",
         "The squire keeps a table of armour. When no state is given for a piece, it should be špinavá (dirty). The piece number must not repeat, and when two pieces arrive with the same number, the one earlier in the alphabet is recorded. Data come from the table prijem (cislo, kus). Fill in both words."),
        starter=code("""
            CREATE TABLE zbroj (
                cislo INTEGER ____ KEY,
                kus TEXT,
                stav TEXT ____ 'špinavá'
            );
            INSERT OR IGNORE INTO zbroj (cislo, kus) SELECT cislo, kus FROM prijem ORDER BY kus;
        """),
        solution=code("""
            CREATE TABLE zbroj (
                cislo INTEGER PRIMARY KEY,
                kus TEXT,
                stav TEXT DEFAULT 'špinavá'
            );
            INSERT OR IGNORE INTO zbroj (cislo, kus) SELECT cislo, kus FROM prijem ORDER BY kus;
        """),
        tests=[show_rows({"prijem": table("cislo kus", [1, "helma"], [2, "rukavice"])}, [[1, "helma", "špinavá"], [2, "rukavice", "špinavá"]], check="SELECT cislo, kus, stav FROM zbroj"),
               show_rows({"prijem": table("cislo kus", [4, "štít"], [4, "kopí"])}, [[4, "kopí", "špinavá"]], check="SELECT cislo, kus, stav FROM zbroj"),
               hide_rows({"prijem": table("cislo kus")}, [], "nic nepřišlo", check="SELECT cislo, kus, stav FROM zbroj")],
        hints=[("První mezera dělá ze sloupce klíč, druhá dává náhradní hodnotu.", "The first gap makes the column a key, the second gives a stand-in value."),
               ("Náhradní hodnota se v angličtině řekne default.", "The stand-in value is called default.")])

    s.predict("r7_q05", "herald", ("Předpověz: kdo dostane číslo", "Predict: who gets which number"),
        ("Sloupec INTEGER PRIMARY KEY si číslo přidělí sám, když ho nezadáš: vezme o jedno víc, než je největší číslo, které v tabulce právě je. Co skript vypíše?",
         "An INTEGER PRIMARY KEY column assigns a number by itself when you give none: one more than the largest number currently in the table. What does the script print?"),
        code("""
            CREATE TABLE turnaj (cislo INTEGER PRIMARY KEY, jmeno TEXT UNIQUE);
            INSERT INTO turnaj (jmeno) VALUES ('Kamil'), ('Mira');
            INSERT OR IGNORE INTO turnaj (jmeno) VALUES ('Kamil');
            INSERT INTO turnaj VALUES (10, 'Alena');
            INSERT INTO turnaj (jmeno) VALUES ('Tom');
            SELECT cislo, jmeno FROM turnaj ORDER BY cislo;
        """), "1|Kamil\n2|Mira\n10|Alena\n11|Tom",
        hints=[("Druhý Kamil se do tabulky nedostane.", "The second Kamil does not get into the table."),
               ("Nové číslo navazuje na největší, ne na počet řádků.", "The new number follows the largest one, not the row count.")])

    s.write("r7_q06", "castellan", ("Rozpis služeb", "The duty roster"),
        ("Ilsa přebírá rozpis z tabulky navrhy (jmeno, hodiny). Do nové tabulky sluzby se smí dostat jen řádek se jménem a se 1 až 12 hodinami. Napiš CREATE TABLE sluzby (jmeno TEXT, hodiny INTEGER) a doplň pravidla. Řádky, které je poruší, připravený INSERT zahodí. Podmínku pravidla píšeš do CHECK (podmínka).",
         "Ilsa takes over a roster from the table navrhy (jmeno, hodiny). Into the new table sluzby only a row with a name and 1 to 12 hours may go. Write CREATE TABLE sluzby (jmeno TEXT, hodiny INTEGER) and add the rules. Rows that break them are thrown away by the prepared INSERT. You write a rule's condition inside CHECK (condition)."),
        starter=code("""
            CREATE TABLE sluzby (jmeno TEXT, hodiny INTEGER);
            INSERT OR IGNORE INTO sluzby SELECT jmeno, hodiny FROM navrhy;
        """),
        solution=code("""
            CREATE TABLE sluzby (
                jmeno TEXT NOT NULL,
                hodiny INTEGER NOT NULL CHECK (hodiny BETWEEN 1 AND 12)
            );
            INSERT OR IGNORE INTO sluzby SELECT jmeno, hodiny FROM navrhy;
        """),
        tests=[show_rows({"navrhy": table("jmeno hodiny", ["Arne", 8], [None, 4], ["Bert", 20])}, [["Arne", 8]], check="SELECT jmeno, hodiny FROM sluzby"),
               show_rows({"navrhy": table("jmeno hodiny", ["Dora", 1], ["Emil", 12], ["Filip", 0])}, [["Dora", 1], ["Emil", 12]], check="SELECT jmeno, hodiny FROM sluzby"),
               hide_rows({"navrhy": table("jmeno hodiny", ["Gita", 13], ["Hana", -1], ["Iva", None])}, [], "všechno mimo", check="SELECT jmeno, hodiny FROM sluzby")],
        hints=[("Pravidla jsou tři: jméno, hodiny vyplněné a hodiny v rozsahu.", "There are three rules: a name, hours filled in and hours within range."),
               ("CHECK sám prázdnou hodnotu pustí, na tu je NOT NULL.", "CHECK by itself lets an empty value through, NOT NULL handles that.")])

    s.predict("r7_q07", "squire", ("Předpověz: co CHECK přehlédne", "Predict: what CHECK overlooks"),
        ("Panoš zkouší pravidlo na sílu koně. CHECK zahodí řádek jen tehdy, když podmínka vyjde nepravdivě. Když vyjde NULL, pustí ho. Co skript vypíše?",
         "The squire tries a rule on horse strength. CHECK rejects a row only when the condition comes out false. If it comes out NULL, the row gets through. What does the script print?"),
        code("""
            CREATE TABLE kone (jmeno TEXT, sila INTEGER CHECK (sila > 10));
            INSERT OR IGNORE INTO kone VALUES ('Blesk', 25), ('Kulhan', 10), ('Nový', NULL), ('Vrbka', 11);
            SELECT jmeno, sila FROM kone ORDER BY jmeno;
            SELECT COUNT(*), COUNT(sila) FROM kone;
        """), "Blesk|25\nNový|NULL\nVrbka|11\n3|2",
        hints=[("Projdi řádky po jednom a u každého vyhodnoť sila > 10.", "Go through the rows one by one and evaluate sila > 10 for each."),
               ("Porovnání s NULL nevyjde nepravdivě, vyjde nevím.", "A comparison with NULL does not come out false, it comes out unknown.")])

    s.fix("r7_q08", "scholar", ("Oprav: vyhaslá lucerna", "Fix: the empty lantern"),
        ("Učenec eviduje lucerny a jejich olej. Olej smí být nula, lucerna prostě nesvítí, jen nesmí být záporný. Jeho tabulka ale prázdné lucerny zahazuje. Oprav pravidlo. Řádky se berou z tabulky mereni (lucerna, olej).",
         "The scholar records lanterns and their oil. The oil may be zero, the lantern just does not burn, it only must not be negative. But his table throws empty lanterns away. Fix the rule. Rows come from the table mereni (lucerna, olej)."),
        starter=code("""
            CREATE TABLE lucerny (lucerna TEXT, olej INTEGER CHECK (olej > 0));
            INSERT OR IGNORE INTO lucerny SELECT lucerna, olej FROM mereni;
        """),
        solution=code("""
            CREATE TABLE lucerny (lucerna TEXT, olej INTEGER CHECK (olej >= 0));
            INSERT OR IGNORE INTO lucerny SELECT lucerna, olej FROM mereni;
        """),
        tests=[show_rows({"mereni": table("lucerna olej", ["sever", 5], ["jih", 0], ["střed", -2])}, [["sever", 5], ["jih", 0]], check="SELECT lucerna, olej FROM lucerny"),
               show_rows({"mereni": table("lucerna olej", ["věž", 0])}, [["věž", 0]], check="SELECT lucerna, olej FROM lucerny"),
               hide_rows({"mereni": table("lucerna olej", ["a", -1], ["b", 1])}, [["b", 1]], "záporná", check="SELECT lucerna, olej FROM lucerny")],
        hints=[("Která hodnota má projít a teď neprojde?", "Which value should get through and does not now?"),
               ("Hranice patří mezi povolené hodnoty.", "The boundary belongs among the allowed values.")])

    s.write("r7_q09", "armorer", ("Jeden druh na rytíře", "One kind per knight"),
        ("Rytíři si ve zbrojnici berou zbraně. Stejný rytíř nesmí mít dvakrát stejný druh, jinak si jich může vzít, kolik chce. Vytvoř tabulku vypujcky se sloupci rytir a zbran a přesyp ji z tabulky zadosti. Pravidlo pro dvojici sloupců se píše za sloupce jako UNIQUE (první, druhý).",
         "Knights take weapons from the armoury. The same knight must not hold the same kind twice, otherwise they may take as many as they like. Create the table vypujcky with the columns rytir and zbran and fill it from the table zadosti. A rule on a pair of columns is written after the columns as UNIQUE (first, second)."),
        starter=code("""
            CREATE TABLE vypujcky (rytir TEXT, zbran TEXT);
            INSERT OR IGNORE INTO vypujcky SELECT rytir, zbran FROM zadosti;
        """),
        solution=code("""
            CREATE TABLE vypujcky (rytir TEXT, zbran TEXT, UNIQUE (rytir, zbran));
            INSERT OR IGNORE INTO vypujcky SELECT rytir, zbran FROM zadosti;
        """),
        tests=[show_rows({"zadosti": table("rytir zbran", ["Radim", "meč"], ["Radim", "luk"], ["Radim", "meč"], ["Ula", "meč"])},
                         [["Radim", "meč"], ["Radim", "luk"], ["Ula", "meč"]], check="SELECT rytir, zbran FROM vypujcky"),
               show_rows({"zadosti": table("rytir zbran", ["Ota", "sekera"], ["Ota", "sekera"])}, [["Ota", "sekera"]], check="SELECT rytir, zbran FROM vypujcky"),
               hide_rows({"zadosti": table("rytir zbran", ["A", "kopí"], ["B", "kopí"], ["A", "štít"], ["B", "štít"])},
                         [["A", "kopí"], ["B", "kopí"], ["A", "štít"], ["B", "štít"]], "nic se neopakuje", check="SELECT rytir, zbran FROM vypujcky")],
        hints=[("Pravidlo za jedním sloupcem by zakázalo moc: co smí mít dva rytíři společného?", "A rule on a single column would forbid too much: what may two knights share?"),
               ("Jen kombinace obou hodnot se nesmí opakovat.", "Only the combination of both values must not repeat.")])

    s.parsons("r7_q10", "castellan", ("Seřaď: pokladnice citadely", "Put in order: the citadel treasury"),
        ("Ilsa chce tabulku pokladna: číslo měšce (nesmí se opakovat), majitel (povinný) a zlata (bez udání 0, nikdy záporná). Když mají dva měšce stejné číslo, platí ten, jehož majitel je v abecedě dřív. Seřaď řádky, dva nepatří nikam.",
         "Ilsa wants the table pokladna: purse number (cislo, must not repeat), owner (majitel, required) and coins (zlata, 0 if not given, never negative). When two purses share a number, the one whose owner comes first in the alphabet counts. Put the lines in order, two do not belong."),
        lines=["CREATE TABLE pokladna (", "    cislo INTEGER PRIMARY KEY,", "    majitel TEXT NOT NULL,", "    zlata INTEGER DEFAULT 0 CHECK (zlata >= 0)", ");",
               "INSERT OR IGNORE INTO pokladna (cislo, majitel) SELECT cislo, majitel FROM mesce ORDER BY majitel;"],
        distractors=["    majitel TEXT UNIQUE,", "    zlata INTEGER CHECK (zlata > 0)"],
        tests=[show_rows({"mesce": table("cislo majitel", [1, "Bruno"], [2, "Ida"])}, [[1, "Bruno", 0], [2, "Ida", 0]], check="SELECT cislo, majitel, zlata FROM pokladna"),
               show_rows({"mesce": table("cislo majitel", [5, "Ida"], [5, "Ota"], [6, None])}, [[5, "Ida", 0]], check="SELECT cislo, majitel, zlata FROM pokladna"),
               hide_rows({"mesce": table("cislo majitel", [1, "Ola"], [2, "Ola"])}, [[1, "Ola", 0], [2, "Ola", 0]], "dva měšce jednoho majitele", check="SELECT cislo, majitel, zlata FROM pokladna")],
        hints=[("Jedny závorky obalí všechny sloupce a INSERT přijde až po tabulce.", "One pair of parentheses wraps all columns and the INSERT comes only after the table."),
               ("Majitel může mít víc měšců a prázdný měšec je v pořádku.", "An owner may have several purses and an empty purse is fine.")])

    s.modify("r7_q11", "squire", ("Uprav: pravidla pro stáje", "Modify: rules for the stables"),
        ("Tabulka staje zatím pustí cokoli. Panoš chce, aby jméno koně bylo povinné a neopakovalo se a aby noví koně dostali 2 kbelíky ovsa, když se oves neuvede. Data jdou z tabulky prijem (jmeno). Uprav tabulku.",
         "The table staje so far lets anything in. The squire wants the horse's name to be required and never repeat, and new horses to get 2 buckets of oats when no amount is given. Data come from the table prijem (jmeno). Change the table."),
        starter=code("""
            CREATE TABLE staje (jmeno TEXT, oves INTEGER);
            INSERT OR IGNORE INTO staje (jmeno) SELECT jmeno FROM prijem;
        """),
        solution=code("""
            CREATE TABLE staje (jmeno TEXT NOT NULL UNIQUE, oves INTEGER DEFAULT 2);
            INSERT OR IGNORE INTO staje (jmeno) SELECT jmeno FROM prijem;
        """),
        tests=[show_rows({"prijem": table("jmeno", ["Blesk"], ["Vrbka"], ["Blesk"])}, [["Blesk", 2], ["Vrbka", 2]], check="SELECT jmeno, oves FROM staje"),
               show_rows({"prijem": table("jmeno", ["Kuře"], [None])}, [["Kuře", 2]], check="SELECT jmeno, oves FROM staje"),
               hide_rows({"prijem": table("jmeno", [None], [None])}, [], "bez jména", check="SELECT jmeno, oves FROM staje")],
        hints=[("Jeden sloupec může mít dvě pravidla za sebou.", "One column can have two rules one after another."),
               ("UNIQUE samo nezakazuje prázdnou hodnotu.", "UNIQUE alone does not forbid an empty value.")])

    s.predict("r7_familiar", "squire", ("Sova, která si pamatuje", "An owl with a memory"),
        ("Sova v SQL je trigger: kód mezi BEGIN a END se spustí po každém řádku vloženém do tabulky ticks. NEW.hodnota je hodnota právě vloženého řádku. Paměť sovy je tabulka state, která mezi voláními zůstává. Co skript vypíše?",
         "An owl in SQL is a trigger: the code between BEGIN and END runs after every row inserted into the table ticks. NEW.hodnota is the value of the row just inserted. The owl's memory is the table state, which stays between calls. What does the script print?"),
        code("""
            CREATE TABLE state (klic TEXT PRIMARY KEY, n INTEGER);
            INSERT INTO state VALUES ('kolikrat', 0), ('nejvic', 0);
            CREATE TABLE ticks (hodnota INTEGER);
            CREATE TRIGGER sova AFTER INSERT ON ticks
            BEGIN
                UPDATE state SET n = n + 1 WHERE klic = 'kolikrat';
                UPDATE state SET n = MAX(n, NEW.hodnota) WHERE klic = 'nejvic';
            END;
            INSERT INTO ticks VALUES (4);
            INSERT INTO ticks VALUES (9), (2);
            SELECT klic, n FROM state ORDER BY klic;
            SELECT COUNT(*), SUM(hodnota) FROM ticks;
        """), "kolikrat|3\nnejvic|9\n3|15",
        hints=[("Trigger běží pro každý vložený řádek zvlášť, i když je INSERT vloží víc najednou.", "The trigger runs for every inserted row separately, even when one INSERT adds several."),
               ("MAX se dvěma hodnotami vrátí tu větší.", "MAX with two values returns the bigger one.")])

    s.hack("r7_q12", "herald", ("Cvičný hack: výpad kopím", "Practice hack: the lance thrust"),
        ("Hlasatel předvádí výpad kopím. Sílu kopí si čte dotazem v závorce z tabulky, kterou kouzlo samo založí a kde se hodnota bere z náhradního nastavení. Uprav řádek s [EDIT], aby tě kopí neporanilo.",
         "The herald demonstrates a lance thrust. The force of the lance comes from a table the spell creates itself, where the value is a stand-in setting. Change the line marked [EDIT] so the lance does not hurt you."),
        "vypad",
        code("""
            CREATE TABLE kopi (druh TEXT, sila INTEGER DEFAULT 14);   -- [EDIT]
            INSERT INTO kopi (druh) VALUES ('jasan');
            UPDATE spell SET element = 'arcane';
            UPDATE spell SET damage = (SELECT sila FROM kopi);
        """),
        code("""
            CREATE TABLE kopi (druh TEXT, sila INTEGER DEFAULT 0);   -- [EDIT]
            INSERT INTO kopi (druh) VALUES ('jasan');
            UPDATE spell SET element = 'arcane';
            UPDATE spell SET damage = (SELECT sila FROM kopi);
        """),
        hints=[("INSERT sílu vůbec neuvádí. Odkud se tedy bere?", "The INSERT never gives the strength. So where does it come from?"),
               ("Náhradní hodnotu určuje DEFAULT v zakládání tabulky.", "The stand-in value is set by DEFAULT when the table is created.")])

    # ---- malé úlohy polních úkolů

    s.field(7, ("Doplň pravidlo, aby tabulka erby nepustila dva stejné erby. Data jsou v tabulce navrhy.", "Add a rule so the table erby does not let in two equal crests. Data are in the table navrhy."),
        starter="CREATE TABLE erby (erb TEXT);\nINSERT OR IGNORE INTO erby SELECT erb FROM navrhy;\n",
        solution="CREATE TABLE erby (erb TEXT UNIQUE);\nINSERT OR IGNORE INTO erby SELECT erb FROM navrhy;\n",
        tests=[show_rows({"navrhy": table("erb", ["lev"], ["lev"], ["orel"])}, [["lev"], ["orel"]], check="SELECT erb FROM erby"),
               show_rows({"navrhy": table("erb", ["vlk"])}, [["vlk"]], check="SELECT erb FROM erby"),
               hide_rows({"navrhy": table("erb", ["a"], ["a"], ["a"])}, [["a"]], check="SELECT erb FROM erby")])
    s.field(7, ("Tabulka pece nesmí pustit prázdný název (NULL).", "The table pece must not let in an empty name (NULL)."),
        starter="CREATE TABLE pece (nazev TEXT);\nINSERT OR IGNORE INTO pece SELECT nazev FROM navrhy;\n",
        solution="CREATE TABLE pece (nazev TEXT NOT NULL);\nINSERT OR IGNORE INTO pece SELECT nazev FROM navrhy;\n",
        tests=[show_rows({"navrhy": table("nazev", ["kovová"], [None])}, [["kovová"]], check="SELECT nazev FROM pece"),
               show_rows({"navrhy": table("nazev", ["cihlová"], ["hliněná"])}, [["cihlová"], ["hliněná"]], check="SELECT nazev FROM pece"),
               hide_rows({"navrhy": table("nazev", [None])}, [], check="SELECT nazev FROM pece")])
    s.field(7, ("Stráži, u které počet šípů chybí, se má zapsat 20.", "Guards without a given arrow count should have 20."),
        starter="CREATE TABLE straze (jmeno TEXT, sipy INTEGER DEFAULT 2);\nINSERT INTO straze (jmeno) SELECT jmeno FROM navrhy;\n",
        solution="CREATE TABLE straze (jmeno TEXT, sipy INTEGER DEFAULT 20);\nINSERT INTO straze (jmeno) SELECT jmeno FROM navrhy;\n",
        tests=[show_rows({"navrhy": table("jmeno", ["Ota"])}, [["Ota", 20]], check="SELECT jmeno, sipy FROM straze"),
               show_rows({"navrhy": table("jmeno", ["A"], ["B"])}, [["A", 20], ["B", 20]], check="SELECT jmeno, sipy FROM straze"),
               hide_rows({"navrhy": table("jmeno")}, [], check="SELECT jmeno, sipy FROM straze")])
    s.field(7, ("Do tabulky vahy smí jen kladná váha (kg).", "Only a positive weight (kg) may go into the table vahy."),
        starter="CREATE TABLE vahy (kg INTEGER CHECK (kg < 0));\nINSERT OR IGNORE INTO vahy SELECT kg FROM navrhy;\n",
        solution="CREATE TABLE vahy (kg INTEGER CHECK (kg > 0));\nINSERT OR IGNORE INTO vahy SELECT kg FROM navrhy;\n",
        tests=[show_rows({"navrhy": table("kg", [5], [-3])}, [[5]], check="SELECT kg FROM vahy"),
               show_rows({"navrhy": table("kg", [1], [9])}, [[1], [9]], check="SELECT kg FROM vahy"),
               hide_rows({"navrhy": table("kg", [0])}, [], check="SELECT kg FROM vahy")])
    s.field(7, ("Tabulka jezdci nesmí pustit dvě stejná čísla (cislo). Zápisy se vkládají podle jména, takže při stejném čísle zůstane jméno, které je v abecedě dřív.", "The table jezdci must not let in two equal numbers (cislo). Entries are added by name, so for the same number the name earlier in the alphabet stays."),
        starter="CREATE TABLE jezdci (cislo INTEGER, jmeno TEXT);\nINSERT OR IGNORE INTO jezdci SELECT cislo, jmeno FROM navrhy ORDER BY jmeno;\n",
        solution="CREATE TABLE jezdci (cislo INTEGER PRIMARY KEY, jmeno TEXT);\nINSERT OR IGNORE INTO jezdci SELECT cislo, jmeno FROM navrhy ORDER BY jmeno;\n",
        tests=[show_rows({"navrhy": table("cislo jmeno", [1, "Ada"], [1, "Bo"])}, [[1, "Ada"]], check="SELECT cislo, jmeno FROM jezdci"),
               show_rows({"navrhy": table("cislo jmeno", [2, "Cyr"], [3, "Dan"])}, [[2, "Cyr"], [3, "Dan"]], check="SELECT cislo, jmeno FROM jezdci"),
               hide_rows({"navrhy": table("cislo jmeno", [4, "a"], [4, "b"], [4, "c"])}, [[4, "a"]], check="SELECT cislo, jmeno FROM jezdci")])

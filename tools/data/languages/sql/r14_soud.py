"""SQL, oblast 14: Soud. CREATE TRIGGER, OLD a NEW, záznam o změnách."""
from kit import code, hide_rows, rule, show_rows, table

DENIK = "SELECT zapis FROM denik"
ZMENY = "SELECT prestupek, stara, nova FROM zmeny"
ARCHIV = "SELECT cislo, strana FROM archiv"
BOSS = "SELECT akce, cislo FROM denik"
TRIGGER = rule(r"(?i)\bCREATE\s+TRIGGER\b", "Zapisovat má trigger (CREATE TRIGGER), ne ruční příkaz.", "A trigger (CREATE TRIGGER) has to do the logging, not a manual statement.")


def fill(s):
    s.write("r14_q01", "advocate", ("Deník podatelny", "The filing log"),
        ("Advokát chce, aby se každý nově podaný spis sám zapsal do deníku. Do tabulky spisy (cislo, strana) vkládá skript řádky z tabulky nove. Doplň trigger, který po každém vložení přidá do tabulky denik (sloupec zapis) text jako 1. přijat spis 7, strana Ida. Číslo na začátku je pořadí podání: kolik jich už přišlo, si pamatuje tabulka stav (sloupec pocet). Nové hodnoty jsou v triggeru pod jménem NEW, tedy NEW.cislo. Trigger zapíšeš takto: CREATE TRIGGER jmeno AFTER INSERT ON spisy BEGIN … END;",
         "The advocate wants every newly filed case to enter the log by itself. The script copies rows from the table nove into the table spisy (cislo, strana). Add a trigger that after every insert puts a text such as 1. přijat spis 7, strana Ida (file 7 received, party Ida) into the table denik (column zapis). The number at the start is the order of filing: the table stav (column pocet) remembers how many have arrived so far. Inside the trigger the new values are called NEW, so NEW.cislo. A trigger is written as CREATE TRIGGER name AFTER INSERT ON spisy BEGIN … END;"),
        starter=code("""
            CREATE TABLE spisy (cislo INTEGER, strana TEXT);
            CREATE TABLE denik (zapis TEXT);
            CREATE TABLE stav (pocet INTEGER);
            INSERT INTO stav VALUES (0);

            -- Sem patří trigger.

            INSERT INTO spisy SELECT cislo, strana FROM nove;
        """),
        solution=code("""
            CREATE TABLE spisy (cislo INTEGER, strana TEXT);
            CREATE TABLE denik (zapis TEXT);
            CREATE TABLE stav (pocet INTEGER);
            INSERT INTO stav VALUES (0);

            CREATE TRIGGER podano AFTER INSERT ON spisy
            BEGIN
                UPDATE stav SET pocet = pocet + 1;
                INSERT INTO denik SELECT pocet || '. přijat spis ' || NEW.cislo || ', strana ' || NEW.strana FROM stav;
            END;

            INSERT INTO spisy SELECT cislo, strana FROM nove;
        """),
        uses=[TRIGGER],
        tests=[show_rows({"nove": table("cislo strana", [7, "Ida"], [8, "Brok"])}, [["1. přijat spis 7, strana Ida"], ["2. přijat spis 8, strana Brok"]], check=DENIK),
               show_rows({"nove": table("cislo strana", [12, "Ota"])}, [["1. přijat spis 12, strana Ota"]], check=DENIK),
               hide_rows({"nove": table("cislo strana")}, [], "nic nepodáno", check=DENIK),
               hide_rows({"nove": table("cislo strana", [3, "Lex"], [3, "Lex"])}, [["1. přijat spis 3, strana Lex"], ["2. přijat spis 3, strana Lex"]], "dvě stejná podání", check=DENIK)],
        hints=[("Deník se plní uvnitř triggeru, ne za posledním INSERT.", "The log is filled inside the trigger, not after the last INSERT."),
               ("Nejdřív v triggeru zvyš počítadlo a teprve potom z něj číslo přečti.", "Inside the trigger raise the counter first and only then read the number from it.")])

    s.write("r14_q02", "bailiff", ("Kdo měnil sazby", "Who changed the fines"),
        ("Soudní sluha hlídá sazby pokut. Skript je přepíše podle novely (tabulka novela, sloupce prestupek a pokuta) a zasáhne přitom i řádky, které se nemění. Doplň trigger, který do tabulky zmeny (prestupek, stara, nova) zapíše jen pokuty, které se skutečně změnily. Staré hodnoty jsou pod jménem OLD a podmínku triggeru píšeš za WHEN.",
         "The bailiff watches the table of fines. The script rewrites it according to an amendment (table novela, columns prestupek, offence, and pokuta, fine) and also touches rows that do not change. Add a trigger that writes only fines that really changed into the table zmeny: the offence (prestupek), the old fine (stara) and the new one (nova). The old values are called OLD and a trigger condition goes after WHEN."),
        starter=code("""
            CREATE TABLE sazby_ulozene (prestupek TEXT, pokuta INTEGER);
            INSERT INTO sazby_ulozene SELECT prestupek, pokuta FROM sazby;
            CREATE TABLE zmeny (prestupek TEXT, stara INTEGER, nova INTEGER);

            -- Sem patří trigger.

            UPDATE sazby_ulozene SET pokuta =
                COALESCE((SELECT n.pokuta FROM novela AS n WHERE n.prestupek = sazby_ulozene.prestupek), pokuta);
        """),
        solution=code("""
            CREATE TABLE sazby_ulozene (prestupek TEXT, pokuta INTEGER);
            INSERT INTO sazby_ulozene SELECT prestupek, pokuta FROM sazby;
            CREATE TABLE zmeny (prestupek TEXT, stara INTEGER, nova INTEGER);

            CREATE TRIGGER sleduj AFTER UPDATE ON sazby_ulozene
            WHEN OLD.pokuta <> NEW.pokuta
            BEGIN
                INSERT INTO zmeny VALUES (NEW.prestupek, OLD.pokuta, NEW.pokuta);
            END;

            UPDATE sazby_ulozene SET pokuta =
                COALESCE((SELECT n.pokuta FROM novela AS n WHERE n.prestupek = sazby_ulozene.prestupek), pokuta);
        """),
        uses=[TRIGGER],
        tests=[show_rows({"sazby": table("prestupek pokuta", ["hluk", 3], ["krádež", 20], ["smetí", 2]), "novela": table("prestupek pokuta", ["krádež", 25])},
                         [["krádež", 20, 25]], check=ZMENY),
               show_rows({"sazby": table("prestupek pokuta", ["hluk", 3], ["smetí", 2]), "novela": table("prestupek pokuta", ["hluk", 1], ["smetí", 2])},
                         [["hluk", 3, 1]], check=ZMENY),
               hide_rows({"sazby": table("prestupek pokuta", ["hluk", 3]), "novela": table("prestupek pokuta")}, [], "novela nic nemění", check=ZMENY)],
        hints=[("Trigger nad UPDATE se spustí i u řádku, kde nová hodnota je stejná jako stará.", "An UPDATE trigger fires even for a row whose new value equals the old one."),
               ("Porovnej OLD a NEW v podmínce WHEN.", "Compare OLD and NEW in the WHEN condition.")])

    s.fix("r14_q03", "judge", ("Oprav: historie, která lže", "Fix: a history that lies"),
        ("Soudkyně Lex ukládá předchozí znění rozsudku, než se změní. Tabulka rozsudky má sloupce spis a vyrok, nové výroky jsou v tabulce opravy se sloupci spis a vyrok. Do tabulky historie ale přicházejí nové výroky místo starých. Oprav trigger.",
         "Judge Lex stores the previous wording of a verdict before it changes. The table rozsudky (verdicts) has the columns spis (case) and vyrok (ruling), the new rulings are in the table opravy with the same columns. But the table historie receives the new rulings instead of the old ones. Fix the trigger."),
        starter=code("""
            CREATE TABLE stav (spis INTEGER, vyrok TEXT);
            INSERT INTO stav SELECT spis, vyrok FROM rozsudky;
            CREATE TABLE historie (spis INTEGER, vyrok TEXT);

            CREATE TRIGGER uloz AFTER UPDATE ON stav
            BEGIN
                INSERT INTO historie VALUES (NEW.spis, NEW.vyrok);
            END;

            UPDATE stav SET vyrok = (SELECT o.vyrok FROM opravy AS o WHERE o.spis = stav.spis)
            WHERE spis IN (SELECT spis FROM opravy);
        """),
        solution=code("""
            CREATE TABLE stav (spis INTEGER, vyrok TEXT);
            INSERT INTO stav SELECT spis, vyrok FROM rozsudky;
            CREATE TABLE historie (spis INTEGER, vyrok TEXT);

            CREATE TRIGGER uloz AFTER UPDATE ON stav
            BEGIN
                INSERT INTO historie VALUES (OLD.spis, OLD.vyrok);
            END;

            UPDATE stav SET vyrok = (SELECT o.vyrok FROM opravy AS o WHERE o.spis = stav.spis)
            WHERE spis IN (SELECT spis FROM opravy);
        """),
        tests=[show_rows({"rozsudky": table("spis vyrok", [1, "pokuta"], [2, "napomenutí"]), "opravy": table("spis vyrok", [1, "zproštěn"])},
                         [[1, "pokuta"]], check="SELECT spis, vyrok FROM historie"),
               show_rows({"rozsudky": table("spis vyrok", [4, "vězení"], [5, "pokuta"]), "opravy": table("spis vyrok", [4, "pokuta"], [5, "vězení"])},
                         [[4, "vězení"], [5, "pokuta"]], check="SELECT spis, vyrok FROM historie"),
               hide_rows({"rozsudky": table("spis vyrok", [9, "klid"]), "opravy": table("spis vyrok")}, [], "žádná oprava", check="SELECT spis, vyrok FROM historie")],
        hints=[("Která z hodnot v triggeru patří k řádku před změnou?", "Which of the values in a trigger belongs to the row before the change?"),
               ("OLD je stará podoba řádku, NEW nová.", "OLD is the old row, NEW is the new one.")])

    s.write("r14_q04", "advocate", ("Napiš: nesmyslné žaloby", "Write: nonsense claims"),
        ("Advokát chce, aby tabulka zaloby (strana, castka) nepřijala žalobu o nula zlaťáků nebo méně. Trigger ji má tiše zahodit dřív, než se uloží, a ostatní řádky pustit dál. Zdroj je tabulka podani se stejnými sloupci. Napiš ten trigger, zbytek skriptu nech být.",
         "The advocate wants the table zaloby (strana, castka) to refuse a claim for zero coins or less. A trigger should silently drop it before it is stored and let the other rows through. The source is the table podani with the same columns. Write that trigger and leave the rest of the script alone."),
        starter=code("""
            CREATE TABLE zaloby (strana TEXT, castka INTEGER);

            INSERT INTO zaloby SELECT strana, castka FROM podani;
            SELECT strana, castka FROM zaloby;
        """),
        solution=code("""
            CREATE TABLE zaloby (strana TEXT, castka INTEGER);

            CREATE TRIGGER filtr BEFORE INSERT ON zaloby
            WHEN NEW.castka <= 0
            BEGIN
                SELECT RAISE(IGNORE);
            END;

            INSERT INTO zaloby SELECT strana, castka FROM podani;
            SELECT strana, castka FROM zaloby;
        """),
        uses=[TRIGGER],
        tests=[show_rows({"podani": table("strana castka", ["Ida", 5], ["Lex", 0], ["Ota", 9])}, [["Ida", 5], ["Ota", 9]]),
               show_rows({"podani": table("strana castka", ["Brok", 1], ["Jan", -4])}, [["Brok", 1]]),
               hide_rows({"podani": table("strana castka", ["Eva", -1])}, [], "všechno zahozeno")],
        hints=[("Řádek se má zahodit ještě před uložením. Kdy tedy trigger běží?", "The row has to be dropped before it is stored. So when does the trigger run?"),
               ("RAISE(IGNORE) zahodí jen ten jeden řádek a skript pokračuje.", "RAISE(IGNORE) drops just that one row and the script carries on.")])

    s.parsons("r14_q05", "recorder", ("Seřaď: nic se neztratí", "Put in order: nothing gets lost"),
        ("Zapisovatel chce při mazání uzavřených spisů uložit kopii do archivu. Tabulka spisy má sloupce cislo, strana a stav. Seřaď řádky skriptu, dva nepatří nikam.",
         "The recorder wants to keep a copy in the archive when closed cases are deleted. The table spisy has the columns cislo, strana and stav (state). Order the lines of the script, two do not belong."),
        lines=["CREATE TABLE archiv (cislo INTEGER, strana TEXT);",
               "CREATE TRIGGER schovej AFTER DELETE ON spisy",
               "BEGIN",
               "    INSERT INTO archiv VALUES (OLD.cislo, OLD.strana);",
               "END;",
               "DELETE FROM spisy WHERE stav = 'uzavřen';"],
        distractors=["    INSERT INTO archiv VALUES (NEW.cislo, NEW.strana);", "CREATE TRIGGER schovej AFTER INSERT ON spisy"],
        tests=[show_rows({"spisy": table("cislo strana stav", [1, "Ida", "uzavřen"], [2, "Lex", "otevřen"])}, [[1, "Ida"]], check=ARCHIV),
               show_rows({"spisy": table("cislo strana stav", [3, "Ota", "uzavřen"], [4, "Ota", "uzavřen"])}, [[3, "Ota"], [4, "Ota"]], check=ARCHIV),
               hide_rows({"spisy": table("cislo strana stav", [5, "Jan", "otevřen"])}, [], "nic uzavřeného", check=ARCHIV)],
        hints=[("Po smazání už řádek existuje jen jako OLD.", "After a delete the row only survives as OLD."),
               ("Trigger se zakládá dřív než příkaz, který ho má spustit.", "The trigger is made before the statement that should fire it.")])

    s.write("r14_boss", "judge", ("Zkouška: neúprosný protokol", "Trial: the merciless record"),
        ("Soudkyně Lex chce protokol, který nejde obejít. Skript zakládá strany, žaloby a denik (akce TEXT, cislo INTEGER), pak vkládá účastníky (tabulka ucastnici, sloupec jmeno), podání (podani: cislo, strana, castka) a rozhodnutí (rozhodnuti: cislo, stav). Doplň triggery: 1) žaloba o 0 zlaťáků nebo méně se tiše nepřijme, 2) každá přijatá žaloba zapíše do deníku akci podana s číslem, 3) každá skutečná změna stavu zapíše do deníku nový stav jako akci, zase s číslem. Rozhodnutí, které stav nemění, se nezapisuje. Stav je v rozhodnutí vždy vyplněný.",
         "Judge Lex wants a record that cannot be bypassed. The script creates the parties, the claims and the log denik (akce TEXT, action, and cislo INTEGER), then inserts the participants (table ucastnici, column jmeno), the filings (podani: cislo, strana, castka) and the decisions (rozhodnuti: cislo, stav). Add triggers: 1) a claim for 0 coins or less is silently refused, 2) every accepted claim writes the action podana with its number into the log, 3) every real change of state writes the new state as an action, again with the number. A decision that does not change the state is not recorded. A decision always has its state filled in."),
        starter=code("""
            CREATE TABLE strany (jmeno TEXT PRIMARY KEY);
            CREATE TABLE zaloby (
                cislo INTEGER PRIMARY KEY,
                strana TEXT REFERENCES strany (jmeno),
                castka INTEGER,
                stav TEXT DEFAULT 'otevřena'
            );
            CREATE TABLE denik (akce TEXT, cislo INTEGER);

            -- Sem patří triggery.

            INSERT INTO strany SELECT jmeno FROM ucastnici;
            INSERT INTO zaloby (cislo, strana, castka) SELECT cislo, strana, castka FROM podani;
            UPDATE zaloby SET stav = (SELECT r.stav FROM rozhodnuti AS r WHERE r.cislo = zaloby.cislo)
            WHERE cislo IN (SELECT cislo FROM rozhodnuti);
        """),
        solution=code("""
            CREATE TABLE strany (jmeno TEXT PRIMARY KEY);
            CREATE TABLE zaloby (
                cislo INTEGER PRIMARY KEY,
                strana TEXT REFERENCES strany (jmeno),
                castka INTEGER,
                stav TEXT DEFAULT 'otevřena'
            );
            CREATE TABLE denik (akce TEXT, cislo INTEGER);

            CREATE TRIGGER odmitni BEFORE INSERT ON zaloby
            WHEN NEW.castka <= 0
            BEGIN
                SELECT RAISE(IGNORE);
            END;

            CREATE TRIGGER podani_zapis AFTER INSERT ON zaloby
            BEGIN
                INSERT INTO denik VALUES ('podana', NEW.cislo);
            END;

            CREATE TRIGGER zmena_zapis AFTER UPDATE ON zaloby
            WHEN OLD.stav <> NEW.stav
            BEGIN
                INSERT INTO denik VALUES (NEW.stav, NEW.cislo);
            END;

            INSERT INTO strany SELECT jmeno FROM ucastnici;
            INSERT INTO zaloby (cislo, strana, castka) SELECT cislo, strana, castka FROM podani;
            UPDATE zaloby SET stav = (SELECT r.stav FROM rozhodnuti AS r WHERE r.cislo = zaloby.cislo)
            WHERE cislo IN (SELECT cislo FROM rozhodnuti);
        """),
        uses=[TRIGGER],
        tests=[show_rows({"ucastnici": table("jmeno", ["Ida"], ["Lex"]), "podani": table("cislo strana castka", [1, "Ida", 10], [2, "Lex", 0]),
                          "rozhodnuti": table("cislo stav", [1, "vyhrána"])}, [["podana", 1], ["vyhrána", 1]], check=BOSS),
               show_rows({"ucastnici": table("jmeno", ["Ota"]), "podani": table("cislo strana castka", [5, "Ota", 3], [6, "Ota", 8]),
                          "rozhodnuti": table("cislo stav", [5, "otevřena"], [6, "zamítnuta"])},
                         [["podana", 5], ["podana", 6], ["zamítnuta", 6]], check=BOSS),
               hide_rows({"ucastnici": table("jmeno", ["Jan"]), "podani": table("cislo strana castka", [7, "Jan", -2]),
                          "rozhodnuti": table("cislo stav", [7, "vyhrána"])}, [], "rozhodnutí o nepřijaté žalobě", check=BOSS),
               hide_rows({"ucastnici": table("jmeno", ["Eva"]), "podani": table("cislo strana castka", [8, "Eva", 1]),
                          "rozhodnuti": table("cislo stav")}, [["podana", 8]], "bez rozhodnutí", check=BOSS)],
        hints=[("Každé ze tří pravidel je jeden trigger s vlastním okamžikem: před vložením, po vložení a po změně.", "Each of the three rules is a trigger of its own moment: before an insert, after an insert and after an update."),
               ("Zahozený řádek už žádný další trigger nespustí a podmínka WHEN oddělí skutečné změny.", "A dropped row fires no further triggers, and a WHEN condition sorts out real changes.")])

    # ---- malé úlohy polních úkolů

    s.field(14, ("Po každém vložení do tabulky hosti (jmeno) má v tabulce kniha (jmeno) přibýt řádek se stejným jménem. Skript vkládá z tabulky prisli.", "After every insert into hosti (jmeno) a row with the same name must appear in kniha (jmeno). The script inserts from prisli."),
        starter="CREATE TABLE hosti (jmeno TEXT);\nCREATE TABLE kniha (jmeno TEXT);\nCREATE TRIGGER t AFTER INSERT ON hosti BEGIN INSERT INTO kniha VALUES (NEW.jmeno || '!'); END;\nINSERT INTO hosti SELECT jmeno FROM prisli;\nSELECT jmeno FROM kniha;\n",
        solution="CREATE TABLE hosti (jmeno TEXT);\nCREATE TABLE kniha (jmeno TEXT);\nCREATE TRIGGER t AFTER INSERT ON hosti BEGIN INSERT INTO kniha VALUES (NEW.jmeno); END;\nINSERT INTO hosti SELECT jmeno FROM prisli;\nSELECT jmeno FROM kniha;\n",
        tests=[show_rows({"prisli": table("jmeno", ["Ida"])}, [["Ida"]]), show_rows({"prisli": table("jmeno", ["Lex"], ["Ota"])}, [["Lex"], ["Ota"]]),
               hide_rows({"prisli": table("jmeno")}, [])])
    s.field(14, ("Po každém vložení do tabulky sklad (kusy) má trigger přičíst vložené kusy k číslu v tabulce soucet (celkem). Tabulka vstup má sloupec kusy.", "After every insert into sklad (kusy) the trigger should add the inserted pieces to the number in soucet (celkem). The table vstup has the column kusy."),
        starter="CREATE TABLE sklad (kusy INTEGER);\nCREATE TABLE soucet (celkem INTEGER);\nINSERT INTO soucet VALUES (0);\nCREATE TRIGGER t AFTER INSERT ON sklad BEGIN UPDATE soucet SET celkem = NEW.kusy; END;\nINSERT INTO sklad SELECT kusy FROM vstup;\nSELECT celkem FROM soucet;\n",
        solution="CREATE TABLE sklad (kusy INTEGER);\nCREATE TABLE soucet (celkem INTEGER);\nINSERT INTO soucet VALUES (0);\nCREATE TRIGGER t AFTER INSERT ON sklad BEGIN UPDATE soucet SET celkem = celkem + NEW.kusy; END;\nINSERT INTO sklad SELECT kusy FROM vstup;\nSELECT celkem FROM soucet;\n",
        tests=[show_rows({"vstup": table("kusy", [3], [4])}, [[7]]), show_rows({"vstup": table("kusy", [2], [2], [5])}, [[9]]), hide_rows({"vstup": table("kusy")}, [[0]])])
    s.field(14, ("Skript smaže všechno z tabulky veci (nazev). Trigger má název každé smazané věci uložit do tabulky kos (nazev).", "The script deletes everything from veci (nazev). The trigger should keep the name of every deleted thing in kos (nazev)."),
        starter="CREATE TABLE kos (nazev TEXT);\nCREATE TRIGGER t AFTER DELETE ON veci BEGIN INSERT INTO kos VALUES (NEW.nazev); END;\nDELETE FROM veci;\nSELECT nazev FROM kos;\n",
        solution="CREATE TABLE kos (nazev TEXT);\nCREATE TRIGGER t AFTER DELETE ON veci BEGIN INSERT INTO kos VALUES (OLD.nazev); END;\nDELETE FROM veci;\nSELECT nazev FROM kos;\n",
        tests=[show_rows({"veci": table("nazev", ["klíč"])}, [["klíč"]]), show_rows({"veci": table("nazev", ["meč"], ["štít"])}, [["meč"], ["štít"]]),
               hide_rows({"veci": table("nazev")}, [])])
    s.field(14, ("Trigger nemá do tabulky cisla (x) pustit záporná čísla, všechna ostatní ano. Tabulka vstup má sloupec x.", "The trigger should keep negative numbers out of cisla (x) and let all the others in. The table vstup has the column x."),
        starter="CREATE TABLE cisla (x INTEGER);\nCREATE TRIGGER t BEFORE INSERT ON cisla WHEN NEW.x <= 0 BEGIN SELECT RAISE(IGNORE); END;\nINSERT INTO cisla SELECT x FROM vstup;\nSELECT x FROM cisla;\n",
        solution="CREATE TABLE cisla (x INTEGER);\nCREATE TRIGGER t BEFORE INSERT ON cisla WHEN NEW.x < 0 BEGIN SELECT RAISE(IGNORE); END;\nINSERT INTO cisla SELECT x FROM vstup;\nSELECT x FROM cisla;\n",
        tests=[show_rows({"vstup": table("x", [4], [-1], [0])}, [[4], [0]]), show_rows({"vstup": table("x", [-5], [6])}, [[6]]), hide_rows({"vstup": table("x", [0])}, [[0]])])
    s.field(14, ("Sloupec autor v tabulce kniha (cislo, autor) odkazuje na autor (id), jenže skript skončí chybou cizího klíče. Data jsou v tabulce vstup (autor, kniha).", "The column autor in kniha (cislo, autor) refers to autor (id), but the script ends with a foreign key error. The data is in the table vstup (autor, kniha)."),
        starter="CREATE TABLE autor (id INTEGER PRIMARY KEY);\nCREATE TABLE kniha (cislo INTEGER, autor INTEGER REFERENCES autor (id));\nINSERT INTO kniha SELECT kniha, autor FROM vstup;\nINSERT INTO autor SELECT autor FROM vstup;\nSELECT cislo, autor FROM kniha;\n",
        solution="CREATE TABLE autor (id INTEGER PRIMARY KEY);\nCREATE TABLE kniha (cislo INTEGER, autor INTEGER REFERENCES autor (id));\nINSERT INTO autor SELECT autor FROM vstup;\nINSERT INTO kniha SELECT kniha, autor FROM vstup;\nSELECT cislo, autor FROM kniha;\n",
        tests=[show_rows({"vstup": table("autor kniha", [1, 10])}, [[10, 1]]), show_rows({"vstup": table("autor kniha", [2, 20], [3, 30])}, [[20, 2], [30, 3]]),
               hide_rows({"vstup": table("autor kniha")}, [])])

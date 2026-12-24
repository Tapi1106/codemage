"""SQL, oblast 17: Mistrovské dílo. Evidence Rady ve třech navazujících částech: tabulky, triggery, přehledy."""
from kit import code, hide_rows, rule, show_rows, table

DILO1 = "SELECT 'clen', id, stupen, jmeno FROM clenove UNION ALL SELECT 'hlas', zasedani, clen, volba FROM hlasy"
DENIK = "SELECT zapis FROM denik"
PREHLEDY = ("SELECT 'v', cislo, tema, pro, proti, stav, schvalenych FROM vysledky "
            "UNION ALL SELECT 'u', jmeno, hlasovani, poradi, NULL, NULL, NULL FROM ucast")


def fill(s):
    s.blanks("r17_q01", "artisan", ("Dílo 1: kniha Rady", "Work 1: the Council's book"),
        ("První část díla: tabulky evidence Rady s pravidly, která je ochrání. Jména členů musí být vyplněná a různá, stupeň je 1 až 5, hlas patří existujícímu členovi a zasedání, volba je pro, proti nebo zdržel a jeden člen hlasuje na zasedání jednou. Data se nahrávají z tabulek novi_clenove, nova_zasedani a nove_hlasy. Řádky s chybným jménem, stupněm nebo volbou a druhý hlas téhož člena se mají přeskočit. Stupeň i volba jsou v datech vždy vyplněné. Hlasy v datech odkazují jen na řádky, které se opravdu nahrají, protože porušený cizí klíč by skript zastavil i s IGNORE. Doplň chybějící slova.",
         "The first part of the work: the tables of the Council's register with rules that protect them. Member names must be filled in and unique, the rank is 1 to 5, a vote belongs to an existing member and meeting, the choice is pro (for), proti (against) or zdržel (abstain) and a member votes once per meeting. The data comes from the tables novi_clenove, nova_zasedani and nove_hlasy. Rows with a faulty name, rank or choice and a second vote of the same member should be skipped. The rank and the choice are always filled in. The votes refer only to rows that really get loaded, because a broken foreign key would stop the script even with IGNORE. Fill in the missing words."),
        starter=code("""
            CREATE TABLE clenove (
                id INTEGER PRIMARY KEY,
                jmeno TEXT ____ NULL UNIQUE,
                stupen INTEGER ____ (stupen BETWEEN 1 AND 5)
            );
            CREATE TABLE zasedani (cislo INTEGER PRIMARY KEY, tema TEXT NOT NULL);
            CREATE TABLE hlasy (
                zasedani INTEGER REFERENCES zasedani (cislo),
                clen INTEGER ____ clenove (id),
                volba TEXT CHECK (volba IN ('pro', 'proti', 'zdržel')),
                ____ (zasedani, clen)
            );

            INSERT OR ____ INTO clenove SELECT id, jmeno, stupen FROM novi_clenove;
            INSERT INTO zasedani SELECT cislo, tema FROM nova_zasedani;
            INSERT OR IGNORE INTO hlasy SELECT zasedani, clen, volba FROM nove_hlasy;
        """),
        solution=code("""
            CREATE TABLE clenove (
                id INTEGER PRIMARY KEY,
                jmeno TEXT NOT NULL UNIQUE,
                stupen INTEGER CHECK (stupen BETWEEN 1 AND 5)
            );
            CREATE TABLE zasedani (cislo INTEGER PRIMARY KEY, tema TEXT NOT NULL);
            CREATE TABLE hlasy (
                zasedani INTEGER REFERENCES zasedani (cislo),
                clen INTEGER REFERENCES clenove (id),
                volba TEXT CHECK (volba IN ('pro', 'proti', 'zdržel')),
                UNIQUE (zasedani, clen)
            );

            INSERT OR IGNORE INTO clenove SELECT id, jmeno, stupen FROM novi_clenove;
            INSERT INTO zasedani SELECT cislo, tema FROM nova_zasedani;
            INSERT OR IGNORE INTO hlasy SELECT zasedani, clen, volba FROM nove_hlasy;
        """),
        tests=[show_rows({"novi_clenove": table("id jmeno stupen", [1, "Vela", 5], [2, "Orm", 3], [3, "Orm", 2], [4, "Lex", 9]),
                          "nova_zasedani": table("cislo tema", [1, "mosty"]),
                          "nove_hlasy": table("zasedani clen volba", [1, 1, "pro"], [1, 1, "proti"], [1, 2, "možná"])},
                         [["clen", 1, 5, "Vela"], ["clen", 2, 3, "Orm"], ["hlas", 1, 1, "pro"]], check=DILO1),
               show_rows({"novi_clenove": table("id jmeno stupen", [5, "Ida", 1], [6, None, 2]),
                          "nova_zasedani": table("cislo tema", [2, "cla"], [3, "daně"]),
                          "nove_hlasy": table("zasedani clen volba", [2, 5, "zdržel"], [3, 5, "pro"])},
                         [["clen", 5, 1, "Ida"], ["hlas", 2, 5, "zdržel"], ["hlas", 3, 5, "pro"]], check=DILO1),
               hide_rows({"novi_clenove": table("id jmeno stupen", [7, "Brok", 0], [8, "Ota", 1]),
                          "nova_zasedani": table("cislo tema"), "nove_hlasy": table("zasedani clen volba")},
                         [["clen", 8, 1, "Ota"]], "stupeň mimo rozsah", check=DILO1)],
        hints=[("Každé prázdné místo je jedno z pravidel nebo jedno slovo, které přeskočí vadný řádek.", "Each gap is one of the rules or one word that skips a faulty row."),
               ("Pravidla tabulky: povinná hodnota, kontrola rozsahu, odkaz, jedinečná dvojice.", "Table rules: a required value, a range check, a reference, a unique pair.")])

    s.modify("r17_q02", "grandmaster", ("Dílo 2: neprůstřelná urna", "Work 2: the tamper-proof ballot box"),
        ("Druhá část: hlasy přicházejí po jednom z tabulky prichozi (poradi, zasedani, clen, volba) a skript každý zapíše do deníku. Teď ale zapisuje i nesmysly. Uprav ho: hlas od člena, který v tabulce clenove není, se tiše zahodí, stejně jako druhý hlas téhož člena na tomtéž zasedání. Zahozený hlas se do deníku nedostane. Podmínku můžeš napsat za WHEN, nebo dovnitř triggeru jako SELECT RAISE(IGNORE) WHERE …;",
         "The second part: votes arrive one by one from the table prichozi (poradi, zasedani, clen, volba: order, meeting, member, choice) and the script writes every one into the log. Now it records nonsense too. Change it: a vote from a member not in the table clenove is silently dropped, and so is a second vote of the same member at the same meeting. A dropped vote never reaches the log. You can put the condition after WHEN, or inside the trigger as SELECT RAISE(IGNORE) WHERE …;"),
        starter=code("""
            CREATE TABLE hlasy (zasedani INTEGER, clen INTEGER, volba TEXT);
            CREATE TABLE denik (zapis TEXT);

            CREATE TRIGGER zapis_hlasu AFTER INSERT ON hlasy
            BEGIN
                INSERT INTO denik VALUES (NEW.zasedani || ':' || NEW.clen || ':' || NEW.volba);
            END;

            INSERT INTO hlasy
            SELECT zasedani, clen, volba FROM prichozi ORDER BY poradi;
        """),
        solution=code("""
            CREATE TABLE hlasy (zasedani INTEGER, clen INTEGER, volba TEXT);
            CREATE TABLE denik (zapis TEXT);

            -- Dva důvody k zahození v jedné podmínce.
            CREATE TRIGGER kontrola BEFORE INSERT ON hlasy
            BEGIN
                SELECT RAISE(IGNORE)
                WHERE NOT EXISTS (SELECT 1 FROM clenove WHERE id = NEW.clen)
                   OR EXISTS (SELECT 1 FROM hlasy WHERE zasedani = NEW.zasedani AND clen = NEW.clen);
            END;

            CREATE TRIGGER zapis_hlasu AFTER INSERT ON hlasy
            BEGIN
                INSERT INTO denik VALUES (NEW.zasedani || ':' || NEW.clen || ':' || NEW.volba);
            END;

            INSERT INTO hlasy
            SELECT zasedani, clen, volba FROM prichozi ORDER BY poradi;
        """),
        tests=[show_rows({"clenove": table("id", [1], [2]), "prichozi": table("poradi zasedani clen volba", [1, 1, 1, "pro"], [2, 1, 9, "proti"], [3, 1, 1, "proti"], [4, 1, 2, "zdržel"])},
                         [["1:1:pro"], ["1:2:zdržel"]], check=DENIK),
               show_rows({"clenove": table("id", [3]), "prichozi": table("poradi zasedani clen volba", [2, 1, 3, "proti"], [1, 1, 3, "pro"], [3, 2, 3, "pro"])},
                         [["1:3:pro"], ["2:3:pro"]], check=DENIK),
               hide_rows({"clenove": table("id"), "prichozi": table("poradi zasedani clen volba", [1, 4, 4, "pro"])}, [], "žádní členové", check=DENIK),
               hide_rows({"clenove": table("id", [5], [6]), "prichozi": table("poradi zasedani clen volba", [1, 7, 5, "pro"], [2, 7, 6, "pro"], [3, 8, 5, "proti"])},
                         [["7:5:pro"], ["7:6:pro"], ["8:5:proti"]], "nic k zahození", check=DENIK)],
        hints=[("Co se má stát, se rozhodne dřív, než se řádek uloží.", "Whether a row is allowed is decided before it is stored."),
               ("Potřebuješ trigger se dvěma důvody k zahození v jedné podmínce, každý se ptá do jiné tabulky.", "You need a trigger with two reasons to drop a row in one condition, each looking into a different table.")])

    s.write("r17_boss", "grandmaster", ("Mistrovské dílo", "The masterwork"),
        ("Třetí část, která korunuje dílo. Dostaneš tabulky clenove (id, jmeno), zasedani (cislo, tema) a hlasy (zasedani, clen, volba). Založ dva pohledy. vysledky: cislo, tema, pro (počet hlasů pro), proti, stav (schváleno, když je pro víc než proti, zamítnuto, když je to naopak, nerozhodnuto při shodě, pokud aspoň někdo hlasoval, třeba i jen zdržením, a bez hlasů, když nehlasoval nikdo) a schvalenych (kolik zasedání od prvního až po toto číslo bylo schváleno, toto včetně). ucast: jmeno, hlasovani (kolikrát člen hlasoval, zdržení se počítá) a poradi podle počtu hlasování od nejvyššího, shodní mají stejné pořadí. Do pohledů patří i zasedání a členové bez hlasů.",
         "The third part, the crown of the work. You get the tables clenove (id, jmeno), zasedani (cislo, tema) and hlasy (zasedani, clen, volba). Create two views. vysledky: cislo, tema, pro (votes for), proti (votes against), stav (schváleno when for beats against, zamítnuto when it is the other way round, nerozhodnuto on a tie with at least one vote, bez hlasů when nobody voted) and schvalenych (how many meetings with a number up to this one were approved). ucast: jmeno, hlasovani (how many times the member voted, abstaining counts) and poradi, the rank by number of votes from the highest, equal ones share a rank. Both include meetings and members with no votes."),
        starter=code("""
            CREATE VIEW vysledky AS
            SELECT cislo, tema, 0 AS pro, 0 AS proti, '' AS stav, 0 AS schvalenych
            FROM zasedani;

            CREATE VIEW ucast AS
            SELECT jmeno, 0 AS hlasovani, 1 AS poradi
            FROM clenove;
        """),
        solution=code("""
            CREATE VIEW vysledky AS
            WITH soucty AS (
                SELECT z.cislo, z.tema,
                       SUM(CASE WHEN h.volba = 'pro' THEN 1 ELSE 0 END) AS pro,
                       SUM(CASE WHEN h.volba = 'proti' THEN 1 ELSE 0 END) AS proti,
                       COUNT(h.volba) AS celkem
                FROM zasedani AS z
                LEFT JOIN hlasy AS h ON h.zasedani = z.cislo
                GROUP BY z.cislo
            ),
            stavy AS (
                SELECT cislo, tema, pro, proti,
                       CASE
                           WHEN celkem = 0 THEN 'bez hlasů'
                           WHEN pro > proti THEN 'schváleno'
                           WHEN proti > pro THEN 'zamítnuto'
                           ELSE 'nerozhodnuto'
                       END AS stav
                FROM soucty
            )
            SELECT cislo, tema, pro, proti, stav,
                   SUM(CASE WHEN stav = 'schváleno' THEN 1 ELSE 0 END) OVER (ORDER BY cislo) AS schvalenych
            FROM stavy;

            CREATE VIEW ucast AS
            SELECT c.jmeno, COUNT(h.volba) AS hlasovani,
                   RANK() OVER (ORDER BY COUNT(h.volba) DESC) AS poradi
            FROM clenove AS c
            LEFT JOIN hlasy AS h ON h.clen = c.id
            GROUP BY c.id;
        """),
        uses=[rule(r"(?i)\bCREATE\s+VIEW\b", "Přehledy mají být pohledy (CREATE VIEW).", "The overviews have to be views (CREATE VIEW).")],
        tests=[show_rows({"clenove": table("id jmeno", [1, "Vela"], [2, "Orm"], [3, "Lex"]),
                          "zasedani": table("cislo tema", [1, "mosty"], [2, "daně"], [3, "brána"]),
                          "hlasy": table("zasedani clen volba", [1, 1, "pro"], [1, 2, "pro"], [1, 3, "proti"], [2, 1, "proti"], [2, 2, "pro"])},
                         [["v", 1, "mosty", 2, 1, "schváleno", 1], ["v", 2, "daně", 1, 1, "nerozhodnuto", 1], ["v", 3, "brána", 0, 0, "bez hlasů", 1],
                          ["u", "Vela", 2, 1, None, None, None], ["u", "Orm", 2, 1, None, None, None], ["u", "Lex", 1, 3, None, None, None]], check=PREHLEDY),
               show_rows({"clenove": table("id jmeno", [1, "Ida"], [2, "Ota"]),
                          "zasedani": table("cislo tema", [4, "cla"], [5, "sklad"]),
                          "hlasy": table("zasedani clen volba", [4, 1, "proti"], [5, 1, "pro"])},
                         [["v", 4, "cla", 0, 1, "zamítnuto", 0], ["v", 5, "sklad", 1, 0, "schváleno", 1],
                          ["u", "Ida", 2, 1, None, None, None], ["u", "Ota", 0, 2, None, None, None]], check=PREHLEDY),
               hide_rows({"clenove": table("id jmeno", [1, "Jan"]), "zasedani": table("cislo tema", [1, "klid"]),
                          "hlasy": table("zasedani clen volba", [1, 1, "zdržel"])},
                         [["v", 1, "klid", 0, 0, "nerozhodnuto", 0], ["u", "Jan", 1, 1, None, None, None]], "jen zdržení", check=PREHLEDY),
               hide_rows({"clenove": table("id jmeno", [1, "Eva"], [2, "Iva"]), "zasedani": table("cislo tema", [2, "věže"], [1, "hráz"]),
                          "hlasy": table("zasedani clen volba", [2, 1, "pro"], [2, 2, "pro"])},
                         [["v", 1, "hráz", 0, 0, "bez hlasů", 0], ["v", 2, "věže", 2, 0, "schváleno", 1],
                          ["u", "Eva", 1, 1, None, None, None], ["u", "Iva", 1, 1, None, None, None]], "zasedání zapsaná pozpátku", check=PREHLEDY)],
        hints=[("Spočti nejdřív počty pro jednotlivá zasedání, až potom z nich vyvoď stav a průběžný počet.", "Work out the counts per meeting first, and only then derive the state and the running count."),
               ("Dva mezivýsledky přes WITH a okno přes celé pořadí zasedání. Nezapomeň na zasedání a členy bez hlasů.", "Two intermediate results with WITH and a window over all meetings in order. Do not forget meetings and members without votes.")])

    # ---- malé úlohy polních úkolů

    s.field(17, ("Tabulka hlasy(volba). Vypiš počet hlasů pro.", "Table hlasy(volba). Print the number of votes for (pro)."),
        starter="SELECT COUNT(*) FROM hlasy;\n",
        solution="SELECT COUNT(*) FROM hlasy WHERE volba = 'pro';\n",
        tests=[show_rows({"hlasy": table("volba", ["pro"], ["proti"])}, [[1]]), show_rows({"hlasy": table("volba", ["pro"], ["pro"], ["zdržel"])}, [[2]]), hide_rows({"hlasy": table("volba", ["proti"])}, [[0]])])
    s.field(17, ("Skript má založit tabulku rada (jmeno), do které se prázdné jméno nedostane, a vložit do ní vyplněná jména z tabulky vstup (jmeno).", "The script should create the table rada (jmeno) that refuses an empty name and insert the filled names from the table vstup (jmeno)."),
        starter="CREATE TABLE rada (jmeno TEXT NOT NULL);\nINSERT INTO rada SELECT jmeno FROM vstup;\nSELECT jmeno FROM rada;\n",
        solution="CREATE TABLE rada (jmeno TEXT NOT NULL);\nINSERT OR IGNORE INTO rada SELECT jmeno FROM vstup;\nSELECT jmeno FROM rada;\n",
        tests=[show_rows({"vstup": table("jmeno", ["Vela"], [None])}, [["Vela"]]), show_rows({"vstup": table("jmeno", ["Orm"], ["Lex"])}, [["Orm"], ["Lex"]]), hide_rows({"vstup": table("jmeno", [None])}, [])])
    s.field(17, ("Pohled prehled má vypsat jména z tabulky clen (jmeno, stupen) od nejvyššího stupně, při stejném stupni podle abecedy.", "The view prehled should list the names from the table clen (jmeno, stupen) from the highest rank, equal ranks in alphabetical order."),
        starter="CREATE VIEW prehled AS SELECT jmeno FROM clen ORDER BY stupen;\nSELECT jmeno FROM prehled;\n",
        solution="CREATE VIEW prehled AS SELECT jmeno FROM clen ORDER BY stupen DESC, jmeno;\nSELECT jmeno FROM prehled;\n",
        tests=[query_ordered([["Ida", 2], ["Lex", 4]], ["Lex", "Ida"]), query_ordered([["Vela", 3], ["Orm", 3], ["Brok", 1]], ["Orm", "Vela", "Brok"]),
               query_ordered([["Jan", 1]], ["Jan"], visible=False)])
    s.field(17, ("Po každém vložení do tabulky hlasy (clen) má trigger zapsat do denik (zapis) text jako hlas: Orm. Jména přicházejí z tabulky vstup (clen).", "After every insert into hlasy (clen) the trigger should write a text such as hlas: Orm into denik (zapis). The names come from the table vstup (clen)."),
        starter="CREATE TABLE hlasy (clen TEXT);\nCREATE TABLE denik (zapis TEXT);\nCREATE TRIGGER t AFTER INSERT ON hlasy BEGIN INSERT INTO denik VALUES ('hlas: ' + NEW.clen); END;\nINSERT INTO hlasy SELECT clen FROM vstup;\nSELECT zapis FROM denik;\n",
        solution="CREATE TABLE hlasy (clen TEXT);\nCREATE TABLE denik (zapis TEXT);\nCREATE TRIGGER t AFTER INSERT ON hlasy BEGIN INSERT INTO denik VALUES ('hlas: ' || NEW.clen); END;\nINSERT INTO hlasy SELECT clen FROM vstup;\nSELECT zapis FROM denik;\n",
        tests=[show_rows({"vstup": table("clen", ["Orm"])}, [["hlas: Orm"]]), show_rows({"vstup": table("clen", ["Lex"], ["Ida"])}, [["hlas: Lex"], ["hlas: Ida"]]), hide_rows({"vstup": table("clen")}, [])])
    s.field(17, ("Tabulka body (clen, pocet). Vypiš členy, kteří mají v součtu aspoň 5 bodů, a k nim ten součet.", "Table body (clen, pocet). Print the members with at least 5 points in total, together with that total."),
        starter="SELECT clen, SUM(pocet) FROM body WHERE pocet >= 5 GROUP BY clen;\n",
        solution="SELECT clen, SUM(pocet) FROM body GROUP BY clen HAVING SUM(pocet) >= 5;\n",
        tests=[show_rows({"body": table("clen pocet", ["Ida", 3], ["Ida", 3], ["Lex", 4])}, [["Ida", 6]]), show_rows({"body": table("clen pocet", ["Ota", 5])}, [["Ota", 5]]),
               hide_rows({"body": table("clen pocet", ["Jan", 2], ["Jan", 2])}, [])])


def query_ordered(rows, names, visible=True):
    tables = {"clen": table("jmeno stupen", *rows)}
    expect = [[n] for n in names]
    return show_rows(tables, expect, ordered=True) if visible else hide_rows(tables, expect, ordered=True)

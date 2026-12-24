"""SQL, oblast 13: Kovárna paměti. BEGIN, COMMIT, ROLLBACK a převody mezi účty."""
from kit import code, hide_rows, rule, show_rows, table

UCTY = "SELECT jmeno, zustatek FROM ucty"
BEGIN = rule(r"(?i)\bBEGIN\b", "Převod zapiš jako transakci mezi BEGIN a COMMIT.", "Write the transfer as a transaction between BEGIN and COMMIT.")


def ucty(*rows):
    return table("jmeno zustatek", *rows)


def fill(s):
    s.fix("r13_q01", "melter", ("Oprav: tavba, která se vypařila", "Fix: the melt that evaporated"),
        ("Tavič přenáší kov mezi pecemi v transakci. Tabulka pece má sloupce nazev a kilo a skript přesune 5 kilo z peci A do peci B. Po skončení skriptu ale v pecích leží pořád totéž, jako by se nic nestalo. Oprav to.",
         "The melter moves metal between furnaces inside a transaction. The table pece (furnaces) has the columns nazev (name) and kilo, and the script moves 5 kilos from furnace A to furnace B. But after the script ends both furnaces hold the same as before, as if nothing happened. Fix it."),
        starter=code("""
            BEGIN;
            UPDATE pece SET kilo = kilo - 5 WHERE nazev = 'A';
            UPDATE pece SET kilo = kilo + 5 WHERE nazev = 'B';
        """),
        solution=code("""
            BEGIN;
            UPDATE pece SET kilo = kilo - 5 WHERE nazev = 'A';
            UPDATE pece SET kilo = kilo + 5 WHERE nazev = 'B';
            COMMIT;
        """),
        tests=[show_rows({"pece": table("nazev kilo", ["A", 30], ["B", 2])}, [["A", 25], ["B", 7]], check="SELECT nazev, kilo FROM pece"),
               show_rows({"pece": table("nazev kilo", ["A", 5], ["B", 0])}, [["A", 0], ["B", 5]], check="SELECT nazev, kilo FROM pece"),
               hide_rows({"pece": table("nazev kilo", ["A", 100], ["B", 40], ["C", 7])}, [["A", 95], ["B", 45], ["C", 7]], "třetí pec zůstane netknutá", check="SELECT nazev, kilo FROM pece")],
        hints=[("Co se stane se změnami v transakci, která nikdy neskončí potvrzením?", "What happens to the changes of a transaction that is never confirmed?"),
               ("BEGIN otevírá, něco musí transakci i zavřít a změny uložit.", "BEGIN opens, something has to close the transaction and save the changes.")])

    s.predict("r13_q02", "jeweler", ("Předpověz: zkouška bez následků", "Predict: a trial without consequences"),
        ("Klenotnice zkouší, jak bude vypadat truhla po přesunu kamenů, a potom celý pokus odvolá. ROLLBACK vrátí všechno, co se stalo od BEGIN. Co skript vypíše?",
         "The jeweller tries out what the chest would look like after moving stones and then calls the whole experiment off. ROLLBACK undoes everything that happened since BEGIN. What does the script print?"),
        code("""
            CREATE TABLE truhla (kamen TEXT, kusu INTEGER);
            INSERT INTO truhla VALUES ('rubín', 4), ('opál', 1);
            BEGIN;
            UPDATE truhla SET kusu = kusu - 1;
            DELETE FROM truhla WHERE kusu = 0;
            SELECT COUNT(*), SUM(kusu) FROM truhla;
            ROLLBACK;
            SELECT COUNT(*), SUM(kusu) FROM truhla;
        """), "1|3\n2|5",
        hints=[("První SELECT vidí rozdělanou práci, druhý už stav po odvolání.", "The first SELECT sees the unfinished work, the second the state after calling it off."),
               ("ROLLBACK vrátí i smazaný řádek.", "ROLLBACK brings back even a deleted row.")])

    s.write("r13_q03", "assayer", ("Převod podle příkazu", "A transfer by order"),
        ("Zkoušeč posílá zlato podle příkazu. Tabulka ucty má sloupce jmeno a zustatek, tabulka prikaz má jeden řádek se sloupci od, komu a castka. Převeď částku z prvního účtu na druhý v jedné transakci. Ve změně účtu si hodnoty z příkazu vytáhni poddotazem, třeba (SELECT castka FROM prikaz).",
         "The assayer sends gold on an order. The table ucty (accounts) has the columns jmeno (name) and zustatek (balance), the table prikaz (order) has one row with od (from), komu (to) and castka (amount). Move the amount from the first account to the second in a single transaction. Pull the order's values into the update with a subquery such as (SELECT castka FROM prikaz)."),
        starter=code("""
            BEGIN;

            COMMIT;
        """),
        solution=code("""
            BEGIN;
            UPDATE ucty SET zustatek = zustatek - (SELECT castka FROM prikaz)
            WHERE jmeno = (SELECT od FROM prikaz);
            UPDATE ucty SET zustatek = zustatek + (SELECT castka FROM prikaz)
            WHERE jmeno = (SELECT komu FROM prikaz);
            COMMIT;
        """),
        uses=[BEGIN],
        tests=[show_rows({"ucty": ucty(["Ota", 50], ["Ida", 10], ["Lex", 5]), "prikaz": table("od komu castka", ["Ota", "Ida", 20])},
                         [["Ota", 30], ["Ida", 30], ["Lex", 5]], check=UCTY),
               show_rows({"ucty": ucty(["Brok", 8], ["Anna", 0]), "prikaz": table("od komu castka", ["Brok", "Anna", 8])},
                         [["Brok", 0], ["Anna", 8]], check=UCTY),
               hide_rows({"ucty": ucty(["Sam", 40], ["Eva", 40]), "prikaz": table("od komu castka", ["Sam", "Eva", 0])},
                         [["Sam", 40], ["Eva", 40]], "nulová částka", check=UCTY)],
        hints=[("Jeden převod jsou dvě změny, jedna odečítá a druhá přičítá.", "A transfer is two changes, one subtracts and one adds."),
               ("Komu má která změna patřit, říká WHERE s hodnotou z tabulky prikaz.", "WHERE, with a value from the table prikaz, says which account each change belongs to.")])

    s.modify("r13_q04", "memsmith", ("Uprav: převod s poplatkem cechu", "Modify: a transfer with a guild fee"),
        ("Mistr Brok vybírá za převod zlata poplatek 2 zlaťáky. Zaplatí ho odesílatel navíc k posílané částce a přijde na účet Cech. Uprav převod tak, aby se poplatek strhl jen jednou a součet všech zůstatků se nezměnil. Tabulky: ucty (jmeno, zustatek) a prikaz (od, komu, castka).",
         "Master Brok charges a 2 coin fee for moving gold. The sender pays it on top of the sent amount and it goes to the account Cech (guild). Change the transfer so the fee is taken just once and the sum of all balances stays the same. Tables: ucty (jmeno, zustatek) and prikaz (od, komu, castka)."),
        starter=code("""
            BEGIN;
            UPDATE ucty SET zustatek = zustatek - (SELECT castka FROM prikaz)
            WHERE jmeno = (SELECT od FROM prikaz);
            UPDATE ucty SET zustatek = zustatek + (SELECT castka FROM prikaz)
            WHERE jmeno = (SELECT komu FROM prikaz);
            COMMIT;
        """),
        solution=code("""
            BEGIN;
            UPDATE ucty SET zustatek = zustatek - (SELECT castka + 2 FROM prikaz)
            WHERE jmeno = (SELECT od FROM prikaz);
            UPDATE ucty SET zustatek = zustatek + (SELECT castka FROM prikaz)
            WHERE jmeno = (SELECT komu FROM prikaz);
            UPDATE ucty SET zustatek = zustatek + 2 WHERE jmeno = 'Cech';
            COMMIT;
        """),
        uses=[BEGIN],
        tests=[show_rows({"ucty": ucty(["Ota", 50], ["Ida", 10], ["Cech", 0]), "prikaz": table("od komu castka", ["Ota", "Ida", 20])},
                         [["Ota", 28], ["Ida", 30], ["Cech", 2]], check=UCTY),
               show_rows({"ucty": ucty(["Brok", 12], ["Anna", 1], ["Cech", 9]), "prikaz": table("od komu castka", ["Brok", "Anna", 10])},
                         [["Brok", 0], ["Anna", 11], ["Cech", 11]], check=UCTY),
               hide_rows({"ucty": ucty(["Sam", 7], ["Eva", 2], ["Cech", 1]), "prikaz": table("od komu castka", ["Sam", "Cech", 3])},
                         [["Sam", 2], ["Eva", 2], ["Cech", 6]], "platba samotnému cechu", check=UCTY)],
        hints=[("Kolik zlata zmizí odesílateli a kde se objeví?", "How much gold leaves the sender, and where does it show up?"),
               ("Poplatek je třetí změna uvnitř téže transakce.", "The fee is a third change inside the same transaction.")])

    s.fix("r13_q05", "assayer", ("Oprav: zlato ze vzduchu", "Fix: gold out of thin air"),
        ("Zkoušeč chce, aby převod proběhl jen tehdy, když má odesílatel dost. Když nemá, nezmění se nic. Jenže skript příjemci částku stejně přičte a zlato vznikne z ničeho. Odesílatel a příjemce jsou vždy dva různé účty. Tabulky: ucty (jmeno, zustatek) a prikaz (od, komu, castka). Oprav ho.",
         "The assayer wants a transfer to happen only if the sender has enough. If not, nothing should change. But the script still adds gold to the receiver and gold appears out of nowhere. The sender and the receiver are always two different accounts. Tables: ucty (jmeno, zustatek) and prikaz (od, komu, castka). Fix it."),
        starter=code("""
            BEGIN;
            UPDATE ucty SET zustatek = zustatek - (SELECT castka FROM prikaz)
            WHERE jmeno = (SELECT od FROM prikaz) AND zustatek >= (SELECT castka FROM prikaz);
            UPDATE ucty SET zustatek = zustatek + (SELECT castka FROM prikaz)
            WHERE jmeno = (SELECT komu FROM prikaz);
            COMMIT;
        """),
        solution=code("""
            BEGIN;
            UPDATE ucty SET zustatek = zustatek + (SELECT castka FROM prikaz)
            WHERE jmeno = (SELECT komu FROM prikaz)
              AND (SELECT zustatek FROM ucty WHERE jmeno = (SELECT od FROM prikaz)) >= (SELECT castka FROM prikaz);
            UPDATE ucty SET zustatek = zustatek - (SELECT castka FROM prikaz)
            WHERE jmeno = (SELECT od FROM prikaz) AND zustatek >= (SELECT castka FROM prikaz);
            COMMIT;
        """),
        tests=[show_rows({"ucty": ucty(["Ota", 30], ["Ida", 5]), "prikaz": table("od komu castka", ["Ota", "Ida", 12])}, [["Ota", 18], ["Ida", 17]], check=UCTY),
               show_rows({"ucty": ucty(["Lex", 4], ["Brok", 9]), "prikaz": table("od komu castka", ["Lex", "Brok", 7])}, [["Lex", 4], ["Brok", 9]], check=UCTY),
               hide_rows({"ucty": ucty(["Sam", 6], ["Eva", 0]), "prikaz": table("od komu castka", ["Sam", "Eva", 6])}, [["Sam", 0], ["Eva", 6]], "přesně všechno, co má", check=UCTY),
               hide_rows({"ucty": ucty(["Jan", 0], ["Ema", 3]), "prikaz": table("od komu castka", ["Jan", "Ema", 1])}, [["Jan", 0], ["Ema", 3]], "prázdný účet", check=UCTY)],
        hints=[("Podmínka o penězích platí jen pro první změnu. Druhá se na nic neptá.", "The money condition only guards the first change. The second one asks nothing."),
               ("Obě změny musí záviset na stejném zůstatku a ten se nesmí mezitím přepsat.", "Both changes must depend on the same balance, and it must not be changed in between.")])

    s.write("r13_boss", "memsmith", ("Zkouška: noční uzávěrka", "Trial: the night closing"),
        ("Mistr Brok má tabulku ucty (jmeno, zustatek) a frontu prikazy (cislo, od, komu, castka). Každý účet posílá nejvýš jednou. Proveď v jedné transakci všechny příkazy, na které měl odesílatel dost peněz už na začátku noci, ostatní nech být. Do tabulky odmitnute (cislo INTEGER) zapiš čísla těch odmítnutých. Změny zapisuj tak, aby se účet, na který míří víc příkazů, navýšil o všechny. Zkouška čte ucty a odmitnute.",
         "Master Brok has a table ucty (jmeno, zustatek) and a queue prikazy (cislo, od, komu, castka). Every account sends at most once. In a single transaction carry out all orders for which the sender had enough money already at the start of the night, leave the rest alone. Write the numbers of the rejected ones into a table odmitnute (cislo INTEGER). An account that receives several orders must grow by all of them. The test reads ucty and odmitnute."),
        starter=code("""
            CREATE TABLE odmitnute (cislo INTEGER);

            BEGIN;

            COMMIT;
        """),
        solution=code("""
            CREATE TABLE odmitnute (cislo INTEGER);

            BEGIN;
            INSERT INTO odmitnute
            SELECT p.cislo FROM prikazy AS p
            JOIN ucty AS u ON u.jmeno = p.od
            WHERE u.zustatek < p.castka;

            CREATE TABLE zmeny (jmeno TEXT, o INTEGER);
            INSERT INTO zmeny
            SELECT od, -castka FROM prikazy WHERE cislo NOT IN (SELECT cislo FROM odmitnute);
            INSERT INTO zmeny
            SELECT komu, castka FROM prikazy WHERE cislo NOT IN (SELECT cislo FROM odmitnute);

            UPDATE ucty SET zustatek = zustatek +
                COALESCE((SELECT SUM(o) FROM zmeny AS z WHERE z.jmeno = ucty.jmeno), 0);
            COMMIT;
        """),
        uses=[BEGIN],
        tests=[show_rows({"ucty": ucty(["Ota", 20], ["Ida", 5], ["Lex", 0]), "prikazy": table("cislo od komu castka", [1, "Ota", "Lex", 15], [2, "Ida", "Lex", 9])},
                         [["Ota", 5], ["Ida", 5], ["Lex", 15], ["odmítnuto 2", None]], check="SELECT jmeno, zustatek FROM ucty UNION ALL SELECT 'odmítnuto ' || cislo, NULL FROM odmitnute"),
               show_rows({"ucty": ucty(["Brok", 10], ["Anna", 10], ["Cech", 0]), "prikazy": table("cislo od komu castka", [1, "Brok", "Cech", 10], [2, "Anna", "Cech", 3])},
                         [["Brok", 0], ["Anna", 7], ["Cech", 13]], check="SELECT jmeno, zustatek FROM ucty UNION ALL SELECT 'odmítnuto ' || cislo, NULL FROM odmitnute"),
               hide_rows({"ucty": ucty(["Sam", 0], ["Eva", 50]), "prikazy": table("cislo od komu castka", [1, "Sam", "Eva", 20], [2, "Eva", "Sam", 20])},
                         [["Sam", 20], ["Eva", 30], ["odmítnuto 1", None]], "peníze dorazí až po rozhodnutí",
                         check="SELECT jmeno, zustatek FROM ucty UNION ALL SELECT 'odmítnuto ' || cislo, NULL FROM odmitnute"),
               hide_rows({"ucty": ucty(["Jan", 4]), "prikazy": table("cislo od komu castka")},
                         [["Jan", 4]], "žádný příkaz", check="SELECT jmeno, zustatek FROM ucty UNION ALL SELECT 'odmítnuto ' || cislo, NULL FROM odmitnute")],
        hints=[("Rozhodni o všech příkazech dřív, než začneš měnit zůstatky.", "Decide on every order before you start changing balances."),
               ("Sečti si pro každý účet všechny jeho přírůstky a úbytky a uplatni je jednou.", "Add up each account's gains and losses and apply them once.")])

    # ---- malé úlohy polních úkolů

    s.field(13, ("Tabulka kov (nazev, kilo). Přidej 2 kila mědi a změnu ulož.", "Table kov (nazev, kilo). Add 2 kilos of copper and save the change."),
        starter="BEGIN;\nUPDATE kov SET kilo = kilo + 2 WHERE nazev = 'měď';\nROLLBACK;\n",
        solution="BEGIN;\nUPDATE kov SET kilo = kilo + 2 WHERE nazev = 'měď';\nCOMMIT;\n",
        tests=[show_rows({"kov": table("nazev kilo", ["měď", 1])}, [["měď", 3]], check="SELECT nazev, kilo FROM kov"),
               show_rows({"kov": table("nazev kilo", ["měď", 10], ["cín", 4])}, [["měď", 12], ["cín", 4]], check="SELECT nazev, kilo FROM kov"),
               hide_rows({"kov": table("nazev kilo", ["měď", 0])}, [["měď", 2]], check="SELECT nazev, kilo FROM kov")])
    s.field(13, ("Vyzkoušej smazání všech řádků a vrať ho zpět. Tabulka zapisy (text).", "Try deleting every row and take it back. Table zapisy (text)."),
        starter="BEGIN;\nDELETE FROM zapisy;\nCOMMIT;\n",
        solution="BEGIN;\nDELETE FROM zapisy;\nROLLBACK;\n",
        tests=[show_rows({"zapisy": table("text", ["a"], ["b"])}, [["a"], ["b"]], check="SELECT text FROM zapisy"),
               show_rows({"zapisy": table("text", ["x"])}, [["x"]], check="SELECT text FROM zapisy"),
               hide_rows({"zapisy": table("text")}, [], check="SELECT text FROM zapisy")])
    s.field(13, ("V tabulce sklad (kusy) uber 1 kus, ale jen když tam nějaký je.", "In the stock table sklad(kusy) take 1 piece away, but only if there is one."),
        starter="UPDATE sklad SET kusy = kusy - 1;\nSELECT kusy FROM sklad;\n",
        solution="UPDATE sklad SET kusy = kusy - 1 WHERE kusy > 0;\nSELECT kusy FROM sklad;\n",
        tests=[show_rows({"sklad": table("kusy", [3])}, [[2]]), show_rows({"sklad": table("kusy", [0])}, [[0]]), hide_rows({"sklad": table("kusy", [1])}, [[0]])])
    s.field(13, ("Přesuň 3 z účtu A na účet B v tabulce ucet (kdo, castka). Obě změny v transakci.", "Move 3 from account A to account B in the table ucet (kdo, castka). Both changes in a transaction."),
        starter="BEGIN;\nUPDATE ucet SET castka = castka - 3 WHERE kdo = 'A';\nUPDATE ucet SET castka = castka - 3 WHERE kdo = 'B';\nCOMMIT;\n",
        solution="BEGIN;\nUPDATE ucet SET castka = castka - 3 WHERE kdo = 'A';\nUPDATE ucet SET castka = castka + 3 WHERE kdo = 'B';\nCOMMIT;\n",
        tests=[show_rows({"ucet": table("kdo castka", ["A", 10], ["B", 0])}, [["A", 7], ["B", 3]], check="SELECT kdo, castka FROM ucet"),
               show_rows({"ucet": table("kdo castka", ["A", 3], ["B", 8])}, [["A", 0], ["B", 11]], check="SELECT kdo, castka FROM ucet"),
               hide_rows({"ucet": table("kdo castka", ["A", 20], ["B", 20], ["C", 1])}, [["A", 17], ["B", 23], ["C", 1]], check="SELECT kdo, castka FROM ucet")])
    s.field(13, ("Do tabulky denik (zapis) přidej v transakci slovo hotovo. Změny se nesmí ztratit.", "Add the word hotovo to the table denik (zapis) in a transaction. The change must not be lost."),
        starter="BEGIN;\nINSERT INTO denik VALUES ('hotovo');\n",
        solution="BEGIN;\nINSERT INTO denik VALUES ('hotovo');\nCOMMIT;\n",
        tests=[show_rows({"denik": table("zapis", ["start"])}, [["start"], ["hotovo"]], check="SELECT zapis FROM denik"),
               show_rows({"denik": table("zapis")}, [["hotovo"]], check="SELECT zapis FROM denik"),
               hide_rows({"denik": table("zapis", ["a"], ["b"])}, [["a"], ["b"], ["hotovo"]], check="SELECT zapis FROM denik")])

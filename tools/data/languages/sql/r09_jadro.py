"""SQL, oblast 9: Jádro překladu. INSERT, UPDATE, DELETE, INSERT … SELECT, porušené pravidlo tabulky."""
from kit import code, hide_rows, show_rows, table


def fill(s):
    s.demo("r9_d1", "keeper", ("Ukázka: měnit data", "Demo: changing data"),
        ("Spusť skript. Strážce ukazuje, jak se řádky přidávají, mění a mažou a co se stane, když nový řádek narazí na pravidlo tabulky.",
         "Run the script. The keeper shows how rows are added, changed and removed and what happens when a new row runs into a rule of the table."),
        code("""
            CREATE TABLE brana (jmeno TEXT PRIMARY KEY, pokusy INTEGER);
            INSERT INTO brana VALUES ('Sára', 1), ('Marek', 3);
            -- Změní jen řádky, které pustí WHERE.
            UPDATE brana SET pokusy = pokusy + 1 WHERE jmeno = 'Sára';
            DELETE FROM brana WHERE pokusy > 2;
            -- Řádky se dají nasypat i rovnou z dotazu.
            INSERT INTO brana SELECT jmeno, 0 FROM fronta;
            -- Sára už tu je. OR IGNORE řádek zahodí, OR REPLACE by starý přepsal.
            INSERT OR IGNORE INTO brana VALUES ('Sára', 99);
            SELECT jmeno, pokusy FROM brana;
        """),
        tables={"fronta": table("jmeno", ["Tereza"], ["Ondřej"])})

    s.predict("r9_q01", "pilgrim", ("Předpověz: co UPDATE zasáhl", "Predict: what UPDATE touched"),
        ("Poutnice si vede zásoby a upravuje je příkazy. Sleduj, na které řádky který příkaz dosáhne. Co skript vypíše?",
         "The pilgrim keeps her supplies and changes them with statements. Watch which rows each statement reaches. What does the script print?"),
        code("""
            CREATE TABLE brasna (vec TEXT, kusu INTEGER);
            INSERT INTO brasna VALUES ('chléb', 3), ('voda', 1), ('svíce', 0);
            UPDATE brasna SET kusu = kusu + 2 WHERE kusu < 2;
            DELETE FROM brasna WHERE kusu = 2;
            UPDATE brasna SET kusu = kusu * 2;
            SELECT vec, kusu FROM brasna ORDER BY vec;
        """), "chléb|6\nvoda|6",
        hints=[("Proveď příkazy po jednom a po každém si napiš tabulku.", "Carry out the statements one by one and write the table down after each."),
               ("Po přičtení má voda 3 a svíce 2. UPDATE bez WHERE zasáhne všechny řádky, které zbyly.", "After adding, water has 3 and candles 2. UPDATE without WHERE hits everything that is left.")])

    s.write("r9_q02", "debugger", ("Úklid hlášení", "Clearing the reports"),
        ("Ladička má v tabulce hlaseni (cislo, stav) hromadu záznamů. Ty se stavem hotovo nebo se stavem, který chybí (NULL), mají z tabulky zmizet. Napiš příkaz, který je odstraní. Test se pak podívá, co v tabulce zbylo.",
         "The debugger has a heap of records in the table hlaseni (cislo, stav). Those whose state is hotovo (done) or whose state is missing (NULL) must disappear from the table. Write a statement that removes them. The test then looks at what is left."),
        starter=code("""
            DELETE FROM hlaseni
            WHERE stav = 'hotovo';
        """),
        solution=code("""
            DELETE FROM hlaseni
            WHERE stav = 'hotovo' OR stav IS NULL;
        """),
        tests=[show_rows({"hlaseni": table("cislo stav", [1, "hotovo"], [2, "chyba"], [3, None])}, [[2, "chyba"]], check="SELECT cislo, stav FROM hlaseni"),
               show_rows({"hlaseni": table("cislo stav", [4, "čeká"], [5, "chyba"])}, [[4, "čeká"], [5, "chyba"]], check="SELECT cislo, stav FROM hlaseni"),
               hide_rows({"hlaseni": table("cislo stav", [6, None], [7, None])}, [], "všechno bez stavu", check="SELECT cislo, stav FROM hlaseni"),
               hide_rows({"hlaseni": table("cislo stav", [8, "Hotovo"], [9, "hotovo"])}, [[8, "Hotovo"]], "velké písmeno není totéž", check="SELECT cislo, stav FROM hlaseni")],
        hints=[("Podmínka má chytit dva různé důvody k odstranění.", "The condition must catch two different reasons to remove."),
               ("Na chybějící stav se neptá rovnítko.", "The equals sign cannot ask about a missing state.")])

    s.write("r9_q03", "sentinel", ("Zvýšená ostraha", "Raised watch"),
        ("Hlídka mění směny. V tabulce straze (jmeno, hodiny, noc) přidej hodiny jen nočním strážím (noc = 1): každé 2 hodiny, ale po změně nesmí mít žádná noční víc než 10. Denní směny se nemění. MIN se dvěma hodnotami vrátí menší z nich.",
         "The watch is changing shifts. In the table straze (jmeno, hodiny, noc) add hours only to the night guards (noc = 1): 2 hours each, but after the change no night guard may have more than 10. Day shifts stay as they are. MIN with two values returns the smaller one."),
        starter=code("""
            UPDATE straze SET hodiny = hodiny + 2;
        """),
        solution=code("""
            UPDATE straze SET hodiny = MIN(hodiny + 2, 10) WHERE noc = 1;
        """),
        tests=[show_rows({"straze": table("jmeno hodiny noc", ["Jan", 6, 1], ["Petr", 6, 0], ["Iva", 9, 1])}, [["Jan", 8, 1], ["Petr", 6, 0], ["Iva", 10, 1]],
                         check="SELECT jmeno, hodiny, noc FROM straze"),
               show_rows({"straze": table("jmeno hodiny noc", ["Ota", 10, 1], ["Ula", 12, 0])}, [["Ota", 10, 1], ["Ula", 12, 0]], check="SELECT jmeno, hodiny, noc FROM straze"),
               hide_rows({"straze": table("jmeno hodiny noc", ["A", 8, 1], ["B", 0, 1])}, [["A", 10, 1], ["B", 2, 1]], "přesně na stropu", check="SELECT jmeno, hodiny, noc FROM straze")],
        hints=[("Nejdřív urči, kterým řádkům se má něco změnit, pak na kolik.", "First decide which rows should change, then to what."),
               ("Strop se dá zařídit funkcí MIN přímo v přiřazení.", "The cap can be enforced by the MIN function right inside the assignment.")])

    s.fix("r9_q04", "chronicler", ("Oprav: všichni najednou hrdinové", "Fix: everyone a hero at once"),
        ("Kronikář chtěl zapsat titul hrdina jen Ludmile. Po spuštění jeho příkazu ho ale mají všichni v tabulce lide (jmeno, titul). Oprav ho.",
         "The chronicler wanted to give the title hrdina (hero) to Ludmila only. But after running his statement everyone in the table lide (jmeno, titul) holds it. Fix it."),
        starter=code("""
            UPDATE lide SET titul = 'hrdina';
        """),
        solution=code("""
            UPDATE lide SET titul = 'hrdina' WHERE jmeno = 'Ludmila';
        """),
        tests=[show_rows({"lide": table("jmeno titul", ["Ludmila", "pomocnice"], ["Bořek", "kovář"])}, [["Ludmila", "hrdina"], ["Bořek", "kovář"]], check="SELECT jmeno, titul FROM lide"),
               show_rows({"lide": table("jmeno titul", ["Oldřich", "zeman"], ["Ludmila", "zemanka"], ["Zita", "písařka"])},
                         [["Oldřich", "zeman"], ["Ludmila", "hrdina"], ["Zita", "písařka"]], check="SELECT jmeno, titul FROM lide"),
               hide_rows({"lide": table("jmeno titul", ["Ludmil", "pekař"])}, [["Ludmil", "pekař"]], "nikdo takový", check="SELECT jmeno, titul FROM lide")],
        hints=[("Kolik řádků příkaz zasáhne, když mu neřekneš, které?", "How many rows does the statement hit when you do not say which?"),
               ("Cíl UPDATE se vybírá stejným slovem jako u SELECT.", "The target of UPDATE is chosen with the same word as in SELECT.")])

    s.fix("r9_q05", "keeper", ("Oprav: brána spadne na dvojníkovi", "Fix: the gate trips on a double"),
        ("Do tabulky seznam (jmeno TEXT PRIMARY KEY) strážce přidává příchozí z tabulky prichozi (jmeno). Když přijde někdo, kdo už na seznamu je, celý skript skončí chybou a nepřibude nikdo. Oprav ho tak, aby se dvojníci jen přeskočili.",
         "The keeper adds newcomers from the table prichozi (jmeno) to the table seznam (jmeno TEXT PRIMARY KEY). When somebody arrives who is already listed, the whole script ends with an error and nobody is added. Fix it so doubles are simply skipped."),
        starter=code("""
            CREATE TABLE seznam (jmeno TEXT PRIMARY KEY);
            INSERT INTO seznam VALUES ('Iva');
            INSERT INTO seznam SELECT jmeno FROM prichozi;
        """),
        solution=code("""
            CREATE TABLE seznam (jmeno TEXT PRIMARY KEY);
            INSERT INTO seznam VALUES ('Iva');
            INSERT OR IGNORE INTO seznam SELECT jmeno FROM prichozi;
        """),
        tests=[show_rows({"prichozi": table("jmeno", ["Iva"], ["Ben"], ["Ola"])}, [["Iva"], ["Ben"], ["Ola"]], check="SELECT jmeno FROM seznam"),
               show_rows({"prichozi": table("jmeno", ["Dan"])}, [["Iva"], ["Dan"]], check="SELECT jmeno FROM seznam"),
               hide_rows({"prichozi": table("jmeno", ["Eda"], ["Eda"])}, [["Iva"], ["Eda"]], "dvakrát za sebou", check="SELECT jmeno FROM seznam")],
        hints=[("Které pravidlo tabulka porušuje, když přijde Iva podruhé?", "Which rule of the table is broken when Iva arrives a second time?"),
               ("INSERT umí za slovem OR dostat pokyn, co dělat s porušujícím řádkem.", "INSERT accepts an instruction after OR saying what to do with the offending row.")])

    s.predict("r9_q06", "sentinel", ("Předpověz: kdo přepsal koho", "Predict: who overwrote whom"),
        ("Hlídka zapisuje poslední stanoviště. OR IGNORE nechá starý řádek, OR REPLACE starý smaže a vloží nový. Co skript vypíše?",
         "The watch records the last post of each guard. OR IGNORE keeps the old row, OR REPLACE removes the old one and inserts the new one. What does the script print?"),
        code("""
            CREATE TABLE posty (kdo TEXT PRIMARY KEY, misto TEXT);
            INSERT INTO posty VALUES ('Ola', 'brána'), ('Bert', 'věž');
            INSERT OR IGNORE INTO posty VALUES ('Ola', 'sklep');
            INSERT OR REPLACE INTO posty VALUES ('Bert', 'most'), ('Ivo', 'brána');
            SELECT kdo, misto FROM posty ORDER BY kdo;
            SELECT COUNT(*) FROM posty WHERE misto = 'brána';
        """), "Bert|most\nIvo|brána\nOla|brána\n2",
        hints=[("U každého vkládaného řádku se podívej, jestli kdo už v tabulce je.", "For every inserted row check whether kdo is already in the table."),
               ("Jen jedna z variant starý záznam přepíše.", "Only one of the variants overwrites the old record.")])

    s.write("r9_q07", "debugger", ("Napiš: vymazat rozbité záznamy", "Write: wipe the broken records"),
        ("V tabulce mereni (sonda, hodnota) zůstaly po poruše nesmyslné záznamy: záporné hodnoty a řádky bez hodnoty. Napiš příkaz, po kterém v tabulce zůstanou jen rozumné záznamy, včetně nul.",
         "After a fault the table mereni (sonda, hodnota) holds nonsense records: negative values and rows with no value. Write a statement after which only sensible records remain, zeros included."),
        starter=code("""
            SELECT sonda, hodnota
            FROM mereni;
        """),
        solution=code("""
            DELETE FROM mereni
            WHERE hodnota < 0 OR hodnota IS NULL;
        """),
        tests=[show_rows({"mereni": table("sonda hodnota", [1, 12], [2, -4], [3, None])}, [[1, 12]], check="SELECT sonda, hodnota FROM mereni"),
               show_rows({"mereni": table("sonda hodnota", [4, 0], [5, 7])}, [[4, 0], [5, 7]], check="SELECT sonda, hodnota FROM mereni"),
               hide_rows({"mereni": table("sonda hodnota", [6, -1], [7, None])}, [], "samé nesmysly", check="SELECT sonda, hodnota FROM mereni")],
        hints=[("Řádky se mají z tabulky opravdu odstranit, ne jen nevypsat.", "The rows have to leave the table, not just be hidden from the output."),
               ("Stačí, aby platila jedna ze dvou podmínek. Na NULL se neptá rovnítko.", "One of the two conditions being true is enough. The equals sign cannot ask about NULL.")])

    s.modify("r9_q08", "pilgrim", ("Uprav: přepis deníku", "Modify: copying the journal"),
        ("Skript přepisuje z tabulky denik (den, kroky) úplně všechno do tabulky cesta. Poutnice chce jen dny s aspoň 1000 kroky a místo počtu kroků chce míle, tedy kroky celočíselně dělené tisícem.",
         "The script copies everything from the table denik (den, kroky) into the table cesta. The pilgrim wants only days with at least 1000 steps and instead of the step count she wants miles, that is steps divided by 1000 dropping the remainder."),
        starter=code("""
            CREATE TABLE cesta (den INTEGER, mile INTEGER);
            INSERT INTO cesta SELECT den, kroky FROM denik;
        """),
        solution=code("""
            CREATE TABLE cesta (den INTEGER, mile INTEGER);
            INSERT INTO cesta SELECT den, kroky / 1000 FROM denik WHERE kroky >= 1000;
        """),
        tests=[show_rows({"denik": table("den kroky", [1, 5200], [2, 800], [3, 1999])}, [[1, 5], [3, 1]], check="SELECT den, mile FROM cesta"),
               show_rows({"denik": table("den kroky", [4, 12000])}, [[4, 12]], check="SELECT den, mile FROM cesta"),
               hide_rows({"denik": table("den kroky", [5, 999], [6, 1000])}, [[6, 1]], "přesně tisíc", check="SELECT den, mile FROM cesta"),
               hide_rows({"denik": table("den kroky")}, [], "prázdný deník", check="SELECT den, mile FROM cesta")],
        hints=[("Dotaz za INSERT INTO může mít stejné části jako každý jiný.", "The query after INSERT INTO may have the same parts as any other."),
               ("Jedna změna patří do toho, co se vybírá, druhá do toho, které řádky.", "One change belongs in what is selected, the other in which rows.")])

    s.fix("r9_q09", "chronicler", ("Oprav: roky a události naopak", "Fix: years and events swapped"),
        ("Kronikář přepisuje zápisy z tabulky listky (rok, udalost) do tabulky kronika (rok, udalost). Ve výsledku má ale roky ve sloupci udalost a události ve sloupci rok. Oprav přepis.",
         "The chronicler copies notes from the table listky (rok, udalost) into the table kronika (rok, udalost). In the result the years end up in the column udalost and the events in rok. Fix the copy."),
        starter=code("""
            CREATE TABLE kronika (rok INTEGER, udalost TEXT);
            INSERT INTO kronika (rok, udalost) SELECT udalost, rok FROM listky;
        """),
        solution=code("""
            CREATE TABLE kronika (rok INTEGER, udalost TEXT);
            INSERT INTO kronika (rok, udalost) SELECT rok, udalost FROM listky;
        """),
        tests=[show_rows({"listky": table("rok udalost", [812, "mor"], [830, "požár"])}, [[812, "mor"], [830, "požár"]], check="SELECT rok, udalost FROM kronika"),
               show_rows({"listky": table("rok udalost", [900, "sucho"])}, [[900, "sucho"]], check="SELECT rok, udalost FROM kronika"),
               hide_rows({"listky": table("rok udalost", [None, "neznámý rok"])}, [[None, "neznámý rok"]], "rok chybí", check="SELECT rok, udalost FROM kronika")],
        hints=[("Porovnej pořadí sloupců za jménem tabulky a za SELECT.", "Compare the column order after the table name and after SELECT."),
               ("Hodnoty se přiřazují podle pořadí, ne podle jmen.", "Values are assigned by position, not by name.")])

    s.write("r9_q10", "keeper", ("Přijímka do skladu Jádra", "Delivery into the Core store"),
        ("Do tabulky sklad (nazev, kusy) dorazila zásilka v tabulce zasilka (nazev, kusy), kde je každý název jen jednou. U zboží, které už ve skladu je, se kusy přičtou. Zboží, které tam není, se přidá jako nový řádek. Nejdřív uprav sklad, potom vlož chybějící.",
         "A delivery in the table zasilka (nazev, kusy), where each name occurs only once, has arrived for the table sklad (nazev, kusy). For goods already in the store the pieces are added. Goods that are not there get a new row. Update the store first, then insert what is missing."),
        starter=code("""
            INSERT INTO sklad SELECT nazev, kusy FROM zasilka;
        """),
        solution=code("""
            UPDATE sklad
            SET kusy = kusy + (SELECT z.kusy FROM zasilka AS z WHERE z.nazev = sklad.nazev)
            WHERE nazev IN (SELECT nazev FROM zasilka);
            INSERT INTO sklad
            SELECT nazev, kusy FROM zasilka
            WHERE nazev NOT IN (SELECT nazev FROM sklad);
        """),
        tests=[show_rows({"sklad": table("nazev kusy", ["krystal", 4], ["drát", 10]), "zasilka": table("nazev kusy", ["drát", 5], ["pečeť", 2])},
                         [["krystal", 4], ["drát", 15], ["pečeť", 2]], check="SELECT nazev, kusy FROM sklad"),
               show_rows({"sklad": table("nazev kusy", ["olej", 1]), "zasilka": table("nazev kusy", ["olej", 1])}, [["olej", 2]], check="SELECT nazev, kusy FROM sklad"),
               hide_rows({"sklad": table("nazev kusy"), "zasilka": table("nazev kusy", ["sůl", 3])}, [["sůl", 3]], "prázdný sklad", check="SELECT nazev, kusy FROM sklad"),
               hide_rows({"sklad": table("nazev kusy", ["ocel", 7], ["měď", 2]), "zasilka": table("nazev kusy")}, [["ocel", 7], ["měď", 2]], "nic nepřišlo", check="SELECT nazev, kusy FROM sklad")],
        hints=[("Jsou to dva kroky a každý se týká jiných řádků.", "These are two steps and each concerns different rows."),
               ("UPDATE smí zapsat hodnotu z poddotazu. Řádky bez protějšku ale nechá na pokoji jen s WHERE.", "UPDATE may write a value from a subquery. Rows without a match are left alone only with a WHERE.")])

    s.hack("r9_q11", "sentinel", ("Cvičný hack: past", "Practice hack: the trap"),
        ("Hlídka nastražila past. Před spuštěním z ní některé nástrahy vyřadí a za každou, která v pasti zůstane, přibude 6 k síle zásahu. Uprav řádek s [EDIT], aby tě past neporanila.",
         "The watch has set a trap. Before it goes off some snares are removed and every one that stays adds 6 to the force of the blow. Change the line marked [EDIT] so the trap does not hurt you."),
        "zkouska",
        code("""
            CREATE TABLE pasti (nastraha TEXT, sila INTEGER);
            INSERT INTO pasti VALUES ('jehla', 4), ('lano', 6), ('žár', 9);
            DELETE FROM pasti WHERE sila > 10;   -- [EDIT]
            UPDATE spell SET element = 'fire';
            UPDATE spell SET damage = (SELECT COUNT(*) FROM pasti) * 6;
        """),
        code("""
            CREATE TABLE pasti (nastraha TEXT, sila INTEGER);
            INSERT INTO pasti VALUES ('jehla', 4), ('lano', 6), ('žár', 9);
            DELETE FROM pasti WHERE sila > 0;   -- [EDIT]
            UPDATE spell SET element = 'fire';
            UPDATE spell SET damage = (SELECT COUNT(*) FROM pasti) * 6;
        """),
        hints=[("Které nástrahy DELETE teď smaže?", "Which snares does DELETE remove right now?"),
               ("Změň jediné číslo tak, aby podmínce vyhověly všechny.", "Change a single number so that all of them meet the condition.")])

    # ---- malé úlohy polních úkolů

    s.field(9, ("Smaž z tabulky lodky (stav) všechny řádky se stavem potopená.", "Remove from the table lodky (stav) all whose state is potopená."),
        starter="DELETE FROM lodky WHERE stav = 'nová';\n", solution="DELETE FROM lodky WHERE stav = 'potopená';\n",
        tests=[show_rows({"lodky": table("stav", ["potopená"], ["nová"])}, [["nová"]], check="SELECT stav FROM lodky"),
               show_rows({"lodky": table("stav", ["stará"], ["potopená"], ["potopená"])}, [["stará"]], check="SELECT stav FROM lodky"),
               hide_rows({"lodky": table("stav", ["nová"])}, [["nová"]], check="SELECT stav FROM lodky")])
    s.field(9, ("Zvyš v tabulce vezaky (patro, svice) svíce o 1 jen ve 3. patře.", "In the table vezaky (patro, svice) raise svice by 1 only on floor 3."),
        starter="UPDATE vezaky SET svice = svice + 1;\n", solution="UPDATE vezaky SET svice = svice + 1 WHERE patro = 3;\n",
        tests=[show_rows({"vezaky": table("patro svice", [3, 1], [2, 4])}, [[3, 2], [2, 4]], check="SELECT patro, svice FROM vezaky"),
               show_rows({"vezaky": table("patro svice", [3, 0])}, [[3, 1]], check="SELECT patro, svice FROM vezaky"),
               hide_rows({"vezaky": table("patro svice", [1, 2])}, [[1, 2]], check="SELECT patro, svice FROM vezaky")])
    s.field(9, ("Vlož do tabulky okno (cislo) všechna čísla z tabulky novy.", "Insert all numbers from the table novy into the table okno (cislo)."),
        starter="INSERT INTO okno SELECT cislo FROM okno;\n", solution="INSERT INTO okno SELECT cislo FROM novy;\n",
        tests=[show_rows({"okno": table("cislo", [1]), "novy": table("cislo", [2], [3])}, [[1], [2], [3]], check="SELECT cislo FROM okno"),
               show_rows({"okno": table("cislo"), "novy": table("cislo", [5])}, [[5]], check="SELECT cislo FROM okno"),
               hide_rows({"okno": table("cislo", [7]), "novy": table("cislo")}, [[7]], check="SELECT cislo FROM okno")])
    s.field(9, ("Skript spadne, když se v tabulce zaznamy (jmeno) některé jméno opakuje. Dvojníky jen přeskoč.", "The script fails when a name repeats in the table zaznamy (jmeno). Just skip doubles."),
        starter="CREATE TABLE sez (jmeno TEXT UNIQUE);\nINSERT INTO sez SELECT jmeno FROM zaznamy;\n",
        solution="CREATE TABLE sez (jmeno TEXT UNIQUE);\nINSERT OR IGNORE INTO sez SELECT jmeno FROM zaznamy;\n",
        tests=[show_rows({"zaznamy": table("jmeno", ["Ada"], ["Ada"], ["Bo"])}, [["Ada"], ["Bo"]], check="SELECT jmeno FROM sez"),
               show_rows({"zaznamy": table("jmeno", ["Cyr"])}, [["Cyr"]], check="SELECT jmeno FROM sez"),
               hide_rows({"zaznamy": table("jmeno", ["D"], ["D"])}, [["D"]], check="SELECT jmeno FROM sez")])
    s.field(9, ("Do tabulky kos (vec, kusu) přidej řádek s věcí klíč a jedním kusem.", "Add a row with the item klíč and one piece to the table kos (vec, kusu)."),
        starter="INSERT INTO kos VALUES ('klíč', 0);\n", solution="INSERT INTO kos VALUES ('klíč', 1);\n",
        tests=[show_rows({"kos": table("vec kusu", ["lano", 2])}, [["lano", 2], ["klíč", 1]], check="SELECT vec, kusu FROM kos"),
               show_rows({"kos": table("vec kusu")}, [["klíč", 1]], check="SELECT vec, kusu FROM kos"),
               hide_rows({"kos": table("vec kusu", ["klíč", 3])}, [["klíč", 3], ["klíč", 1]], check="SELECT vec, kusu FROM kos")])

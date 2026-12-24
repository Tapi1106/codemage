"""SQL, oblast 5: Bažina seznamů. GROUP BY, HAVING, AVG, GROUP_CONCAT."""
from kit import code, hide_rows, show_rows, table


def fill(s):
    s.demo("r5_d1", "witch", ("Ukázka: hromádky", "Demo: little piles"),
        ("Spusť skript. Runa ukazuje, že GROUP BY rozdělí řádky na hromádky se stejnou hodnotou a souhrnné funkce pak počítají každou hromádku zvlášť.",
         "Run the script. Runa shows that GROUP BY splits the rows into piles with the same value and the summary functions then work on each pile separately."),
        code("""
            -- Jedna hromádka pro každou bylinu.
            SELECT bylina, COUNT(*), SUM(gramy) FROM sber GROUP BY bylina ORDER BY bylina;
            -- AVG je průměr hromádky.
            SELECT bylina, AVG(gramy) FROM sber GROUP BY bylina ORDER BY bylina;
            -- HAVING vyhodí celé hromádky, WHERE jen jednotlivé řádky.
            SELECT bylina FROM sber GROUP BY bylina HAVING COUNT(*) > 1 ORDER BY bylina;
            -- GROUP_CONCAT slepí hodnoty hromádky do jednoho textu.
            SELECT bylina, GROUP_CONCAT(kdo, ', ') FROM sber GROUP BY bylina ORDER BY bylina;
        """),
        tables={"sber": table("kdo bylina gramy", ["Runa", "rdesno", 30], ["Jitka", "puškvorec", 80], ["Runa", "puškvorec", 40], ["Jitka", "rdesno", 10], ["Bela", "blatouch", 25])})

    s.predict("r5_q01", "fisher", ("Předpověz: co vytáhla síť", "Predict: what the net pulled up"),
        ("Rybář si nechal sečíst úlovek podle druhů. ORDER BY druh seřadí hromádky podle abecedy. Co skript vypíše?",
         "The fisher had his catch added up by species. ORDER BY druh sorts the piles alphabetically. What does the script print?"),
        code("""
            SELECT druh, COUNT(*), SUM(vaha)
            FROM ulovek
            GROUP BY druh
            ORDER BY druh;
        """), "kapr|2|7\nokoun|3|3\nsumec|1|12",
        tables={"ulovek": table("druh vaha", ["okoun", 1], ["kapr", 3], ["sumec", 12], ["okoun", 1], ["kapr", 4], ["okoun", 1])},
        hints=[("Rozděl si řádky na hromádky podle druhu.", "Split the rows into piles by species."),
               ("COUNT u hromádky počítá ryby, SUM sčítá jejich váhy.", "COUNT of a pile counts the fish, SUM adds their weights.")])

    s.write("r5_q02", "trader", ("Pytlíky podle bylin", "Sacks by herb"),
        ("Obchodník vykupuje byliny po hrstech a večer chce vědět, kolik gramů má od každé. V tabulce vykup jsou sloupce bylina a gramy. Vypiš pro každou bylinu její jméno a součet gramů.",
         "The trader buys herbs by the handful and in the evening wants to know how many grams of each he has. The table vykup has the columns bylina (herb) and gramy (grams). For every herb print its name and the total of grams."),
        starter=code("""
            SELECT bylina, gramy
            FROM vykup;
        """),
        solution=code("""
            SELECT bylina, SUM(gramy)
            FROM vykup
            GROUP BY bylina;
        """),
        tests=[show_rows({"vykup": table("bylina gramy", ["šalvěj", 20], ["máta", 15], ["šalvěj", 35])}, [["šalvěj", 55], ["máta", 15]]),
               show_rows({"vykup": table("bylina gramy", ["rdesno", 5], ["rdesno", 6], ["rdesno", 7])}, [["rdesno", 18]]),
               hide_rows({"vykup": table("bylina gramy")}, [], "nic nevykoupil"),
               hide_rows({"vykup": table("bylina gramy", ["a", 1], ["b", 2], ["c", 3])}, [["a", 1], ["b", 2], ["c", 3]], "každá jen jednou")],
        hints=[("Kolik řádků má mít výsledek? Jeden pro každou různou bylinu.", "How many rows should the result have? One for each different herb."),
               ("GROUP BY za FROM udělá hromádky a SUM sečte každou zvlášť.", "GROUP BY after FROM makes the piles and SUM adds each one separately.")])

    s.blanks("r5_q03", "witch", ("Doplň: přísady, které nestačí", "Fill in: ingredients running short"),
        ("Runa zapisuje do tabulky spiz každý sáček přísady a jeho váhu. Chce názvy přísad, kterých má ve všech sáčcích dohromady méně než 50 gramů. Doplň dotaz.",
         "Runa writes every sachet of an ingredient and its weight into the table spiz (columns prisada and gramy). She wants the names of the ingredients of which all sachets together hold less than 50 grams. Complete the query."),
        starter=code("""
            SELECT prisada
            FROM spiz
            ____ BY prisada
            ____ SUM(gramy) < 50;
        """),
        solution=code("""
            SELECT prisada
            FROM spiz
            GROUP BY prisada
            HAVING SUM(gramy) < 50;
        """),
        tests=[show_rows({"spiz": table("prisada gramy", ["popel", 30], ["sliz", 10], ["popel", 40], ["sliz", 20])}, [["sliz"]]),
               show_rows({"spiz": table("prisada gramy", ["kosti", 49], ["mech", 5], ["mech", 6])}, [["kosti"], ["mech"]]),
               hide_rows({"spiz": table("prisada gramy", ["sůl", 25], ["sůl", 25], ["led", 49])}, [["led"]], "přesně padesát")],
        hints=[("První mezera dělá hromádky, druhá mezi nimi vybírá.", "The first gap makes piles, the second picks among them."),
               ("Podmínka o celé hromádce nepatří do WHERE, má vlastní slovo.", "A condition about a whole pile does not belong in WHERE, it has its own word.")])

    s.fix("r5_q04", "runesmith", ("Oprav: jeden řádek za všechny runy", "Fix: one row for all runes"),
        ("Runař chce vědět, kolik run má od každého materiálu. Jeho dotaz nad tabulkou runy (nazev, material) ale vypíše jen jeden řádek s počtem všech. Oprav ho, ať vypíše materiál a počet run.",
         "The runesmith wants to know how many runes he has of each material. His query on the table runy (nazev, material) prints just one row with the count of them all. Fix it so it prints the material and the number of runes."),
        starter=code("""
            SELECT material, COUNT(*)
            FROM runy;
        """),
        solution=code("""
            SELECT material, COUNT(*)
            FROM runy
            GROUP BY material;
        """),
        tests=[show_rows({"runy": table("nazev material", ["Isa", "kost"], ["Ur", "kámen"], ["Is", "kost"])}, [["kost", 2], ["kámen", 1]]),
               show_rows({"runy": table("nazev material", ["A", "dřevo"], ["B", "dřevo"], ["C", "dřevo"])}, [["dřevo", 3]]),
               hide_rows({"runy": table("nazev material")}, [], "žádné runy")],
        hints=[("COUNT bez dalšího pokynu spočítá celou tabulku jako jednu hromádku.", "Without any other instruction COUNT treats the whole table as one pile."),
               ("Řekni dotazu, podle kterého sloupce má hromádky dělat.", "Tell the query which column to make the piles by.")])

    s.fix("r5_q05", "ferryman", ("Oprav: stálí cestující", "Fix: regular passengers"),
        ("Převozník chce odměnit ty, kdo za měsíc zaplatili dohromady aspoň 10 grošů. Dotaz nad tabulkou plavby (kdo, grose) ale spadne na chybě. Oprav ho, ať vypíše jejich jména a celkovou útratu.",
         "The ferryman wants to reward those who paid at least 10 groats in total this month. The query on the table plavby (kdo, grose) fails with an error. Fix it so it prints their names and total spending."),
        starter=code("""
            SELECT kdo, SUM(grose)
            FROM plavby
            WHERE SUM(grose) >= 10
            GROUP BY kdo;
        """),
        solution=code("""
            SELECT kdo, SUM(grose)
            FROM plavby
            GROUP BY kdo
            HAVING SUM(grose) >= 10;
        """),
        tests=[show_rows({"plavby": table("kdo grose", ["Kuba", 4], ["Dora", 3], ["Kuba", 8], ["Dora", 2])}, [["Kuba", 12]]),
               show_rows({"plavby": table("kdo grose", ["Ada", 11], ["Bert", 15])}, [["Ada", 11], ["Bert", 15]]),
               hide_rows({"plavby": table("kdo grose", ["Ema", 5], ["Ema", 5], ["Oto", 9])}, [["Ema", 10]], "přesně deset")],
        hints=[("Kdy se WHERE rozhoduje, před sestavením hromádek, nebo po něm?", "When does WHERE decide, before the piles are built or after?"),
               ("WHERE vidí jednotlivé řádky, součet hromádky zná až HAVING. To stojí za GROUP BY.", "WHERE sees single rows, only HAVING knows the sum of a pile. It goes after GROUP BY.")])

    s.predict("r5_q06", "witch", ("Předpověz: odvar po lžících", "Predict: brew by the spoonful"),
        ("Runa měřila, jak teplý byl každý kotlík při několika zkouškách. AVG vrací desetinné číslo, takže se vypisuje s tečkou. Co skript vypíše?",
         "Runa measured how warm each cauldron was in several trials. AVG returns a decimal number, so it prints with a dot. What does the script print?"),
        code("""
            SELECT kotlik, AVG(teplota), MAX(teplota)
            FROM mereni
            GROUP BY kotlik
            HAVING COUNT(*) >= 2
            ORDER BY kotlik;
        """), "1|70.0|80\n3|55.5|60",
        tables={"mereni": table("kotlik teplota", [1, 60], [2, 90], [3, 51], [1, 80], [3, 60])},
        hints=[("Nejdřív sestav hromádky podle kotlíku a teprve pak je protřiď.", "First build the piles by cauldron and only then sift them."),
               ("Kotlík s jediným měřením se k výpisu nedostane.", "A cauldron with a single measurement does not reach the printout.")])

    s.write("r5_q07", "fisher", ("Průměrný úlovek", "The average catch"),
        ("Rybáři se hádají, kdo tahá větší ryby. Z tabulky ulovky (rybar, vaha) vypiš pro každého, kdo chytil aspoň tři ryby, jeho jméno a průměrnou váhu zaokrouhlenou na jedno desetinné místo.",
         "The fishers argue about who pulls out bigger fish. From the table ulovky (rybar, vaha) print, for each one who caught at least three fish, the name and the average weight rounded to one decimal place."),
        starter=code("""
            SELECT rybar, AVG(vaha)
            FROM ulovky
            GROUP BY rybar;
        """),
        solution=code("""
            SELECT rybar, ROUND(AVG(vaha), 1)
            FROM ulovky
            GROUP BY rybar
            HAVING COUNT(*) >= 3;
        """),
        tests=[show_rows({"ulovky": table("rybar vaha", ["Jan", 2], ["Jan", 3], ["Petr", 9], ["Jan", 3], ["Petr", 7])}, [["Jan", 2.7]]),
               show_rows({"ulovky": table("rybar vaha", ["Vít", 1], ["Ota", 4], ["Vít", 2], ["Ota", 5], ["Vít", 3], ["Ota", 5])},
                         [["Vít", 2.0], ["Ota", 4.7]]),
               hide_rows({"ulovky": table("rybar vaha", ["Aleš", 6], ["Aleš", 6])}, [], "jen dvě ryby"),
               hide_rows({"ulovky": table("rybar vaha", ["Kuba", 1], ["Kuba", 1], ["Kuba", 2], ["Kuba", 2])}, [["Kuba", 1.5]], "čtyři ryby")],
        hints=[("Potřebuješ dvě různé věci: počet ryb na vyřazení a průměr na výpis.", "You need two different things: the number of fish to filter by and the average to print."),
               ("Podmínka na počet v hromádce patří do HAVING, zaokrouhlení obalí průměr.", "A condition on the pile size goes into HAVING, the rounding wraps around the average.")],
        scene=("Rybář {0} se pyšní průměrem {result} liber.", "The fisher {0} boasts an average of {result} pounds.",
               "Rybář {0} si s průměrem {result} moc nevěří a váží znovu.", "The fisher {0} does not trust an average of {result} and weighs again."))

    s.modify("r5_q08", "trader", ("Uprav: jen zaplacený nákup", "Modify: only what was paid"),
        ("Dotaz sčítá, co si kdo odnesl z krámu. Obchodník teď chce počítat jen zaplacené řádky (zaplaceno = 1) a vypsat jen ty, jejichž zaplacená útrata je přes 20 grošů. Uprav dotaz nad tabulkou nakupy (kdo, cena, zaplaceno).",
         "The query adds up what each person took from the shop. The trader now wants to count only paid rows (zaplaceno = 1) and list only those whose paid total is over 20 groats. Change the query on the table nakupy (kdo, cena, zaplaceno)."),
        starter=code("""
            SELECT kdo, SUM(cena)
            FROM nakupy
            GROUP BY kdo;
        """),
        solution=code("""
            SELECT kdo, SUM(cena)
            FROM nakupy
            WHERE zaplaceno = 1
            GROUP BY kdo
            HAVING SUM(cena) > 20;
        """),
        tests=[show_rows({"nakupy": table("kdo cena zaplaceno", ["Lída", 15, 1], ["Lída", 12, 1], ["Vašek", 30, 0], ["Vašek", 8, 1])}, [["Lída", 27]]),
               show_rows({"nakupy": table("kdo cena zaplaceno", ["Bára", 25, 1], ["Jirka", 22, 1], ["Jirka", 40, 0])}, [["Bára", 25], ["Jirka", 22]]),
               hide_rows({"nakupy": table("kdo cena zaplaceno", ["Zdena", 10, 1], ["Zdena", 10, 1])}, [], "přesně dvacet"),
               hide_rows({"nakupy": table("kdo cena zaplaceno", ["Oto", 50, 0])}, [], "nezaplaceno")],
        hints=[("Jedna podmínka je o jednotlivých řádcích, druhá o celé hromádce.", "One condition is about single rows, the other about a whole pile."),
               ("WHERE stojí před GROUP BY, HAVING za ním.", "WHERE stands before GROUP BY, HAVING after it.")])

    s.parsons("r5_q09", "runesmith", ("Seřaď: kameny na zeď", "Put in order: stones for the wall"),
        ("Runař počítá, ze kterých lomů má aspoň dva kameny s nápisem (napis = 1). Vypsat se má lom a počet, seřazené podle lomu. Seřaď řádky, dva nepatří nikam.",
         "The runesmith counts which quarries gave him at least two inscribed stones (napis = 1). Print the quarry (lom) and the count, sorted by quarry. Put the lines in order, two do not belong."),
        lines=["SELECT lom, COUNT(*)", "FROM kameny", "WHERE napis = 1", "GROUP BY lom", "HAVING COUNT(*) >= 2", "ORDER BY lom;"],
        distractors=["WHERE COUNT(*) >= 2", "HAVING napis = 1"],
        tests=[show_rows({"kameny": table("lom napis", ["Skalka", 1], ["Důl", 1], ["Skalka", 1], ["Důl", 0])}, [["Skalka", 2]], ordered=True),
               show_rows({"kameny": table("lom napis", ["B", 1], ["A", 1], ["B", 1], ["A", 1], ["B", 1])}, [["A", 2], ["B", 3]], ordered=True),
               hide_rows({"kameny": table("lom napis", ["C", 0], ["C", 0], ["C", 1])}, [], "jen jeden popsaný", ordered=True)],
        hints=[("Části dotazu mají pevné pořadí: řádky, hromádky, výběr hromádek a nakonec řazení.", "The parts of a query have a fixed order: rows, piles, choosing piles and sorting last."),
               ("WHERE nepoužívá souhrnné funkce a HAVING se ptá na celou hromádku.", "WHERE uses no summary functions and HAVING asks about the whole pile.")])

    s.write("r5_q10", "witch", ("Zářezy za lahvičky", "A notch for every vial"),
        ("Runa si chce udělat přehled zásob jako zářezy na trámu. V tabulce lahve má každá lahvička svůj řádek a ve sloupci lektvar stojí, co v ní je. Vypiš pro každý lektvar jeho jméno, počet lahviček a čárky, za každou lahvičku jednu a bez mezer, třeba |||.",
         "Runa wants an overview of her stock, like notches on a beam. In the table lahve every vial has its own row and the column lektvar (potion) says what is inside. For every potion print its name, the number of vials and one vertical bar per vial with no spaces, such as |||."),
        starter=code("""
            SELECT lektvar
            FROM lahve;
        """),
        solution=code("""
            SELECT lektvar, COUNT(*), GROUP_CONCAT('|', '')
            FROM lahve
            GROUP BY lektvar;
        """),
        tests=[show_rows({"lahve": table("lektvar", ["spánek"], ["síla"], ["spánek"])}, [["spánek", 2, "||"], ["síla", 1, "|"]]),
               show_rows({"lahve": table("lektvar", ["hojení"], ["hojení"], ["hojení"], ["hojení"])}, [["hojení", 4, "||||"]]),
               hide_rows({"lahve": table("lektvar")}, [], "prázdný sklep")],
        hints=[("Každý lektvar je jedna hromádka a z ní chceš číslo i text.", "Each potion is one pile and you want both a number and a text from it."),
               ("GROUP_CONCAT umí pro každý řádek hromádky zapsat i pevný text a jeho druhý vstup určuje, co stojí mezi nimi.", "GROUP_CONCAT can also write a fixed text for every row of a pile, and its second input decides what stands between them.")])

    s.write("r5_q11", "fisher", ("Nejlepší tůň", "The best pool"),
        ("Rybář chce vědět, do které tůně se má vracet. Tabulka ulovky má sloupce tun a vaha. Vypiš jen název tůně s nejvyšší průměrnou váhou ryb. Žádné dvě tůně nemají průměr stejný. Seřadit hromádky jde i podle souhrnné funkce.",
         "The fisher wants to know which pool to go back to. The table ulovky has the columns tun (pool) and vaha (weight). Print only the name of the pool with the highest average fish weight. No two pools have the same average. Piles can be sorted by a summary function too."),
        starter=code("""
            SELECT tun
            FROM ulovky;
        """),
        solution=code("""
            SELECT tun
            FROM ulovky
            GROUP BY tun
            ORDER BY AVG(vaha) DESC
            LIMIT 1;
        """),
        tests=[show_rows({"ulovky": table("tun vaha", ["mlýnská", 2], ["hluboká", 8], ["mlýnská", 10], ["rákosí", 5])}, [["hluboká"]]),
               show_rows({"ulovky": table("tun vaha", ["a", 3], ["b", 1], ["a", 3], ["b", 2], ["b", 30])}, [["b"]]),
               hide_rows({"ulovky": table("tun vaha", ["velká", 4], ["velká", 4], ["velká", 4], ["malá", 7])}, [["malá"]], "hodně ryb, ale malých"),
               hide_rows({"ulovky": table("tun vaha", ["jediná", 1])}, [["jediná"]], "jedna tůň")],
        hints=[("Nejdřív spočítej průměr každé tůně, pak je porovnej.", "First work out the average of each pool, then compare them."),
               ("Hromádky se dají seřadit a vzít jen první.", "The piles can be sorted and only the first taken.")])

    s.predict("r5_q13", "trader", ("Předpověz: police s lahvičkami", "Predict: shelves of vials"),
        ("Obchodník si sepsal lahvičky na policích. GROUP_CONCAT bez druhého vstupu odděluje hodnoty čárkou bez mezery. Co skript vypíše?",
         "The trader listed the vials on his shelves. GROUP_CONCAT without a second input separates values with a comma and no space. What does the script print?"),
        code("""
            SELECT police, GROUP_CONCAT(barva), SUM(kusu)
            FROM lahvicky
            WHERE kusu > 0
            GROUP BY police
            ORDER BY police;
            SELECT COUNT(DISTINCT police) FROM lahvicky;
        """), "1|rudá,rudá|7\n2|zelená|1\n3",
        tables={"lahvicky": table("police barva kusu", [1, "rudá", 4], [2, "zelená", 1], [3, "bílá", 0], [1, "rudá", 3])},
        hints=[("WHERE vyhodí prázdné lahvičky ještě před hromádkami.", "WHERE drops the empty vials before the piles are built."),
               ("Druhý příkaz se dívá na celou tabulku, i na prázdné.", "The second statement looks at the whole table, empty ones included.")])

    s.hack("r5_q12", "ferryman", ("Cvičný hack: hejno komárů", "Practice hack: swarm of mosquitoes"),
        ("Převozník na tebe vypustí hejna komárů. Kouzlo si je zapíše do tabulky hejna (CREATE TABLE, INSERT), dotazy v závorkách je sečtou po cílech a kouzlo zaútočí na ten cíl, na který jich letí dost. Uprav řádky s [EDIT], aby tě komáři neporanili.",
         "The ferryman sets swarms of mosquitoes on you. The spell writes them into the table hejna (CREATE TABLE, INSERT), queries in parentheses add them up by target and the spell attacks the target with enough of them. Change the lines marked [EDIT] so the mosquitoes do not hurt you."),
        "hejno",
        code("""
            CREATE TABLE hejna (cil, kusy);
            INSERT INTO hejna VALUES ('player', 6), ('guardian', 4), ('player', 5), ('guardian', 3);
            UPDATE spell SET element = 'poison';
            UPDATE spell SET damage = (SELECT MAX(kusy) FROM hejna) * 2;                        -- [EDIT]
            UPDATE spell SET target = (SELECT cil FROM hejna GROUP BY cil HAVING SUM(kusy) > 10);  -- [EDIT]
        """),
        code("""
            CREATE TABLE hejna (cil, kusy);
            INSERT INTO hejna VALUES ('player', 6), ('guardian', 4), ('player', 5), ('guardian', 3);
            UPDATE spell SET element = 'poison';
            UPDATE spell SET damage = (SELECT MAX(kusy) FROM hejna) * 2;                        -- [EDIT]
            UPDATE spell SET target = (SELECT cil FROM hejna GROUP BY cil HAVING SUM(kusy) < 10);  -- [EDIT]
        """),
        hints=[("Sečti komáry zvlášť pro každý cíl a podívej se, který projde přes HAVING.", "Add up the mosquitoes separately for each target and see which one gets past HAVING."),
               ("Stačí obrátit porovnání, aby prošla druhá hromádka.", "Turning the comparison around lets the other pile through.")])

    # ---- malé úlohy polních úkolů

    s.field(5, ("Tabulka pytle: vypiš pro každý druh, kolik je od něj pytlů.", "Table pytle: for every druh print how many sacks hold it."),
        starter="SELECT druh, COUNT(*)\nFROM pytle;\n", solution="SELECT druh, COUNT(*)\nFROM pytle\nGROUP BY druh;\n",
        tests=[show_rows({"pytle": table("druh", ["sůl"], ["mouka"], ["sůl"])}, [["sůl", 2], ["mouka", 1]]),
               show_rows({"pytle": table("druh", ["oves"])}, [["oves", 1]]), hide_rows({"pytle": table("druh")}, [])])
    s.field(5, ("Tabulka sbery: vypiš jména (kdo), která mají víc než jeden zápis.", "Table sbery: print the names (kdo) that have more than one entry."),
        starter="SELECT kdo\nFROM sbery\nGROUP BY kdo\nHAVING COUNT(*) >= 1;\n", solution="SELECT kdo\nFROM sbery\nGROUP BY kdo\nHAVING COUNT(*) > 1;\n",
        tests=[show_rows({"sbery": table("kdo", ["Iva"], ["Jan"], ["Iva"])}, [["Iva"]]),
               show_rows({"sbery": table("kdo", ["A"], ["A"], ["B"], ["B"])}, [["A"], ["B"]]), hide_rows({"sbery": table("kdo", ["C"])}, [])])
    s.field(5, ("Tabulka hloubky: vypiš pro každé misto průměrnou hodnotu metry.", "Table hloubky: for every misto print the average of metry."),
        starter="SELECT misto, SUM(metry)\nFROM hloubky\nGROUP BY misto;\n", solution="SELECT misto, AVG(metry)\nFROM hloubky\nGROUP BY misto;\n",
        tests=[show_rows({"hloubky": table("misto metry", ["brod", 1], ["brod", 2])}, [["brod", 1.5]]),
               show_rows({"hloubky": table("misto metry", ["tůň", 4], ["kal", 6], ["tůň", 8])}, [["tůň", 6.0], ["kal", 6.0]]),
               hide_rows({"hloubky": table("misto metry", ["x", 0])}, [["x", 0.0]])])
    s.field(5, ("Tabulka zvony: spoj všechny hodnoty zvuk pomlčkou, jak zvon vyzvání. V tabulce se opakuje jen jeden zvuk.", "Table zvony: join all values of zvuk with hyphens, the way a bell rings. Only one sound repeats in the table."),
        starter="SELECT GROUP_CONCAT(zvuk)\nFROM zvony;\n", solution="SELECT GROUP_CONCAT(zvuk, '-')\nFROM zvony;\n",
        tests=[show_rows({"zvony": table("zvuk", ["bim"], ["bim"], ["bim"])}, [["bim-bim-bim"]]), show_rows({"zvony": table("zvuk", ["bum"], ["bum"])}, [["bum-bum"]]),
               hide_rows({"zvony": table("zvuk", ["cink"])}, [["cink"]])])
    s.field(5, ("Tabulka mince: vypiš druh mincí, kterých je dohromady (kusy) aspoň 10.", "Table mince: print the druh of coins whose total (kusy) is at least 10."),
        starter="SELECT druh\nFROM mince\nWHERE kusy >= 10\nGROUP BY druh;\n", solution="SELECT druh\nFROM mince\nGROUP BY druh\nHAVING SUM(kusy) >= 10;\n",
        tests=[show_rows({"mince": table("druh kusy", ["groš", 6], ["groš", 5], ["dukát", 2])}, [["groš"]]),
               show_rows({"mince": table("druh kusy", ["tolar", 10])}, [["tolar"]]), hide_rows({"mince": table("druh kusy", ["halíř", 9])}, [])])

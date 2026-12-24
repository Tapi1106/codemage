"""SQL, oblast 1: Vesnice Proměnných. SELECT, výrazy se sloupci, AS, dělení, zbytek a spojování textů."""
from kit import code, hide_rows, show_rows, table


def fill(s):
    s.write("r1_q01", "elder", ("Kolik zbylo v truhle", "What is left in the chest"),
        ("Tabulka truhla má jeden řádek: ve sloupci zlataky je obsah obecní truhly a ve sloupci vedro cena nového vědra ke studni. SELECT vypíše, co za ním stojí, a FROM řekne, ze které tabulky. Místo celého obsahu vypiš, kolik zlaťáků zbude po nákupu.",
         "The table truhla has one row: the column zlataky holds the contents of the village chest and vedro the price of a new well bucket. SELECT prints whatever follows it and FROM says which table to use. Instead of the whole contents, print how many coins are left after the purchase."),
        starter=code("""
            SELECT zlataky
            FROM truhla;
        """),
        solution=code("""
            SELECT zlataky - vedro
            FROM truhla;
        """),
        tests=[show_rows({"truhla": table("zlataky vedro", [52, 17])}, [[35]]),
               show_rows({"truhla": table("zlataky vedro", [30, 12])}, [[18]]),
               hide_rows({"truhla": table("zlataky vedro", [9, 9])}, [[0]], "nezbude nic")],
        hints=[("Se sloupci se počítá jako s čísly. Který sloupec od kterého odečteš?", "You can calculate with columns just like with numbers. Which one do you subtract from which?"),
               ("Za SELECT nemusí stát jen jméno sloupce, může tam být celý výpočet.", "SELECT does not need a bare column name, a whole calculation can stand there.")],
        scene=("Stařešina zavře truhlu: zůstalo v ní {result} zlaťáků.", "The elder closes the chest: {result} coins remain.",
               "Stařešina přepočítává mince. {result}? To přece nesedí.", "The elder recounts the coins. {result}? That can't be right."),
        similar=(("Jablka v sadu", "Apples in the orchard"), "SELECT urodilo - snedeno\nFROM sad;",
                 ("Vezme z každého řádku dva sloupce a vypíše jejich rozdíl.", "It takes two columns from each row and prints their difference.")))

    s.demo("r1_e1", "teacher", ("Ukázka: SELECT jako kalkulačka", "Demo: SELECT as a calculator"),
        ("Spusť hotový skript. Učitel ukazuje, že SELECT počítá i bez tabulky a že dělení má v SQL dvě podoby.",
         "Run the finished script. The teacher shows that SELECT can calculate without a table and that SQL has two kinds of division."),
        code("""
            -- Celé číslo děleno celým číslem je zase celé číslo.
            SELECT 7 / 2;
            -- Zbytek po dělení.
            SELECT 7 % 2;
            -- Stačí jedno desetinné číslo a dělí se přesně.
            SELECT 7 / 2.0;
            -- Víc hodnot na jednom řádku, každá má své jméno.
            SELECT 7 / 2 AS cele, 7 % 2 AS zbytek;
        """))

    s.predict("r1_e2", "teacher", ("Předpověz: svíčky do svícnů", "Predict: candles for candlesticks"),
        ("Učitel rozděluje 23 svíček do svícnů po čtyřech. Hodnoty na jednom řádku odděluje svislá čára, třeba 1|2. Co skript vypíše?",
         "The teacher puts 23 candles into candlesticks of four. Values on one row are separated by a vertical bar, for example 1|2. What does the script print?"),
        "SELECT 23 / 4, 23 % 4;\n", "5|3",
        hints=[("Kolik celých čtveřic se vejde do 23 a kolik svíček zbude?", "How many whole fours fit into 23, and how many candles are left over?")])

    s.modify("r1_e3", "baker", ("Uprav: těsto na celý den", "Modify: dough for the whole day"),
        ("Dotaz vypíše pečivo a kolik kusů je na jednom plechu. Uprav ho, aby místo toho vypsal kusy za celý den. Pekař peče od každého druhu tři plechy a k tomu 2 kusy navíc na ochutnání.",
         "The query prints each pastry and how many pieces fit on one tray. Change it to print the pieces for the whole day instead. The baker makes three trays of every kind plus 2 extra pieces to taste."),
        starter=code("""
            SELECT druh, na_plechu
            FROM pecivo;
        """),
        solution=code("""
            SELECT druh, na_plechu * 3 + 2
            FROM pecivo;
        """),
        tests=[show_rows({"pecivo": table("druh na_plechu", ["rohlík", 20], ["koláč", 12])}, [["rohlík", 62], ["koláč", 38]]),
               show_rows({"pecivo": table("druh na_plechu", ["chléb", 4])}, [["chléb", 14]]),
               hide_rows({"pecivo": table("druh na_plechu", ["preclík", 0], ["houska", 15])}, [["preclík", 2], ["houska", 47]], "prázdný plech")],
        hints=[("Sloupec druh zůstane, změní se jen to, co stojí za čárkou.", "The column druh stays, only the part after the comma changes."),
               ("Dotaz provede stejný výpočet pro každý řádek tabulky. Cyklus nepotřebuješ.", "The query runs the same calculation for every row of the table. You need no loop.")])

    s.blanks("r1_e4", "villager", ("Doplň: cedulky na košíky", "Fill in: labels for the baskets"),
        ("Každý košík na trhu má mít cedulku se jménem majitele a počtem vajec, třeba Anežka: 12. Texty se v SQL lepí k sobě dvěma svislými čarami: 'pod' || 'kova' dá podkova. Doplň, co chybí.",
         "Every basket at the market needs a label with the owner's name and the number of eggs, such as Anežka: 12. SQL glues texts together with two vertical bars: 'pod' || 'kova' gives podkova. Fill in what is missing."),
        starter=code("""
            SELECT majitel ____ ': ' ____ vejce
            FROM kosiky;
        """),
        solution=code("""
            SELECT majitel || ': ' || vejce
            FROM kosiky;
        """),
        tests=[show_rows({"kosiky": table("majitel vejce", ["Anežka", 12], ["Matěj", 7])}, [["Anežka: 12"], ["Matěj: 7"]]),
               show_rows({"kosiky": table("majitel vejce", ["Bára", 30])}, [["Bára: 30"]]),
               hide_rows({"kosiky": table("majitel vejce", ["Ondra", 0])}, [["Ondra: 0"]], "prázdný košík")],
        hints=[("Na obě místa patří totéž znaménko.", "The same operator goes into both places."),
               ("Číslo se při lepení samo změní na text.", "A number turns into text by itself when glued.")])

    s.parsons("r1_e5", "smith", ("Seřaď: řetězy z jedné tyče", "Put in order: chains from one bar"),
        ("Kovář z každé tyče nejdřív uřízne 3 cm ohořelého konce a ze zbytku ková oka po 4 cm. Dotaz vypíše označení tyče a kolik celých ok z ní bude. Seřaď řádky, dva nepatří nikam.",
         "The smith first cuts a burnt 3 cm end off every bar and forges links of 4 cm from the rest. The query prints the bar's mark and how many whole links it gives. Order the lines, two do not belong."),
        lines=["SELECT znacka,", "       (delka - 3) / 4 AS oka", "FROM tyce;"],
        distractors=["       delka - 3 / 4 AS oka", "FROM oka;"],
        tests=[show_rows({"tyce": table("znacka delka", ["A", 43], ["B", 25])}, [["A", 10], ["B", 5]]),
               show_rows({"tyce": table("znacka delka", ["C", 7])}, [["C", 1]]),
               hide_rows({"tyce": table("znacka delka", ["D", 3], ["E", 102])}, [["D", 0], ["E", 24]], "samý ohořelý konec")],
        hints=[("Nejdřív se odřízne, teprve potom dělí. Co to zařídí?", "First you trim, only then you divide. What makes that happen?"),
               ("Za AS je jméno výsledku. Tabulka, ze které se čte, stojí za FROM.", "The name after AS belongs to the result. The table you read from follows FROM.")])

    s.write("r1_q02", "villager", ("Vajíčka na trh", "Eggs for the market"),
        ("Vesničanka má v tabulce kosiky sloupce kdo (kdo košík nese), vejce a cena (za jedno vejce). Cestou se z každého košíku dvě vejce rozbijí. Vypiš pro každý košík, kdo ho nese a kolik utrží za zbylá vejce.",
         "The villager keeps a table kosiky with the columns kdo (who carries the basket), vejce (eggs) and cena (price of one egg). Two eggs from every basket break on the way. For each basket print who carries it and how much the remaining eggs earn."),
        starter=code("""
            -- Dva sloupce výsledku odděl čárkou.
            SELECT kdo
            FROM kosiky;
        """),
        solution=code("""
            SELECT kdo, (vejce - 2) * cena AS trzba
            FROM kosiky;
        """),
        tests=[show_rows({"kosiky": table("kdo vejce cena", ["Anežka", 12, 3], ["Matěj", 8, 4])}, [["Anežka", 30], ["Matěj", 24]]),
               show_rows({"kosiky": table("kdo vejce cena", ["Bára", 5, 2])}, [["Bára", 6]]),
               hide_rows({"kosiky": table("kdo vejce cena", ["Ondra", 2, 5], ["Lída", 3, 1])}, [["Ondra", 0], ["Lída", 1]], "všechno rozbité")],
        hints=[("Spočítej na prstech jeden řádek: 12 vajec, dvě rozbitá, každé za 3.", "Work out one row by hand: 12 eggs, two broken, 3 coins each."),
               ("Násobení má přednost před odčítáním. Závorky to otočí.", "Multiplication goes before subtraction. Parentheses turn that around.")],
        scene=("{0} se vrací z trhu a cinká jí v kapse {result} měďáků.", "{0} comes back from the market with {result} coppers jingling.",
               "{0} čeká {result} měďáků, ale v kapse má jinou sumu.", "{0} expects {result} coppers but the pocket holds a different sum."),
        similar=(("Svíčky do lustrů", "Candles for chandeliers"), "SELECT sal, (ramena - 1) * lustry AS svicky\nFROM hrad;",
                 ("První sloupec se jen opíše, druhý se spočítá z dalších dvou.", "The first column is copied, the second is computed from two others.")))

    s.write("r1_q03", "smith", ("Hřebíky pro stáje", "Nails for the stables"),
        ("Do tabulky staje si kovář zapisuje jméno stáje (jmeno), počet koní (kone) a náhradní hřebíky (rezerva). Kůň má čtyři podkovy a každá drží na šesti hřebících. Vypiš jméno stáje a sloupec hrebiky s počtem hřebíků pro všechny koně i s náhradními. Sloupec výsledku pojmenuješ slovem AS.",
         "In the table staje the smith records the stable's name (jmeno), the number of horses (kone) and spare nails (rezerva). A horse has four shoes and each one takes six nails. Print the stable's name and a column hrebiky with the nails for all horses including the spares. The word AS names a result column."),
        starter=code("""
            SELECT jmeno, kone AS hrebiky
            FROM staje;
        """),
        solution=code("""
            SELECT jmeno, kone * 4 * 6 + rezerva AS hrebiky
            FROM staje;
        """),
        tests=[show_rows({"staje": table("jmeno kone rezerva", ["U brány", 2, 10], ["Na kopci", 1, 0])}, [["U brány", 58], ["Na kopci", 24]]),
               show_rows({"staje": table("jmeno kone rezerva", ["Panská", 5, 30])}, [["Panská", 150]]),
               hide_rows({"staje": table("jmeno kone rezerva", ["Prázdná", 0, 7])}, [["Prázdná", 7]], "stáj bez koní")],
        hints=[("Kolik hřebíků padne na jednoho koně?", "How many nails does one horse take?"),
               ("Rezerva je pro celou stáj, přičte se jednou.", "The spares are for the whole stable, add them once.")],
        scene=("Kovář odváží {result} hřebíků pro stáj {0} a žádný kůň nekulhá.", "The smith weighs out {result} nails for the stable {0} and no horse limps.",
               "Na stáj {0} má padnout {result} hřebíků? Kůň jen nedůvěřivě zafrká.", "{result} nails for the stable {0}? The horse snorts in disbelief."))

    s.fix("r1_q04", "merchant", ("Oprav: cena lokte látky", "Fix: the price per ell"),
        ("Obchodník prodává štůčky látky. Dotaz má u každé vypsat přesnou cenu jednoho lokte i s desetinami, jenže za len chce 2 zlaťáky místo 2.5. Najdi, kde se půlka ztrácí.",
         "The merchant sells bolts of cloth. For each one the query should print the exact price of a single ell including decimals, but for linen it asks 2 coins instead of 2.5. Find out where the half gets lost."),
        starter=code("""
            SELECT latka, cena / lokty AS za_loket
            FROM stucky;
        """),
        solution=code("""
            SELECT latka, cena * 1.0 / lokty AS za_loket
            FROM stucky;
        """),
        tests=[show_rows({"stucky": table("latka cena lokty", ["len", 5, 2], ["vlna", 12, 3])}, [["len", 2.5], ["vlna", 4]]),
               show_rows({"stucky": table("latka cena lokty", ["hedvábí", 30, 4])}, [["hedvábí", 7.5]]),
               hide_rows({"stucky": table("latka cena lokty", ["pytlovina", 1, 4])}, [["pytlovina", 0.25]], "méně než zlaťák"),
               hide_rows({"stucky": table("latka cena lokty", ["sukno", 9, 9])}, [["sukno", 1]])],
        hints=[("Oba sloupce jsou celá čísla. Jak SQL dělí dvě celá čísla?", "Both columns are whole numbers. How does SQL divide two whole numbers?"),
               ("Jedno z čísel musí být desetinné ještě před dělením, třeba po vynásobení 1.0.", "One of the numbers must be a decimal before the division, for example after multiplying by 1.0.")],
        scene=("Za loket látky {0} si obchodník řekne přesně {result}.", "The merchant asks exactly {result} for an ell of {0}.",
               "Obchodník chce {result} a zákazník přepočítává drobné.", "The merchant wants {result} and the customer recounts the change."),
        similar=(("Čtvrtina koláče", "A quarter of a pie"), "SELECT nazev, cena / 4.0 AS ctvrtina\nFROM kolace;",
                 ("Když je v dělení aspoň jedno desetinné číslo, zlomek nezmizí.", "One decimal number in the division is enough to keep the fraction.")))

    s.predict("r1_c1", "merchant", ("Předpověz: dvě cedulky", "Predict: two labels"),
        ("Obchodník zkouší dvě cedulky na med. Jednou hodnoty slepil do jednoho textu, podruhé je dal do dvou sloupců. Co se vypíše?",
         "The merchant tries two labels for honey. First he glued the values into one text, then he put them into two columns. What gets printed?"),
        code("""
            SELECT 'med' || ' ' || 4;
            SELECT 'med', 4;
        """), "med 4\nmed|4",
        hints=[("Čárka dělá další sloupec, dvě svislé čáry lepí texty k sobě.", "A comma makes another column, two vertical bars glue texts together."),
               ("Sloupce na řádku odděluje při výpisu jedna svislá čára.", "In the printout one vertical bar separates the columns of a row.")])

    s.predict("r1_q05", "baker", ("Předpověz: koláče do krabic", "Predict: pies into boxes"),
        ("Pekař balí koláče do krabic po pěti. V tabulce plech je jediný řádek. Co skript vypíše?",
         "The baker packs pies into boxes of five. The table plech has a single row. What does the script print?"),
        code("""
            SELECT 'krabic: ' || (kusu / 5) FROM plech;
            SELECT kusu % 5 AS zbyde FROM plech;
        """), "krabic: 4\n3",
        tables={"plech": table("druh kusu", ["koláč", 23])},
        hints=[("Místo jména sloupce si dosaď jeho hodnotu z tabulky.", "Replace the column name with its value from the table."),
               ("Jméno za AS je nadpis sloupce, do výpisu řádků se nedostane.", "The name after AS is a column heading, it does not appear in the printed rows.")])

    s.puzzle("r1_q06", "well", ("Zámek studny: kamenné váhy", "The well lock: stone scales"),
        ("Na poklopu studny leží váhy. V tabulce vahy je jeden řádek se sloupci leva, prava a zavazi. Poklop se pohne, jen když levá miska převáží pravou i s přidaným závažím. Vypiš 1, když se pohne, jinak 0. Porovnání je v SQL samo číslo: 3 > 2 dá 1 a 2 > 3 dá 0.",
         "Scales lie on the lid of the well. The table vahy has one row with the columns leva (left), prava (right) and zavazi (weight). The lid only moves if the left pan outweighs the right one together with the added weight. Print 1 if it moves, otherwise 0. In SQL a comparison is itself a number: 3 > 2 gives 1 and 2 > 3 gives 0."),
        starter=code("""
            SELECT 0
            FROM vahy;
        """),
        solution=code("""
            SELECT leva > prava + zavazi
            FROM vahy;
        """),
        tests=[show_rows({"vahy": table("leva prava zavazi", [9, 5, 2])}, [[1]]),
               show_rows({"vahy": table("leva prava zavazi", [7, 5, 2])}, [[0]]),
               hide_rows({"vahy": table("leva prava zavazi", [8, 5, 2])}, [[1]], "o jediný kamínek"),
               hide_rows({"vahy": table("leva prava zavazi", [3, 3, 0])}, [[0]], "rovnováha")],
        hints=[("Co všechno tlačí na pravou stranu?", "What pushes down on the right side?"),
               ("Za SELECT může stát celé porovnání, výsledek už je 1, nebo 0.", "A whole comparison can follow SELECT, its result already is 1 or 0.")])

    s.hack("r1_q08", "teacher", ("Cvičný hack: učitelova střela", "Practice hack: the teacher's bolt"),
        ("Učitel na tebe sesílá cvičnou střelu. Kouzlo je tabulka spell s jedním řádkem a příkaz UPDATE v ní přepíše sloupec. Měnit smíš jen řádky s [EDIT]. Uprav je, aby ti střela neublížila, nebo ji pošli zpátky.",
         "The teacher casts a practice bolt at you. The spell is a table called spell with one row, and UPDATE rewrites its column. You may only change the lines marked [EDIT]. Make the bolt harmless or send it back."),
        "cvicne",
        code("""
            UPDATE spell SET element = 'arcane';
            UPDATE spell SET damage = 10;         -- [EDIT]
            UPDATE spell SET target = 'player';   -- [EDIT]
        """),
        code("""
            UPDATE spell SET element = 'arcane';
            UPDATE spell SET damage = 0;         -- [EDIT]
            UPDATE spell SET target = 'player';   -- [EDIT]
        """),
        hints=[("Který sloupec říká, jak moc to bude bolet?", "Which column says how much it will hurt?"),
               ("Cíl může být 'player', nebo 'guardian'.", "The target can be 'player' or 'guardian'.")])

    s.parsons("r1_v1", "guard", ("Rozsypaný rozkaz: kdo stojí kde", "Scattered order: who stands where"),
        ("Rozkaz měl u každého strážného vypsat jméno a text jako věž č. 2. Vítr ho rozházel. Slož ho zpátky, dva řádky nepatří nikam.",
         "The order was meant to print each guard's name and a text such as věž č. 2 (tower no. 2). The wind scattered it. Put it back together, two lines do not belong."),
        lines=["SELECT jmeno,", "       'věž č. ' || vez AS misto", "FROM straze;"],
        distractors=["       'věž č. ' + vez AS misto", "FROM misto;"],
        tests=[show_rows({"straze": table("jmeno vez", ["Vít", 2], ["Hynek", 1])}, [["Vít", "věž č. 2"], ["Hynek", "věž č. 1"]]),
               show_rows({"straze": table("jmeno vez", ["Radka", 4])}, [["Radka", "věž č. 4"]]),
               hide_rows({"straze": table("jmeno vez", ["Beneš", 10])}, [["Beneš", "věž č. 10"]])],
        hints=[("Plus v SQL sčítá čísla. Texty se spojují jinak.", "Plus adds numbers in SQL. Texts are joined in a different way.")])

    s.fix("r1_v2", "smith", ("Oprav: zakázky beze jména", "Fix: orders without a name"),
        ("Dotaz má u každé zakázky vypsat věc a počet nýtů, na každý kus padnou čtyři. Nýty sedí, jenže místo podkovy i mříže stojí všude slovo vec.",
         "For each order the query should print the item and the number of rivets, four per piece. The rivets are right, but instead of a horseshoe or a grate every row says vec."),
        starter=code("""
            SELECT 'vec', kusy * 4 AS nyty
            FROM zakazky;
        """),
        solution=code("""
            SELECT vec, kusy * 4 AS nyty
            FROM zakazky;
        """),
        tests=[show_rows({"zakazky": table("vec kusy", ["podkova", 3], ["mříž", 1])}, [["podkova", 12], ["mříž", 4]]),
               show_rows({"zakazky": table("vec kusy", ["závora", 2])}, [["závora", 8]]),
               hide_rows({"zakazky": table("vec kusy", ["vec", 1], ["kotva", 0])}, [["vec", 4], ["kotva", 0]], "nic k nýtování")],
        hints=[("Porovnej, jak je v dotazu zapsané slovo vec a jak slovo kusy.", "Compare how the word vec is written in the query and how kusy is."),
               ("Co je v apostrofech, je hotový text. Jméno sloupce se píše bez nich.", "Anything in apostrophes is a finished text. A column name is written without them.")],
        similar=(("Kdo má klíče", "Who has the keys"), "SELECT jmeno, 'klíč od věže' AS co\nFROM straze;",
                 ("jmeno je sloupec a na každém řádku se mění. Text v apostrofech je všude stejný.", "jmeno is a column and changes on every row. The text in apostrophes is the same everywhere.")))

    s.write("r1_q09", "elder", ("Opakování: jak dlouho trvá cesta", "Review: how long the journey takes"),
        ("Stařešina měří cesty v minutách, ale pocestní tomu nerozumí. Vypiš z tabulky cesty sloupec cil a text s hodinami a minutami, třeba 2 h 15 min. Cesta pod hodinu začíná 0 h.",
         "The elder measures journeys in minutes, but travellers cannot make sense of it. From the table cesty print the column cil (destination) and a text with hours and minutes, such as 2 h 15 min. A journey under an hour starts with 0 h."),
        starter=code("""
            SELECT cil, minuty || ' min' AS trva
            FROM cesty;
        """),
        solution=code("""
            SELECT cil, (minuty / 60) || ' h ' || (minuty % 60) || ' min' AS trva
            FROM cesty;
        """),
        tests=[show_rows({"cesty": table("cil minuty", ["les", 135], ["hory", 300])}, [["les", "2 h 15 min"], ["hory", "5 h 0 min"]]),
               show_rows({"cesty": table("cil minuty", ["mlýn", 40])}, [["mlýn", "0 h 40 min"]]),
               hide_rows({"cesty": table("cil minuty", ["brána", 60], ["studna", 1])}, [["brána", "1 h 0 min"], ["studna", "0 h 1 min"]], "přesně hodina")],
        hints=[("Kolik celých hodin je ve 135 minutách a kolik minut zbude?", "How many whole hours are in 135 minutes, and how many minutes remain?"),
               ("Lepení || má přednost i před dělením. Každý výpočet dej do vlastních závorek.", "Gluing with || goes even before division. Put each calculation into its own parentheses.")],
        scene=("Na rozcestníku přibyla cedule: {0}, {result}.", "The signpost has a new board: {0}, {result}.",
               "Pocestný čte na rozcestníku {result} a raději se ptá znovu.", "A traveller reads {result} on the signpost and asks again to be sure."))

    s.write("r1_road_lanterns", "road_mender", ("Štěrk do výmolů", "Gravel for the potholes"),
        ("Cestářka má v tabulce vymoly u každé díry místo (misto), délku (delka) a šířku (sirka) v metrech. Na metr čtvereční padnou 3 kbelíky štěrku a na vozík se jich vejde 10. Vypiš misto, kolik plných vozíků je potřeba a kolik kbelíků k tomu zbude donést v ruce.",
         "In the table vymoly the road mender keeps the place (misto), length (delka) and width (sirka) of every pothole in metres. A square metre takes 3 buckets of gravel and a cart holds 10. Print the place, the number of full carts and how many buckets are left to carry by hand."),
        starter=code("""
            SELECT misto, delka * sirka
            FROM vymoly;
        """),
        solution=code("""
            SELECT misto, delka * sirka * 3 / 10 AS voziky, delka * sirka * 3 % 10 AS kbeliky
            FROM vymoly;
        """),
        tests=[show_rows({"vymoly": table("misto delka sirka", ["u mostu", 4, 2], ["za mlýnem", 5, 4])}, [["u mostu", 2, 4], ["za mlýnem", 6, 0]]),
               show_rows({"vymoly": table("misto delka sirka", ["na návsi", 1, 1])}, [["na návsi", 0, 3]]),
               hide_rows({"vymoly": table("misto delka sirka", ["v lese", 7, 3], ["u brány", 3, 1])}, [["v lese", 6, 3], ["u brány", 0, 9]], "vozík se nenaplní")],
        hints=[("Nejdřív si spočítej všechny kbelíky pro jeden výmol.", "First work out all the buckets for one pothole."),
               ("Celé vozíky dá dělení, zbylé kbelíky zbytek po stejném dělení.", "Division gives the full carts, the remainder of the same division the leftover buckets.")])

    s.write("r1_shrine_ward", "field_keeper", ("Ochrana svatyně: které kameny drží", "Shrine ward: which stones hold"),
        ("Runový kámen drží, dokud má světlo aspoň 5 a nemá víc než 2 praskliny. Dvě podmínky spojí slovo AND. Vypiš z tabulky kameny sloupec kamen a vedle 1, když kámen drží, nebo 0, když ne.",
         "A rune stone holds while its light (svetlo) is at least 5 and it has no more than 2 cracks (praskliny). The word AND joins two conditions. From the table kameny print the column kamen and next to it 1 if the stone holds, or 0 if it does not."),
        starter=code("""
            SELECT kamen, svetlo
            FROM kameny;
        """),
        solution=code("""
            SELECT kamen, svetlo >= 5 AND praskliny <= 2 AS drzi
            FROM kameny;
        """),
        tests=[show_rows({"kameny": table("kamen svetlo praskliny", ["severní", 8, 1], ["jižní", 9, 4], ["východní", 3, 0])},
                         [["severní", 1], ["jižní", 0], ["východní", 0]]),
               show_rows({"kameny": table("kamen svetlo praskliny", ["západní", 6, 2])}, [["západní", 1]]),
               hide_rows({"kameny": table("kamen svetlo praskliny", ["střední", 5, 2], ["starý", 4, 3])}, [["střední", 1], ["starý", 0]], "přesně na hranici")],
        hints=[("Aspoň 5 znamená, že pětka ještě stačí.", "At least 5 means that five is still enough."),
               ("Celá spojená podmínka je jedna hodnota, může stát za čárkou jako další sloupec.", "The whole joined condition is a single value, it can follow the comma as another column.")])

    # ---- malé úlohy polních úkolů

    s.field(1, ("Tabulka nakup: cena kusu se nejdřív zlevní o 2 a teprve pak se násobí počtem kusů.", "Table nakup: the price per piece is first lowered by 2 and only then multiplied by the count."),
        starter="SELECT kusy * cena - 2\nFROM nakup;\n",
        solution="SELECT kusy * (cena - 2)\nFROM nakup;\n",
        tests=[show_rows({"nakup": table("kusy cena", [3, 10])}, [[24]]), show_rows({"nakup": table("kusy cena", [1, 5])}, [[3]]),
               hide_rows({"nakup": table("kusy cena", [4, 2])}, [[0]])])
    s.field(1, ("Tabulka vazeni: vypiš průměr dvou vážení i s desetinami.", "Table vazeni: print the average of two weighings including decimals."),
        starter="SELECT (rano + vecer) / 2\nFROM vazeni;\n",
        solution="SELECT (rano + vecer) / 2.0\nFROM vazeni;\n",
        tests=[show_rows({"vazeni": table("rano vecer", [3, 4])}, [[3.5]]), show_rows({"vazeni": table("rano vecer", [10, 20])}, [[15]]),
               hide_rows({"vazeni": table("rano vecer", [0, 1])}, [[0.5]])])
    s.field(1, ("Tabulka zamky: vypiš poslední číslici čísla na zámku.", "Table zamky: print the last digit of the number on the lock."),
        starter="SELECT cislo / 10\nFROM zamky;\n",
        solution="SELECT cislo % 10\nFROM zamky;\n",
        tests=[show_rows({"zamky": table("cislo", [347])}, [[7]]), show_rows({"zamky": table("cislo", [20], [61])}, [[0], [1]]),
               hide_rows({"zamky": table("cislo", [5])}, [[5]])])
    s.field(1, ("Tabulka sipy: vypiš text jako Zbývá 7. Číslo je ve sloupci kusy.", "Table sipy: print a text such as Zbývá 7 (7 left), the number is in the column kusy."),
        starter="SELECT 'Zbývá ' + kusy\nFROM sipy;\n",
        solution="SELECT 'Zbývá ' || kusy\nFROM sipy;\n",
        tests=[show_rows({"sipy": table("kusy", [7])}, [["Zbývá 7"]]), show_rows({"sipy": table("kusy", [12])}, [["Zbývá 12"]]),
               hide_rows({"sipy": table("kusy", [0])}, [["Zbývá 0"]])])
    s.field(1, ("Tabulka runy: vypiš jméno runy a její dvojnásobnou sílu.", "Table runy: print the rune's name and twice its strength."),
        starter="SELECT 'runa', sila * 2\nFROM runy;\n",
        solution="SELECT runa, sila * 2\nFROM runy;\n",
        tests=[show_rows({"runy": table("runa sila", ["oheň", 4], ["led", 6])}, [["oheň", 8], ["led", 12]]),
               show_rows({"runy": table("runa sila", ["blesk", 1])}, [["blesk", 2]]), hide_rows({"runy": table("runa sila", ["stín", 0])}, [["stín", 0]])])
    s.field(1, ("Dotaz neví, odkud sloupec vzít. Vypiš z tabulky lano délku v centimetrech.", "The query does not know where to find the column. Print the length from the table lano in centimetres."),
        starter="SELECT metry * 100;\n",
        solution="SELECT metry * 100\nFROM lano;\n",
        tests=[show_rows({"lano": table("metry", [3])}, [[300]]), show_rows({"lano": table("metry", [12])}, [[1200]]),
               hide_rows({"lano": table("metry", [0])}, [[0]])])

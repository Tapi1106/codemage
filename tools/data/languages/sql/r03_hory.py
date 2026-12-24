"""SQL, oblast 3: Smyčkové hory. ORDER BY, LIMIT, OFFSET, DISTINCT, COUNT, SUM, MIN, MAX."""
from kit import code, hide_rows, show_rows, table


def fill(s):
    s.demo("r3_d1", "sage", ("Ukázka: seřadit, uříznout, spočítat", "Demo: sort, cut, count"),
        ("Spusť skript. Orm jím ukazuje, že SQL projde všechny řádky samo: umí je seřadit, vzít jen začátek a shrnout do pár čísel.",
         "Run the script. Orm uses it to show that SQL walks through all the rows by itself: it can sort them, take just the start and sum them up into a few numbers."),
        code("""
            -- Od nejvyššího vrcholu. Bez DESC by šly od nejnižšího.
            SELECT nazev FROM vrcholy ORDER BY vyska DESC;
            -- Jen první dva řádky.
            SELECT nazev FROM vrcholy ORDER BY vyska DESC LIMIT 2;
            -- Jeden řádek přeskoč a vezmi další.
            SELECT nazev FROM vrcholy ORDER BY vyska DESC LIMIT 1 OFFSET 1;
            -- Kolik jich je, kolik měří dohromady a který je nejnižší.
            SELECT COUNT(*), SUM(vyska), MIN(vyska) FROM vrcholy;
        """),
        tables={"vrcholy": table("nazev vyska", ["Sokol", 1420], ["Orel", 1980], ["Jelen", 1150], ["Vlk", 1610])})

    s.predict("r3_q01", "miner", ("Předpověz: nejtěžší kusy z dolu", "Predict: the heaviest lumps from the mine"),
        ("Horník zapsal nalezené kusy rudy a jejich váhu. ORDER BY řádky seřadí, DESC od největšího, a LIMIT nechá jen zadaný počet. Co skript vypíše?",
         "The miner noted the lumps of ore he found and their weight. ORDER BY sorts the rows, DESC from the largest, and LIMIT keeps only the given number. What does the script print?"),
        code("""
            SELECT ruda, vaha FROM kusy ORDER BY vaha DESC LIMIT 2;
            SELECT ruda FROM kusy ORDER BY vaha LIMIT 1;
        """), "zlato|31\nměď|24\ncín",
        tables={"kusy": table("ruda vaha", ["železo", 18], ["měď", 24], ["cín", 7], ["zlato", 31])},
        hints=[("Nejdřív si celou tabulku seřaď v hlavě, teprve potom z ní odřízni začátek.", "First sort the whole table in your head, then cut off the start."),
               ("Bez DESC se řadí od nejmenšího.", "Without DESC the order goes from the smallest.")],
        similar=(("Nejmladší kozy", "The youngest goats"), "SELECT jmeno\nFROM kozy\nORDER BY vek\nLIMIT 3;",
                 ("Seřadí kozy od nejmladší a vezme první tři.", "It sorts the goats from the youngest and takes the first three.")))

    s.blanks("r3_q02", "shepherd", ("Doplň: dvě nejstarší ovce", "Fill in: the two oldest sheep"),
        ("Pastevkyně chce přes zimu nechat v ohradě dvě nejstarší ovce. Tabulka stado má sloupce jmeno a vek. Doplň dotaz tak, aby vypsal jejich jména, nejstarší první.",
         "The shepherdess wants to keep the two oldest sheep in the pen over winter. The table stado (flock) has the columns jmeno (name) and vek (age). Complete the query so it prints their names, the oldest first."),
        starter=code("""
            SELECT jmeno
            FROM stado
            ____ BY vek ____
            LIMIT 2;
        """),
        solution=code("""
            SELECT jmeno
            FROM stado
            ORDER BY vek DESC
            LIMIT 2;
        """),
        tests=[show_rows({"stado": table("jmeno vek", ["Bělka", 3], ["Huňáč", 9], ["Sněženka", 6])}, [["Huňáč"], ["Sněženka"]], ordered=True),
               show_rows({"stado": table("jmeno vek", ["Vločka", 2], ["Beran", 8], ["Žofka", 1], ["Dáša", 5])}, [["Beran"], ["Dáša"]], ordered=True),
               hide_rows({"stado": table("jmeno vek", ["Samotářka", 4])}, [["Samotářka"]], "jediná ovce", ordered=True)],
        hints=[("První mezera spolu s BY říká, že se bude řadit.", "The first gap together with BY says there will be sorting."),
               ("Nejstarší má nejvyšší číslo, takže se řadí sestupně.", "The oldest has the highest number, so the order is descending.")])

    s.fix("r3_q03", "builder", ("Oprav: trámy na most", "Fix: beams for the bridge"),
        ("Na hlavní oblouk potřebuje stavitel tři nejdelší trámy. Dotaz nad tabulkou tramy (znacka, delka) mu ale přinesl tři nejkratší. Oprav ho, ať vypíše značky od nejdelšího.",
         "For the main arch the builder needs the three longest beams. But the query on the table tramy (znacka, delka) brought him the three shortest. Fix it so it prints the marks starting with the longest."),
        starter=code("""
            SELECT znacka
            FROM tramy
            ORDER BY delka
            LIMIT 3;
        """),
        solution=code("""
            SELECT znacka
            FROM tramy
            ORDER BY delka DESC
            LIMIT 3;
        """),
        tests=[show_rows({"tramy": table("znacka delka", ["T1", 4], ["T2", 12], ["T3", 9], ["T4", 7], ["T5", 15])}, [["T5"], ["T2"], ["T3"]], ordered=True),
               show_rows({"tramy": table("znacka delka", ["A", 20], ["B", 30], ["C", 10], ["D", 25])}, [["B"], ["D"], ["A"]], ordered=True),
               hide_rows({"tramy": table("znacka delka", ["X", 6], ["Y", 11])}, [["Y"], ["X"]], "méně než tři trámy", ordered=True)],
        hints=[("Kterým směrem řadí ORDER BY, když mu nic neřekneš?", "Which way does ORDER BY sort if you tell it nothing?"),
               ("Sestupné pořadí se musí napsat slovem za jménem sloupce.", "Descending order has to be written as a word after the column name.")])

    s.fix("r3_q04", "pass_guard", ("Oprav: kolik kupců prošlo", "Fix: how many merchants passed"),
        ("Strážce zapisuje do tabulky pruchody jméno kupce při každém průchodu. Hlásit má, kolik různých kupců prošlo. Jeho dotaz ale počítá i opakované návštěvy. Oprav ho, ať vyjde jedno číslo.",
         "The guard writes a merchant's name into the table pruchody (column kupec) every time they pass. He has to report how many different merchants came through. His query counts repeat visits too. Fix it so a single number comes out."),
        starter=code("""
            SELECT COUNT(kupec)
            FROM pruchody;
        """),
        solution=code("""
            SELECT COUNT(DISTINCT kupec)
            FROM pruchody;
        """),
        tests=[show_rows({"pruchody": table("kupec", ["Hanuš"], ["Vrba"], ["Hanuš"], ["Hanuš"])}, [[2]]),
               show_rows({"pruchody": table("kupec", ["Lenka"], ["Vrba"], ["Matouš"])}, [[3]]),
               hide_rows({"pruchody": table("kupec")}, [[0]], "nikdo neprošel"),
               hide_rows({"pruchody": table("kupec", ["Vrba"], ["Vrba"])}, [[1]], "pořád tentýž")],
        hints=[("Kolikrát dotaz započítá kupce, který prošel třikrát?", "How many times does the query count a merchant who passed three times?"),
               ("DISTINCT nechá z opakovaných hodnot jednu a dá se napsat i dovnitř COUNT.", "DISTINCT keeps one of repeated values and can be written inside COUNT too.")])

    s.write("r3_q05", "miner", ("Vozíky se železem", "Carts of iron"),
        ("Z dolu vyjíždějí vozíky se vším možným. V tabulce voziky je druh nákladu a vaha. Vypiš jeden řádek se dvěma čísly: kolik vozíků veze železo a kolik váží všechny dohromady. Když žádný železný nevyjel, má vyjít 0 a NULL.",
         "Carts leave the mine loaded with all sorts of things. The table voziky has the cargo (druh) and its weight (vaha). Print one row with two numbers: how many carts carry iron (železo) and how much they weigh together. If no iron cart came out, the result is 0 and NULL."),
        starter=code("""
            SELECT vaha
            FROM voziky
            WHERE druh = 'železo';
        """),
        solution=code("""
            SELECT COUNT(*), SUM(vaha)
            FROM voziky
            WHERE druh = 'železo';
        """),
        tests=[show_rows({"voziky": table("druh vaha", ["železo", 40], ["hlína", 55], ["železo", 35])}, [[2, 75]]),
               show_rows({"voziky": table("druh vaha", ["železo", 28], ["stříbro", 12])}, [[1, 28]]),
               hide_rows({"voziky": table("druh vaha", ["hlína", 30], ["uhlí", 20])}, [[0, None]], "žádné železo"),
               hide_rows({"voziky": table("druh vaha", ["železo", 10], ["železo", 10], ["železo", 10])}, [[3, 30]], "stejně těžké vozíky")],
        hints=[("Místo jednotlivých vah chceš dvě souhrnná čísla za všechny vybrané řádky.", "Instead of the single weights you want two summary numbers for all selected rows."),
               ("Jedna funkce počítá řádky, druhá sčítá hodnoty sloupce. Mohou stát vedle sebe.", "One function counts rows, another adds up the values of a column. They can stand side by side.")],
        scene=("Váha cvakne a horník zapíše: {result} liber železa.", "The scales click and the miner writes down: {result} pounds of iron.",
               "Horník se podrbe pod přilbou. {result} liber? Tolik ten vozík neunese.", "The miner scratches under his helmet. {result} pounds? No cart can carry that."))

    s.parsons("r3_q06", "sage", ("Seřaď: kronika vrcholů", "Put in order: the chronicle of peaks"),
        ("Orm chce seznam vrcholů, na které poutníci vystoupili: každý jen jednou a podle abecedy. V tabulce vystupy je u každého výstupu sloupec vrchol. Seřaď řádky, dva nepatří nikam.",
         "Orm wants a list of the peaks pilgrims have climbed: each one only once and in alphabetical order. The table vystupy has a column vrchol (peak) for every climb. Put the lines in order, two do not belong."),
        lines=["SELECT DISTINCT vrchol", "FROM vystupy", "ORDER BY vrchol;"],
        distractors=["SELECT vrchol", "ORDER BY vrchol DESC;"],
        tests=[show_rows({"vystupy": table("vrchol", ["Vlk"], ["Orel"], ["Vlk"], ["Jelen"])}, [["Jelen"], ["Orel"], ["Vlk"]], ordered=True),
               show_rows({"vystupy": table("vrchol", ["Sokol"], ["Sokol"])}, [["Sokol"]], ordered=True),
               hide_rows({"vystupy": table("vrchol", ["Rys"], ["Bizon"], ["Rys"], ["Medvěd"], ["Bizon"])}, [["Bizon"], ["Medvěd"], ["Rys"]], "samá opakování", ordered=True)],
        hints=[("Které slovo vyhazuje opakované řádky?", "Which word throws out repeated rows?"),
               ("Abecední pořadí je obyčejné vzestupné řazení. ORDER BY stojí na konci.", "Alphabetical order is plain ascending sorting. ORDER BY stands at the end.")])

    s.modify("r3_q07", "shepherd", ("Uprav: stříbrná a bronzová ovce", "Modify: silver and bronze sheep"),
        ("Dotaz vypíše nejtěžší ovci ze stáda. Jenže ta už svou mašli dostala. Uprav ho, aby místo ní vypsal druhou a třetí nejtěžší, v tomto pořadí. OFFSET 2 za LIMIT znamená, že se první dva řádky přeskočí. Váhy se neopakují.",
         "The query prints the heaviest sheep in the flock. But that one already got its ribbon. Change it to print the second and third heaviest instead, in this order. OFFSET 2 after LIMIT means the first two rows are skipped. No two weights are equal."),
        starter=code("""
            SELECT jmeno
            FROM stado
            ORDER BY vaha DESC
            LIMIT 1;
        """),
        solution=code("""
            SELECT jmeno
            FROM stado
            ORDER BY vaha DESC
            LIMIT 2 OFFSET 1;
        """),
        tests=[show_rows({"stado": table("jmeno vaha", ["Bělka", 44], ["Huňáč", 61], ["Sněženka", 52], ["Vločka", 39])}, [["Sněženka"], ["Bělka"]], ordered=True),
               show_rows({"stado": table("jmeno vaha", ["Beran", 70], ["Dáša", 48], ["Žofka", 55])}, [["Žofka"], ["Dáša"]], ordered=True),
               hide_rows({"stado": table("jmeno vaha", ["Jedna", 40], ["Dvě", 41])}, [["Jedna"]], "bronz nezbyl", ordered=True),
               hide_rows({"stado": table("jmeno vaha", ["Sama", 40])}, [], "jediná ovce", ordered=True)],
        hints=[("Změní se jen poslední řádek dotazu.", "Only the last line of the query changes."),
               ("LIMIT říká, kolik řádků chceš, OFFSET kolik jich předtím přeskočit.", "LIMIT says how many rows you want, OFFSET how many to skip first.")])

    s.predict("r3_q08", "builder", ("Předpověz: účet za prkna", "Predict: the plank account"),
        ("Stavitel si nechal několika dotazy shrnout celou hromadu prken. Co skript vypíše?",
         "The builder had the whole pile of planks summed up by a few queries. What does the script print?"),
        code("""
            SELECT COUNT(*), SUM(delka), MIN(delka), MAX(delka) FROM prkna;
            SELECT COUNT(*) FROM prkna WHERE delka > 5;
            SELECT MAX(delka) - MIN(delka) FROM prkna WHERE sirka = 2;
        """), "4|22|3|8\n2\n4",
        tables={"prkna": table("delka sirka", [4, 2], [8, 2], [3, 1], [7, 1])},
        hints=[("Každá souhrnná funkce projde všechny řádky, které pustí WHERE.", "Each summary function walks through all the rows WHERE lets through."),
               ("COUNT počítá řádky, SUM sčítá hodnoty. To není totéž.", "COUNT counts rows, SUM adds values. They are not the same.")])

    s.write("r3_q09", "miner", ("Nejhlubší a nejmělčí šachta", "The deepest and the shallowest shaft"),
        ("Horník chce vědět, o kolik metrů se liší nejhlubší a nejmělčí použitelná šachta. Tabulka sachty má sloupce nazev, hloubka a zatopena (1 ano, 0 ne). Zatopené se nepočítají. Když suchá šachta není žádná, má vyjít NULL.",
         "The miner wants to know by how many metres the deepest and the shallowest usable shaft differ. The table sachty has the columns nazev (name), hloubka (depth) and zatopena (flooded, 1 yes, 0 no). Flooded shafts do not count. If there is no dry shaft, the result is NULL."),
        starter=code("""
            SELECT MAX(hloubka)
            FROM sachty;
        """),
        solution=code("""
            SELECT MAX(hloubka) - MIN(hloubka)
            FROM sachty
            WHERE zatopena = 0;
        """),
        tests=[show_rows({"sachty": table("nazev hloubka zatopena", ["Stará", 80, 0], ["Nová", 35, 0], ["Černá", 120, 1])}, [[45]]),
               show_rows({"sachty": table("nazev hloubka zatopena", ["Krátká", 12, 0], ["Dlouhá", 90, 0], ["Kočičí", 40, 0])}, [[78]]),
               hide_rows({"sachty": table("nazev hloubka zatopena", ["Sama", 50, 0], ["Mokrá", 9, 1])}, [[0]], "jediná suchá"),
               hide_rows({"sachty": table("nazev hloubka zatopena", ["Mokrá", 9, 1])}, [[None]], "všechny zatopené")],
        hints=[("Nejdřív vyřaď řádky, které se nepočítají, pak teprve hledej krajní hodnoty.", "First drop the rows that do not count, only then look for the extremes."),
               ("Výsledky dvou souhrnných funkcí se dají přímo od sebe odečíst.", "The results of two summary functions can be subtracted directly.")])

    s.fix("r3_q10", "pass_guard", ("Oprav: druhá stránka zápisů", "Fix: the second page of records"),
        ("Strážce listuje hlášeními po třech od nejstaršího. Druhou stránku tvoří čtvrté až šesté hlášení. Jeho dotaz nad tabulkou hlaseni (cislo, zprava) ale začíná o jedno dřív. Oprav ho, ať vypíše čísla a zprávy druhé stránky.",
         "The guard leafs through reports three at a time, from the oldest. The second page holds the fourth to the sixth report. His query on the table hlaseni (cislo, zprava) starts one report too early. Fix it so it prints the numbers and messages of the second page."),
        starter=code("""
            SELECT cislo, zprava
            FROM hlaseni
            ORDER BY cislo
            LIMIT 3 OFFSET 2;
        """),
        solution=code("""
            SELECT cislo, zprava
            FROM hlaseni
            ORDER BY cislo
            LIMIT 3 OFFSET 3;
        """),
        tests=[show_rows({"hlaseni": table("cislo zprava", [3, "sníh"], [1, "klid"], [2, "kupec"], [4, "vlci"], [5, "mlha"], [6, "posel"], [7, "noc"])},
                         [[4, "vlci"], [5, "mlha"], [6, "posel"]], ordered=True),
               show_rows({"hlaseni": table("cislo zprava", [11, "a"], [12, "b"], [13, "c"], [14, "d"], [15, "e"])}, [[14, "d"], [15, "e"]], ordered=True),
               hide_rows({"hlaseni": table("cislo zprava", [1, "a"], [2, "b"], [3, "c"])}, [], "jen jedna stránka", ordered=True)],
        hints=[("Kolik hlášení leží na první stránce?", "How many reports sit on the first page?"),
               ("OFFSET je počet přeskočených řádků, ne číslo prvního vypsaného.", "OFFSET is the number of skipped rows, not the number of the first printed one.")])

    s.predict("r3_q11", "sage", ("Předpověz: kolikátý poutník", "Predict: which pilgrim is which"),
        ("Orm má knihu výstupů, kde se jména opakují. Tentokrát míchá DISTINCT, řazení i přeskakování. Co skript vypíše?",
         "Orm keeps a book of climbs in which names repeat. This time he mixes DISTINCT, sorting and skipping. What does the script print?"),
        code("""
            SELECT COUNT(*), COUNT(DISTINCT kdo) FROM vystupy;
            SELECT DISTINCT kdo FROM vystupy ORDER BY kdo LIMIT 2 OFFSET 1;
            SELECT kdo FROM vystupy ORDER BY den DESC LIMIT 1;
        """), "5|3\nIvan\nOla\nIvan",
        tables={"vystupy": table("kdo den", ["Ola", 4], ["Bert", 2], ["Ivan", 9], ["Ola", 7], ["Bert", 5])},
        hints=[("U každého příkazu začni znovu od celé tabulky.", "Start again from the whole table for every statement."),
               ("Napiš si různá jména podle abecedy a první z nich přeskoč.", "Write the different names alphabetically and skip the first one.")])

    s.hack("r3_q12", "builder", ("Cvičný hack: lavinka", "Practice hack: little avalanche"),
        ("Stavitel ti posílá lavinku z vlastní hromady kamení. Kouzlo si nejdřív založí a naplní tabulku kameny (CREATE TABLE, INSERT) a sílu i zásah z ní počítá dotazem v závorce. Uprav řádky s [EDIT], aby tě lavina neporanila.",
         "The builder sends a little avalanche from his own pile of stones at you. The spell first creates and fills the table kameny (CREATE TABLE, INSERT) and works out its force and its hit from it with a query in parentheses. Change the lines marked [EDIT] so the avalanche does not hurt you."),
        "lavinka",
        code("""
            CREATE TABLE kameny (vaha);
            INSERT INTO kameny VALUES (3), (9), (5), (7);
            UPDATE spell SET element = 'earth';
            UPDATE spell SET damage = (SELECT SUM(vaha) FROM kameny);              -- [EDIT]
            UPDATE spell SET hit = (SELECT COUNT(*) FROM kameny WHERE vaha > 2);   -- [EDIT]
        """),
        code("""
            CREATE TABLE kameny (vaha);
            INSERT INTO kameny VALUES (3), (9), (5), (7);
            UPDATE spell SET element = 'earth';
            UPDATE spell SET damage = (SELECT SUM(vaha) FROM kameny);              -- [EDIT]
            UPDATE spell SET hit = (SELECT COUNT(*) FROM kameny WHERE vaha > 9);   -- [EDIT]
        """),
        hints=[("Sloupec hit říká, jestli kouzlo vůbec zasáhne. Čím se teď plní?", "The column hit says whether the spell lands at all. What fills it now?"),
               ("Když podmínce nevyhoví žádný řádek, COUNT vrátí nulu.", "When no row meets the condition, COUNT returns zero.")])

    s.write("r3_grand_ritual", "sage", ("Velký rituál: tři nejjasnější runy", "The grand ritual: three brightest runes"),
        ("Do rituálního kruhu patří tři runy. Z tabulky runy (jmeno, sila, prasklina) vyber jen ty bez praskliny (prasklina = 0) a vezmi tři nejsilnější. Vypiš jméno a sílu od nejsilnější. Při stejné síle jde dřív runa, jejíž jméno je v abecedě dřív. ORDER BY zvládne dvě kritéria oddělená čárkou.",
         "Three runes belong in the ritual circle. From the table runy (jmeno, sila, prasklina) pick only those without a crack (prasklina = 0) and take the three strongest. Print name and strength starting with the strongest. Among equal strengths the rune whose name comes first in the alphabet goes first. ORDER BY accepts two criteria separated by a comma."),
        starter=code("""
            SELECT jmeno, sila
            FROM runy
            ORDER BY jmeno;
        """),
        solution=code("""
            SELECT jmeno, sila
            FROM runy
            WHERE prasklina = 0
            ORDER BY sila DESC, jmeno
            LIMIT 3;
        """),
        tests=[show_rows({"runy": table("jmeno sila prasklina", ["Ansuz", 7, 0], ["Berkana", 12, 1], ["Dagaz", 9, 0], ["Fehu", 4, 0], ["Gebo", 11, 0])},
                         [["Gebo", 11], ["Dagaz", 9], ["Ansuz", 7]], ordered=True),
               show_rows({"runy": table("jmeno sila prasklina", ["Isa", 5, 0], ["Hagal", 5, 0], ["Kenaz", 8, 0], ["Eihwaz", 5, 0])},
                         [["Kenaz", 8], ["Eihwaz", 5], ["Hagal", 5]], ordered=True),
               hide_rows({"runy": table("jmeno sila prasklina", ["Laguz", 3, 0], ["Mannaz", 9, 1])}, [["Laguz", 3]], "málo celých run", ordered=True),
               hide_rows({"runy": table("jmeno sila prasklina", ["Nauthiz", 6, 1], ["Othala", 6, 1])}, [], "všechny prasklé", ordered=True)],
        hints=[("Postupuj po částech: které řádky, v jakém pořadí a kolik jich.", "Go step by step: which rows, in what order and how many."),
               ("Druhé kritérium řazení rozhoduje jen tam, kde se první shoduje.", "The second sorting criterion only decides where the first one is equal.")],
        scene=("Kruh se rozzáří a v jeho čele pulzuje runa o síle {result}.", "The circle lights up and its lead rune pulses with strength {result}.",
               "Kruh zasyčí a zhasne. Síla {result} v jeho čele nesedí.", "The circle hisses and goes dark. A lead strength of {result} is wrong."))

    # ---- malé úlohy polních úkolů

    s.field(3, ("Tabulka lana: vypiš sloupec delka všech lan od nejkratšího.", "Table lana: print delka of all ropes from the shortest."),
        starter="SELECT delka\nFROM lana\nORDER BY delka DESC;\n", solution="SELECT delka\nFROM lana\nORDER BY delka;\n",
        tests=[show_rows({"lana": table("delka", [8], [3], [5])}, [[3], [5], [8]], ordered=True),
               show_rows({"lana": table("delka", [1], [9])}, [[1], [9]], ordered=True),
               hide_rows({"lana": table("delka", [4], [4], [2])}, [[2], [4], [4]], ordered=True)])
    s.field(3, ("Tabulka kbeliky: vypiš, kolik litrů je ve všech kbelících dohromady.", "Table kbeliky: print how many litres all the buckets hold together."),
        starter="SELECT COUNT(litry)\nFROM kbeliky;\n", solution="SELECT SUM(litry)\nFROM kbeliky;\n",
        tests=[show_rows({"kbeliky": table("litry", [5], [8], [2])}, [[15]]), show_rows({"kbeliky": table("litry", [10])}, [[10]]),
               hide_rows({"kbeliky": table("litry", [0], [0])}, [[0]])])
    s.field(3, ("Tabulka kameny: vypiš váhu nejtěžšího kamene. Když v tabulce žádný není, má vyjít jeden řádek s NULL.", "Table kameny: print the weight of the heaviest stone. If there is no stone, print one row with NULL."),
        starter="SELECT MIN(vaha)\nFROM kameny;\n", solution="SELECT MAX(vaha)\nFROM kameny;\n",
        tests=[show_rows({"kameny": table("vaha", [12], [40], [7])}, [[40]]), show_rows({"kameny": table("vaha", [3], [4])}, [[4]]),
               hide_rows({"kameny": table("vaha")}, [[None]])])
    s.field(3, ("Tabulka stopy: vypiš, která zvířata tu chodila, každé jen jednou (sloupec zvire).", "Table stopy: print which animals walked here (column zvire), each only once."),
        starter="SELECT zvire\nFROM stopy;\n", solution="SELECT DISTINCT zvire\nFROM stopy;\n",
        tests=[show_rows({"stopy": table("zvire", ["koza"], ["rys"], ["koza"])}, [["koza"], ["rys"]]),
               show_rows({"stopy": table("zvire", ["orel"], ["orel"])}, [["orel"]]),
               hide_rows({"stopy": table("zvire")}, [])])
    s.field(3, ("Tabulka stupne: vypiš sloupec cislo u dvou nejvyšších schodů, vyšší první (podle sloupce vyska).", "Table stupne: print cislo of the two tallest steps, the taller first (column vyska)."),
        starter="SELECT cislo\nFROM stupne\nORDER BY vyska DESC\nLIMIT 1;\n", solution="SELECT cislo\nFROM stupne\nORDER BY vyska DESC\nLIMIT 2;\n",
        tests=[show_rows({"stupne": table("cislo vyska", [1, 20], [2, 35], [3, 28])}, [[2], [3]], ordered=True),
               show_rows({"stupne": table("cislo vyska", [4, 9], [5, 10])}, [[5], [4]], ordered=True),
               hide_rows({"stupne": table("cislo vyska", [6, 1])}, [[6]], ordered=True)])
    s.field(3, ("Tabulka louce: vypiš, na kolika loukách se pase aspoň 10 ovcí.", "Table louce: print on how many meadows at least 10 sheep graze."),
        starter="SELECT COUNT(*)\nFROM louce\nWHERE ovce > 10;\n", solution="SELECT COUNT(*)\nFROM louce\nWHERE ovce >= 10;\n",
        tests=[show_rows({"louce": table("ovce", [12], [10], [3])}, [[2]]), show_rows({"louce": table("ovce", [10])}, [[1]]),
               hide_rows({"louce": table("ovce", [9], [0])}, [[0]])])

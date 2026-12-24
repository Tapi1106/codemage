"""SQL, oblast 2: Les Podmínek. WHERE, AND, OR, NOT, IN, BETWEEN, LIKE."""
from kit import code, hide_rows, show_rows, table


def fill(s):
    s.demo("r2_d1", "ranger", ("Ukázka: WHERE jako síto", "Demo: WHERE as a sieve"),
        ("Spusť skript a sleduj, které řádky tabulky projdou. Vela ukazuje, že WHERE pustí dál jen ty, u kterých podmínka platí.",
         "Run the script and watch which rows get through. Vela shows that WHERE only lets through the rows for which the condition is true."),
        code("""
            -- Jen velké stopy.
            SELECT zvire FROM stopy WHERE velikost > 8;
            -- AND: musí platit obojí.
            SELECT zvire FROM stopy WHERE velikost > 8 AND cerstva = 1;
            -- OR: stačí jedno z toho.
            SELECT zvire FROM stopy WHERE zvire = 'liška' OR cerstva = 1;
            -- NOT obrátí podmínku naruby.
            SELECT zvire FROM stopy WHERE NOT cerstva = 1;
        """),
        tables={"stopy": table("zvire velikost cerstva", ["medvěd", 22, 0], ["vlk", 10, 1], ["liška", 5, 0], ["zajíc", 4, 1])})

    s.predict("r2_q01", "scout", ("Předpověz: kdo šel v noci", "Predict: who walked at night"),
        ("Zvěd zapisuje, kdo v kterou hodinu přešel brod. Noc začíná ve 20 a končí před šestou. ORDER BY hodina na konci dotazu seřadí vypsané řádky od nejmenší hodiny. Co skript vypíše?",
         "The scout notes who crossed the ford at which hour. Night starts at 20 and ends before six. ORDER BY hodina at the end of a query sorts the printed rows from the smallest hour up. What does the script print?"),
        code("""
            SELECT kdo FROM pruchody WHERE hodina >= 20 OR hodina < 6 ORDER BY hodina;
            SELECT kdo, hodina FROM pruchody WHERE pes = 1 AND NOT hodina >= 20 ORDER BY hodina;
        """), "pytlák\ntulák\npytlák|5\nbylinář|11",
        tables={"pruchody": table("kdo hodina pes", ["kupec", 9, 0], ["tulák", 20, 0], ["pytlák", 5, 1], ["bylinář", 11, 1])},
        hints=[("Projdi tabulku řádek po řádku a u každého řekni, jestli podmínka platí.", "Go through the table row by row and decide whether the condition holds."),
               ("U OR stačí jedna strana, u AND musí platit obě. Hodina 20 už do noci patří.", "For OR one side is enough, for AND both must hold. Hour 20 already counts as night.")])

    s.blanks("r2_q02", "woodcutter", ("Doplň: kmeny na pilu", "Fill in: logs for the sawmill"),
        ("Pila bere jen suché kmeny s průměrem aspoň 30. V tabulce kmeny jsou sloupce znacka, prumer a suchy (1 znamená ano). Doplň podmínku tak, aby vypsala značky těch, které pila vezme.",
         "The sawmill only takes dry logs with a diameter of at least 30. The table kmeny has the columns znacka (mark), prumer (diameter) and suchy (dry, 1 means yes). Fill in the condition so it prints the marks of the logs the sawmill accepts."),
        starter=code("""
            SELECT znacka
            FROM kmeny
            ____ prumer ____ 30 AND suchy = 1;
        """),
        solution=code("""
            SELECT znacka
            FROM kmeny
            WHERE prumer >= 30 AND suchy = 1;
        """),
        tests=[show_rows({"kmeny": table("znacka prumer suchy", ["K1", 45, 1], ["K2", 22, 1], ["K3", 51, 0])}, [["K1"]]),
               show_rows({"kmeny": table("znacka prumer suchy", ["K4", 33, 1], ["K5", 38, 1])}, [["K4"], ["K5"]]),
               hide_rows({"kmeny": table("znacka prumer suchy", ["K6", 30, 1], ["K7", 29, 1], ["K8", 30, 0])}, [["K6"]], "přesně 30")],
        hints=[("První mezera je slovo, které uvádí podmínku. Druhá je porovnání.", "The first gap is the word that introduces a condition. The second one is a comparison."),
               ("Aspoň 30 znamená, že třicítka projde.", "At least 30 means that thirty passes.")])

    s.write("r2_q03", "hermit", ("Houby do polévky", "Mushrooms for the soup"),
        ("Poustevník vysypal košík a každou houbu zapsal do tabulky houby: nazev, jedla (1 ano, 0 ne) a cervy (kolik jich v ní leze). Vypiš názvy hub, které smí do polévky: jsou jedlé a nemají ani jednoho červa.",
         "The hermit emptied his basket and listed every mushroom in the table houby: nazev (name), jedla (edible, 1 yes, 0 no) and cervy (how many worms crawl in it). Print the names of the mushrooms that may go into the soup: they are edible and have no worm at all."),
        starter=code("""
            SELECT nazev
            FROM houby;
        """),
        solution=code("""
            SELECT nazev
            FROM houby
            WHERE jedla = 1 AND cervy = 0;
        """),
        tests=[show_rows({"houby": table("nazev jedla cervy", ["hřib", 1, 0], ["muchomůrka", 0, 0], ["liška", 1, 0])}, [["hřib"], ["liška"]]),
               show_rows({"houby": table("nazev jedla cervy", ["kozák", 1, 3], ["bedla", 1, 0])}, [["bedla"]]),
               hide_rows({"houby": table("nazev jedla cervy", ["křemenáč", 1, 1], ["satan", 0, 2])}, [], "nic k jídlu"),
               hide_rows({"houby": table("nazev jedla cervy", ["ryzec", 0, 0], ["václavka", 1, 0])}, [["václavka"]], "jedovatá bez červů")],
        hints=[("Za FROM může přijít ještě WHERE s podmínkou.", "After FROM you can add WHERE with a condition."),
               ("Dvě podmínky, které musí platit naráz, spojí jedno slovo.", "One word joins two conditions that must hold at the same time.")],
        scene=("Do kotlíku letí {result} a chýše voní.", "Into the pot goes {result} and the hut smells lovely.",
               "Poustevník podezřívavě očichává, co mu dáváš: {result}.", "The hermit sniffs suspiciously at what you hand him: {result}."),
        similar=(("Suché polínko", "A dry log"), "SELECT znacka\nFROM polena\nWHERE suche = 1 AND hniloba = 0;",
                 ("Projdou jen řádky, kde platí obě části podmínky.", "Only rows where both parts of the condition hold get through.")))

    s.modify("r2_q04", "herbalist", ("Uprav: co patří na sušení", "Modify: what goes on the drying rack"),
        ("Dotaz vybírá z tabulky kosik jen mátu. Bylinkářka teď suší i meduňku a šalvěj. Uprav ho, aby vypsal sloupec bylina u všech tří. Seznam hodnot se píše do závorky za IN, třeba barva IN ('rudá', 'bílá').",
         "The query picks only mint from the table kosik. The herbalist now dries lemon balm (meduňka) and sage (šalvěj) too. Change it to print the column bylina for all three. A list of values goes into parentheses after IN, such as barva IN ('rudá', 'bílá')."),
        starter=code("""
            SELECT bylina
            FROM kosik
            WHERE bylina = 'máta';
        """),
        solution=code("""
            SELECT bylina
            FROM kosik
            WHERE bylina IN ('máta', 'meduňka', 'šalvěj');
        """),
        tests=[show_rows({"kosik": table("bylina", ["máta"], ["kopřiva"], ["šalvěj"], ["meduňka"])}, [["máta"], ["šalvěj"], ["meduňka"]]),
               show_rows({"kosik": table("bylina", ["meduňka"], ["blín"])}, [["meduňka"]]),
               hide_rows({"kosik": table("bylina", ["blín"], ["rulík"])}, [], "nic z toho"),
               hide_rows({"kosik": table("bylina", ["šalvěj"], ["šalvěj"], ["pelyněk"])}, [["šalvěj"], ["šalvěj"]], "dvakrát v košíku")],
        hints=[("Změní se jen řádek s WHERE.", "Only the WHERE line changes."),
               ("IN se ptá, jestli je hodnota jedna z vyjmenovaných.", "IN asks whether a value is one of those listed.")])

    s.parsons("r2_q05", "ranger", ("Seřaď: hlášení z obchůzky", "Put in order: report from the rounds"),
        ("Vela chce zkontrolovat stopy, které jsou 2 až 5 mil od srubu a mladší než 3 dny. BETWEEN 2 AND 5 bere i obě krajní čísla. Seřaď řádky dotazu, dva nepatří nikam.",
         "Vela wants to check the tracks that are 2 to 5 miles from the lodge and younger than 3 days. BETWEEN 2 AND 5 includes both ends. Put the lines of the query in order, two do not belong."),
        lines=["SELECT misto", "FROM stopy", "WHERE mile BETWEEN 2 AND 5", "  AND dny < 3;"],
        distractors=["WHERE mile BETWEEN 5 AND 2", "  OR dny < 3;"],
        tests=[show_rows({"stopy": table("misto mile dny", ["u potoka", 3, 1], ["v rokli", 9, 1], ["na pasece", 4, 6])}, [["u potoka"]]),
               show_rows({"stopy": table("misto mile dny", ["pod dubem", 2, 0], ["u skály", 1, 2])}, [["pod dubem"]]),
               hide_rows({"stopy": table("misto mile dny", ["u pařezu", 5, 2], ["u tůně", 5, 3], ["u mostku", 6, 0])}, [["u pařezu"]], "na hraně rozsahu")],
        hints=[("Pořadí částí dotazu je vždy stejné: co, odkud, které řádky.", "The parts of a query always come in the same order: what, from where, which rows."),
               ("Menší číslo v BETWEEN stojí jako první. Musí platit obě podmínky.", "BETWEEN takes the smaller number first. Both conditions must hold.")])

    s.fix("r2_q06", "hermit", ("Oprav: host na parapetu", "Fix: guests on the windowsill"),
        ("Poustevník krmí jen veverky a sýkory. Jeho dotaz nad tabulkou hoste (jmeno, zvire) ale sýkory posílá pryč. Oprav ho, ať vypíše jména všech veverek a sýkor.",
         "The hermit only feeds squirrels (veverka) and tits (sýkora). But his query on the table hoste (jmeno, zvire) sends the tits away. Fix it so it prints the names of all squirrels and tits."),
        starter=code("""
            SELECT jmeno
            FROM hoste
            WHERE zvire = 'veverka' OR 'sýkora';
        """),
        solution=code("""
            SELECT jmeno
            FROM hoste
            WHERE zvire = 'veverka' OR zvire = 'sýkora';
        """),
        tests=[show_rows({"hoste": table("jmeno zvire", ["Zrzka", "veverka"], ["Píp", "sýkora"], ["Hryz", "potkan"])}, [["Zrzka"], ["Píp"]]),
               show_rows({"hoste": table("jmeno zvire", ["Cvrček", "sýkora"])}, [["Cvrček"]]),
               hide_rows({"hoste": table("jmeno zvire", ["Rys", "rys"], ["Kuna", "kuna"])}, [], "žádný vítaný host")],
        hints=[("Přečti si, co stojí napravo od OR. Je to vůbec podmínka?", "Read what stands to the right of OR. Is it a condition at all?"),
               ("Každá strana OR je samostatná podmínka, sloupec se nedomyslí.", "Each side of OR is a condition of its own, the column is not implied.")])

    s.fix("r2_q07", "woodcutter", ("Oprav: mladé duby pod sekerou", "Fix: young oaks under the axe"),
        ("Dřevorubec smí kácet jen duby a buky starší než 80 let. Dotaz nad tabulkou stromy (znacka, druh, vek) mu ale označil i dubový semenáček. Najdi chybu a vypiš správné značky.",
         "The woodcutter may only fell oaks (dub) and beeches (buk) older than 80 years. But the query on the table stromy (znacka, druh, vek) also marked an oak sapling. Find the mistake and print the right marks."),
        starter=code("""
            SELECT znacka
            FROM stromy
            WHERE druh = 'dub' OR druh = 'buk' AND vek > 80;
        """),
        solution=code("""
            SELECT znacka
            FROM stromy
            WHERE (druh = 'dub' OR druh = 'buk') AND vek > 80;
        """),
        tests=[show_rows({"stromy": table("znacka druh vek", ["A", "dub", 12], ["B", "buk", 130], ["C", "smrk", 95])}, [["B"]]),
               show_rows({"stromy": table("znacka druh vek", ["D", "dub", 200], ["E", "buk", 40])}, [["D"]]),
               hide_rows({"stromy": table("znacka druh vek", ["F", "dub", 80], ["G", "buk", 81])}, [["G"]], "přesně 80 let")],
        hints=[("Které dvě podmínky se spojí jako první, AND, nebo OR?", "Which two conditions get joined first, the AND or the OR?"),
               ("AND má přednost před OR. Závorky řeknou, co patří k sobě.", "AND binds tighter than OR. Parentheses say what belongs together.")],
        similar=(("Vozy na trh", "Carts to the market"), "SELECT cislo\nFROM vozy\nWHERE (zbozi = 'sůl' OR zbozi = 'med') AND naklad > 10;",
                 ("Závorky drží obě možnosti pohromadě a podmínka o nákladu platí pro obě.", "The parentheses keep both options together and the load condition applies to both.")))

    s.predict("r2_q08", "ranger", ("Předpověz: pravda jako číslo", "Predict: truth as a number"),
        ("Vela ti ukazuje, co vrátí samotná podmínka: 1 nebo 0. LIKE porovnává texty a u písmen bez háčků a čárek nerozlišuje velká a malá. Co skript vypíše?",
         "Vela shows you what a bare condition returns: 1 or 0. LIKE compares texts and ignores the case of letters without accents. What does the script print?"),
        code("""
            SELECT 5 BETWEEN 1 AND 5, NOT 3 > 4;
            SELECT 'Vlk' = 'vlk', 'Vlk' LIKE 'vlk';
            SELECT 1 = 1 OR 1 = 2 AND 1 = 2;
        """), "1|1\n0|1\n1",
        hints=[("Každou podmínku si přečti jako otázku a odpověz ano (1) nebo ne (0).", "Read each condition as a question and answer yes (1) or no (0)."),
               ("Znaménko = velikost písmen rozlišuje, LIKE tady ne. Operátor AND se vyhodnotí dřív než OR.", "The = sign cares about letter case, LIKE here does not. The AND operator is evaluated before OR.")])

    s.write("r2_q09", "herbalist", ("Listy do čaje", "Leaves for tea"),
        ("Police v chalupě jsou popsané všelijak. Z tabulky police (nazev, hrsti) vypiš názvy, ve kterých se kdekoli objeví list (třeba i listy nebo listový) a zároveň je z nich aspoň 3 hrsti. LIKE '%med%' najde text, který má med kdekoli, znak % zastupuje cokoli.",
         "The shelves in the cottage are labelled every which way. From the table police (nazev, hrsti = handfuls) print the names that contain list (leaf) anywhere, even inside listy or listový, and have at least 3 handfuls. LIKE '%med%' finds text with med anywhere inside, the % sign stands for anything."),
        starter=code("""
            SELECT nazev
            FROM police
            WHERE hrsti >= 3;
        """),
        solution=code("""
            SELECT nazev
            FROM police
            WHERE nazev LIKE '%list%' AND hrsti >= 3;
        """),
        tests=[show_rows({"police": table("nazev hrsti", ["listy máty", 5], ["kořen puškvorce", 9], ["jitrocelový list", 4])},
                         [["listy máty"], ["jitrocelový list"]]),
               show_rows({"police": table("nazev hrsti", ["Listový čaj", 3], ["list břízy", 1])}, [["Listový čaj"]]),
               hide_rows({"police": table("nazev hrsti", ["květ lípy", 8], ["plody hlohu", 3])}, [], "nic listového"),
               hide_rows({"police": table("nazev hrsti", ["list ostružiny", 2], ["sušený list", 3])}, [["sušený list"]], "málo hrstí")],
        hints=[("Hledaný kousek může být na začátku, uprostřed i na konci názvu.", "The piece you look for can be at the start, in the middle or at the end of the name."),
               ("% dej před i za hledané slovo a přidej druhou podmínku s hrstmi.", "Put % both before and after the word and add a second condition for the handfuls.")],
        scene=("Bylinkářka sundá z police sklenici se štítkem {result}.", "The herbalist takes the jar labelled {result} off the shelf.",
               "Bylinkářka otevře {result}, přičichne a zavrtí hlavou.", "The herbalist opens {result}, sniffs and shakes her head."))

    s.modify("r2_q10", "scout", ("Uprav: kdo smí přes brod", "Modify: who may cross the ford"),
        ("Zvěd teď vypisuje všechny ozbrojené lukem. Nový rozkaz zní jinak. Vypiš ze sloupce jmeno tabulky pocestni ty, které brod pustí: jejich zbran není meč ani kuše a jméno nezačíná slovem Černý. Obrácený seznam se píše NOT IN, obrácený vzor NOT LIKE.",
         "The scout currently prints everyone armed with a bow. The new order is different. From the column jmeno of the table pocestni print those who may cross: their weapon (zbran) is neither a sword (meč) nor a crossbow (kuše), and their name does not start with Černý. A reversed list is written NOT IN, a reversed pattern NOT LIKE."),
        starter=code("""
            SELECT jmeno
            FROM pocestni
            WHERE zbran = 'luk';
        """),
        solution=code("""
            SELECT jmeno
            FROM pocestni
            WHERE zbran NOT IN ('meč', 'kuše') AND jmeno NOT LIKE 'Černý%';
        """),
        tests=[show_rows({"pocestni": table("jmeno zbran", ["Ota", "hůl"], ["Rudá Bela", "meč"], ["Černý Jan", "hůl"])}, [["Ota"]]),
               show_rows({"pocestni": table("jmeno zbran", ["Mína", "luk"], ["Drak", "kuše"], ["Běta", "nůž"])}, [["Mína"], ["Běta"]]),
               hide_rows({"pocestni": table("jmeno zbran", ["Starý Černý", "luk"], ["Černý Petr", "kuše"])}, [["Starý Černý"]], "Černý uprostřed jména"),
               hide_rows({"pocestni": table("jmeno zbran", ["Vavřinec", "meč"])}, [], "nikdo neprojde")],
        hints=[("Jsou to dvě nezávislé zkoušky a pocestný musí projít oběma.", "These are two separate checks and a traveller must pass both."),
               ("Začíná na znamená, že % stojí jen za slovem.", "Starts with means the % goes only after the word.")])

    s.hack("r2_q11", "hermit", ("Cvičný hack: obrácená logika", "Practice hack: logic turned around"),
        ("Poustevník na tebe posílá jedovatý osten. Každý UPDATE má podmínku WHERE, takže se provede jen někdy. Uprav řádky s [EDIT], aby osten neublížil nebo se vrátil k poustevníkovi.",
         "The hermit sends a poisoned thorn at you. Every UPDATE has a WHERE condition, so it only happens sometimes. Change the lines marked [EDIT] so the thorn does no harm or flies back to the hermit."),
        "osten",
        code("""
            UPDATE spell SET element = 'poison', damage = 14;
            UPDATE spell SET damage = 0 WHERE element <> 'poison';   -- [EDIT]
            UPDATE spell SET target = 'player' WHERE damage > 10;    -- [EDIT]
        """),
        code("""
            UPDATE spell SET element = 'poison', damage = 14;
            UPDATE spell SET damage = 0 WHERE element = 'poison';   -- [EDIT]
            UPDATE spell SET target = 'player' WHERE damage > 10;    -- [EDIT]
        """),
        hints=[("U druhého příkazu si řekni, jestli jeho podmínka teď platí.", "Ask yourself whether the condition of the second statement holds right now."),
               ("<> znamená není rovno. Obrácená podmínka pustí příkaz ke slovu.", "<> means not equal. Turning the condition around lets the statement run.")])

    s.demo("r2_s1", "scout", ("Ukázka: tři zkratky pro podmínky", "Demo: three shortcuts for conditions"),
        ("Spusť hotový skript. Zvěd v něm ukazuje IN pro výběr ze seznamu, BETWEEN pro rozsah a LIKE pro vzor textu.",
         "Run the finished script. The scout shows IN for picking from a list, BETWEEN for a range and LIKE for a text pattern."),
        code("""
            SELECT kdo FROM tabor WHERE odkud IN ('hory', 'bažina');
            SELECT kdo FROM tabor WHERE vek BETWEEN 20 AND 40;
            -- % je libovolný počet znaků, _ je právě jeden.
            SELECT kdo FROM tabor WHERE kdo LIKE 'B%';
            SELECT kdo FROM tabor WHERE kdo LIKE '_va';
        """),
        tables={"tabor": table("kdo vek odkud", ["Bořek", 45, "hory"], ["Iva", 20, "město"], ["Eva", 33, "bažina"], ["Bruno", 40, "les"])})

    s.predict("r2_s2", "woodcutter", ("Předpověz: přebraná hranice", "Predict: sorting the woodpile"),
        ("Dřevorubec třídí polena: délka je v palcích, mokre je 1 u mokrého dřeva. ORDER BY delka seřadí vypsané řádky od nejkratšího polena. Co skript vypíše?",
         "The woodcutter sorts his logs: delka is the length in inches, mokre is 1 for wet wood. ORDER BY delka sorts the printed rows from the shortest log up. What does the script print?"),
        code("""
            SELECT druh FROM drevo WHERE delka NOT BETWEEN 10 AND 20 ORDER BY delka;
            SELECT druh, delka FROM drevo WHERE druh LIKE '%k' AND NOT mokre = 1;
        """), "bříza\nbuk\nbuk|24",
        tables={"drevo": table("druh delka mokre", ["dub", 20, 1], ["bříza", 8, 0], ["buk", 24, 0], ["smrk", 10, 1])},
        hints=[("NOT BETWEEN vybere jen to, co leží mimo rozsah. Krajní čísla do rozsahu patří.", "NOT BETWEEN picks only what lies outside the range. The end numbers belong to the range."),
               ("Vzor %k znamená, že slovo končí na k. Potom ještě vyřaď mokré dřevo.", "The pattern %k means the word ends with k. Then drop the wet wood.")])

    # ---- malé úlohy polních úkolů

    s.field(2, ("Tabulka brasny: vypiš jmeno u brašen, které váží víc než 5.", "Table brasny: print jmeno of the bags that weigh more than 5."),
        starter="SELECT jmeno\nFROM brasny\nWHERE vaha < 5;\n", solution="SELECT jmeno\nFROM brasny\nWHERE vaha > 5;\n",
        tests=[show_rows({"brasny": table("jmeno vaha", ["malá", 2], ["velká", 9])}, [["velká"]]),
               show_rows({"brasny": table("jmeno vaha", ["pytel", 6])}, [["pytel"]]),
               hide_rows({"brasny": table("jmeno vaha", ["akorát", 5])}, [])])
    s.field(2, ("Tabulka pasti: vypiš misto, kde je past nastražená a zároveň prázdná (nastrazena = 1, ulovek = 0).", "Table pasti: print misto where the trap is set and empty (nastrazena = 1, ulovek = 0)."),
        starter="SELECT misto\nFROM pasti\nWHERE nastrazena = 1 OR ulovek = 0;\n", solution="SELECT misto\nFROM pasti\nWHERE nastrazena = 1 AND ulovek = 0;\n",
        tests=[show_rows({"pasti": table("misto nastrazena ulovek", ["sever", 1, 0], ["jih", 1, 1], ["západ", 0, 0])}, [["sever"]]),
               show_rows({"pasti": table("misto nastrazena ulovek", ["brod", 1, 0])}, [["brod"]]),
               hide_rows({"pasti": table("misto nastrazena ulovek", ["háj", 0, 1])}, [])])
    s.field(2, ("Tabulka klice: vypiš sloupec cislo u klíčů, které nejsou rezavé (stav se nerovná rezavý).", "Table klice: print cislo of the keys that are not rusty (stav is not rezavý)."),
        starter="SELECT cislo\nFROM klice\nWHERE stav = 'rezavý';\n", solution="SELECT cislo\nFROM klice\nWHERE NOT stav = 'rezavý';\n",
        tests=[show_rows({"klice": table("cislo stav", [1, "rezavý"], [2, "lesklý"])}, [[2]]),
               show_rows({"klice": table("cislo stav", [3, "nový"], [4, "lesklý"])}, [[3], [4]]),
               hide_rows({"klice": table("cislo stav", [5, "rezavý"])}, [])])
    s.field(2, ("Tabulka svitky: vypiš sloupec nazev u svitků, které začínají slovem Oheň.", "Table svitky: print nazev of the scrolls that start with the word Oheň."),
        starter="SELECT nazev\nFROM svitky\nWHERE nazev = 'Oheň%';\n", solution="SELECT nazev\nFROM svitky\nWHERE nazev LIKE 'Oheň%';\n",
        tests=[show_rows({"svitky": table("nazev", ["Oheň lesa"], ["Led"])}, [["Oheň lesa"]]),
               show_rows({"svitky": table("nazev", ["Oheň"], ["Malý oheň"])}, [["Oheň"]]),
               hide_rows({"svitky": table("nazev", ["Voda"])}, [])])
    s.field(2, ("Tabulka truhly: vypiš sloupec cislo u truhel, jejichž zamek je dřevěný nebo měděný.", "Table truhly: print cislo of the chests whose zamek is dřevěný or měděný."),
        starter="SELECT cislo\nFROM truhly\nWHERE zamek IN ('dřevěný');\n", solution="SELECT cislo\nFROM truhly\nWHERE zamek IN ('dřevěný', 'měděný');\n",
        tests=[show_rows({"truhly": table("cislo zamek", [1, "měděný"], [2, "zlatý"], [3, "dřevěný"])}, [[1], [3]]),
               show_rows({"truhly": table("cislo zamek", [4, "měděný"])}, [[4]]),
               hide_rows({"truhly": table("cislo zamek", [5, "železný"])}, [])])
    s.field(2, ("Tabulka svice: vypiš sloupec barva u svíček s délkou od 3 do 7 včetně.", "Table svice: print barva of the candles whose delka is 3 to 7 inclusive."),
        starter="SELECT barva\nFROM svice\nWHERE delka > 3 AND delka < 7;\n", solution="SELECT barva\nFROM svice\nWHERE delka BETWEEN 3 AND 7;\n",
        tests=[show_rows({"svice": table("barva delka", ["rudá", 3], ["bílá", 9])}, [["rudá"]]),
               show_rows({"svice": table("barva delka", ["žlutá", 7], ["modrá", 5])}, [["žlutá"], ["modrá"]]),
               hide_rows({"svice": table("barva delka", ["černá", 2], ["zelená", 8])}, [])])

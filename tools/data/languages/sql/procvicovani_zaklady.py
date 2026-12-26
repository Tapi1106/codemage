"""SQL: další výzvy k tématům oblastí 1 až 8 (nástěnka a zkoušky ve Stromu Znalostí).

Hodnoty "{a}" a "{b}" v tabulkách dosadí hra, očekávaný výsledek dopočítá řešením.
"""
from kit import code, hide_rows, show_rows, table


def checks(build, check="", ordered=False):
    """Tři testy: build(v) vrátí tabulky. check je dotaz na stav po skriptu, ordered chce pořadí."""
    return [show_rows(build("{a}"), [], ordered, check), show_rows(build(5), [], ordered, check),
            hide_rows(build("{b}"), [], ordered=ordered, check=check)]


def fill(s):
    # ---- oblast 1
    s.practice("variables", ("Oprav: zlato po odměně", "Fix: gold after the reward"),
        ("Dotaz má vypsat, kolik zlata bude hrdina mít po odměně, ale vychází jen odměna. Tabulka hrac má sloupce zlato a odmena.",
         "The query should print how much gold the hero will have after the reward, but only the reward comes out. The table hrac has the columns zlato and odmena."),
        "SELECT 'zlato' + odmena\nFROM hrac;\n", "SELECT zlato + odmena\nFROM hrac;\n",
        tests=checks(lambda v: {"hrac": table("zlato odmena", [100, v])}))
    s.practice("variables", ("Obvod a obsah", "Perimeter and area"),
        ("Tabulka pole má sloupce sirka a vyska. Ke každému poli vypiš obvod (potřebný plot) a obsah, v tomhle pořadí.",
         "The table pole has the columns sirka and vyska. For each field print the perimeter (the fence needed) and the area, in this order."),
        "SELECT sirka, vyska\nFROM pole;\n", "SELECT 2 * (sirka + vyska) AS obvod, sirka * vyska AS obsah\nFROM pole;\n",
        tests=checks(lambda v: {"pole": table("sirka vyska", [3, v], [v, 10])}))

    s.practice("integer_division", ("Oprav: ztracené půlky", "Fix: the lost halves"),
        ("Tabulka vysledky má sloupce prvni a druhy. Dotaz má vypsat jejich průměr, ale půlky se ztrácejí.",
         "The table vysledky has the columns prvni and druhy. The query should print their average, but the halves get lost."),
        "SELECT (prvni + druhy) / 2\nFROM vysledky;\n", "SELECT (prvni + druhy) / 2.0\nFROM vysledky;\n",
        tests=checks(lambda v: {"vysledky": table("prvni druhy", [10, v], [11, v])}))
    s.practice("integer_division", ("Jen celá balení", "Whole packs only"),
        ("Tabulka nakup má sloupce kusu (kolik jich máš), v_baleni a cena (za jedno balení). Prodávají se jen plná balení. Vypiš, kolik za ně dostaneš.",
         "The table nakup has the columns kusu (how many you have), v_baleni (per pack) and cena (price of one pack). Only full packs are sold. Print how much you get for them."),
        "SELECT kusu\nFROM nakup;\n", "SELECT kusu / v_baleni * cena\nFROM nakup;\n",
        tests=checks(lambda v: {"nakup": table("kusu v_baleni cena", [100, v, 7], [59, v, 12])}))

    s.practice("modulo", ("Oprav: hodiny přes půlnoc", "Fix: hours past midnight"),
        ("Tabulka hlidka má sloupce ted (hodina 0 až 23) a za (za kolik hodin). Dotaz má vypsat, kolik bude hodin, ale přes půlnoc vychází nesmysl.",
         "The table hlidka has the columns ted (hour 0 to 23) and za (in how many hours). The query should print what hour it will be, but past midnight it gives nonsense."),
        "SELECT ted + za % 24\nFROM hlidka;\n", "SELECT (ted + za) % 24\nFROM hlidka;\n",
        tests=checks(lambda v: {"hlidka": table("ted za", [23, v], [9, v])}))
    s.practice("modulo", ("Tři brány", "Three gates"),
        ("Tabulka listky má sloupec cislo. Lidé jdou po řadě do tří bran: brána je zbytek po dělení třemi plus 1. Vypiš číslo lístku a jeho bránu.",
         "The table listky has the column cislo. People go in turn to three gates: the gate is the remainder after dividing by three plus 1. Print the ticket number and its gate."),
        "SELECT cislo\nFROM listky;\n", "SELECT cislo, cislo % 3 + 1\nFROM listky;\n",
        tests=checks(lambda v: {"listky": table("cislo", [17], [v], [30])}))

    # ---- oblast 2
    s.practice("conditions", ("Oprav: co dochází", "Fix: what is running out"),
        ("Tabulka zbozi má sloupce nazev, kusy a mez. Dotaz má vypsat názvy zboží, kterého je méně než jeho mez, ale vypisuje to, čeho je dost.",
         "The table zbozi has the columns nazev, kusy and mez. The query should print the names of goods that are below their limit, but it prints the plentiful ones."),
        "SELECT nazev\nFROM zbozi\nWHERE kusy > mez;\n", "SELECT nazev\nFROM zbozi\nWHERE kusy < mez;\n",
        tests=checks(lambda v: {"zbozi": table("nazev kusy mez", ["lano", 1, v], ["sůl", 12, v], ["med", v, 5], ["svíčka", 4, 4])}))
    s.practice("conditions", ("Špatné kódy", "Wrong codes"),
        ("Tabulka zamky má sloupce dvere, zadany a spravny. Vypiš dveře a zadaný kód všude, kde se zadaný kód se správným neshoduje.",
         "The table zamky has the columns dvere, zadany and spravny. Print the door and the entered code wherever the entered code does not match the correct one."),
        "SELECT dvere, zadany\nFROM zamky;\n", "SELECT dvere, zadany\nFROM zamky\nWHERE zadany <> spravny;\n",
        tests=checks(lambda v: {"zamky": table("dvere zadany spravny", ["brána", v, 4], ["sklep", 7, 7], ["věž", 3, v], ["stáj", v, v])}))

    s.practice("short_circuit", ("Oprav: nováček v hlídce", "Fix: a rookie on the watch"),
        ("Tabulka vojaci má sloupce jmeno, druh a sluzba (roky). Dotaz má vybrat lučištníky (luk) a kopiníky (kopí) se službou aspoň 5 let, ale pustí i nováčky.",
         "The table vojaci has the columns jmeno, druh and sluzba (years). The query should pick archers (luk) and spearmen (kopí) with at least 5 years of service, but rookies get through too."),
        "SELECT jmeno\nFROM vojaci\nWHERE druh = 'luk' OR druh = 'kopí' AND sluzba >= 5;\n",
        "SELECT jmeno\nFROM vojaci\nWHERE (druh = 'luk' OR druh = 'kopí') AND sluzba >= 5;\n",
        tests=checks(lambda v: {"vojaci": table("jmeno druh sluzba", ["Ada", "luk", 1], ["Bo", "kopí", v], ["Cyr", "luk", v], ["Dan", "meč", 9], ["Eda", "kopí", 6])}))
    s.practice("short_circuit", ("Vody v polici", "Waters on the shelf"),
        ("Tabulka lektvary má sloupce nazev a sila. Vypiš názvy, které končí slovem voda a jejichž síla není od 3 do 6.",
         "The table lektvary has the columns nazev and sila. Print the names that end with the word voda and whose strength is not from 3 to 6."),
        "SELECT nazev\nFROM lektvary;\n", "SELECT nazev\nFROM lektvary\nWHERE nazev LIKE '%voda' AND sila NOT BETWEEN 3 AND 6;\n",
        tests=checks(lambda v: {"lektvary": table("nazev sila", ["živá voda", v], ["mrtvá voda", 8], ["voda z ledu", 9], ["medová voda", 4], ["odvar", 1])}))

    # ---- oblast 3
    s.practice("loops", ("Oprav: stupně vítězů", "Fix: the podium"),
        ("Tabulka zavod má sloupce jmeno a cas. Dotaz má vypsat tři nejrychlejší od nejlepšího, ale vypisuje tři nejpomalejší.",
         "The table zavod has the columns jmeno and cas. The query should print the three fastest, best first, but it prints the three slowest."),
        "SELECT jmeno, cas\nFROM zavod\nORDER BY cas DESC\nLIMIT 3;\n", "SELECT jmeno, cas\nFROM zavod\nORDER BY cas\nLIMIT 3;\n",
        tests=checks(lambda v: {"zavod": table("jmeno cas", ["Ada", 25], ["Bo", v], ["Cyr", 31], ["Dan", 23], ["Eda", 22], ["Fík", 40])}, ordered=True))
    s.practice("loops", ("Druhý a třetí", "Second and third"),
        ("Tabulka hraci má sloupce jmeno a body. Vítěz už cenu dostal. Vypiš jméno a body druhého a třetího v pořadí od nejvyšších bodů.",
         "The table hraci has the columns jmeno and body. The winner already has a prize. Print the name and points of the second and third, ordered from the highest points."),
        "SELECT jmeno, body\nFROM hraci\nORDER BY body DESC\nLIMIT 2;\n", "SELECT jmeno, body\nFROM hraci\nORDER BY body DESC\nLIMIT 2 OFFSET 1;\n",
        tests=checks(lambda v: {"hraci": table("jmeno body", ["Lex", v], ["Ida", 60], ["Ula", 1], ["Ota", 41], ["Rok", 0])}, ordered=True))

    s.practice("sql_aggregates", ("Oprav: hosté, ne návštěvy", "Fix: guests, not visits"),
        ("Tabulka navstevy má sloupec host s číslem hosta. Dotaz má vypsat počet různých hostů a nejvyšší číslo hosta, ale počítá každou návštěvu.",
         "The table navstevy has the column host with the guest number. The query should print the number of different guests and the highest guest number, but it counts every visit."),
        "SELECT COUNT(host), MAX(host)\nFROM navstevy;\n", "SELECT COUNT(DISTINCT host), MAX(host)\nFROM navstevy;\n",
        tests=checks(lambda v: {"navstevy": table("host", [1], [1], [v], [1], [v])}))
    s.practice("sql_aggregates", ("Účet z trhu", "The market bill"),
        ("Tabulka nakup má sloupce zbozi, kusy a cena (za kus). Vypiš jedním řádkem, kolik stál celý nákup, nejnižší cenu a nejvyšší cenu.",
         "The table nakup has the columns zbozi, kusy and cena (per piece). Print in one row what the whole purchase cost, the lowest price and the highest price."),
        "SELECT SUM(cena)\nFROM nakup;\n", "SELECT SUM(kusy * cena), MIN(cena), MAX(cena)\nFROM nakup;\n",
        tests=checks(lambda v: {"nakup": table("zbozi kusy cena", ["chléb", 2, 3], ["sůl", v, 5], ["med", 1, v], ["lano", 3, 4])}))

    # ---- oblast 4
    s.practice("functions", ("Oprav: zaokrouhlení dolů", "Fix: rounding down"),
        ("Tabulka mereni má sloupec soucet tří měření. Dotaz má vypsat jejich průměr (soucet děleno třemi) zaokrouhlený na celé číslo, ale vždy jen usekne desetiny.",
         "The table mereni has the column soucet, the sum of three readings. The query should print their average (soucet divided by three) rounded to a whole number, but it just cuts the decimals off."),
        "SELECT CAST(soucet / 3.0 AS INTEGER)\nFROM mereni;\n", "SELECT ROUND(soucet / 3.0)\nFROM mereni;\n",
        tests=checks(lambda v: {"mereni": table("soucet", [8], [v], [20])}))
    s.practice("functions", ("Noc a den", "Night and day"),
        ("Tabulka teploty má sloupce noc a den. Vypiš jejich rozdíl (vždy kladně) a průměr zaokrouhlený na jedno desetinné místo.",
         "The table teploty has the columns noc and den. Print their difference (always positive) and the average rounded to one decimal place."),
        "SELECT den - noc\nFROM teploty;\n", "SELECT ABS(den - noc), ROUND((den + noc) / 2.0, 1)\nFROM teploty;\n",
        tests=checks(lambda v: {"teploty": table("noc den", [-3, v], [10, 4], [v, -2])}))

    s.practice("string", ("Oprav: konec nápisu", "Fix: the end of the inscription"),
        ("Tabulka napisy má sloupce text a n. Dotaz má vypsat posledních n znaků každého textu, ale vypisuje trochu jiné.",
         "The table napisy has the columns text and n. The query should print the last n characters of every text, but it prints slightly different ones."),
        "SELECT SUBSTR(text, LENGTH(text) - n, n)\nFROM napisy;\n", "SELECT SUBSTR(text, LENGTH(text) - n + 1, n)\nFROM napisy;\n",
        tests=checks(lambda v: {"napisy": table("text n", ["nejvzácnější lektvar z bažin", v], ["nejstarší kronika z citadely", 4])}))
    s.practice("string", ("Štítky do šatny", "Cloakroom tags"),
        ("Tabulka hraci má sloupce prijmeni a cislo. Štítek jsou první tři písmena příjmení velkými a hned za nimi číslo, třeba NOV7. Vypiš štítek a délku příjmení.",
         "The table hraci has the columns prijmeni and cislo. A tag is the first three letters of the surname in capitals followed by the number, such as NOV7. Print the tag and the length of the surname."),
        "SELECT prijmeni\nFROM hraci;\n", "SELECT UPPER(SUBSTR(prijmeni, 1, 3)) || cislo, LENGTH(prijmeni)\nFROM hraci;\n",
        tests=checks(lambda v: {"hraci": table("prijmeni cislo", ["novak", v], ["kral", 12], ["dvorakova", v])}))

    s.practice("sql_case", ("Oprav: nikdo není výborný", "Fix: nobody is excellent"),
        ("Tabulka zkousky má sloupce jmeno a body. Od 90 bodů je hodnocení výborně, od 50 prošel, jinak neprošel. Dotaz ale výborně nikdy nedá.",
         "The table zkousky has the columns jmeno and body. From 90 points the grade is výborně (excellent), from 50 prošel (passed), otherwise neprošel (failed). But the query never gives výborně."),
        "SELECT jmeno, body,\n    CASE WHEN body >= 50 THEN 'prošel' WHEN body >= 90 THEN 'výborně' ELSE 'neprošel' END\nFROM zkousky;\n",
        "SELECT jmeno, body,\n    CASE WHEN body >= 90 THEN 'výborně' WHEN body >= 50 THEN 'prošel' ELSE 'neprošel' END\nFROM zkousky;\n",
        tests=checks(lambda v: {"zkousky": table("jmeno body", ["Ada", 95], ["Bo", v], ["Cyr", 60])}))
    s.practice("sql_case", ("Poštovné", "Postage"),
        ("Tabulka baliky má sloupec vaha. Do 5 včetně se platí 2 groše, do 10 včetně 4 groše a nad 10 ke 4 grošům ještě 1 za každou jednotku navíc. Vypiš váhu a cenu.",
         "The table baliky has the column vaha (weight). Up to and including 5 costs 2 groats, up to and including 10 costs 4, above 10 it is 4 plus 1 for every extra unit. Print the weight and the price."),
        "SELECT vaha, 2\nFROM baliky;\n",
        "SELECT vaha,\n    CASE WHEN vaha <= 5 THEN 2 WHEN vaha <= 10 THEN 4 ELSE 4 + (vaha - 10) END\nFROM baliky;\n",
        tests=checks(lambda v: {"baliky": table("vaha", [3], [v], [10], [14])}))

    # ---- oblast 5
    s.practice("arrays", ("Oprav: sklad po druzích", "Fix: stock by kind"),
        ("Tabulka sklad má sloupce druh a kusy, jeden druh je v ní vícekrát. Dotaz má vypsat každý druh jednou s celkovým počtem kusů, ale počet nesedí.",
         "The table sklad has the columns druh and kusy, one kind appears several times. The query should print every kind once with its total count, but the count is wrong."),
        "SELECT druh, kusy\nFROM sklad\nGROUP BY druh;\n", "SELECT druh, SUM(kusy)\nFROM sklad\nGROUP BY druh;\n",
        tests=checks(lambda v: {"sklad": table("druh kusy", ["chléb", v], ["sýr", 4], ["chléb", 7], ["sýr", 1])}))
    s.practice("arrays", ("Služby na věžích", "Tower duty"),
        ("Tabulka zaznamy má sloupce vez a hodin, co řádek, to jedna služba. Vypiš ke každé věži počet služeb a jejich průměrnou délku.",
         "The table zaznamy has the columns vez and hodin, each row is one shift. Print for every tower the number of shifts and their average length."),
        "SELECT vez, COUNT(*)\nFROM zaznamy\nGROUP BY vez;\n", "SELECT vez, COUNT(*), AVG(hodin)\nFROM zaznamy\nGROUP BY vez;\n",
        tests=checks(lambda v: {"zaznamy": table("vez hodin", ["sever", v], ["jih", 4], ["sever", 9], ["jih", 6], ["sever", 1])}))
    s.practice("arrays", ("Stráže po dnech a branách", "Guards by day and gate"),
        ("Tabulka hlidky má sloupce den, brana a straze. Vypiš pro každou dvojici dne a brány, kolik strážných tam dohromady stálo.",
         "The table hlidky has the columns den (day), brana (gate) and straze (guards). Print for every pair of day and gate how many guards stood there in total."),
        "SELECT den, SUM(straze)\nFROM hlidky\nGROUP BY den;\n", "SELECT den, brana, SUM(straze)\nFROM hlidky\nGROUP BY den, brana;\n",
        tests=checks(lambda v: {"hlidky": table("den brana straze", ["po", "sever", v], ["po", "sever", 2], ["po", "jih", 1], ["út", "sever", 3], ["út", "sever", v])}))

    s.practice("sql_having", ("Oprav: štědří dárci", "Fix: generous donors"),
        ("Tabulka dary má sloupce darce a castka. Dotaz má vypsat dárce, kteří dali dohromady aspoň 10, a jejich součet. Teď ale bere jen jednotlivé velké dary.",
         "The table dary has the columns darce and castka. The query should print donors who gave at least 10 altogether, with their sum. Right now it only counts single large gifts."),
        "SELECT darce, SUM(castka)\nFROM dary\nWHERE castka >= 10\nGROUP BY darce;\n",
        "SELECT darce, SUM(castka)\nFROM dary\nGROUP BY darce\nHAVING SUM(castka) >= 10;\n",
        tests=checks(lambda v: {"dary": table("darce castka", ["Ida", 6], ["Ida", 5], ["Lex", 12], ["Ota", v], ["Ota", 3])}))
    s.practice("sql_having", ("Rychlí a vytrvalí", "Fast and persistent"),
        ("Tabulka pokusy má sloupce hrac a cas. Do finále jde, kdo má aspoň dva pokusy a průměrný čas pod 10. Vypiš jeho jméno a průměr.",
         "The table pokusy has the columns hrac and cas. The final is for those with at least two tries and an average time under 10. Print the name and the average."),
        "SELECT hrac, AVG(cas)\nFROM pokusy\nGROUP BY hrac;\n",
        "SELECT hrac, AVG(cas)\nFROM pokusy\nGROUP BY hrac\nHAVING COUNT(*) >= 2 AND AVG(cas) < 10;\n",
        tests=checks(lambda v: {"pokusy": table("hrac cas", ["Ada", v], ["Ada", 8], ["Bo", 3], ["Cyr", 20], ["Cyr", 4], ["Dan", 5], ["Dan", 6])}))

    # ---- oblast 6
    s.practice("sql_join", ("Oprav: cizí koně", "Fix: the wrong horses"),
        ("Tabulka rytiri (id, jmeno) a kone (id, jmeno, majitel, vek), kde majitel je id rytíře. Dotaz má vypsat rytíře, jeho koně a věk koně, ale dává jim cizí koně.",
         "Tables rytiri (id, jmeno) and kone (id, jmeno, majitel, vek), where majitel is the knight's id. The query should print the knight, their horse and the horse's age, but it gives them other knights' horses."),
        "SELECT r.jmeno, k.jmeno, k.vek\nFROM rytiri AS r\nJOIN kone AS k ON k.id = r.id;\n",
        "SELECT r.jmeno, k.jmeno, k.vek\nFROM rytiri AS r\nJOIN kone AS k ON k.majitel = r.id;\n",
        tests=checks(lambda v: {"rytiri": table("id jmeno", [1, "Radim"], [2, "Ula"], [3, "Ota"]),
                                "kone": table("id jmeno majitel vek", [1, "Blesk", 2, v], [2, "Vrbka", 3, 7], [3, "Kuře", 1, 4])}))
    s.practice("sql_join", ("Kdo čte co", "Who reads what"),
        ("Tabulky ctenari (id, jmeno), knihy (id, nazev, stran) a vypujcky (ctenar, kniha) s jejich id. Vypiš ke každé výpůjčce jméno čtenáře, název knihy a počet stran.",
         "Tables ctenari (id, jmeno), knihy (id, nazev, stran) and vypujcky (ctenar, kniha) holding their ids. For every loan print the reader's name, the book title and the number of pages."),
        "SELECT ctenar, kniha\nFROM vypujcky;\n",
        "SELECT c.jmeno, k.nazev, k.stran\nFROM vypujcky AS v\nJOIN ctenari AS c ON c.id = v.ctenar\nJOIN knihy AS k ON k.id = v.kniha;\n",
        tests=checks(lambda v: {"ctenari": table("id jmeno", [1, "Ida"], [2, "Lex"]),
                                "knihy": table("id nazev stran", [1, "Runy", v], [2, "Byliny", 120], [3, "Mapy", 90]),
                                "vypujcky": table("ctenar kniha", [2, 1], [1, 3], [1, 2])}))
    s.practice("sql_join", ("Učitelé a žáci", "Teachers and pupils"),
        ("Tabulka lide má sloupce id, jmeno, ucitel (id jiného člověka ze stejné tabulky) a rok. Vypiš jméno žáka, jméno jeho učitele a rok. Kdo učitele nemá, ve výpisu není.",
         "The table lide has the columns id, jmeno, ucitel (the id of another person in the same table) and rok. Print the pupil's name, their teacher's name and the year. People with no teacher are left out."),
        "SELECT jmeno, ucitel, rok\nFROM lide;\n",
        "SELECT zak.jmeno, ucitel.jmeno, zak.rok\nFROM lide AS zak\nJOIN lide AS ucitel ON ucitel.id = zak.ucitel;\n",
        tests=checks(lambda v: {"lide": table("id jmeno ucitel rok", [1, "Orm", None, 1], [2, "Ida", 1, v], [3, "Lex", 1, 4], [4, "Ula", 2, 2])}))

    s.practice("sql_null", ("Oprav: nikdo se nehlásí", "Fix: nobody steps forward"),
        ("Tabulka ukoly má sloupce nazev, resitel a body. Dotaz má vypsat název a body úkolů, které nikdo neřeší, ale nevrátí nic.",
         "The table ukoly has the columns nazev, resitel (solver) and body. The query should print the name and points of tasks nobody is solving, but it returns nothing."),
        "SELECT nazev, body\nFROM ukoly\nWHERE resitel = NULL;\n", "SELECT nazev, body\nFROM ukoly\nWHERE resitel IS NULL;\n",
        tests=checks(lambda v: {"ukoly": table("nazev resitel body", ["lano", None, v], ["sůl", "Ida", 3], ["med", None, 2])}))
    s.practice("sql_null", ("I ti bez mincí", "Even those without coins"),
        ("Tabulky lide (id, jmeno) a mince (clovek, pocet). Vypiš každého člověka a kolik má mincí dohromady. Kdo žádný záznam nemá, má 0, ne NULL.",
         "Tables lide (id, jmeno) and mince (clovek, pocet). Print every person and how many coins they have altogether. Whoever has no record has 0, not NULL."),
        "SELECT l.jmeno, SUM(m.pocet)\nFROM lide AS l\nJOIN mince AS m ON m.clovek = l.id\nGROUP BY l.id, l.jmeno;\n",
        "SELECT l.jmeno, COALESCE(SUM(m.pocet), 0)\nFROM lide AS l\nLEFT JOIN mince AS m ON m.clovek = l.id\nGROUP BY l.id, l.jmeno;\n",
        tests=checks(lambda v: {"lide": table("id jmeno", [1, "Ida"], [2, "Lex"], [3, "Ota"]), "mince": table("clovek pocet", [1, v], [1, 2], [3, 7])}))
    s.practice("sql_null", ("Nezaplacené zásilky", "Unpaid parcels"),
        ("Tabulka zasilky má sloupce cislo, cena a zaplaceno. Prázdné zaplaceno znamená, že nepřišlo nic. Vypiš číslo a dluh u každé zásilky, která není zaplacená celá.",
         "The table zasilky has the columns cislo, cena and zaplaceno (paid). An empty zaplaceno means nothing has arrived. Print the number and the debt for every parcel that is not fully paid."),
        "SELECT cislo, cena - zaplaceno\nFROM zasilky\nWHERE zaplaceno < cena;\n",
        "SELECT cislo, cena - COALESCE(zaplaceno, 0)\nFROM zasilky\nWHERE zaplaceno IS NULL OR zaplaceno < cena;\n",
        tests=checks(lambda v: {"zasilky": table("cislo cena zaplaceno", [1, 10, 10], [2, v, None], [3, 30, v], [4, 5, 0], [5, 3, 7])}))

    # ---- oblast 7
    s.practice("sql_create", ("Oprav: osmnáctiletí", "Fix: the eighteen-year-olds"),
        ("Do tabulky ucastnici smí jen ti, komu je aspoň 18. Data jdou z tabulky zadosti (cislo, vek), ale právě osmnáctiletí se dovnitř nedostanou. Oprav pravidlo.",
         "Only those aged at least 18 may get into the table ucastnici. Data come from the table zadosti (cislo, vek), but exactly eighteen-year-olds do not get in. Fix the rule."),
        "CREATE TABLE ucastnici (cislo INTEGER, vek INTEGER CHECK (vek > 18));\nINSERT OR IGNORE INTO ucastnici SELECT cislo, vek FROM zadosti;\n",
        "CREATE TABLE ucastnici (cislo INTEGER, vek INTEGER CHECK (vek >= 18));\nINSERT OR IGNORE INTO ucastnici SELECT cislo, vek FROM zadosti;\n",
        tests=checks(lambda v: {"zadosti": table("cislo vek", [v, 30], [11, 18], [12, 17])}, check="SELECT cislo, vek FROM ucastnici"))
    inserts = "INSERT OR IGNORE INTO sklad SELECT kod, nazev, kusy FROM dodavky;\nINSERT OR IGNORE INTO sklad (kod, nazev) SELECT kod, nazev FROM novinky;\n"
    s.practice("sql_create", ("Sklad s pravidly", "A store with rules"),
        ("Doplň do CREATE TABLE pravidla: kod se nesmí opakovat, nazev je povinný a kusy jsou bez udání 0. Řádky, které pravidla poruší, připravené příkazy INSERT zahodí.",
         "Add rules to CREATE TABLE: kod must not repeat, nazev is required and kusy is 0 when not given. The prepared INSERT statements throw away rows that break the rules."),
        "CREATE TABLE sklad (kod INTEGER, nazev TEXT, kusy INTEGER);\n" + inserts,
        "CREATE TABLE sklad (kod INTEGER PRIMARY KEY, nazev TEXT NOT NULL, kusy INTEGER DEFAULT 0);\n" + inserts,
        tests=checks(lambda v: {"dodavky": table("kod nazev kusy", [1, "lano", v], [2, None, 3], [1, "kopie", 9]),
                                "novinky": table("kod nazev", [3, "sůl"], [1, "med"])}, check="SELECT kod, nazev, kusy FROM sklad"))
    s.practice("sql_create", ("Rozvrh učeben", "The classroom timetable"),
        ("Založ tabulku rozvrh se sloupci mistnost, hodina a trida. Hodina je od 1 do 8 a jedna místnost smí mít v jednu hodinu jen jednu třídu. Naplň ji z tabulky zadosti a řádky porušující pravidla zahoď přes INSERT OR IGNORE.",
         "Create a table rozvrh with the columns mistnost, hodina and trida. The hour is from 1 to 8 and one room may hold only one class in one hour. Fill it from the table zadosti and drop rows that break the rules with INSERT OR IGNORE."),
        "CREATE TABLE rozvrh (mistnost TEXT, hodina INTEGER, trida INTEGER);\nINSERT OR IGNORE INTO rozvrh SELECT mistnost, hodina, trida FROM zadosti;\n",
        "CREATE TABLE rozvrh (\n    mistnost TEXT,\n    hodina INTEGER CHECK (hodina BETWEEN 1 AND 8),\n    trida INTEGER,\n    UNIQUE (mistnost, hodina)\n);\nINSERT OR IGNORE INTO rozvrh SELECT mistnost, hodina, trida FROM zadosti;\n",
        tests=checks(lambda v: {"zadosti": table("mistnost hodina trida", ["A", 1, v], ["A", 1, 17], ["B", 1, 2], ["A", 9, 3], ["A", 2, v])},
                     check="SELECT mistnost, hodina, trida FROM rozvrh"))

    s.practice("familiar", ("Oprav: sova zapomíná", "Fix: the forgetful owl"),
        ("Tabulka pamet má sloupce soucet a krok. Sova má dvakrát po sobě přičíst krok k součtu a pak ho vypsat, ale pokaždé si starý součet přepíše.",
         "The table pamet has the columns soucet and krok. The owl should add krok to the sum twice in a row and then print it, but every time it overwrites the old sum."),
        "UPDATE pamet SET soucet = krok;\nUPDATE pamet SET soucet = krok;\nSELECT soucet FROM pamet;\n",
        "UPDATE pamet SET soucet = soucet + krok;\nUPDATE pamet SET soucet = soucet + krok;\nSELECT soucet FROM pamet;\n",
        tests=checks(lambda v: {"pamet": table("soucet krok", [100, v])}))
    s.practice("familiar", ("Co bylo předtím", "What came before"),
        ("Tabulka pamet má jeden řádek se sloupci ted, predtim a krok. Jeden tik uloží ted do predtim a k ted přičte krok. Proveď tři tiky a vypiš ted a predtim.",
         "The table pamet has one row with the columns ted (now), predtim (before) and krok. One tick stores ted into predtim and adds krok to ted. Run three ticks and print ted and predtim."),
        "SELECT ted, predtim\nFROM pamet;\n",
        "UPDATE pamet SET predtim = ted, ted = ted + krok;\nUPDATE pamet SET predtim = ted, ted = ted + krok;\nUPDATE pamet SET predtim = ted, ted = ted + krok;\nSELECT ted, predtim\nFROM pamet;\n",
        tests=checks(lambda v: {"pamet": table("ted predtim krok", [1, 0, v])}))

    # ---- oblast 8
    s.practice("sql_subquery", ("Oprav: jen první dlužník", "Fix: only the first debtor"),
        ("Tabulky lide (id, jmeno, vek) a dluznici (clovek) s id lidí. Dotaz má vypsat jméno a věk všech dlužníků, ale neukáže všechny.",
         "Tables lide (id, jmeno, vek) and dluznici (clovek) holding people's ids. The query should print the name and age of all debtors, but it does not show them all."),
        "SELECT jmeno, vek\nFROM lide\nWHERE id = (SELECT clovek FROM dluznici);\n",
        "SELECT jmeno, vek\nFROM lide\nWHERE id IN (SELECT clovek FROM dluznici);\n",
        tests=checks(lambda v: {"lide": table("id jmeno vek", [1, "Ida", 20], [2, "Lex", v], [3, "Ota", 33]), "dluznici": table("clovek", [2], [3])}))
    s.practice("sql_subquery", ("Nikdy dlouho pryč", "Never gone for long"),
        ("Tabulky knihy (id, nazev, stran) a vypujcky (kniha, dni). Vypiš název a počet stran knih, které nikdy nebyly půjčené na víc než 10 dní. Knihy bez výpůjčky sem patří také.",
         "Tables knihy (id, nazev, stran) and vypujcky (kniha, dni). Print the title and pages of books that were never on loan for more than 10 days. Books with no loan belong here too."),
        "SELECT nazev, stran\nFROM knihy;\n",
        "SELECT nazev, stran\nFROM knihy AS k\nWHERE NOT EXISTS (SELECT 1 FROM vypujcky AS v WHERE v.kniha = k.id AND v.dni > 10);\n",
        tests=checks(lambda v: {"knihy": table("id nazev stran", [1, "Runy", 100], [2, "Hvězdy", 200], [3, "Byliny", v], [4, "Mapy", 50]),
                                "vypujcky": table("kniha dni", [1, v], [2, 30], [3, 10], [3, 4])}))

    s.practice("sql_sets", ("Oprav: ztracené tržby", "Fix: the lost takings"),
        ("Tabulky rano a vecer mají sloupec castka, co řádek, to jeden prodej. Dotaz má sečíst celý den, ale stejné částky započítá jen jednou.",
         "Tables rano and vecer have the column castka, each row is one sale. The query should total the whole day, but equal amounts are counted only once."),
        "SELECT SUM(castka)\nFROM (SELECT castka FROM rano UNION SELECT castka FROM vecer);\n",
        "SELECT SUM(castka)\nFROM (SELECT castka FROM rano UNION ALL SELECT castka FROM vecer);\n",
        tests=checks(lambda v: {"rano": table("castka", [5], [v]), "vecer": table("castka", [5], [v])}))
    s.practice("sql_sets", ("Byli na obou", "Attended both"),
        ("Tabulky zkouska a prednaska mají sloupec cislo se studentem. Vypiš čísla studentů, kteří byli na obou.",
         "Tables zkouska and prednaska have the column cislo with a student. Print the numbers of students who attended both."),
        "SELECT cislo\nFROM zkouska;\n", "SELECT cislo FROM zkouska\nINTERSECT\nSELECT cislo FROM prednaska;\n",
        tests=checks(lambda v: {"zkouska": table("cislo", [1], [2], [v], [15]), "prednaska": table("cislo", [v], [2], [21])}))

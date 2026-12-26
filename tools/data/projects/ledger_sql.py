"""Kniha cechu v SQL: databáze cechu, která roste z vlastního skriptu hráče. Ostatní jazyky ji mají v ledger.py.

Každý krok otevře skript z předchozího kroku a hráč do něj přidává. Skript běží celý nad tabulkami testu,
pak kontrolní dotaz (check) přečte jednu stránku knihy. Aby šlo z rostoucího skriptu zkoušet cokoli staršího,
má každá stránka předepsané jméno: dotazy jsou pohledy (regal, doplnit, …), data vlastní tabulky (sklad, nakupy, …).
U pohledů kontrola nečte názvy sloupců, jen jejich pořadí. Výjimkou je uctenky, které v kroku 17 dostanou sloupec
navíc. U vlastních tabulek jsou názvy sloupců součástí zadání, kontrola je používá. Protože skript běží před kontrolou,
zkušební řádky (začínají slovem zkouska) do tabulek vkládá kontrola sama, a tak jde ověřit i omezení a triggery.

Vedení postupně mizí: kroky 1 až 3 dávají přesné zadání, 4 až 10 popisují chování se dvěma nápovědami,
11 až 14 mají jednu nápovědu, 15 až 17 žádnou.

Očekávané výsledky počítá skutečné SQLite nad vzorovými řešeními v game/tests/projects/sql (každé je předchozí
krok a nové řádky). Spuštění: py -3.12 tools/data/projects/ledger_sql.py
"""
import json
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOLUTIONS = ROOT / "game/tests/projects/sql"
OUT = ROOT / "game/data/languages/sql/project.json"
MAX_STEPS = 200000
CATEGORY = ("dřívější chování, krok %d", "earlier behaviour, step %d")
STARTER = """-- Kniha cechu: každou stránku knihy ulož jako pohled.
CREATE VIEW regal AS
SELECT nazev
FROM zbozi;
"""

# Tabulky, které dodává test: sloupce a krok, od kterého je skript dostává.
TABLES = {
    "zbozi": ("nazev druh kusy cena", 1),
    "prodeje": ("cislo zakaznik zbozi kusy cena", 4),
    "zakaznici": ("id jmeno mesto", 6),
    "dodavky": ("nazev kusy cena", 9),
    "hlidane": ("nazev minimum", 11),
    "presuny": ("nazev kusy", 13),
}


def case(check, data=None, category=None, ordered=False, keep=False):
    """Jeden test. keep=True: test se v dalších krocích zopakuje jako hlídač dřívějšího chování."""
    return dict(check=check, data=data or {}, category=category, ordered=ordered, keep=keep)


# ---------------------------------------------------------------- data

EMPTY = ("prázdné tabulky", "empty tables")

STOCK = [["mec", "zbran", 27, 40], ["luk", "zbran", 3, 60], ["chleb", "potraviny", 29, 2], ["med", "potraviny", 30, 9],
         ["stit", "zbran", 11, 120], ["koberec", "latky", 12, 500], ["stary stan", "naradi", 0, 200]]

PEOPLE = [[1, "Ada", "Brod"], [2, "Jan", "Lhota"], [3, "Eva", "Brod"], [4, "Bára", None], [5, "Ota", None], [6, "Vít", "Brod"]]

SALES = [[1, 1, "mec", 2, 40], [2, 2, "luk", 3, 60], [3, 1, "stit", 5, 120], [4, 3, "chleb", 50, 2], [5, 2, "mec", 1, 99],
         [6, 1, "lano", 0, 12]]

HISTORY = [[1, 1, "mec", 2, 40], [2, 1, "chleb", 50, 2], [3, 2, "luk", 3, 60], [4, 1, "mec", 4, 99], [5, 3, "chleb", 4, 2],
           [6, 2, "lano", 0, 12], [7, 3, "luk", 1, 60], [8, 1, "mec", -1, 40]]


def views(name, datasets, ordered=False):
    """Testy jednoho pohledu; první sada dat hlídá stránku i v dalších krocích."""
    return [case("SELECT * FROM %s;" % name, data, category, ordered, i == 0) for i, (data, category) in enumerate(datasets)]


def interleave(*groups):
    """První dva testy hráč vidí, proto jde napřed první test každé stránky."""
    firsts = [g[0] for g in groups] + ([groups[0][1]] if len(groups) == 1 else [])
    return firsts + [t for g in groups for t in g if not any(t is f for f in firsts)]


# Viditelným testům se doplní tabulky, které jejich sada nezmiňuje, aby hráč viděl celé knihy.
SAMPLE = {"zbozi": STOCK, "prodeje": SALES, "zakaznici": PEOPLE, "dodavky": [["mec", 5, 45], ["sul", 20, 1]],
          "hlidane": [["mec", 40], ["chleb", 10]], "presuny": [["mec", 10], ["chleb", 5]]}

# ---------------------------------------------------------------- kroky

UCTENKY = "SELECT cislo, zakaznik, zbozi, kusy, castka, stitek FROM uctenky;"

SKLAD_RULES = """INSERT OR IGNORE INTO sklad (nazev, druh, cena) VALUES ('zkouska lopata', 'naradi', 25);
INSERT OR IGNORE INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska lopata', 'naradi', 3, 30);
INSERT OR IGNORE INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska kbelik', 'naradi', -1, 30);
INSERT OR IGNORE INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska hrabe', 'naradi', 2, 0);
INSERT OR IGNORE INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska sekera', 'naradi', 0, 1);
SELECT nazev, kusy, cena FROM sklad WHERE nazev LIKE 'zkouska%';"""

# DEFAULT platí jen pro vynechaný sloupec: napsaný NULL v kusech (sito) musí tabulka odmítnout.
SKLAD_MISSING = """INSERT OR IGNORE INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska motyka', NULL, 2, 10);
INSERT OR IGNORE INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska vidle', 'naradi', 2, NULL);
INSERT OR IGNORE INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska sito', 'naradi', NULL, 10);
INSERT OR IGNORE INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska pila', 'naradi', 4, -5);
INSERT OR IGNORE INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska srp', 'naradi', 4, 5);
SELECT nazev, kusy, cena FROM sklad WHERE nazev LIKE 'zkouska%';"""

WAREHOUSE = "SELECT * FROM sklad WHERE nazev NOT LIKE 'zkouska%';"

MOVE_STOCK = [["mec", "zbran", 27, 40], ["luk", "zbran", 3, 60], ["chleb", "potraviny", 29, 2], ["stit", "zbran", 11, 120]]
MOVES = [["mec", 10], ["luk", 3], ["chleb", 100], ["drak", 1]]

PRICE_LOG = """INSERT INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska', 'naradi', 10, 50);
UPDATE sklad SET cena = 60 WHERE nazev = 'zkouska';
UPDATE sklad SET cena = 60 WHERE nazev = 'zkouska';
UPDATE sklad SET kusy = 9 WHERE nazev = 'zkouska';
UPDATE sklad SET cena = 55 WHERE nazev = 'zkouska';
SELECT nazev, stara, nova FROM zmeny WHERE nazev = 'zkouska';"""

SALE = """INSERT INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska', 'naradi', 10, 5);
INSERT INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska druha', 'naradi', 10, 5);
INSERT INTO nakupy (cislo, odberatel, zbozi, kusy, castka) VALUES (9001, 1, 'zkouska', 3, 15);
INSERT INTO nakupy (cislo, odberatel, zbozi, kusy, castka) VALUES (9002, 1, 'zkouska', 7, 35);
SELECT nazev, kusy FROM sklad WHERE nazev LIKE 'zkouska%';"""

LOYAL = "SELECT cislo, castka, COALESCE(poznamka, '') FROM uctenky;"
LOYAL_A = [[1, 1, "mec", 3, 400], [2, 1, "mec", 1, 400], [3, 1, "mec", 1, 400], [4, 2, "mec", 1, 400], [5, 1, "mec", 1, 50]]
LOYAL_B = [[1, 1, "mec", 2, 625], [2, 1, "sul", 1, 10], [3, 2, "med", 1, 1249], [4, 2, "sul", 1, 10], [5, 2, "sul", 1, 10]]

STAGES = [
    dict(
        title=("Kniha cechu 1: regál po bednách", "The Guild Ledger 1: the shelf in crates"),
        story=("Cech si u tebe objednal knihu skladu v databázi. Budeš ji psát celou hru a každý další krok naváže na tvůj vlastní skript. Každou stránku knihy ulož jako pohled: CREATE VIEW jmeno AS a za ním dotaz. Pak se k ní dá kdykoli vrátit.\n\n"
               "Skladník má tabulku zbozi(nazev, druh, kusy, cena), cena je v měďácích za kus. Založ pohled regal se čtyřmi sloupci v tomto pořadí: popis ve tvaru mec (zbran), počet plných beden po 12 kusech, počet kusů, které zbyly mimo bedny, a hodnota celé zásoby v měďácích.\n\n"
               "Pro 27 mečů po 40 měďácích je v pohledu řádek mec (zbran)|2|3|1080.",
               "The guild has ordered a warehouse ledger in a database from you. You will write it throughout the game and every step builds on your own script. Save every page of the ledger as a view: CREATE VIEW name AS followed by a query. You can then return to it at any time.\n\n"
               "The storekeeper has a table zbozi(nazev, druh, kusy, cena), where cena is the price per piece in coppers. Create a view regal with four columns in this order: a label shaped like mec (zbran), the number of full crates of 12 pieces, the number of pieces left outside the crates, and the value of the whole stock in coppers.\n\n"
               "For 27 swords at 40 coppers the view has the row mec (zbran)|2|3|1080."),
        hints=[("Dvě z čísel dostaneš z počtu kusů a dvanáctky: jedno je celý podíl, druhé to, co po dělení zbude.",
                "Two of the numbers come from the piece count and twelve: one is the whole quotient, the other is what the division leaves over."),
               ("Texty se spojují operátorem ||. Mezera i závorky kolem druhu jsou také text v apostrofech.",
                "Texts are joined with the || operator. The space and the brackets around the kind are text in quotes too.")],
        cases=interleave(views("regal", [
            ({"zbozi": [["mec", "zbran", 27, 40], ["chleb", "potraviny", 29, 2], ["lano", "naradi", 12, 5], ["luk", "zbran", 3, 60]]}, None),
            ({"zbozi": [["sul", "potraviny", 120, 1], ["svice", "svetlo", 11, 3]]}, None),
            ({}, EMPTY),
            ({"zbozi": [["stit", "zbran", 0, 90], ["med", "potraviny", 24, 9]]}, ("nula kusů a přesné bedny", "zero pieces and exact crates")),
        ])),
    ),
    dict(
        title=("Kniha cechu 2: co dokoupit", "The Guild Ledger 2: what to restock"),
        story=("Stránku regal nech být a přidej druhou: pohled doplnit se sloupci nazev a kusy.\n\n"
               "Patří do něj zboží, pro které platí aspoň jedno z toho:\n"
               "- zbývá ho méně než 5 kusů,\n"
               "- je to potraviny nebo svetlo a zbývá méně než 30 kusů,\n"
               "- stojí od 100 do 500 měďáků (včetně) a zbývá méně než 12 kusů.\n\n"
               "Zboží, jehož název začíná slovem stary a mezerou, se už nedokupuje, ať je ho jakkoli málo.\n\n"
               "Luk, kterého zbývají 3 kusy, je v pohledu jako luk|3. Řádek stary stan|0 tam nepatří.",
               "Leave the page regal alone and add a second one: a view doplnit with the columns nazev and kusy.\n\n"
               "It contains goods for which at least one of these holds:\n"
               "- fewer than 5 pieces are left,\n"
               "- the kind is potraviny or svetlo and fewer than 30 pieces are left,\n"
               "- the price is from 100 to 500 coppers (inclusive) and fewer than 12 pieces are left.\n\n"
               "Goods whose name starts with the word stary and a space are never restocked, however few are left.\n\n"
               "A luk with 3 pieces left appears in the view as luk|3. The row stary stan|0 does not belong there."),
        hints=[("AND má přednost před OR. Co se má vyhodnotit dohromady, dej do závorek.",
                "AND binds tighter than OR. Put into brackets whatever has to be evaluated together."),
               ("Výjimka pro staré zboží platí pro všechny tři možnosti zároveň. Na začátek názvu se ptá LIKE se znakem %.",
                "The exception for old goods applies to all three options at once. LIKE with the % sign asks about the start of a name.")],
        cases=interleave(views("doplnit", [
            ({"zbozi": STOCK}, None),
            ({"zbozi": [["svice", "svetlo", 29, 3], ["sul", "potraviny", 30, 1], ["dyka", "zbran", 11, 100], ["sekera", "naradi", 11, 500],
                        ["kladivo", "naradi", 11, 501], ["hrnec", "naradi", 5, 99], ["vaza", "ozdoby", 4, 99]]}, ("přesné hranice", "exact limits")),
            ({"zbozi": [["stary med", "potraviny", 2, 9], ["starobyly prsten", "sperk", 2, 900], ["mec", "zbran", 12, 300]]},
             ("staré zboží a podobná jména", "old goods and similar names")),
            ({}, EMPTY),
        ])),
    ),
    dict(
        title=("Kniha cechu 3: přehledy pro mistra", "The Guild Ledger 3: overviews for the master"),
        story=("Mistr chce mít po ruce dvě stránky.\n\n"
               "Pohled nejdrazsi: tři nejdražší položky, sloupce nazev a cena, od nejvyšší ceny. Při stejné ceně rozhodne abeceda.\n"
               "Pohled souhrn: jediný řádek se čtyřmi čísly: kolik je v tabulce zbozi položek, kolik různých druhů, kolik kusů dohromady a jaká je nejvyšší cena.\n\n"
               "Nejdražší může začínat řádkem koberec|500 a souhrn vypadat třeba 7|4|112|500.",
               "The master wants two pages at hand.\n\n"
               "View nejdrazsi: the three most expensive items, columns nazev and cena, from the highest price. Equal prices are decided alphabetically.\n"
               "View souhrn: a single row with four numbers: how many items the table zbozi has, how many different kinds, how many pieces altogether and what the highest price is.\n\n"
               "The most expensive list may start with koberec|500 and the summary may look like 7|4|112|500."),
        hints=[("Pořadí a počet řádků jsou dvě různé věci: nejdřív seřaď, potom ořízni.",
                "Order and number of rows are two different things: sort first, then cut."),
               ("Funkce nad celou tabulkou vrátí jeden řádek. Různé hodnoty umí počítat se slovem DISTINCT uvnitř závorky.",
                "A function over the whole table returns one row. With the word DISTINCT inside the brackets it counts different values.")],
        cases=interleave(
            views("nejdrazsi", [
                ({"zbozi": STOCK}, None),
                ({"zbozi": [["buben", "hudba", 1, 10], ["arfa", "hudba", 2, 10], ["citera", "hudba", 3, 10], ["dudy", "hudba", 4, 5]]},
                 ("stejné ceny", "equal prices")),
                ({"zbozi": [["sul", "potraviny", 5, 1], ["med", "potraviny", 2, 9]]}, ("méně než tři položky", "fewer than three items")),
                ({}, EMPTY),
            ], ordered=True),
            views("souhrn", [
                ({"zbozi": STOCK}, None),
                ({"zbozi": [["buben", "hudba", 1, 10], ["arfa", "hudba", 2, 70]]}, ("jeden druh", "a single kind")),
                ({}, EMPTY),
            ])),
    ),
    dict(
        title=("Kniha cechu 4: účtenky", "The Guild Ledger 4: receipts"),
        story=("Čas sepsat účtenky. V tabulce prodeje(cislo, zakaznik, zbozi, kusy, cena) stojí u každého prodeje cena za kus v den prodeje.\n\n"
               "Založ pohled uctenky se sloupci cislo, zakaznik, zbozi, kusy, castka, stitek, pojmenovanými právě takhle. Částka je počet kusů krát cena. Od 500 měďáků dostane zákazník slevu 20 %, od 100 měďáků 10 %. Měďáky se nedělí, zbytek po slevě zahoď. Prodej s nulou nebo záporným počtem kusů stojí 0.\n"
               "Štítek jsou první tři písmena zboží velkými písmeny, pomlčka a číslo prodeje.\n\n"
               "Prodej číslo 3, pět štítů po 120, dá řádek 3|1|stit|5|480|STI-3.",
               "Time to write receipts. The table prodeje(cislo, zakaznik, zbozi, kusy, cena) records for every sale the price per piece on the day of the sale.\n\n"
               "Create a view uctenky with the columns cislo, zakaznik, zbozi, kusy, castka, stitek, named exactly like this. The amount (castka) is pieces times price. From 500 coppers the customer gets 20 % off, from 100 coppers 10 % off. Coppers cannot be split, so drop the remainder. A sale of zero or fewer pieces costs 0.\n"
               "The label (stitek) is the first three letters of the goods in capitals, a dash and the sale number.\n\n"
               "Sale number 3, five shields at 120, gives the row 3|1|stit|5|480|STI-3."),
        hints=[("Na pořadí větví záleží: částka 600 splní i „aspoň 100“.",
                "The order of the branches matters: 600 also passes “at least 100”."),
               ("Slevu spočítej v celých číslech: nejdřív vynásob, potom vyděl stem.",
                "Work out the discount with whole numbers: multiply first, then divide by a hundred.")],
        cases=interleave([
            case(UCTENKY, {"zbozi": STOCK, "prodeje": SALES}, keep=True),
            case(UCTENKY, {"prodeje": [[1, 1, "med", 1, 500], [2, 1, "med", 1, 499], [3, 2, "sul", 100, 1], [4, 2, "sul", 99, 1],
                                       [5, 3, "med", 7, 9], [6, 3, "koberec", 1, 1237]]}, ("hranice slevy", "discount limits")),
            case(UCTENKY, {"prodeje": [[7, 4, "med", -2, 9], [8, 4, "lano", 0, 700]]}, ("nula a záporný počet", "zero and negative pieces")),
            case(UCTENKY, {}, EMPTY),
        ]),
    ),
    dict(
        title=("Kniha cechu 5: útraty a tahouni", "The Guild Ledger 5: spending and best sellers"),
        story=("Mistr se ptá, kdo nakupuje a co se prodává. Obě stránky postav na účtenkách a počítej jen prodeje s kladným počtem kusů.\n\n"
               "Pohled utraty: za každého zákazníka, který něco koupil, řádek se čtyřmi sloupci: číslo zákazníka, počet nákupů, součet částek a průměrná částka zaokrouhlená na jedno desetinné místo.\n"
               "Pohled tahouni: zboží, kterého se prodalo dohromady aspoň 5 kusů, a kolik to bylo.\n\n"
               "Útrata může vypadat jako 1|3|526|175.3 a tahoun jako mec|6.",
               "The master asks who is buying and what sells. Build both pages on the receipts and count only sales with a positive number of pieces.\n\n"
               "View utraty: for every customer who bought something, a row with four columns: the customer number, the number of purchases, the sum of amounts and the average amount rounded to one decimal place.\n"
               "View tahouni: goods of which at least 5 pieces were sold altogether, and how many.\n\n"
               "A spending row may look like 1|3|526|175.3 and a best seller like mec|6."),
        hints=[("Nejdřív vyřaď řádky, které se nepočítají, a teprve ze zbytku skládej skupiny.",
                "First drop the rows that do not count and only then make groups from the rest."),
               ("Podmínka na jednotlivý řádek a podmínka na celou skupinu patří v dotazu na různá místa.",
                "A condition on a single row and a condition on a whole group belong in different places of the query.")],
        cases=interleave(
            views("utraty", [
                ({"zbozi": STOCK, "prodeje": HISTORY}, None),
                ({"prodeje": [[1, 7, "sul", 0, 1], [2, 8, "sul", 3, 1]]}, ("zákazník jen s prázdným prodejem", "a customer with an empty sale only")),
                ({}, EMPTY),
            ]),
            views("tahouni", [
                ({"zbozi": STOCK, "prodeje": HISTORY}, None),
                ({"prodeje": [[1, 5, "sul", 5, 1], [2, 5, "med", 4, 9], [3, 6, "luk", 9, 60], [4, 6, "luk", -5, 60]]}, ("přesně pět kusů", "exactly five pieces")),
                ({}, EMPTY),
            ])),
    ),
    dict(
        title=("Kniha cechu 6: karta zákazníka", "The Guild Ledger 6: the customer card"),
        story=("Cech má i seznam zákazníků: zakaznici(id, jmeno, mesto).\n\n"
               "Pohled karta: každý zákazník ze seznamu, sloupce jmeno, mesto, počet nákupů a celková útrata. Chybějící město zapiš jako nezname. Kdo nic nekoupil, má 0 a 0.\n"
               "Pohled sousede: dvojice zákazníků ze stejného města, každá jednou, první je ten s menším id. Kdo město nemá, souseda nemá.\n\n"
               "Na kartě může stát Bára|nezname|0|0 a mezi sousedy Ada|Eva.",
               "The guild also has a list of customers: zakaznici(id, jmeno, mesto).\n\n"
               "View karta: every customer on the list, columns jmeno, mesto, number of purchases and total spending. Write a missing town as nezname. Whoever bought nothing has 0 and 0.\n"
               "View sousede: pairs of customers from the same town, each pair once, the first one has the smaller id. Without a town there are no neighbours.\n\n"
               "A card may read Bára|nezname|0|0 and a pair of neighbours Ada|Eva."),
        hints=[("Útraty už máš spočítané na minulé stránce. Spoj s nimi seznam zákazníků tak, aby z něj nikdo nevypadl.",
                "The previous page already worked out the spending. Join the customer list to it so that nobody drops out."),
               ("Tabulku můžeš spojit samu se sebou, když jí dáš dvě přezdívky.",
                "You can join a table with itself if you give it two aliases.")],
        cases=interleave(
            views("karta", [
                ({"zbozi": STOCK, "prodeje": HISTORY, "zakaznici": PEOPLE}, None),
                ({"prodeje": [[1, 1, "sul", 0, 1]], "zakaznici": [[1, "Iva", None], [2, "Petr", "Brod"]]}, ("bez nákupu a bez města", "no purchase and no town")),
                ({"prodeje": HISTORY}, ("žádní zákazníci", "no customers")),
            ]),
            views("sousede", [
                ({"zbozi": STOCK, "prodeje": HISTORY, "zakaznici": PEOPLE}, None),
                ({"zakaznici": [[1, "Iva", None], [2, "Petr", None], [3, "Ema", "Brod"], [4, "Leo", "Lhota"]]}, ("nikdo nemá souseda", "nobody has a neighbour")),
                ({"zakaznici": [[9, "Iva", "Brod"], [2, "Petr", "Brod"]]}, ("menší id stojí první", "the smaller id comes first")),
            ])),
    ),
    dict(
        title=("Kniha cechu 7: vlastní sklad", "The Guild Ledger 7: your own warehouse"),
        story=("Staré knihy přijmou cokoli, i záporný počet mečů. Odteď vede cech vlastní sklad, do kterého se nesmysl nedostane.\n\n"
               "Založ tabulku sklad se sloupci nazev, druh, kusy, cena:\n"
               "- název se neopakuje,\n"
               "- druh ani cena nesmí chybět a cena je kladná,\n"
               "- kusy nesmí chybět ani být záporné. Když je při zápisu nikdo neuvede, je to 0.\n\n"
               "Správnost ověříme zkušebním zbožím, jehož název začíná slovem zkouska: dobré zápisy musí tabulka přijmout a špatné odmítnout. Po zápisu zboží zkouska lopata, naradi, cena 25 v ní stojí zkouska lopata|naradi|0|25.",
               "The old books accept anything, even a negative number of swords. From now on the guild keeps its own warehouse that nonsense cannot get into.\n\n"
               "Create a table sklad with the columns nazev, druh, kusy, cena:\n"
               "- a name never repeats,\n"
               "- neither kind nor price may be missing and the price is positive,\n"
               "- pieces may be neither missing nor negative. When nobody states them on entry, they are 0.\n\n"
               "We will check it with trial goods whose names start with the word zkouska: the table must accept good entries and refuse bad ones. After entering zkouska lopata, naradi, price 25 it holds zkouska lopata|naradi|0|25."),
        hints=[("Každé pravidlo ze zadání se píše rovnou ke sloupci, kterého se týká.",
                "Each rule of the task is written right next to the column it concerns."),
               ("Pro „nesmí chybět“, „když chybí, doplň“ a „musí splnit podmínku“ má SQL tři různá slova. Potřebuješ všechna.",
                "SQL has three different words for “must not be missing”, “fill it in when missing” and “must satisfy a condition”. You need all of them.")],
        cases=[
            case(SKLAD_RULES, {"zbozi": STOCK, "prodeje": HISTORY, "zakaznici": PEOPLE}, keep=True),
            case(SKLAD_MISSING, {}, ("chybějící údaje", "missing values")),
            case(SKLAD_RULES, {}, ("prázdné staré knihy", "empty old books")),
        ],
    ),
    dict(
        title=("Kniha cechu 8: ležáky", "The Guild Ledger 8: dead stock"),
        story=("Některé zboží jen zabírá místo a v knihách se objevují i jména, o kterých skladník neslyšel.\n\n"
               "Pohled lezaky: zboží z tabulky zbozi, které je dražší než průměrná cena v té tabulce a nikdo ho nekoupil. Sloupce nazev a cena. Prodej s nulou nebo záporným počtem kusů se za koupi nepočítá.\n"
               "Pohled nazvy: všechny názvy zboží, které se objevují v tabulce zbozi nebo prodeje, každý jednou.\n\n"
               "Ležákem může být stary stan|200.",
               "Some goods only take up space, and the books also mention names the storekeeper has never heard of.\n\n"
               "View lezaky: goods from the table zbozi that cost more than the average price in that table and that nobody has bought. Columns nazev and cena. A sale of zero or fewer pieces does not count as buying.\n"
               "View nazvy: every goods name that appears in the table zbozi or prodeje, each once.\n\n"
               "A piece of dead stock may be stary stan|200."),
        hints=[("Průměr spočítá vnořený dotaz a hlavní dotaz se s ním porovná. Stejně se dá ptát, jestli k řádku existuje prodej.",
                "A subquery works out the average and the main query compares against it. In the same way you can ask whether a sale exists for a row."),
               ("Dva seznamy názvů umí jeden operátor sečíst do jednoho bez opakování.",
                "One operator can add two lists of names into one without repeats.")],
        cases=interleave(
            views("lezaky", [
                ({"zbozi": STOCK, "prodeje": [[1, 1, "mec", 2, 40], [2, 2, "koberec", 1, 500], [3, 3, "stary stan", 0, 200], [4, 1, "drak", 1, 900]],
                  "zakaznici": PEOPLE}, None),
                ({"zbozi": [["sul", "potraviny", 5, 10], ["med", "potraviny", 2, 10]]}, ("stejné ceny", "equal prices")),
                ({"zbozi": [["sul", "potraviny", 5, 1], ["zlato", "kov", 2, 90]], "prodeje": [[1, 1, "zlato", -1, 90]]}, ("vrácené zboží není koupě", "a return is not a purchase")),
                ({}, EMPTY),
            ]),
            views("nazvy", [
                ({"zbozi": STOCK[:3], "prodeje": [[1, 1, "mec", 2, 40], [2, 2, "drak", 1, 500], [3, 3, "drak", 2, 500]], "zakaznici": PEOPLE}, None),
                ({"prodeje": [[1, 1, "mec", 2, 40], [2, 2, "mec", 1, 40]]}, ("jen prodeje", "sales only")),
                ({}, EMPTY),
            ])),
    ),
    dict(
        title=("Kniha cechu 9: stěhování skladu", "The Guild Ledger 9: moving the warehouse"),
        story=("Nastěhuj nový sklad. Přibyla tabulka dodavky(nazev, kusy, cena).\n\n"
               "1. Přenes zboží ze zbozi do sklad. Řádek, který porušuje pravidla, se vynechá a ostatní projdou. Je-li zboží zapsané dvakrát, platí první zápis.\n"
               "2. Zpracuj dodávky: známému zboží kusy přičti a cenu nahraď novou, neznámé přidej s druhem nove.\n"
               "3. Nakonec vyřaď zboží s nulou kusů, jehož název začíná slovem stary a mezerou.\n\n"
               "Ze zboží mec, zbran, 27 kusů po 40 a dodávky 5 mečů po 45 vznikne ve skladu mec|zbran|32|45.",
               "Fill the new warehouse. There is a new table dodavky(nazev, kusy, cena).\n\n"
               "1. Move the goods from zbozi into sklad. A row that breaks the rules is left out and the others go through. If goods are written down twice, the first entry counts.\n"
               "2. Process the deliveries: for known goods add the pieces and replace the price with the new one, add unknown goods with the kind nove.\n"
               "3. Finally remove goods with zero pieces whose name starts with the word stary and a space.\n\n"
               "From mec, zbran, 27 pieces at 40 and a delivery of 5 swords at 45 the warehouse gets mec|zbran|32|45."),
        hints=[("Porušené pravidlo obyčejný INSERT zastaví a skript skončí chybou. Jde mu říct, ať takový řádek jen přeskočí.",
                "A broken rule stops a plain INSERT and the script ends with an error. It can be told to merely skip such a row."),
               ("Jeden příkaz umí řádek vložit, a když už tam zboží je, místo toho ho upravit.",
                "A single statement can insert a row and, when the goods are already there, update them instead.")],
        cases=[
            case(WAREHOUSE, {"zbozi": [["mec", "zbran", 27, 40], ["mec", "zbran", 99, 1], ["rez", "zbran", -3, 10], ["dar", "latky", 4, 0],
                                       ["stary stan", "naradi", 0, 200], ["stary kos", "naradi", 4, 5], ["med", "potraviny", 0, 9]],
                             "dodavky": [["mec", 5, 45], ["sul", 20, 1], ["med", 6, 10]]}, keep=True),
            case(WAREHOUSE, {"dodavky": [["lano", 4, 7], ["lano", 6, 8]]}, ("dvě dodávky téhož", "two deliveries of the same goods")),
            case(WAREHOUSE, {"zbozi": [["rez", "zbran", -3, 10], ["stary vuz", "naradi", 0, 90], ["stary mlyn", "naradi", 0, 70], ["starosta", "socha", 0, 5]],
                             "dodavky": [["rez", 2, 11], ["stary vuz", 1, 80]]}, ("odmítnuté a staré zboží", "refused and old goods")),
            case(WAREHOUSE, {}, EMPTY),
        ],
    ),
    dict(
        title=("Kniha cechu 10: kniha nákupů", "The Guild Ledger 10: the book of purchases"),
        story=("Sklad máš. Teď přepiš do vlastní podoby i odběratele a nákupy.\n\n"
               "Tabulka odberatele(id, jmeno, mesto): id je číslo zákazníka a hlavní klíč, jméno nesmí chybět ani se opakovat. Přenes do ní všechny zákazníky.\n"
               "Tabulka nakupy(cislo, odberatel, zbozi, kusy, castka): cislo je hlavní klíč, ostatní sloupce nesmí chybět a kusy jsou kladné. Naplň ji z účtenek i s jejich částkami. Prodej s nulovým nebo záporným počtem kusů a prodej neznámému zákazníkovi se nepřepisuje.\n\n"
               "Řádek v nakupy vypadá třeba 2|2|luk|3|162.",
               "You have the warehouse. Now rewrite the customers and purchases into your own form too.\n\n"
               "Table odberatele(id, jmeno, mesto): id is the customer number and the primary key, the name must be present and may not repeat. Move all customers into it.\n"
               "Table nakupy(cislo, odberatel, zbozi, kusy, castka): cislo is the primary key, the other columns must be present and the pieces are positive. Fill it from the receipts, amounts included. A sale with zero or negative pieces and a sale to an unknown customer is not copied.\n\n"
               "A row in nakupy looks like 2|2|luk|3|162."),
        hints=[("Pravidla se píšou stejně jako u skladu. Řádky k vložení může dodat dotaz, i nad pohledem.",
                "Rules are written the same way as for the warehouse. A query can supply the rows to insert, even a query over a view."),
               ("Neznámého zákazníka poznáš podle toho, že jeho číslo mezi odběrateli není.",
                "You recognise an unknown customer by their number not being among the customers.")],
        cases=[
            case("SELECT * FROM nakupy;", {"zbozi": STOCK, "zakaznici": PEOPLE[:4],
                                           "prodeje": [[1, 1, "mec", 2, 40], [2, 2, "luk", 3, 60], [3, 9, "stit", 1, 120], [4, 1, "lano", 0, 12],
                                                       [5, 3, "chleb", 50, 2], [6, 4, "med", -2, 9]]}, keep=True),
            case("SELECT * FROM odberatele;", {"zakaznici": PEOPLE}, keep=True),
            case("INSERT OR IGNORE INTO nakupy (cislo, odberatel, zbozi, kusy, castka) VALUES (9001, 1, 'zkouska', 0, 5), (9002, 1, 'zkouska', 1, 5), "
                 "(9002, 1, 'zkouska', 2, 9), (9003, NULL, 'zkouska', 1, 5);\nSELECT cislo, kusy FROM nakupy WHERE zbozi = 'zkouska';",
                 {}, ("pravidla knihy nákupů", "rules of the purchase book")),
            case("INSERT OR IGNORE INTO odberatele (id, jmeno) VALUES (901, 'zkouska'), (902, 'zkouska'), (903, NULL), (901, 'druha');\n"
                 "SELECT id, jmeno FROM odberatele WHERE id > 900;", {}, ("pravidla odběratelů", "rules of the customers")),
            case("SELECT * FROM nakupy;", {}, EMPTY),
        ],
    ),
    dict(
        title=("Kniha cechu 11: hlídané zásoby", "The Guild Ledger 11: watched stock"),
        story=("Skladník si do tabulky hlidane(nazev, minimum) zapsal, čeho nesmí ubýt pod určitou mez. Minima jsou kladná.\n\n"
               "Založ tabulku minima(nazev, minimum): název je jedinečný a odkazuje na zboží ve skladu, minimum je kladné. Když zboží ze skladu zmizí, zmizí i jeho minimum. Přenes do ní hlídané zboží, které ve skladu opravdu je.\n"
               "Pohled dokup: zboží, kterého je méně než minimum, a kolik kusů chybí.\n\n"
               "Při 29 chlebech a minimu 40 ukáže dokup řádek chleb|11. Zkusíme i vyřadit ze skladu meč: jeho minimum musí zmizet s ním.",
               "In the table hlidane(nazev, minimum) the storekeeper wrote down what must not drop below a certain level. The minimums are positive.\n\n"
               "Create a table minima(nazev, minimum): the name is unique and refers to goods in the warehouse, the minimum is positive. When goods disappear from the warehouse, their minimum disappears too. Move into it the watched goods that really are in the warehouse.\n"
               "View dokup: goods with fewer pieces than their minimum, and how many pieces are missing.\n\n"
               "With 29 loaves and a minimum of 40, dokup shows the row chleb|11. We will also try removing mec from the warehouse: its minimum has to go with it."),
        hints=[("Vazbu mezi tabulkami popisuje REFERENCES, a to včetně toho, co se má stát při smazání.",
                "REFERENCES describes the link between tables, including what should happen on deletion.")],
        cases=interleave(
            views("dokup", [
                ({"zbozi": STOCK, "hlidane": [["mec", 30], ["luk", 2], ["chleb", 40], ["drak", 5], ["stit", 11]]}, None),
                ({"zbozi": [["sul", "potraviny", 4, 1]], "dodavky": [["sul", 3, 1]], "hlidane": [["sul", 10]]}, ("po dodávce", "after a delivery")),
                ({}, EMPTY),
            ]),
            [case("DELETE FROM sklad WHERE nazev = 'mec';\nSELECT * FROM minima;",
                  {"zbozi": STOCK, "hlidane": [["mec", 30], ["luk", 2], ["chleb", 40], ["drak", 5], ["stit", 11]]}, keep=True),
             case("INSERT INTO sklad (nazev, druh, kusy, cena) VALUES ('zkouska', 'naradi', 1, 1);\n"
                  "INSERT OR IGNORE INTO minima (nazev, minimum) VALUES ('zkouska', 0);\n"
                  "INSERT OR IGNORE INTO minima (nazev, minimum) VALUES ('zkouska', 2), ('zkouska', 3);\n"
                  "SELECT * FROM minima;", {}, ("pravidla minim", "rules of the minimums"))]),
    ),
    dict(
        title=("Kniha cechu 12: účty a žebříček", "The Guild Ledger 12: accounts and ranking"),
        story=("Mistryně chce vidět, jak komu rostla útrata a co jde nejlíp. Obě stránky čti z nové knihy nákupů.\n\n"
               "Pohled ucty: každý nákup se jménem odběratele, číslem, částkou a součtem jeho útraty až po tento nákup včetně. Řazeno podle jména a čísla nákupu.\n"
               "Pohled zebricek: pořadí, zboží a počet prodaných kusů, od nejprodávanějšího. Stejný počet znamená stejné pořadí a další číslo se přeskočí (1, 2, 3, 3, 5). Při shodě řaď podle abecedy.\n\n"
               "V účtech stojí třeba Ada|3|480|560 a v žebříčku 1|chleb|51.",
               "The master wants to see how each customer's spending grew and what sells best. Read both pages from the new book of purchases.\n\n"
               "View ucty: every purchase with the customer's name, its number, amount and the sum of their spending up to and including this purchase. Sorted by name and purchase number.\n"
               "View zebricek: rank, goods and number of pieces sold, best sellers first. The same number means the same rank and the next number is skipped (1, 2, 3, 3, 5). Sort ties alphabetically.\n\n"
               "The accounts contain a row like Ada|3|480|560 and the ranking like 1|chleb|51."),
        hints=[("Okenní funkce počítá nad sousedními řádky a všechny je nechá stát.",
                "A window function calculates over neighbouring rows and leaves all of them standing.")],
        cases=interleave(
            views("ucty", [
                ({"zbozi": STOCK, "zakaznici": PEOPLE[:3],
                  "prodeje": [[1, 1, "mec", 2, 40], [2, 2, "luk", 3, 60], [3, 1, "stit", 5, 120], [4, 3, "mec", 1, 40], [5, 2, "chleb", 50, 2], [6, 1, "chleb", 1, 60]]}, None),
                ({"zakaznici": PEOPLE[:2], "prodeje": [[9, 1, "sul", 1, 7], [3, 1, "med", 1, 5], [5, 2, "sul", 1, 2]]}, ("čísla nejdou po sobě", "numbers out of order")),
                ({}, EMPTY),
            ], ordered=True),
            views("zebricek", [
                ({"zbozi": STOCK, "zakaznici": PEOPLE[:3],
                  "prodeje": [[1, 1, "mec", 2, 40], [2, 2, "luk", 3, 60], [3, 1, "stit", 5, 120], [4, 3, "mec", 1, 40], [5, 2, "chleb", 50, 2], [6, 1, "chleb", 1, 60]]}, None),
                ({"zakaznici": PEOPLE[:2], "prodeje": [[1, 1, "sul", 4, 1], [2, 2, "med", 4, 9], [3, 1, "luk", 1, 60]]}, ("shoda na prvním místě", "a tie for first place")),
                ({}, EMPTY),
            ], ordered=True)),
    ),
    dict(
        title=("Kniha cechu 13: převoz na pobočku", "The Guild Ledger 13: the move to the branch"),
        story=("Cech otevřel pobočku v Brodě. Tabulka presuny(nazev, kusy) říká, co se tam veze. Každé zboží je v ní nejvýš jednou a počty jsou kladné.\n\n"
               "Založ tabulku pobocka(nazev, kusy) s jedinečným názvem a kladným počtem. Převez zboží: ve skladu ubude, na pobočce přibude. Přesun, na který sklad nestačí, a přesun neznámého zboží se neprovede vůbec. Obě změny musí proběhnout v jedné transakci, aby se kusy cestou neztratily.\n\n"
               "Když se z 32 mečů odveze 10, zůstane jich ve skladu 22 a na pobočce je mec|10.",
               "The guild has opened a branch in Brod. The table presuny(nazev, kusy) says what is being taken there. Each item is in it at most once and the numbers are positive.\n\n"
               "Create a table pobocka(nazev, kusy) with a unique name and a positive count. Move the goods: the warehouse loses them, the branch gains them. A move the warehouse cannot cover, and a move of unknown goods, does not happen at all. Both changes must run in one transaction so that no pieces get lost on the way.\n\n"
               "When 10 of 32 swords are taken away, 22 stay in the warehouse and the branch has mec|10."),
        hints=[("Rozmysli si, co zapsat dřív. Jakmile ze skladu odečteš, sklad už neřekne, jestli na přesun stačil.",
                "Think about what to write first. Once you have subtracted from the warehouse, it can no longer tell whether it covered the move.")],
        constraints={"uses": [
            {"pattern": "(?i)\\bbegin(\\s+transaction)?\\s*;", "text_cs": "Přesun zatím nezačíná transakci.", "text_en": "The move does not start a transaction yet."},
            {"pattern": "(?i)\\b(commit|end\\s+transaction)\\b", "text_cs": "Transakci je potřeba potvrdit.", "text_en": "The transaction has to be confirmed."}]},
        cases=[
            case("SELECT nazev, kusy FROM sklad;", {"zbozi": MOVE_STOCK, "presuny": MOVES}, keep=True),
            case("SELECT * FROM pobocka;", {"zbozi": MOVE_STOCK, "presuny": MOVES}, keep=True),
            case("SELECT nazev, kusy FROM sklad;", {"zbozi": [["sul", "potraviny", 5, 1], ["med", "potraviny", 2, 9]], "dodavky": [["sul", 3, 1]],
                                                    "presuny": [["sul", 8], ["med", 3]]}, ("přesně celá zásoba", "exactly the whole stock")),
            case("SELECT * FROM pobocka;", {"zbozi": [["sul", "potraviny", 5, 1], ["med", "potraviny", 2, 9]], "dodavky": [["sul", 3, 1]],
                                            "presuny": [["sul", 8], ["med", 3]]}, ("přesně celá zásoba", "exactly the whole stock")),
            case("SELECT * FROM pobocka;", {}, EMPTY),
        ],
    ),
    dict(
        title=("Kniha cechu 14: kniha změn", "The Guild Ledger 14: the change log"),
        story=("Mistryně chce vědět o každé změně ceny a skladník už nechce odečítat prodeje ručně.\n\n"
               "Založ tabulku zmeny(nazev, stara, nova) a zařiď, ať do ní každá změna ceny ve skladu sama zapíše řádek se starou a novou cenou. Zápis, který cenu nechá stejnou, se nepočítá.\n"
               "Každý nový řádek v nakupy ať sám odebere zboží ze skladu. Nákupy přenesené ze starých knih už nic neodebírají.\n\n"
               "Obojí ověříme na zboží, jehož název začíná slovem zkouska: změníme mu cenu a zapíšeme na něj nákupy. Po zdražení z 50 na 60 přibude zkouska|50|60.",
               "The master wants to know about every price change and the storekeeper no longer wants to subtract sales by hand.\n\n"
               "Create a table zmeny(nazev, stara, nova) and arrange for every price change in the warehouse to write a row with the old and new price into it by itself. A write that leaves the price the same does not count.\n"
               "Every new row in nakupy is to take the goods out of the warehouse by itself. The purchases copied from the old books take nothing any more.\n\n"
               "We will check both on goods whose names start with the word zkouska: we change their price and record purchases of them. After a raise from 50 to 60 the row zkouska|50|60 appears."),
        hints=[("Trigger se spustí po INSERT nebo UPDATE sám a ve svém těle vidí nový i starý řádek jako NEW a OLD.",
                "A trigger runs by itself after an INSERT or UPDATE, and in its body it sees the new and the old row as NEW and OLD.")],
        cases=[
            case(PRICE_LOG, {"zbozi": STOCK}, keep=True),
            case(SALE, {"zbozi": STOCK, "zakaznici": PEOPLE}, keep=True),
            case("SELECT nazev, kusy FROM sklad;", {"zbozi": STOCK, "zakaznici": PEOPLE, "prodeje": SALES}, ("dřívější nákupy", "earlier purchases")),
            case("UPDATE sklad SET cena = cena + 1 WHERE druh = 'zbran';\nSELECT nazev, stara, nova FROM zmeny;", {"zbozi": STOCK},
                 ("zdražení více položek najednou", "raising several prices at once")),
        ],
    ),
    dict(
        title=("Kniha cechu 15: chyby ve starých knihách", "The Guild Ledger 15: errors in the old books"),
        story=("Než mistr staré knihy spálí, chce vědět, co v nich bylo špatně.\n\n"
               "Pohled chyby se sloupci kniha, klic, duvod. Jeden řádek za každou chybu, jeden záznam jich může mít víc.\n"
               "zbozi, název, kusy: záporný počet.\n"
               "zbozi, název, cena: cena nula nebo záporná.\n"
               "prodej, číslo, kusy: počet nula nebo záporný.\n"
               "prodej, číslo, zakaznik: zákazník, který v zakaznici není.\n"
               "prodej, číslo, zbozi: zboží, které v zbozi není.\n\n"
               "Prodej číslo 2 cizímu člověku se ohlásí jako prodej|2|zakaznik.",
               "Before the master burns the old books, they want to know what was wrong in them.\n\n"
               "View chyby with the columns kniha, klic, duvod. One row for every error, one record can have several.\n"
               "zbozi, name, kusy: a negative count.\n"
               "zbozi, name, cena: a price of zero or less.\n"
               "prodej, number, kusy: zero or negative pieces.\n"
               "prodej, number, zakaznik: a customer who is not in zakaznici.\n"
               "prodej, number, zbozi: goods that are not in zbozi.\n\n"
               "Sale number 2 to a stranger is reported as prodej|2|zakaznik."),
        hints=[],
        cases=interleave(views("chyby", [
            ({"zbozi": [["mec", "zbran", -2, 40], ["dar", "latky", 4, 0], ["chleb", "potraviny", 5, 2]], "zakaznici": PEOPLE[:1],
              "prodeje": [[1, 1, "chleb", 2, 2], [2, 9, "chleb", 1, 2], [3, 1, "drak", 1, 5], [4, 1, "chleb", 0, 2]]}, None),
            ({"zbozi": [["rez", "zbran", -1, -5]], "zakaznici": PEOPLE[:2], "prodeje": [[5, 8, "drak", -1, 3]]}, ("víc chyb v jednom záznamu", "several errors in one record")),
            ({"zbozi": [["sul", "potraviny", 0, 1]], "zakaznici": PEOPLE[:1], "prodeje": [[1, 1, "sul", 1, 1]]}, ("čisté knihy", "clean books")),
            ({}, EMPTY),
        ])),
    ),
    dict(
        title=("Kniha cechu 16: hlášení pro Radu", "The Guild Ledger 16: the Council report"),
        story=("Rada chce hlášení a skladník štítky na bedny.\n\n"
               "Pohled rada: za každého odběratele s nějakým nákupem jméno, počet nákupů, celková útrata a zboží, kterého koupil nejvíc kusů (při shodě první podle abecedy). Od největší útraty, při shodě podle jména.\n"
               "Pohled bedny: veškerá zásoba skladu rozdělená do beden po nejvýš 12 kusech. Řádek na bednu: zboží, číslo bedny od jedné a kolik je v ní kusů. Řazeno podle zboží a čísla bedny.\n\n"
               "Pro 22 mečů jsou to řádky mec|1|12 a mec|2|10. Hlášení může začínat Ada|3|620|stit.",
               "The Council wants a report and the storekeeper wants crate labels.\n\n"
               "View rada: for every customer with a purchase the name, number of purchases, total spending and the goods they bought the most pieces of (ties: the first alphabetically). From the highest spending, ties by name.\n"
               "View bedny: the whole warehouse stock split into crates of at most 12 pieces. One row per crate: goods, crate number from one and how many pieces it holds. Sorted by goods and crate number.\n\n"
               "For 22 swords these are the rows mec|1|12 and mec|2|10. The report may start with Ada|3|620|stit."),
        hints=[],
        cases=interleave(
            views("rada", [
                ({"zbozi": [["mec", "zbran", 27, 40], ["luk", "zbran", 12, 60], ["chleb", "potraviny", 13, 2], ["stit", "zbran", 0, 120]], "zakaznici": PEOPLE[:4],
                  "prodeje": [[1, 1, "mec", 2, 40], [2, 2, "luk", 3, 60], [3, 1, "stit", 5, 120], [4, 3, "chleb", 40, 2], [5, 2, "mec", 3, 40],
                              [6, 1, "luk", 1, 60], [7, 4, "mec", 2, 40]]}, None),
                ({"zakaznici": PEOPLE[:2], "prodeje": [[1, 1, "sul", 2, 1], [2, 1, "med", 1, 9], [3, 1, "med", 1, 9]]}, ("shoda v počtu kusů", "a tie in pieces")),
                ({}, EMPTY),
            ], ordered=True),
            views("bedny", [
                ({"zbozi": [["mec", "zbran", 27, 40], ["luk", "zbran", 12, 60], ["chleb", "potraviny", 13, 2], ["stit", "zbran", 0, 120]]}, None),
                ({"zbozi": [["sul", "potraviny", 24, 1], ["med", "potraviny", 1, 9]], "dodavky": [["lano", 25, 4]]}, ("přesně plné bedny", "exactly full crates")),
                ({}, EMPTY),
            ], ordered=True)),
    ),
    dict(
        title=("Kniha cechu 17: dopis od zákaznice", "The Guild Ledger 17: a letter from a customer"),
        story=("„Milý mistře, nakupuji u vás roky a pořád platím jako cizí. Slyšela jsem, že jinde dostávají věrní zákazníci desetinu dolů. Kdybych měla nakoupeno za tisíc měďáků, slevu bych si snad zasloužila, a to na každý další nákup, i když už mám slevu za velké množství. A napište mi to prosím na účtenku, ať vím, že o mně víte. Ada“\n\n"
               "Cech souhlasí: na účtence bude sloupec poznamka a v něm verny zakaznik. Nová částka ať platí všude, kde s ní kniha počítá. Zbytek si rozmysli.",
               "“Dear master, I have shopped with you for years and still pay like a stranger. I hear that elsewhere loyal customers get a tenth off. Once I have spent a thousand coppers, I think I deserve the discount, on every further purchase, even when I already get one for a large quantity. And please write it on the receipt, so I know that you know me. Ada”\n\n"
               "The guild agrees: the receipt gets a column poznamka with verny zakaznik in it. The new amount is to apply everywhere the ledger works with it. Work out the rest yourself."),
        hints=[],
        cases=[
            case(LOYAL, {"zbozi": STOCK, "prodeje": LOYAL_A, "zakaznici": PEOPLE[:2]}),
            case(LOYAL, {"prodeje": LOYAL_B, "zakaznici": PEOPLE[:2]}, ("přesně tisíc a o měďák méně", "exactly a thousand and one copper less")),
            case("SELECT cislo, castka FROM nakupy;", {"prodeje": LOYAL_A, "zakaznici": PEOPLE[:2]}, ("kniha nákupů", "the book of purchases")),
            case("SELECT * FROM rada;", {"prodeje": LOYAL_B, "zakaznici": PEOPLE[:2]}, ("hlášení pro Radu", "the Council report"), True),
            case(LOYAL, {"prodeje": [[8, 1, "sul", 1, 100], [2, 1, "mec", 2, 700], [5, 1, "sul", 1, 10]], "zakaznici": PEOPLE[:1]},
                 ("prodeje nejdou po sobě", "sales out of order")),
            case(LOYAL, {}, EMPTY),
        ],
    ),
]


# ---------------------------------------------------------------- výpočet očekávaných výsledků

def tables_of(number, data):
    """Všechny tabulky, které skript v kroku number potřebuje; chybějící jsou prázdné."""
    return {name: {"columns": columns.split(), "rows": data.get(name, [])} for name, (columns, since) in TABLES.items() if number >= since}


def statements(script):
    out, part = [], ""
    for line in script.splitlines(keepends=True):
        part += line
        if sqlite3.complete_statement(part):
            out.append(part)
            part = ""
    if part.strip():
        raise ValueError("neukončený příkaz: %r" % part)
    return out


def evaluate(solution, tables, check):
    """Řádky posledního SELECT kontroly, stejně jako je čte hra: skript, pak check nad výslednými tabulkami."""
    db = sqlite3.connect(":memory:", isolation_level=None)
    db.execute("PRAGMA foreign_keys = ON")
    for name, table in tables.items():
        db.execute("CREATE TABLE %s (%s)" % (name, ", ".join(table["columns"])))
        db.executemany("INSERT INTO %s VALUES (%s)" % (name, ", ".join("?" * len(table["columns"]))), table["rows"])
    db.executescript(solution)
    if db.in_transaction:
        db.execute("ROLLBACK")
    rows = []
    for statement in statements(check):
        cursor = db.execute(statement)
        if cursor.description:
            rows = [list(row) for row in cursor.fetchall()]
    db.close()
    return rows


def passes(solution, test):
    try:
        rows = evaluate(solution, test["tables"], test["check"])
    except sqlite3.Error:
        return False
    if not test["ordered"]:
        return sorted(rows, key=repr) == sorted(test["expect"], key=repr)
    return rows == test["expect"]


def main():
    stages, carried = [], []
    previous = STARTER
    for number, stage in enumerate(STAGES, start=1):
        solution = (SOLUTIONS / ("step_%02d.sql" % number)).read_text(encoding="utf-8")
        assert number == 1 or solution.startswith(previous), "krok %d nenavazuje na předchozí" % number
        tests = []
        # nejdřív nové chování (první dva testy hráč vidí), potom hlídači z dřívějších kroků
        for i, item in enumerate(stage["cases"] + carried):
            own = i < len(stage["cases"])
            tables = tables_of(number, {**SAMPLE, **item["data"]} if own and i < 2 else item["data"])
            test = {"args": [], "tables": tables, "expect": evaluate(solution, tables, item["check"]),
                    "ordered": item["ordered"], "check": item["check"], "visible": own and i < 2}
            category = item["category"] if own else (CATEGORY[0] % item["step"], CATEGORY[1] % item["step"])
            if category:
                test["category"] = dict(zip(("cs", "en"), category))
            tests.append(test)
        new = tests[:len(stage["cases"])]
        assert not all(passes(previous, t) for t in new), "krok %d projde i s kódem z minula" % number
        previous = solution
        carried += [dict(item, step=number) for item in stage["cases"] if item["keep"]]
        stages.append({"id": "kniha_%02d" % number, "region": number, "entry": "query",
                       "title": dict(zip(("cs", "en"), stage["title"])), "story": dict(zip(("cs", "en"), stage["story"])),
                       "hints": [dict(zip(("cs", "en"), h)) for h in stage["hints"]],
                       **({"constraints": stage["constraints"]} if "constraints" in stage else {}), "tests": tests})
    # pozdější řešení musí dál projít testy dřívějších kroků
    for number, stage in enumerate(stages[:-1], start=1):
        for later in range(number + 1, len(stages)):
            solution = (SOLUTIONS / ("step_%02d.sql" % later)).read_text(encoding="utf-8")
            for test in stage["tests"]:
                assert passes(solution, dict(test, tables=tables_of(later, {n: t["rows"] for n, t in test["tables"].items()}))), \
                    "řešení %d rozbilo test kroku %d: %s" % (later, number, test["check"])
    data = {"max_steps": MAX_STEPS, "stages": stages, "starters": {"sql": STARTER}}
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("Kniha cechu v SQL: %d kroků, %d testů" % (len(stages), sum(len(s["tests"]) for s in stages)))


if __name__ == "__main__":
    main()

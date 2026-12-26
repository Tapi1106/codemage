"""Kniha cechu: jeden projekt přes celou hru. Každý krok navazuje na vlastní kód hráče z předchozího kroku.

Zadání a testy jsou pro všechny jazyky stejné, protože ověřují jen vstup a výstup programu. Jak program vypadá uvnitř,
je na hráči. Vedení postupně mizí: kroky 1 až 3 říkají, jakou funkci napsat, 4 až 10 popisují chování s nápovědami,
11 až 14 mají jednu nápovědu, 15 až 17 žádnou.

Očekávané výstupy počítá vzorové řešení v Pythonu (game/tests/projects/python). SQL má vlastní projekt.
Spuštění: py -3.12 tools/data/projects/ledger.py
"""
import contextlib
import io
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOLUTIONS = ROOT / "game/tests/projects"
OUT = ROOT / "game/data/projects/ledger.json"
LANGUAGES = ["cpp", "python", "javascript", "csharp", "java", "c"]
MAX_STEPS = 200000

# Parametry funkcí prvních tří kroků, jména se píšou podle zvyku jazyka.
PARAMS = {"cena": ("kusy", "za_kus"), "konecna_cena": ("kusy", "za_kus"), "vydrzi": ("zasoba", "spotreba", "dodavka")}
# Pojmy C++, které krok procvičuje. Ostatní jazyky berou hlavní téma oblasti ze své osnovy.
CPP_CONCEPTS = [["expressions", "return"], ["conditions"], ["loops"], ["main_cout", "functions"], ["vector", "string"], ["references"],
                ["classes"], ["stl_algorithms", "lambdas"], ["exceptions", "cin"], ["compiler", "cin"], ["multi_file", "include_guards"],
                ["container_choice"], ["move"], ["error_handling"], ["unit_tests"], ["structured_bindings"], ["masterwork"]]
CATEGORY = ("dřívější chování, krok %d", "earlier behaviour, step %d")


def camel(name):
    head, *rest = name.split("_")
    return head + "".join(part.capitalize() for part in rest)


def function(language, entry):
    """(jméno funkce, hlavička) v daném jazyce."""
    if language == "python":
        return entry, "def %s(%s):" % (entry, ", ".join(PARAMS[entry]))
    if language in ("c", "cpp"):
        return entry, "int %s(%s)" % (entry, ", ".join("int " + p for p in PARAMS[entry]))
    name = camel(entry)
    params = [camel(p) for p in PARAMS[entry]]
    if language == "javascript":
        return name, "function %s(%s)" % (name, ", ".join(params))
    if language == "csharp":
        name = name[0].upper() + name[1:]
    return name, "int %s(%s)" % (name, ", ".join("int " + p for p in params))


def starter(language):
    head = function(language, "cena")[1]
    if language == "python":
        return head + "\n    # Napiš výpočet.\n    return 0\n"
    return head + " {\n    // Napiš výpočet.\n    return 0;\n}\n"


# Každý krok: název, zadání, nápovědy a testy. První dva testy hráč vidí. "|" ve vstupu programu je konec řádku.
STAGES = [
    dict(title=("Kniha cechu 1: cena zásilky", "The Guild Ledger 1: the price of a parcel"), entry="cena",
         story=("Cech si u tebe objednal program na vedení skladu. Budeš ho psát celou hru a každý další krok navazuje na tvůj vlastní kód. Piš ho tak, aby ses v něm za měsíc vyznal.\n\n"
                "Začni malou funkcí. {signature} vrátí cenu zásilky v měďácích: počet kusů krát cena za kus a k tomu 3 měďáky za balení.",
                "The guild has ordered a warehouse program from you. You will write it throughout the game and every step builds on your own code. Write it so that you can still read it in a month.\n\n"
                "Start with a small function. {signature} returns the price of a parcel in coppers: the number of pieces times the price per piece, plus 3 coppers for packing."),
         hints=[("Nejdřív spočítej příklad na papíře: 4 kusy po 10. Které číslo je v každé zásilce stejné?", "Work out an example on paper first: 4 pieces at 10. Which number is the same in every parcel?"),
                ("Celý výpočet se vejde do jednoho výrazu za return.", "The whole calculation fits in one expression after return.")],
         cases=[(4, 10), (1, 25), (0, 9), (12, 100)]),
    dict(title=("Kniha cechu 2: sleva pro velké zásilky", "The Guild Ledger 2: a discount for large parcels"), entry="konecna_cena",
         story=("V editoru máš svůj kód z minula. Nech ho být a přidej druhou funkci {signature}.\n\n"
                "Základem je výsledek tvé funkce z prvního kroku. Od 500 měďáků dostane zákazník slevu 20 %, od 100 měďáků 10 %. Měďáky se nedělí, zbytek po slevě zahoď. Když je kusů nula nebo méně, zásilka nic nestojí.",
                "Your code from last time is in the editor. Leave it alone and add a second function {signature}.\n\n"
                "Start from the result of the function you wrote in step one. From 500 coppers the customer gets 20 % off, from 100 coppers 10 % off. Coppers cannot be split, so drop the remainder. With zero or fewer pieces the parcel costs nothing."),
         hints=[("Zavolej svou první funkci a výsledek si ulož do proměnné. Pak teprve rozhoduj o slevě.", "Call your first function and store the result in a variable. Only then decide about the discount."),
                ("Na pořadí podmínek záleží: částka 600 splní i „aspoň 100“. Slevu 20 % spočítáš celočíselně jako částka krát 80 děleno 100.", "The order of conditions matters: 600 also passes “at least 100”. You get 20 % off with whole numbers as the amount times 80 divided by 100.")],
         cases=[(4, 10), (10, 50), (1, 97), (0, 50), (1, 96), (7, 71), (1, 497), (-2, 40)]),
    dict(title=("Kniha cechu 3: jak dlouho zásoba vydrží", "The Guild Ledger 3: how long will the stock last"), entry="vydrzi",
         story=("Skladník chce vědět, na kolik dní má zásobu. Přidej funkci {signature}.\n\n"
                "Každé ráno dorazí dodávka, během dne se vydá spotřeba. Den se počítá jen tehdy, když zásoba s dodávkou na spotřebu stačí. Funkce vrátí počet dní. Dál než na 365 dní skladník neplánuje.",
                "The storekeeper wants to know how many days the stock will last. Add a function {signature}.\n\n"
                "Every morning a delivery arrives and during the day the consumption is handed out. A day counts only if the stock with the delivery covers the consumption. Return the number of days. The storekeeper never plans beyond 365 days."),
         hints=[("Projdi si na papíře zásobu 10, spotřebu 4 a dodávku 1 den po dni.", "Walk through stock 10, consumption 4 and delivery 1 on paper, day by day."),
                ("Cyklus potřebuje dvě podmínky zároveň: zásoba ještě stačí a dní je méně než 365.", "The loop needs two conditions at once: the stock still suffices and there are fewer than 365 days.")],
         cases=[(10, 4, 1), (5, 5, 0), (0, 3, 2), (7, 2, 2), (100, 1, 0), (20, 6, 5)]),
    dict(title=("Kniha cechu 4: první program", "The Guild Ledger 4: the first program"),
         story=("Z funkcí se dnes stane program. Přidej ke svému kódu hlavní program, který přečte počet položek a pak pro každou položku dva řádky: kusy a cenu za kus. Cenu položky počítej svou funkcí se slevou.\n\n"
                "Pro každou položku vypiš „Polozka 1: 43“, číslování jde od jedné. Na konec vypiš „Celkem: 43“ se součtem všech položek.",
                "Today your functions become a program. Add a main program to your code that reads the number of items and then two lines for each item: pieces and price per piece. Work out the price of an item with your discount function.\n\n"
                "For each item print “Polozka 1: 43”, numbering from one. At the end print “Celkem: 43” with the sum of all items."),
         hints=[("Rozděl si to: načíst počet, opakovat pro každou položku, nakonec součet.", "Split it up: read the count, repeat for each item, print the sum at the end."),
                ("Součet začíná na nule a roste uvnitř cyklu. Vypiš ho až za cyklem.", "The sum starts at zero and grows inside the loop. Print it only after the loop.")],
         inputs=["1|4|10", "3|2|30|10|50|0|9", "0", "2|1|97|1|497"]),
    dict(title=("Kniha cechu 5: příkazy", "The Guild Ledger 5: commands"),
         story=("Skladník nechce hlásit počet položek předem. Chce program, kterému píše příkazy, jeden na řádek:\n\n"
                "pridej NAZEV KUSY CENA uloží zboží a vypíše „Pridano: mec, 3 ks“.\n"
                "vypis ukáže všechno zboží v pořadí, jak přibývalo: „mec: 3 ks po 40“. Prázdný sklad ohlásí „Sklad je prazdny.“\n"
                "konec vypíše „Konec.“ a program skončí.\n"
                "Na cokoli jiného odpoví „Neznamy prikaz: tanci“.\n\n"
                "Hlavní program z minula přepiš. Funkce s cenami si nech, ještě se budou hodit.",
                "The storekeeper does not want to announce the number of items up front. The program should take commands, one per line:\n\n"
                "pridej NAME PIECES PRICE stores goods and prints “Pridano: mec, 3 ks”.\n"
                "vypis shows all goods in the order they were added: “mec: 3 ks po 40”. An empty warehouse reports “Sklad je prazdny.”\n"
                "konec prints “Konec.” and the program ends.\n"
                "Anything else gets “Neznamy prikaz: tanci”.\n\n"
                "Rewrite last time's main program. Keep the price functions, you will need them again."),
         hints=[("Nejdřív rozjeď smyčku, která umí jen „konec“ a neznámý příkaz. Pak přidávej příkazy po jednom.", "First get a loop running that knows only “konec” and unknown commands. Then add the commands one at a time."),
                ("Jedno zboží má tři údaje, které patří k sobě. Drž je tak, aby na stejném místě byl vždy název, kusy i cena téhož zboží.", "One item has three values that belong together. Keep them so that the name, pieces and price of the same item always share a position.")],
         inputs=["pridej mec 3 40|pridej stit 1 75|vypis|konec", "vypis|tanci|konec", "konec", "pridej lano 12 2|vypis|pridej med 5 9|vypis|konec"]),
    dict(title=("Kniha cechu 6: výdej ze skladu", "The Guild Ledger 6: handing goods out"),
         story=("Zboží ze skladu taky odchází. Přidej příkaz odeber NAZEV KUSY, který vypíše „Odebrano: mec, 2 ks“.\n\n"
                "Když zboží neznáš, odpověz „Neznam: mec“. Když ho je málo, neodebírej nic a odpověz „Nedostatek: mec, zbyva 1 ks“. Zboží s nulou kusů ve výpisu zůstává.\n\n"
                "Druhé „pridej“ stejného zboží už nesmí založit nový řádek. Přičti kusy, cenu nahraď novou a vypiš celkový počet: „Pridano: mec, 5 ks“.",
                "Goods also leave the warehouse. Add the command odeber NAME PIECES, which prints “Odebrano: mec, 2 ks”.\n\n"
                "If you do not know the goods, answer “Neznam: mec”. If there are too few, take nothing and answer “Nedostatek: mec, zbyva 1 ks”. Goods with zero pieces stay in the list.\n\n"
                "A second “pridej” of the same goods must no longer create a new line. Add the pieces, replace the price and print the total: “Pridano: mec, 5 ks”."),
         hints=[("Hledání zboží podle názvu teď potřebuješ na dvou místech. Napiš ho jednou.", "You now need to find goods by name in two places. Write it once."),
                ("Pozor, jestli měníš zboží ve skladu, nebo jen jeho kopii.", "Watch whether you are changing the goods in the warehouse or only a copy.")],
         inputs=["pridej mec 3 40|odeber mec 2|vypis|odeber mec 2|konec", "pridej mec 3 40|pridej mec 2 45|vypis|odeber luk 1|konec",
                 "pridej a 1 1|odeber a 1|vypis|pridej a 4 2|vypis|konec", "odeber nic 1|vypis|konec"]),
    dict(title=("Kniha cechu 7: zboží jako celek", "The Guild Ledger 7: goods as one thing"),
         story=("Program roste a údaje o zboží jsou rozházené. Než přidáš další, dej je dohromady do vlastního typu (třída, struktura nebo záznam podle jazyka) a uprav kód tak, aby s ním pracoval. Staré příkazy musí dál fungovat.\n\n"
                "Pak přidej:\n"
                "hodnota vypíše „Hodnota skladu: 195“, tedy součet kusů krát cena.\n"
                "minimum NAZEV KUSY si k zboží zapamatuje nejmenší zásobu a vypíše „Hlidam: mec, minimum 4 ks“. Neznámé zboží hlásí jako odeber.\n"
                "dokup vypíše u každého zboží pod minimem „mec: chybi 2 ks“, jinak „Neni co dokoupit.“\n"
                "vydrzi NAZEV SPOTREBA vypíše „mec vydrzi 5 dni“. Funkci na to už máš, dodávka je nulová.",
                "The program grows and the data about goods is scattered. Before adding more, put it together into your own type (a class, structure or record, depending on the language) and change the code to use it. The old commands must keep working.\n\n"
                "Then add:\n"
                "hodnota prints “Hodnota skladu: 195”, the sum of pieces times price.\n"
                "minimum NAME PIECES remembers the lowest stock for the goods and prints “Hlidam: mec, minimum 4 ks”. Unknown goods are reported as in odeber.\n"
                "dokup prints “mec: chybi 2 ks” for all goods below their minimum, otherwise “Neni co dokoupit.”\n"
                "vydrzi NAME CONSUMPTION prints “mec vydrzi 5 dni”. You already have a function for that, the delivery is zero."),
         hints=[("Udělej to ve dvou krocích. Nejdřív jen přestavba, po které projdou staré testy. Teprve pak nové příkazy.", "Do it in two steps. First only the rebuild, after which the old tests pass. Then the new commands."),
                ("Minimum je další vlastnost zboží. Nové zboží ho má nulové.", "The minimum is one more property of the goods. New goods have it at zero.")],
         inputs=["pridej mec 3 40|pridej stit 1 75|hodnota|minimum mec 5|dokup|konec", "pridej chleb 11 2|vydrzi chleb 2|dokup|minimum luk 1|konec",
                 "hodnota|dokup|vydrzi voda 1|konec", "pridej a 2 5|minimum a 2|dokup|odeber a 1|dokup|pridej b 1 1|minimum b 9|dokup|konec"]),
    dict(title=("Kniha cechu 8: řazení a hledání", "The Guild Ledger 8: sorting and searching"),
         story=("Ve skladu už se nikdo nevyzná. Přidej:\n\n"
                "serad nazev seřadí sklad podle abecedy, serad kusy a serad cena od největšího čísla. Zboží se stejnou hodnotou zůstane v původním pořadí. Vypiš „Serazeno: cena“. Pořadí platí i pro další výpisy.\n"
                "hledej TEXT vypíše zboží, které má text kdekoli v názvu, ve stejném tvaru jako vypis. Jinak „Nic nenalezeno.“",
                "Nobody can find anything in the warehouse any more. Add:\n\n"
                "serad nazev sorts the warehouse alphabetically, serad kusy and serad cena from the largest number. Goods with equal values keep their order. Print “Serazeno: cena”. The order also applies to later listings.\n"
                "hledej TEXT prints the goods with the text anywhere in the name, in the same form as vypis. Otherwise “Nic nenalezeno.”"),
         hints=[("Řazení se liší jen tím, co se porovnává. Zbytek je stejný.", "The sorts differ only in what they compare. The rest is the same."),
                ("Zjisti, jestli řazení ve tvém jazyce zachová pořadí stejných hodnot. Pokud ne, rozhodni při shodě podle původního pořadí.", "Find out whether sorting in your language keeps the order of equal values. If not, decide ties by the original position.")],
         inputs=["pridej stit 1 75|pridej mec 3 40|pridej luk 3 60|serad nazev|vypis|serad kusy|vypis|konec", "pridej mec 1 5|pridej mecik 1 3|pridej luk 1 9|hledej mec|hledej sip|serad cena|vypis|konec",
                 "serad kusy|vypis|hledej a|konec", "pridej d 2 1|pridej c 2 1|pridej b 5 1|pridej a 2 1|serad kusy|vypis|pridej z 9 1|vypis|serad nazev|vypis|konec"]),
    dict(title=("Kniha cechu 9: špatné vstupy", "The Guild Ledger 9: bad input"),
         story=("Učeň napsal „pridej mec tri 40“ a program spadl. Uživatel se jednou překlepne vždycky. Program mu to má říct a běžet dál:\n\n"
                "Chybí údaj: „Chyba: chybi udaje“.\n"
                "Místo celého čísla je něco jiného: „Chyba: tri neni cislo“, vždy první špatný údaj zleva.\n"
                "Číslo je nula nebo záporné: „Chyba: cislo musi byt kladne“.\n"
                "serad podle něčeho neznámého: „Chyba: neznam razeni barva“.\n\n"
                "Kontroluj v tomhle pořadí a teprve potom hledej zboží. Údaje navíc ignoruj, prázdný řádek přeskoč. Chybný příkaz nesmí nic změnit.",
                "An apprentice typed “pridej mec tri 40” and the program crashed. Users always mistype sooner or later. The program should tell them and carry on:\n\n"
                "Missing value: “Chyba: chybi udaje”.\n"
                "Something other than a whole number: “Chyba: tri neni cislo”, always the first bad value from the left.\n"
                "The number is zero or negative: “Chyba: cislo musi byt kladne”.\n"
                "serad by something unknown: “Chyba: neznam razeni barva”.\n\n"
                "Check in this order and only then look for the goods. Ignore extra values and skip empty lines. A bad command must not change anything."),
         hints=[("Kontrola čísla se opakuje skoro v každém příkazu. Patří na jedno místo, které umí ohlásit chybu.", "The number check repeats in almost every command. It belongs in one place that can report an error."),
                ("Chyba vznikne hluboko v kódu, ale vypsat ji má jedno místo v hlavní smyčce. Na to máš v jazyce nástroj.", "The error arises deep in the code, but one place in the main loop should print it. Your language has a tool for that.")],
         inputs=["pridej mec tri 40|pridej mec 3|vypis|pridej mec -1 5|serad barva|konec", "pridej mec 3 40|odeber mec 0||odeber luk x|odeber luk 1|pridej mec 1 2 9|konec",
                 "odeber|serad|hledej|minimum a|vydrzi a b|pridej a 1x 2y|konec", "pridej a -5 b|pridej a 0 1|pridej a - 1|pridej a 2 3|minimum a -1|vypis|konec"]),
    dict(title=("Kniha cechu 10: uložení a načtení", "The Guild Ledger 10: saving and loading"),
         story=("Když program skončí, sklad zmizí. Nauč ho zapsat celý stav jako text a zase ho přečíst.\n\n"
                "export vypíše každé zboží jako „mec;3;40;0“ (název, kusy, cena, minimum) a nakonec „Polozek: 1“.\n"
                "import POCET přečte tolik dalších řádků ve stejném tvaru. Známé zboží přepíše, nové přidá na konec. Řádek, který nemá čtyři části nebo má místo nezáporného čísla něco jiného, ohlásí „Preskoceno: ten řádek“. Na konci vypíše „Nacteno: 2“ s počtem dobrých řádků.\n\n"
                "Po skončení příběhu budeš stejný formát ukládat do skutečného souboru.",
                "When the program ends, the warehouse is gone. Teach it to write its whole state as text and read it back.\n\n"
                "export prints every item as “mec;3;40;0” (name, pieces, price, minimum) and finally “Polozek: 1”.\n"
                "import COUNT reads that many further lines in the same form. It overwrites known goods and appends new ones. A line without four parts, or with something other than a non-negative number, is reported as “Preskoceno: that line”. At the end it prints “Nacteno: 2” with the number of good lines.\n\n"
                "After the story you will save the same format to a real file."),
         hints=[("Vyzkoušej, že export jednoho běhu jde vložit jako import do dalšího a vznikne stejný sklad.", "Check that the export of one run can be pasted as the import of the next and gives the same warehouse."),
                ("Nejdřív ověř celý řádek a teprve potom měň sklad.", "Check the whole line first and only then change the warehouse.")],
         inputs=["pridej mec 3 40|minimum mec 2|export|import 2|luk;1;60;0|mec;9;41;3|vypis|konec", "import 3|luk;1;60|mec;x;1;1|sip;0;2;0|export|konec",
                 "export|import 0|import x|import 1||konec", "import 2|a;1;1;5|a;-1;1;5|dokup|hodnota|konec"]),
    dict(title=("Kniha cechu 11: prodej", "The Guild Ledger 11: selling"),
         story=("Cech začal prodávat. Přidej:\n\n"
                "prodej ZAKAZNIK NAZEV KUSY vydá zboží ze skladu za cenu podle tvé funkce se slevou a vypíše „Prodano: Ada, mec, 2 ks za 83“. Neznámé zboží a nedostatek hlásí jako odeber.\n"
                "ucet ZAKAZNIK vypíše jeho nákupy po řádcích „mec 2 ks 83“ a „Celkem: 83“. Kdo nic nekoupil: „Zakaznik Ada nic nekoupil.“\n\n"
                "Program už je velký. Rozděl ho na části, které o sobě vědí co nejméně: sklad, čtení příkazů, výpočty cen. Kde to editor nabízí, použij víc souborů.",
                "The guild has started selling. Add:\n\n"
                "prodej CUSTOMER NAME PIECES hands out goods for the price given by your discount function and prints “Prodano: Ada, mec, 2 ks za 83”. Unknown goods and shortages are reported as in odeber.\n"
                "ucet CUSTOMER prints their purchases one per line, “mec 2 ks 83”, and “Celkem: 83”. For someone without purchases: “Zakaznik Ada nic nekoupil.”\n\n"
                "The program is large now. Split it into parts that know as little as possible about each other: the warehouse, reading commands, prices. Where the editor offers it, use several files."),
         hints=[("Kdyby cech chtěl místo příkazů okno s tlačítky, která část by zůstala beze změny? Tu odděl.", "If the guild wanted a window with buttons instead of commands, which part would stay unchanged? Separate that one.")],
         inputs=["pridej mec 9 40|prodej Ada mec 2|prodej Jan mec 3|ucet Ada|ucet Eva|vypis|konec", "pridej luk 1 60|prodej Ada luk 2|prodej Ada sip 1|prodej Ada luk x|prodej Ada luk|konec",
                 "pridej a 100 10|prodej Ada a 60|prodej Ada a 1|ucet Ada|konec"]),
    dict(title=("Kniha cechu 12: co jde na odbyt", "The Guild Ledger 12: what sells best"),
         story=("Mistryně chce vědět, co se prodává. Příkaz top POCET vypíše nejprodávanější zboží podle prodaných kusů: „1. mec 5 ks“. Při shodě rozhodne abeceda. Zboží, které se neprodalo, se nepočítá. Bez prodejů: „Zatim se nic neprodalo.“\n\n"
                "Zákazníků přibývá a jeden test má přes sto řádků. Prohledávat kvůli každému zboží všechny prodeje znovu je zbytečné.",
                "The master wants to know what sells. The command top COUNT prints the best-selling goods by pieces sold: “1. mec 5 ks”. Ties are decided alphabetically. Unsold goods do not count. Without sales: “Zatim se nic neprodalo.”\n\n"
                "Customers keep coming and one test has over a hundred lines. Going through all sales again for every item is wasteful."),
         hints=[("Projdi prodeje jednou a u každého názvu si průběžně drž součet. Která kolekce hledá podle jména?", "Go through the sales once and keep a running total for each name. Which collection looks things up by name?")],
         inputs=["pridej mec 9 40|pridej luk 9 60|prodej Ada luk 2|prodej Jan mec 3|prodej Eva luk 1|top 1|top 5|konec", "pridej mec 9 40|top 3|top|top 0|konec", "@big"]),
    dict(title=("Kniha cechu 13: krok zpět", "The Guild Ledger 13: undo"),
         story=("Skladník se spletl a chce příkaz zpet. Vrátí poslední povedenou změnu (pridej, odeber, minimum, serad, import, prodej) a vypíše „Vraceno: pridej“. Opakovaně jde dál do minulosti. Když není co vracet: „Neni co vratit.“\n\n"
                "Příkazy, které skončily chybou nebo nic nemění, se nevracejí.",
                "The storekeeper made a mistake and wants the command zpet. It takes back the last successful change (pridej, odeber, minimum, serad, import, prodej) and prints “Vraceno: pridej”. Repeated use goes further into the past. When there is nothing to take back: “Neni co vratit.”\n\n"
                "Commands that ended with an error or change nothing are not taken back."),
         hints=[("Dvě cesty: pamatovat si stav před každou změnou, nebo ke každé změně její opak. U první pozor na to, jestli je kopie opravdu samostatná.", "Two ways: remember the state before every change, or the opposite of every change. With the first, make sure the copy is truly independent.")],
         inputs=["pridej mec 3 40|odeber mec 1|zpet|vypis|zpet|vypis|zpet|konec", "pridej b 1 1|pridej a 1 1|serad nazev|odeber a 5|vypis|zpet|vypis|konec",
                 "pridej a 5 10|prodej Ada a 2|zpet|ucet Ada|minimum a 9|zpet|dokup|import 2|b;1;1;1|a;9;9;9|zpet|vypis|konec"]),
    dict(title=("Kniha cechu 14: všechno, nebo nic", "The Guild Ledger 14: all or nothing"),
         story=("Objednávka má pět řádků, třetí selže a ve skladu zůstane půlka objednávky. To už se nesmí stát.\n\n"
                "davka vypíše „Davka zacala.“ Příkazy pak fungují normálně.\n"
                "zrus vrátí sklad před dávku: „Davka zrusena.“\n"
                "potvrd změny nechá: „Davka potvrzena.“ Pokud ale kterýkoli příkaz v dávce ohlásil chybu, neznámé zboží, neznámý příkaz nebo nedostatek, vrátí vše a vypíše „Davka ma chyby, nic se nezmenilo.“\n\n"
                "Potvrzená dávka je pro zpet jedna změna: „Vraceno: davka“. Uvnitř dávky zpet odpoví „Chyba: v davce nejde vracet“, druhá davka „Chyba: davka uz bezi“. Příkazy potvrd a zrus bez dávky odpoví „Chyba: zadna davka nebezi“.",
                "An order has five lines, the third one fails and half an order stays in the warehouse. That must never happen again.\n\n"
                "davka prints “Davka zacala.” Commands then work as usual.\n"
                "zrus returns the warehouse to the state before the batch: “Davka zrusena.”\n"
                "potvrd keeps the changes: “Davka potvrzena.” But if any command in the batch reported an error, unknown goods, an unknown command or a shortage, everything is taken back and it prints “Davka ma chyby, nic se nezmenilo.”\n\n"
                "For zpet a confirmed batch is a single change: “Vraceno: davka”. Inside a batch zpet answers “Chyba: v davce nejde vracet” and a second davka “Chyba: davka uz bezi”. Without a batch, potvrd and zrus answer “Chyba: zadna davka nebezi”."),
         hints=[("Většinu práce už máš hotovou z kroku zpět. Dávka je jen větší krok.", "Most of the work is already done by undo. A batch is just a bigger step.")],
         inputs=["pridej mec 3 40|davka|odeber mec 1|pridej luk 1 60|potvrd|vypis|zpet|vypis|konec", "pridej mec 3 40|davka|odeber mec 1|odeber mec 9|potvrd|vypis|konec",
                 "davka|davka|zpet|pridej a 1 1|zrus|vypis|zrus|potvrd|konec", "pridej a 5 5|davka|prodej Ada a 1|potvrd|ucet Ada|zpet|ucet Ada|zpet|zpet|davka|tanci|potvrd|konec"]),
    dict(title=("Kniha cechu 15: hlášení od zákazníků", "The Guild Ledger 15: customer reports"),
         story=("Přišly dva vzkazy.\n\n"
                "„Chci zboží jménem stary mec, ale program si myslí, že stary je název a mec počet.“ Text v uvozovkách má být jeden údaj: pridej \"stary mec\" 3 40. Platí to všude, i u zákazníků. Neuzavřené uvozovky: „Chyba: chybi uvozovka“.\n\n"
                "„Minule jste něco opravili a rozbili něco jiného.“ Napiš si vlastní testy. Příkaz test je spustí a vypíše „Testy v poradku: 5“. Potřebuješ jich aspoň pět, každý má ověřit jednu věc a žádný nesmí sáhnout na skutečný sklad. Rozbij si schválně kód a přesvědč se, že test spadne.",
                "Two messages arrived.\n\n"
                "“I want goods called stary mec, but the program thinks stary is the name and mec the count.” Text in quotes is to be one value: pridej \"stary mec\" 3 40. This holds everywhere, for customers too. Unclosed quotes: “Chyba: chybi uvozovka”.\n\n"
                "“Last time you fixed one thing and broke another.” Write your own tests. The command test runs them and prints “Testy v poradku: 5”. You need at least five, each checks one thing and none may touch the real warehouse. Break your code on purpose and make sure a test fails."),
         hints=[],
         inputs=["pridej \"stary mec\" 3 40|vypis|prodej \"Ada z Brodu\" \"stary mec\" 1|ucet \"Ada z Brodu\"|konec", "pridej \"mec 3 40|vypis|konec",
                 "pridej \"a  b\" 1 1|export|import 1|c d;1;1;0|odeber \"c d\" 1|hledej \" \"|konec"],
         extra=[{"input": "test\nvypis\nkonec\n", "expect_output": "Testy v poradku: 5\nSklad je prazdny.\nKonec.\n",
                 "expect_pattern": "^Testy v poradku: ([5-9]|[1-9][0-9]+)\\s+Sklad je prazdny\\.\\s+Konec\\.\\s*$"}]),
    dict(title=("Kniha cechu 16: přehled pro Radu", "The Guild Ledger 16: the Council report"),
         story=("Rada chce příkaz prehled. Jeden řádek na zákazníka, od největší útraty, při shodě podle abecedy:\n\n"
                "Ada | nakupu 2 | celkem 1324 | nejvic mec\n\n"
                "Za slovem nejvic je zboží, kterého zákazník koupil nejvíc kusů, při shodě podle abecedy. Poslední řádek je „Trzba: 1324“. Bez prodejů „Zatim se nic neprodalo.“",
                "The Council wants the command prehled. One line per customer, from the highest spending, ties alphabetically:\n\n"
                "Ada | nakupu 2 | celkem 1324 | nejvic mec\n\n"
                "After the word nejvic comes the item the customer bought the most pieces of, ties alphabetically. The last line is “Trzba: 1324”. Without sales “Zatim se nic neprodalo.”"),
         hints=[],
         inputs=["pridej mec 50 40|pridej luk 50 60|prodej Ada mec 2|prodej Jan luk 3|prodej Ada luk 1|prehled|konec", "prehled|pridej mec 1 1|prehled|konec",
                 "pridej b 9 1|pridej a 9 1|prodej Z a 1|prodej Y b 1|prodej Y a 1|prodej Z b 1|prehled|zpet|prehled|konec"]),
    dict(title=("Kniha cechu 17: dopis od zákaznice", "The Guild Ledger 17: a letter from a customer"),
         story=("„Milý mistře, nakupuji u vás roky a pořád platím jako cizí. Slyšela jsem, že jinde dostávají věrní zákazníci desetinu dolů. Kdybych měla nakoupeno za tisíc měďáků, slevu bych si snad zasloužila, a to na každý další nákup, i když už mám slevu za velkou zásilku. A napište mi to prosím k prodeji, ať vím, že o mně víte. Ada“\n\n"
                "Cech souhlasí. U prodeje má být „Prodano: Ada, mec, 1 ks za 325 (verny zakaznik)“. Zbytek si rozmysli.",
                "“Dear master, I have shopped with you for years and still pay like a stranger. I hear that elsewhere loyal customers get a tenth off. Once I have spent a thousand coppers, I think I deserve the discount, on every further purchase, even when I already get one for a large parcel. And please write it next to the sale, so I know that you know me. Ada”\n\n"
                "The guild agrees. The sale should read “Prodano: Ada, mec, 1 ks za 325 (verny zakaznik)”. Work out the rest yourself."),
         hints=[],
         inputs=["pridej mec 20 400|prodej Ada mec 3|prodej Ada mec 1|prodej Ada mec 1|ucet Ada|konec", "pridej mec 20 997|prodej Jan mec 1|prodej Eva mec 2|prodej Eva mec 1|prodej Jan mec 1|prodej Jan mec 1|prehled|konec",
                 "pridej a 5000 1|prodej Ada a 1247|prodej Ada a 1|zpet|prodej Ada a 7|prodej Ada a 1|zpet|zpet|prodej Ada a 1|konec"]),
]


def program_input(text):
    if text == "@big":
        out = ["pridej z%02d 90 %d" % (i, i % 7 + 1) for i in range(25)]
        out += ["prodej k%d z%02d %d" % (i % 9, i * 7 % 25, i % 4 + 1) for i in range(80)]
        text = "|".join(out + ["top 6", "konec"])
    return text.replace("|", "\n") + "\n"


def load(name):
    source = (SOLUTIONS / "python" / name).read_text(encoding="utf-8")
    namespace = {"__name__": "ledger"}
    exec(compile(re.sub(r"\nmain\(\)\s*$", "\n", source), name, "exec"), namespace)
    return namespace


def run(main, text):
    """Vstup se čte po řádcích jako ve hře."""
    out = io.StringIO()
    feed = iter(text.split("\n"))
    main.__globals__["input"] = lambda: next(feed)
    with contextlib.redirect_stdout(out):
        main()
    return out.getvalue()


def main():
    functions, first, final = load("functions.py"), load("first_program.py"), load("final.py")
    stages = []
    regress = []
    for number, stage in enumerate(STAGES, start=1):
        tests = []
        if "cases" in stage:
            for i, args in enumerate(stage["cases"]):
                tests.append({"args": list(args), "expect": functions[stage["entry"]](*args), "visible": i < 2})
        else:
            program = first["main"] if number == 4 else final["main"]
            for i, text in enumerate(map(program_input, stage["inputs"])):
                tests.append({"input": text, "expect_output": run(program, text), "visible": i < 2})
            last = tests[-1]
            tests += stage.get("extra", []) + regress
            if number >= 5:   # další kroky hlídají, že nový kód nerozbil starý
                regress = regress + [{**last, "visible": False, "category": {"cs": CATEGORY[0] % number, "en": CATEGORY[1] % number}}]
        stages.append({"id": "kniha_%02d" % number, "region": number, "entry": stage.get("entry", "main"),
                       "title": dict(zip(("cs", "en"), stage["title"])), "story": dict(zip(("cs", "en"), stage["story"])),
                       "hints": [dict(zip(("cs", "en"), h)) for h in stage["hints"]], "cpp_concepts": CPP_CONCEPTS[number - 1], "tests": tests})
    data = {"max_steps": MAX_STEPS, "stages": stages,
            "functions": {language: {entry: dict(zip(("name", "signature"), function(language, entry))) for entry in PARAMS} for language in LANGUAGES},
            "starters": {language: starter(language) for language in LANGUAGES}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("Kniha cechu: %d kroků, %d testů" % (len(stages), sum(len(s["tests"]) for s in stages)))


if __name__ == "__main__":
    main()

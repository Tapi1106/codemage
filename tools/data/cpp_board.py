"""C++ board exercises, grouped by the first concept used by the exam."""
from textwrap import indent


CHALLENGES = []


def function(signature, body):
    return f"{signature} {{\n{indent(body, '    ')}\n}}\n"


def add(topic, key, phase, cs_title, en_title, cs, en, signature, body, cases,
        *, starter="return 0;", setup="", before="", after="", params=None, output=None):
    def source(lines):
        return before + function(signature, setup + lines) + after

    tests = [{"args": list(args), "visible": i < 2} for i, args in enumerate(cases)]
    if output:
        for test, expected in zip(tests, output, strict=True):
            test["expect_output"] = expected
    CHALLENGES.append({
        "id": "ch_" + key, "concepts": [topic], "phase": phase,
        "title": {"cs": cs_title, "en": en_title}, "story": {"cs": cs, "en": en},
        "signature": signature, "entry": signature.split("(")[0].split()[-1],
        "params": params or {}, "starter_code": source(starter),
        "solution": source(body), "tests": tests,
    })


# 1 – hodnoty a výrazy. Bez větvení a cyklů.
add("functions_basics", "function", 1, "Dvojitá dávka", "Double batch",
    "Napiš dávku z počtu lahví. Vrať dvojnásobek počtu a přidej {a} lahví do zásoby, i při nulové objednávce.",
    "Write the batch function from the bottle count. Return twice the count plus {a} spares, even for an empty order.",
    "int davka(int pocet)", "return 2 * pocet + {a};", [(4,), (1,), (0,), (15,)],
    params={"a": [1, 9]})
add("functions_basics", "perimeter", 1, "Ohrada", "Pen perimeter",
    "Napiš funkci, která z délky a šířky vrátí obvod obdélníku. Při nulové šířce započti délku dvakrát.",
    "Write a function that returns the perimeter from length and width. With zero width, count the length twice.",
    "int obvod(int delka, int sirka)", "return 2 * (delka + sirka);", [(2, 5), (5, 5), (9, 0), (0, 0)])
add("functions_basics", "temperature", 1, "Rozdíl teplot", "Temperature change",
    "Napiš funkci, která z ranní a večerní teploty vrátí změnu za den. Pokud se ochladilo, výsledek je záporný.",
    "Write a function that returns the change from morning to evening. A drop gives a negative result.",
    "int zmena(int rano, int vecer)", "return vecer - rano;", [(1, 3), (3, 5), (6, -1), (-2, -2)])

add("semicolon", "semicolon", 1, "Chybějící středníky", "Missing semicolons",
    "Oprav zápis. Ze dvou počtů pytlů vrať součet. Prázdný sklad má součet 0.",
    "Fix the syntax. Return the sum of the two sack counts. An empty store has a total of 0.",
    "int zasoby(int prvni, int druhy)", "int soucet = prvni + druhy;\nreturn soucet;",
    [(2, 7), (4, 4), (0, 0), (0, 6)], starter="int soucet = prvni + druhy\nreturn soucet")
add("semicolon", "semicolon_update", 1, "Doplnění vody", "Water refill",
    "Oprav zápis. Vrať stav nádrže po přítoku a odtoku. Když všechna voda odteče, vrať 0.",
    "Fix the syntax. Return the tank level after inflow and outflow. If it drains completely, return 0.",
    "int voda(int stav, int pritok, int odtok)", "stav += pritok;\nstav -= odtok;\nreturn stav;",
    [(6, 4, 3), (4, 2, 2), (0, 4, 4), (5, 0, 2)], starter="stav += pritok\nstav -= odtok;\nreturn stav;")
add("semicolon", "semicolon_return", 1, "Celé pytle", "Full sacks",
    "Oprav zápis. Vrať počet plných pytlů z počtu jablek a kladné velikosti pytle. Nedoplněný pytel nepočítej.",
    "Fix the syntax. Return the number of full sacks from the apple count and positive sack size. Skip the partial sack.",
    "int pytle(int jablka, int velikost)", "return jablka / velikost;",
    [(10, 3), (8, 4), (2, 3), (0, 1)], starter="return jablka / velikost")

add("variables", "var_sum", 1, "Tři dodávky", "Three deliveries",
    "Uchovej průběžný stav po každé dodávce. Ze tří počtů kusů vrať celkový stav. Dodávka může být nulová.",
    "Keep a running total after each delivery. Return the total of the three item counts. A delivery can be empty.",
    "int celkem(int rano, int poledne, int vecer)", "int stav = rano;\nstav = stav + poledne;\nstav = stav + vecer;\nreturn stav;",
    [(2, 4, 8), (1, 5, 1), (0, 0, 9), (3, 0, 0)])
add("variables", "variables_swap", 1, "Přehozené přihrádky", "Swapped slots",
    "Prohoď hodnoty vlevo a vpravo. Vrať novou levou číslici v desítkách a pravou v jednotkách. Nula je platná číslice.",
    "Swap the left and right values. Return the new left digit in the tens place and the right digit in the ones place. Zero is valid.",
    "int prehod(int leva, int prava)", "int puvodni = leva;\nleva = prava;\nprava = puvodni;\nreturn 10 * leva + prava;",
    [(2, 7), (3, 3), (0, 9), (8, 0)], starter="leva = prava;\nprava = leva;\nreturn 10 * leva + prava;")
add("variables", "variables_units", 1, "Před a po", "Before and after",
    "Z původní zásoby odeber dodávku. Uchovej původní i nový stav a vrať jejich součet. Odběr může vyprázdnit sklad.",
    "Take a shipment from stock. Keep both the original and new levels and return their sum. The shipment may empty the store.",
    "int stavy(int zasoba, int odber)", "int puvodni = zasoba;\nzasoba = zasoba - odber;\nreturn puvodni + zasoba;",
    [(9, 3), (8, 1), (5, 5), (0, 0)], starter="zasoba = zasoba - odber;\nreturn zasoba + zasoba;")

add("types", "types_half", 1, "Půlkrok", "Half-step",
    "Vrať celkovou délku z počtu kroků a délky jednoho kroku. Délka může být třeba 0,5 nebo 0.",
    "Return the total distance from the step count and step length. A step can be 0.5 units long or zero.",
    "double draha(int kroky, double delka)", "double soucet = kroky * delka;\nreturn soucet;",
    [(5, 0.5), (4, 1.0), (1, 0.25), (0, 1.75)], starter="int soucet = kroky * delka;\nreturn soucet;")
add("types", "types_wide", 1, "Velká pokladna", "Large treasury",
    "Vrať počet mincí ve všech měšcích z počtu měšců a mincí v jednom. Výsledek může přesáhnout dvě miliardy.",
    "Return the total coin count from the number of purses and coins per purse. The result can exceed two billion.",
    "long long mince(long long mesce, long long v_mesci)", "return mesce * v_mesci;",
    [(2, 9), (7, 1), (50000, 50000), (0, 99999)])
add("types", "types_flag", 1, "Signální vlajka", "Signal flag",
    "Vstup je příznak připravenosti. Vrať 5 bodů za stav true a 0 za false.",
    "The input is a readiness flag. Return 5 points for true and 0 for false.",
    "int body(bool pripraven)", "return pripraven * 5;", [(True,), (False,), (True,), (False,)], starter="return 5;")

add("expressions", "expressions_bill", 1, "Účet se slevou", "Discounted bill",
    "Dostaneš počet kusů, cenu jednoho kusu a slevu z ceny jednoho kusu. Vrať celý účet. Za nula kusů je účet nula.",
    "Given quantity, unit price, and discount per unit, return the whole bill. Zero units cost zero.",
    "int ucet(int kusy, int cena, int sleva)", "return kusy * (cena - sleva);",
    [(4, 5, 1), (3, 7, 0), (0, 8, 2), (7, 6, 6)], starter="return kusy * cena - sleva;")
add("expressions", "expressions_tiles", 1, "Okraj z dlaždic", "Tile border",
    "Z délky a šířky plochy bez okraje vrať počet dlaždic jen v okraji širokém jednu dlaždici. Počítej i všechny čtyři rohy.",
    "Given the inner length and width, return the tile count in the one-tile border alone. Include all four corners.",
    "int okraj(int delka, int sirka)", "return (delka + 2) * (sirka + 2) - delka * sirka;",
    [(4, 3), (2, 2), (1, 1), (7, 1)])
add("expressions", "expressions_trip", 1, "Zpáteční cesta", "Round trip",
    "Dostaneš délku běžné jedné cesty a délku zkratky pro návrat. Vrať ušetřené kilometry za celý výlet. Bez úspory vrať 0.",
    "Given the normal one-way distance and the shortcut distance home, return the kilometres saved on the round trip. Return 0 when nothing is saved.",
    "int uspora(int bezna, int zkratka)", "int bez_zkratky = 2 * bezna;\nreturn bez_zkratky - (bezna + zkratka);",
    [(10, 6), (7, 1), (3, 3), (12, 0)], starter="return 2 * bezna - zkratka;")

add("integer_division", "int_div", 1, "Plné směny", "Complete shifts",
    "Dostaneš počet hodin a kladnou délku směny v hodinách. Vrať počet celých směn. Zbytek hodin nepočítej.",
    "Given the hours available and the positive shift length in hours, return the number of complete shifts. Ignore leftover hours.",
    "int smeny(int hodiny, int delka)", "return hodiny / delka;",
    [("{a}", "{b}"), (12, 4), (3, 4), (0, 1), (17, 5)], params={"a": [10, 29], "b": [2, 7]})
add("integer_division", "division_signed", 1, "Připsané celé body", "Whole point adjustment",
    "Dostaneš změnu v desetinách bodu. Vrať celé body směrem k nule. Změna -9 desetin tedy připíše 0.",
    "Given an adjustment in tenths of a point, return whole points towards zero. An adjustment of -9 tenths adds 0.",
    "int cele_body(int desetiny)", "return desetiny / 10;", [(25,), (-25,), (-9,), (0,), (-31,)])
add("integer_division", "division_price", 1, "Dělení honby", "Splitting the reward",
    "Dostaneš odměnu v mincích a kladný počet členů. Vrať stejný podíl jednoho člena jako desetinné číslo. Podíl může být menší než jedna mince.",
    "Given the reward in coins and a positive party size, return one member's share as a decimal. It can be less than one coin.",
    "double podil(int mince, int clenove)", "return static_cast<double>(mince) / clenove;",
    [(9, 3), (5, 2), (1, 4), (0, 3)], starter="return mince / clenove;")

add("modulo", "modulo", 1, "Zbytek do truhly", "Leftover items",
    "Dostaneš počet kusů a kladnou velikost balíčku. Vrať počet kusů mimo plné balíčky. Při přesném rozdělení vrať 0.",
    "Given item count and positive pack size, return the items outside full packs. An exact split leaves 0.",
    "int zbytek(int kusy, int balicek)", "return kusy % balicek;",
    [("{a}", "{b}"), (8, 3), (10, 5), (2, 4)], params={"a": [20, 99], "b": [3, 9]})
add("modulo", "modulo_clock", 1, "Další hodina", "Clock advance",
    "Dostaneš hodinu 0 až 23 a nezáporný počet hodin navíc. Vrať novou hodinu na 24hodinových hodinách. Po 23 následuje 0.",
    "Given an hour from 0 to 23 and a nonnegative advance in hours, return the new hour on a 24-hour clock. Hour 0 follows 23.",
    "int hodina(int ted, int navic)", "return (ted + navic) % 24;",
    [(7, 5), (23, 1), (21, 52), (0, 0)], starter="return ted + navic;")
add("modulo", "modulo_digit", 1, "Číslice desítek", "Tens digit",
    "Z nezáporného čísla vrať číslici desítek. Jednociferné číslo má na místě desítek nulu.",
    "Return the tens digit of a nonnegative number. A single-digit number has a zero in the tens place.",
    "int desitka(int cislo)", "return cislo / 10 % 10;", [(58,), (20,), (739,), (7,)], starter="return cislo / 10;")

add("compound_ops", "compound", 1, "Rostoucí účet", "Growing balance",
    "Uprav zůstatek pomocí složených přiřazení. Přičti příjem a odečti výdaj. Když výdaj vyčerpá celý zůstatek, vrať 0.",
    "Update the balance using compound assignments. Add income and subtract spending. If spending empties the account, return 0.",
    "int poklad(int stav, int prijem, int vydaj)", "stav += prijem;\nstav -= vydaj;\nreturn stav;",
    [(5, 6, 2), (4, 0, 2), (3, 8, 11), (0, 0, 0)], starter="return stav;")
add("compound_ops", "compound_post", 1, "Starý štítek", "Old label",
    "Při zvýšení pořadového čísla použij postfixové ++. Vrať dvojnásobek původního čísla plus nové číslo. Z nuly tak dostaneš 1.",
    "Use postfix ++ when advancing the serial number. Return twice the old number plus the new one. Zero gives 1.",
    "int stitek(int poradi)", "int stare = poradi++;\nreturn 2 * stare + poradi;",
    [(4,), (8,), (0,), (1,)], starter="int stare = ++poradi;\nreturn 2 * stare + poradi;")
add("compound_ops", "compound_pre", 1, "Další patro", "Next floor",
    "Nejdřív posuň patro o jedno pomocí prefixového ++ a ulož novou hodnotu. Vrať součet nové hodnoty a posunu výtahu v patrech. Suterén může mít záporné číslo.",
    "Advance the floor with prefix ++ and save that new value. Return it plus the lift's floor offset. Basement floors can be negative.",
    "int vytah(int patro, int posun)", "int nove = ++patro;\nreturn nove + posun;",
    [(4, 3), (2, -1), (-2, 0), (0, 0)], starter="int nove = patro++;\nreturn nove + posun;")

add("return", "return_value", 1, "Čistý výnos", "Net yield",
    "Dostaneš úrodu a spotřebu. Vrať čistý výnos. Při vyšší spotřebě vrať záporný výsledek.",
    "Given harvest and consumption, return the net yield. Return a negative result when consumption is higher.",
    "int vynos(int uroda, int spotreba)", "int cisty = uroda - spotreba;\nreturn cisty;",
    [(8, 3), (6, 6), (2, 7), (4, 0)], starter="int cisty = uroda - spotreba;\nreturn uroda;")
add("return", "return_ratio", 1, "Výsledek měření", "Measurement result",
    "Vrať délku v metrech z celých centimetrů. Zachovej desetinnou část. Jeden centimetr je 0,01 metru.",
    "Return metres from whole centimetres. Keep the fractional part. One centimetre is 0.01 metres.",
    "double metry(int cm)", "return cm / 100.0;", [(250,), (100,), (1,), (0,)], starter="return cm / 100;")
add("return", "return_range", 2, "Přednost oprav", "Repair priority",
    "Z počtu závad a příznaku havárie vrať prioritu. Havárie má 2 i bez závad. Jinak má kladný počet závad 1 a nula závad 0.",
    "Given the fault count and emergency flag, return priority. An emergency is 2 even without faults. Otherwise any fault gives 1 and zero faults give 0.",
    "int prednost(int zavady, bool havarie)", "if (havarie) return 2;\nif (zavady > 0) return 1;\nreturn 0;",
    [(3, False), (2, True), (0, True), (0, False)])

add("comparison", "compare", 1, "Dost many?", "Enough mana?",
    "Dostaneš množství many. Vrať true, když stačí na kouzlo za {a} many. Přesná částka stačí.",
    "Given the mana on hand, return true if it covers a spell costing {a} mana. The exact amount is enough.",
    "bool staci(int mana)", "return mana >= {a};", [(99,), (0,), ("{a}",), (2,)],
    starter="return mana > {a};", params={"a": [10, 40]})
add("comparison", "compare_match", 1, "Stejný otisk", "Matching imprint",
    "Dostaneš dva číselné otisky. Vrať true jen při shodě. Dvě nuly se také shodují.",
    "Given two numeric imprints, return true only if they match. Two zeroes also match.",
    "bool shoda(int prvni, int druhy)", "return prvni == druhy;",
    [(7, 7), (4, 5), (0, 0), (0, -1)], starter="return prvni != druhy;")
add("comparison", "compare_stock", 1, "Dost místa", "Room for delivery",
    "Dostaneš kapacitu, obsazená a nově potřebná místa. Vrať true, pokud se dodávka vejde. Zaplnit místo přesně je povolené.",
    "Given capacity, used slots, and new slots needed, return true if the delivery fits. Filling exactly to capacity is allowed.",
    "bool vejde(int kapacita, int obsazeno, int potreba)", "return obsazeno + potreba <= kapacita;",
    [(10, 2, 3), (10, 8, 4), (12, 9, 3), (0, 0, 0), (9, 7, 4)], starter="return potreba <= kapacita;")

add("bool", "bool_flip", 1, "Volná dráha", "Clear track",
    "Dostaneš příznak obsazení. Vrať pravdivost toho, že je dráha volná. Obsazená dráha dává false.",
    "Given the occupied flag, return whether the track is clear. An occupied track gives false.",
    "bool volna(bool obsazena)", "return !obsazena;", [(True,), (False,), (False,), (True,)], starter="return obsazena;")
add("bool", "bool_both", 2, "Dvě kontroly", "Two checks",
    "Dostaneš dva příznaky. Vrať true, jen když prošly obě kontroly. Jedna úspěšná kontrola nestačí.",
    "Given two flags, return true only when both checks passed. One success is insufficient.",
    "bool povol(bool tlak, bool teplota)", "return tlak && teplota;",
    [(True, True), (False, False), (True, False), (False, True)], starter="return tlak || teplota;")
add("bool", "bool_changed", 1, "Změnil se stav?", "Did the state change?",
    "Dostaneš dva příznaky, před měřením a po něm. Vrať true při změně v libovolném směru. Dvakrát true je beze změny.",
    "Given flags before and after the reading, return true for a change in either direction. Two true values mean no change.",
    "bool zmena(bool pred, bool po)", "return pred != po;",
    [(False, False), (False, True), (True, False), (True, True)], starter="return po;")

add("const", "const_price", 1, "Pevná cena", "Fixed price",
    "Dostaneš počet lektvarů. Ulož neměnnou cenu {b} za kus a vrať cenu nákupu. Za nula kusů vrať 0.",
    "Given the potion count, store the fixed price of {b} each and return the total cost. No potions cost 0.",
    "int cena(int pocet)", "const int cena_kusu = {b};\nreturn pocet * cena_kusu;",
    [(3,), (1,), (0,), (11,)], params={"b": [2, 12]})
add("const", "const_units", 1, "Minuty na sekundy", "Minutes to seconds",
    "Dostaneš celé minuty a další sekundy. Použij neměnný převodní poměr a vrať vše v sekundách. Sekundy navíc mohou být nula.",
    "Given whole minutes and extra seconds, use a fixed conversion factor and return the total in seconds. There may be no extra seconds.",
    "int cas(int minuty, int sekundy)", "const int za_minutu = 60;\nreturn minuty * za_minutu + sekundy;",
    [(2, 45), (1, 20), (0, 59), (8, 0)], starter="return minuty + sekundy;")
add("const", "const_tare", 1, "Hmotnost bez obalu", "Weight without packaging",
    "Dostaneš celkovou hmotnost a počet obalů. Každý obal váží {a} jednotek. Ulož tuto neměnnou hodnotu a vrať čistou hmotnost, která může být nula.",
    "Given gross weight and package count, store the fixed package weight of {a} units and return the net weight, which can be zero.",
    "int cista(int hmotnost, int obaly)", "const int tara = {a};\nreturn hmotnost - tara * obaly;",
    [(55, 2), (33, 1), (0, 0), (44, 4)], starter="return hmotnost;", params={"a": [3, 11]})

add("char", "char", 1, "Pořadí runy", "Rune position",
    "Dostaneš malé písmeno a až z. Vrať jeho pořadí od 1 pro a po 26 pro z.",
    "Given a lowercase letter from a to z, return its position from 1 for a to 26 for z.",
    "int poradi(char runa)", "return runa - 'a' + 1;", [(98,), (109,), (97,), (122,)], starter="return runa - 'a';")
add("char", "char_digit", 1, "Přečti číslici", "Read a digit",
    "Dostaneš znak číslice 0 až 9. Vrať jeho číselnou hodnotu. Znak '0' znamená číslo 0.",
    "Given a digit character from 0 to 9, return its numeric value. The character '0' means the number 0.",
    "int cislice(char znak)", "return znak - '0';", [(52,), (55,), (48,), (57,)], starter="return znak;")
add("char", "char_upper", 1, "Velká runa", "Uppercase rune",
    "Dostaneš malé písmeno a až z. Vrať odpovídající velké písmeno. Z krajních písmen vznikne A a Z.",
    "Given a lowercase letter from a to z, return its uppercase counterpart. The endpoints give A and Z.",
    "char velka(char male)", "return static_cast<char>('A' + (male - 'a'));",
    [(99,), (109,), (97,), (122,)], starter="return male;")

add("auto", "auto", 1, "Cena po půlkách", "Half-coin price",
    "Dostaneš počet svitků. Ulož průběžnou cenu pomocí auto a vrať cenu při 2,5 mincích za svitek. Nulový počet stojí 0.",
    "Given the scroll count, store the subtotal using auto and return the price at 2.5 coins each. Zero scrolls cost 0.",
    "double cena(int pocet)", "auto celkem = pocet * 2.5;\nreturn celkem;",
    [(2,), (6,), (1,), (0,)], starter="auto celkem = pocet * 2;\nreturn celkem;")
add("auto", "auto_compare", 1, "Potvrzená výška", "Height confirmed",
    "Ulož pomocí auto výsledek porovnání výšky s mezí a vrať ho. Výška přesně na mezi stačí.",
    "Store the comparison of height to the limit using auto and return it. Exactly meeting the limit is enough.",
    "bool vyska_staci(int vyska, int mez)", "auto staci = vyska >= mez;\nreturn staci;",
    [(5, 4), (4, 5), (0, 0), (7, 7)], starter="auto staci = vyska > mez;\nreturn staci;")
add("auto", "auto_letter", 1, "Výchozí značka", "Default mark",
    "Ulož pomocí auto znak 'A'. Z nezáporného posunu 0 až 25 vrať velké písmeno o tolik míst dál. Posun 0 zachová A.",
    "Store the character 'A' using auto. Given an offset from 0 to 25, return the uppercase letter that far along. Zero keeps A.",
    "char znacka(int posun)", "auto zacatek = 'A';\nreturn static_cast<char>(zacatek + posun);",
    [(1,), (7,), (0,), (25,)], starter="auto zacatek = 'A';\nreturn zacatek;")

add("static_cast", "static_cast", 1, "Průměr hodu", "Average roll",
    "Vrať průměr dvou celočíselných hodů jako desetinné číslo. Lichý součet musí dát půlbod.",
    "Return the average of two integer rolls as a decimal. An odd sum must produce a half point.",
    "double prumer(int prvni, int druhy)", "return static_cast<double>(prvni + druhy) / 2;",
    [("{a}", "{b}"), (2, 6), (3, 4), (1, 2)], starter="return (prvni + druhy) / 2;",
    params={"a": [1, 6], "b": [1, 6]})
add("static_cast", "cast_before_sum", 1, "Celá závaží", "Whole weights",
    "Dostaneš hmotnosti dvou balíků. Vrať součet celých jednotek každého zvlášť, směrem k nule. Dvě hmotnosti 0,75 tedy dají 0.",
    "Given two package weights, return their whole units truncated individually towards zero. Two weights of 0.75 give 0.",
    "int vaha(double prvni, double druhy)", "return static_cast<int>(prvni) + static_cast<int>(druhy);",
    [(2.25, 4.5), (4.0, 2.0), (0.75, 0.75), (2.5, 3.5)], starter="return static_cast<int>(prvni + druhy);")
add("static_cast", "cast_scaled", 1, "Podíl v procentech", "Percentage share",
    "Dostaneš vyřízenou část a kladný celkový počet. Vrať procento včetně desetinné části. Jedna osmina je 12,5 %.",
    "Given a completed count and a positive total, return the percentage including its fractional part. One eighth is 12.5%.",
    "double procento(int cast, int celek)", "return static_cast<double>(cast) * 100 / celek;",
    [(3, 4), (1, 2), (1, 8), (0, 6)], starter="return cast * 100 / celek;")

add("elements", "elements", 1, "Ohnivá runa?", "A fire rune?",
    "Dostaneš platný kód herního živlu. Pracuj s typem Element a vrať true pro oheň, pro ostatní živly false.",
    "Given a valid game element code, work with Element and return true for fire and false for the other elements.",
    "bool je_ohen(int kod)", "Element zivel = static_cast<Element>(kod);\nreturn zivel == Element::Fire;",
    [(0,), (2,), (1,), (3,)])
add("elements", "elements_ice", 1, "Ledový klíč", "Ice key",
    "Porovnej platný kód živlu s ledem jako hodnoty typu Element. Vrať true jen pro led. Ani oheň ani blesk klíč nenahradí.",
    "Compare a valid element code with ice as Element values. Return true only for ice. Fire and lightning cannot replace the key.",
    "bool je_led(int kod)", "Element zivel = static_cast<Element>(kod);\nreturn zivel == Element::Ice;",
    [(1,), (3,), (0,), (2,)], starter="return kod == static_cast<int>(Element::Fire);")
add("elements", "elements_equal", 1, "Shodné živly", "Matching elements",
    "Dostaneš dva platné kódy živlů. Porovnej je jako hodnoty Element. Vrať true jen pro stejný živel, i když jde v obou případech o oheň.",
    "Given two valid element codes, compare them as Element values. Return true only for the same element, including two fire elements.",
    "bool stejne(int prvni, int druhy)", "Element a = static_cast<Element>(prvni);\nElement b = static_cast<Element>(druhy);\nreturn a == b;",
    [(1, 1), (3, 2), (0, 0), (0, 1)], starter="return prvni == static_cast<int>(Element::Fire);")

add("blocks", "blocks", 2, "Odměna za body", "Reward for points",
    "Oprav blok odměny. Za více než {a} bodů vrať 10 mincí. Na hranici nebo pod ní vrať 0.",
    "Fix the reward block. Return 10 coins for more than {a} points. At or below the threshold return 0.",
    "int odmena(int body)", "int zlato = 0;\nif (body > {a}) {\n    zlato = 10;\n}\nreturn zlato;",
    [(99,), (0,), ("{a}",), (51,)], starter="int zlato = 0;\nif (body > {a}) {\n    int zlato = 10;\n}\nreturn zlato;",
    params={"a": [5, 50]})
add("blocks", "blocks_pair", 2, "Dvojitý poplatek", "Two-part fee",
    "Poplatek má pevnou a proměnnou část. Oprav blok tak, aby u placené zásilky započítal obě. Pro zásilku zdarma vrať 0.",
    "The fee has a fixed and variable part. Fix the block so a paid shipment includes both. Return 0 for a free shipment.",
    "int poplatek(bool placena, int vaha)", "int cena = 0;\nif (placena) {\n    cena = 3;\n    cena += vaha;\n}\nreturn cena;",
    [(True, 4), (False, 4), (True, 0), (False, 19)],
    starter="int cena = 0;\nif (placena)\n    cena = 3;\ncena += vaha;\nreturn cena;")
add("blocks", "blocks_local", 1, "Dva převody", "Two conversions",
    "V každém bloku se hodnota měří v jiných jednotkách. Sečti dvojnásobek prvního vstupu a trojnásobek druhého. Nulový vstup přidá nulu.",
    "Each block measures in different units. Add twice the first input and three times the second. A zero input adds zero.",
    "int celkem(int prvni, int druhy)", "int soucet = 0;\n{ int prevod = 2; soucet += prvni * prevod; }\n{ int prevod = 3; soucet += druhy * prevod; }\nreturn soucet;",
    [(2, 3), (2, 2), (0, 5), (4, 0)], starter="int prevod = 2;\nint soucet = prvni * prevod;\nint prevod = 3;\nreturn soucet + druhy * prevod;")

add("ub", "ub", 1, "Počáteční stav", "Starting value",
    "Oprav čtení počátečního stavu. Funkce má z dvojice přírůstků vrátit jejich součet. Dva nulové přírůstky dávají nulu.",
    "Fix the read of the starting value. Return the sum of two additions. Two zero additions give zero.",
    "int soucet(int prvni, int druhy)", "int stav = 0;\nstav += prvni;\nstav += druhy;\nreturn stav;",
    [(4, 9), (2, 3), (0, 0), (5, -5)], starter="int stav;\nstav += prvni;\nstav += druhy;\nreturn stav;")
add("ub", "ub_divisor", 2, "Podíl bez pádu", "Safe quotient",
    "Dostaneš dvě celá čísla. Vrať celočíselný podíl prvního a druhého. Pokud je dělitel 0, vrať -1.",
    "Given two integers, return the integer quotient of the first by the second. Return -1 for a zero divisor.",
    "int podil(int prvni, int druhy)", "if (druhy == 0) return -1;\nreturn prvni / druhy;",
    [(9, 2), (-10, 3), (5, 0), (0, 0)], starter="return prvni / druhy;")
add("ub", "ub_product", 1, "Bezpečný součin", "Safe product",
    "Dostaneš dva počty typu int. Vrať jejich přesný součin, i když přeteče rozsah int. Nulový činitel dává 0.",
    "Given two int counts, return their exact product even when it exceeds the int range. A zero factor gives 0.",
    "long long soucin(int prvni, int druhy)", "return static_cast<long long>(prvni) * druhy;",
    [(9, 4), (3, 8), (50000, 50000), (0, 80000)], starter="return prvni * druhy;")


# 2 – větvení.
add("conditions", "condition_fee", 2, "Poštovné", "Postage",
    "Dostaneš cenu nákupu. Od {a} mincí je doprava zdarma, jinak stojí 4. Vrať celkovou cenu.",
    "Given the purchase price, return the total. Delivery is free from {a} coins and costs 4 below that.",
    "int cena(int nakup)", "if (nakup >= {a}) return nakup;\nreturn nakup + 4;",
    [(99,), (3,), ("{a}",), (0,)], params={"a": [20, 79]})
add("conditions", "condition_bracket", 2, "Stav nádrže", "Tank status",
    "Dostaneš stav nádrže a její kapacitu. Vrať -1 při záporném stavu, 1 při přeplnění a 0 jinak. Naplnění přesně po okraj je v pořádku.",
    "Given tank level and capacity, return -1 for a negative level, 1 for overflow and 0 otherwise. Filling exactly to capacity is fine.",
    "int stav(int hladina, int kapacita)", "if (hladina < 0) return -1;\nif (hladina > kapacita) return 1;\nreturn 0;",
    [(10, 4), (-3, 5), (5, 5), (0, 2), (8, 7)])
add("conditions", "condition_limit", 2, "Nedočerpaná záloha", "Unused deposit",
    "Dostaneš zálohu a cenu. Vrať, kolik ze zálohy zbývá. Při ceně vyšší než záloha nic nezbývá.",
    "Given a deposit and charge, return the unused deposit. If the charge is larger, nothing is left.",
    "int zbyva(int zaloha, int cena)", "if (cena >= zaloha) return 0;\nreturn zaloha - cena;",
    [(10, 8), (6, 9), (3, 3), (0, 1)], starter="return zaloha - cena;")

add("switch", "switch_fee", 2, "Tarif podle druhu", "Rates by type",
    "Použij switch pro kód zásilky. Kódy 1 a 2 stojí 4 mince, kód 3 stojí 9. Neznámý kód včetně 0 odmítni hodnotou -1.",
    "Use switch on the shipment code. Codes 1 and 2 cost 4 coins, code 3 costs 9. Reject unknown codes including 0 with -1.",
    "int tarif(int kod)", "switch (kod) {\ncase 1:\ncase 2: return 4;\ncase 3: return 9;\ndefault: return -1;\n}",
    [(1,), (3,), (2,), (0,), (-3,)])
add("switch", "switch_delta", 2, "Tři ovladače", "Three controls",
    "Z hodnoty a kódu změny vrať nový stav. Switch obslouží 0 jako beze změny, 1 jako přičtení 2 a 2 jako vynulování. Neznámý kód stav ponechá.",
    "Given a value and control code, return the new value. Handle 0 as no change, 1 as plus 2 and 2 as reset using switch. Unknown codes leave it alone.",
    "int posun(int stav, int kod)", "switch (kod) {\ncase 1: stav += 2; break;\ncase 2: stav = 0; break;\n}\nreturn stav;",
    [(3, 1), (6, 2), (-2, 0), (9, -1), (-2, 1)], starter="return stav;")
add("switch", "switch_units", 2, "Přepočet času", "Time conversion",
    "Převeď množství na sekundy pomocí switch. Kód 0 jsou sekundy, 1 minuty, 2 hodiny. Pro neznámou jednotku vrať -1 i při množství 0.",
    "Convert a quantity to seconds using switch. Code 0 is seconds, 1 minutes and 2 hours. Unknown units return -1 even for zero quantity.",
    "int sekundy(int pocet, int kod)", "switch (kod) {\ncase 0: return pocet;\ncase 1: return 60 * pocet;\ncase 2: return 3600 * pocet;\ndefault: return -1;\n}",
    [(2, 1), (3, 2), (0, 8), (18, 0)])

add("enum_class", "enum", 2, "Počasí na cestu", "Weather for the road",
    "Kódy 0, 1, 2 jsou slunce, déšť a sníh. Převeď kód na Pocasi a vrať počet vrstev 1, 2 nebo 3. Jiný kód vrací 0.",
    "Codes 0, 1 and 2 mean sun, rain and snow. Convert to Pocasi and return 1, 2 or 3 layers respectively. Other codes return 0.",
    "int vrstvy(int kod)", "Pocasi stav = static_cast<Pocasi>(kod);\nif (stav == Pocasi::Slunce) return 1;\nif (stav == Pocasi::Dest) return 2;\nif (stav == Pocasi::Snih) return 3;\nreturn 0;",
    [(0,), (1,), (2,), (5,)], before="enum class Pocasi { Slunce, Dest, Snih };\n\n")
add("enum_class", "enum_direction", 2, "Protilehlý směr", "Opposite direction",
    "Kódy 0 a 1 jsou sever a jih, 2 a 3 východ a západ. Při práci s typem Smer vrať kód opačného směru. Neznámý kód vrací -1.",
    "Codes 0 and 1 mean north and south, 2 and 3 east and west. Using Smer, return the code opposite the input. An unknown code returns -1.",
    "int opak(int kod)", "switch (static_cast<Smer>(kod)) {\ncase Smer::Sever: return static_cast<int>(Smer::Jih);\ncase Smer::Jih: return static_cast<int>(Smer::Sever);\ncase Smer::Vychod: return static_cast<int>(Smer::Zapad);\ncase Smer::Zapad: return static_cast<int>(Smer::Vychod);\ndefault: return -1;\n}",
    [(0,), (2,), (1,), (3,), (9,)], before="enum class Smer { Sever, Jih, Vychod, Zapad };\n\n")
add("enum_class", "enum_machine", 2, "Po startu", "After start",
    "Kódy 0, 1, 2 jsou klid, běh a porucha. Zpracuj stav jako Rezim. Příkaz start mění pouze klid na běh. Vrať nový kód; porucha se startem nepřepíše.",
    "Codes 0, 1 and 2 mean idle, running and fault. Use Rezim. A start command changes only idle to running. Return the new code; a fault survives start.",
    "int otoc(int kod, bool start)", "Rezim stav = static_cast<Rezim>(kod);\nif (start && stav == Rezim::Klid) stav = Rezim::Beh;\nreturn static_cast<int>(stav);",
    [(0, False), (1, True), (2, True), (0, True)], starter="return kod;",
    before="enum class Rezim { Klid, Beh, Porucha };\n\n")

add("short_circuit", "short_div", 2, "Dost plných balíků", "Enough full packs",
    "Vrať true, když z kusů složíš aspoň dva celé balíky. Nulová nebo záporná velikost balíčku vždy vrací false. Využij krátké vyhodnocení.",
    "Return true if there are enough items for two full packs. A nonpositive pack size always returns false. Use short-circuit evaluation.",
    "bool dva(int kusy, int velikost)", "return velikost > 0 && kusy / velikost >= 2;",
    [(8, 3), (7, 4), (6, 0), (8, -2)], starter="return kusy / velikost >= 2 && velikost > 0;")
add("short_circuit", "short_remainder", 2, "Přesné rozdělení", "Exact division",
    "Vrať true, když se zásoba rozdělí bez zbytku. Prázdná zásoba je platná i s nulovým počtem příjemců. Při neprázdné zásobě musí být příjemců víc než nula.",
    "Return true if stock divides evenly. Empty stock is valid even with no recipients. Nonempty stock needs a positive recipient count.",
    "bool rozdel(int kusy, int lide)", "return kusy == 0 || (lide > 0 && kusy % lide == 0);",
    [(9, 3), (8, 3), (0, 0), (7, 0)], starter="return kusy % lide == 0 || kusy == 0;")
add("short_circuit", "short_override", 2, "Nouzový průchod", "Emergency passage",
    "Povol průchod při nouzi i bez měření. Jinak povol jen při nenulovém děliteli a podílu měření alespoň 3. Nula bez nouze průchod nepovolí.",
    "Allow passage in an emergency even without measurements. Otherwise require a nonzero divisor and a ratio of at least 3. Zero without an emergency fails.",
    "bool pruchod(bool nouze, int soucet, int delitel)", "return nouze || (delitel != 0 && soucet / delitel >= 3);",
    [(False, 9, 3), (False, 5, 2), (True, 1, 0), (False, 1, 0)],
    starter="return soucet / delitel >= 3 || nouze;")


# 3 – cykly a ukončovací podmínky.
add("loops", "loop_growth", 3, "Růst rezervy", "Reserve growth",
    "Dostaneš počáteční zásobu a počet dní. Každý den zásobu zdvojnásob a přidej jednu jednotku. Při nula dnech vrať původní zásobu.",
    "Given starting stock and days, double the stock and add one unit each day. At zero days return the original stock.",
    "int rezerva(int stav, int dny)", "for (int i = 0; i < dny; ++i) stav = 2 * stav + 1;\nreturn stav;",
    [(2, 3), (0, 2), (7, 0), (2, 1)], starter="return stav;")
add("loops", "loop_halves", 3, "Půlení dávky", "Halving a dose",
    "Dostaneš nezápornou dávku. Vrať počet celočíselných půlení, než bude nulová. Nulová dávka nepotřebuje žádné půlení.",
    "Given a nonnegative dose, return the number of integer halvings until it is zero. Zero needs no halving.",
    "int puleni(int davka)", "int pocet = 0;\nwhile (davka > 0) { davka /= 2; ++pocet; }\nreturn pocet;",
    [(16,), (7,), (0,), (1,)])
add("loops", "loop_stride", 3, "Součet měření", "Reading sum",
    "Sečti kladné násobky zadaného kroku po limit včetně. Krok je kladný. Pokud je větší než limit, vrať 0.",
    "Sum the positive multiples of the positive step up to and including the limit. If the step exceeds the limit, return 0.",
    "int merit(int limit, int krok)", "int soucet = 0;\nfor (int i = krok; i <= limit; i += krok) soucet += i;\nreturn soucet;",
    [(8, 3), (5, 2), (6, 6), (0, 1)])

add("do_while", "do_while", 3, "Aspoň jeden pokus", "At least one try",
    "Dostaneš stav 1 až 16. Míchání změní stav na zbytek po dělení jeho trojnásobku 17. Vrať počet míchání do stavu 1. Použij do-while i při začátku na 1.",
    "Given a state from 1 to 16, stirring sets it to the remainder of triple its value divided by 17. Return the number of stirs to reach 1. Use do-while even when starting at 1.",
    "int michani(int stav)", "int pocet = 0;\ndo { stav = stav * 3 % 17; ++pocet; } while (stav != 1);\nreturn pocet;",
    [("{a}",), (6,), (1,), (16,)], params={"a": [2, 16]},
    starter="int pocet = 0;\nwhile (stav != 1) { stav = stav * 3 % 17; ++pocet; }\nreturn pocet;")
add("do_while", "do_digits", 3, "Zápis nuly", "Writing zero",
    "Dostaneš nezáporné číslo. Pomocí do-while vrať počet číslic v desítkovém zápisu. Nula má jednu číslici.",
    "Given a nonnegative number, use do-while to return its decimal digit count. Zero has one digit.",
    "int cifry(int cislo)", "int pocet = 0;\ndo { cislo /= 10; ++pocet; } while (cislo > 0);\nreturn pocet;",
    [(458,), (12,), (0,), (10,)])
add("do_while", "do_rounds", 3, "Povinná zkouška", "Mandatory trial",
    "Dostaneš výkon a mez. Každá zkouška zvedne výkon o 3. Pomocí do-while vrať výkon po dosažení meze. První zkouška proběhne i nad mezí.",
    "Given power and a threshold, each trial raises power by 3. Use do-while to return power once it reaches the threshold. Run one trial even above the threshold.",
    "int zkouska(int vykon, int mez)", "do { vykon += 3; } while (vykon < mez);\nreturn vykon;",
    [(2, 7), (0, 4), (6, 6), (9, 4)], starter="return vykon;")

add("nested_loops", "nested_pairs", 3, "Dvojice s daným součtem", "Pairs with a target sum",
    "První číslo vybírej od 1 do sirka, druhé od 1 do vyska. Vrať počet uspořádaných dvojic s daným součtem. Nulový rozsah nedá žádnou dvojici.",
    "Choose the first number from 1 through sirka and the second from 1 through vyska. Return the count of ordered pairs with the target sum. A zero range gives no pairs.",
    "int dvojice(int sirka, int vyska, int cil)", "int pocet = 0;\nfor (int x = 1; x <= sirka; ++x) {\n    for (int y = 1; y <= vyska; ++y) if (x + y == cil) ++pocet;\n}\nreturn pocet;",
    [(3, 4, 5), (4, 4, 4), (0, 8, 4), (1, 1, 2)])
add("nested_loops", "nested_tiles", 3, "Šachovnice", "Checkerboard",
    "Veď souřadnice desky od nuly. Vrať počet polí, kde je součet souřadnic sudý. Prázdná deska má 0 polí.",
    "Index board coordinates from zero. Count cells whose coordinate sum is even. An empty board has 0 cells.",
    "int svetla(int sirka, int vyska)", "int pocet = 0;\nfor (int x = 0; x < sirka; ++x) {\n    for (int y = 0; y < vyska; ++y) if ((x + y) % 2 == 0) ++pocet;\n}\nreturn pocet;",
    [(4, 3), (2, 2), (1, 1), (3, 3), (0, 5)])
add("nested_loops", "nested_rect", 3, "Příčky regálu", "Rack sizes",
    "Spočítej dvojice kladných rozměrů do zadané šířky a výšky včetně, jejichž plocha nepřekročí kapacitu. Při kapacitě 0 vrať 0.",
    "Count positive width and height pairs within the given inclusive bounds whose area fits the capacity. Zero capacity gives 0.",
    "int vytvary(int sirka, int vyska, int kapacita)", "int pocet = 0;\nfor (int x = 1; x <= sirka; ++x) {\n    for (int y = 1; y <= vyska; ++y) if (x * y <= kapacita) ++pocet;\n}\nreturn pocet;",
    [(3, 3, 5), (4, 3, 2), (8, 8, 0), (1, 1, 1)])

add("algorithms_basic", "alg_gcd", 3, "Stejně dlouhé díly", "Equal-length pieces",
    "Dostaneš délky dvou prutů. Vrať největší délku celého dílu, na který jdou oba rozřezat beze zbytku. Je-li jeden prut prázdný, vrať délku druhého.",
    "Given two rod lengths, return the greatest whole piece length that divides both exactly. If one rod is empty, return the other length.",
    "int dil(int prvni, int druhy)", "while (druhy != 0) { int zbytek = prvni % druhy; prvni = druhy; druhy = zbytek; }\nreturn prvni;",
    [(18, 12), (20, 16), (0, 9), (9, 7)], starter="return prvni;")
add("algorithms_basic", "alg_prime", 3, "Prvočíslo", "Prime number",
    "Dostaneš celé číslo. Vrať true, pokud je prvočíslo. Čísla menší než 2 prvočísla nejsou.",
    "Given an integer, return whether it is prime. Numbers below 2 are not prime.",
    "bool prvocislo(int cislo)", "if (cislo < 2) return false;\nfor (int delitel = 2; delitel * delitel <= cislo; ++delitel) {\n    if (cislo % delitel == 0) return false;\n}\nreturn true;",
    [(7,), (15,), (49,), (1,), (2,)], starter="return cislo % 2 != 0;")
add("algorithms_basic", "alg_reverse", 3, "Číslo pozpátku", "Reversed number",
    "Dostaneš nezáporné číslo do 99999. Vrať jeho desítkové číslice pozpátku. Nuly na novém začátku se nepočítají a 0 zůstane 0.",
    "Given a nonnegative integer up to 99999, return its decimal digits reversed. Drop leading zeroes in the result and keep zero as zero.",
    "int pozpatku(int cislo)", "int vysledek = 0;\nwhile (cislo > 0) {\n    vysledek = 10 * vysledek + cislo % 10;\n    cislo /= 10;\n}\nreturn vysledek;",
    [(123,), (810,), (0,), (1040,)])


# 4 – spolupráce funkcí. Reference jsou v běžném cpplite zapnuté až od fáze 6.
add("functions", "helpers_area", 4, "Dvě plochy", "Two areas",
    "Napiš obalovou funkci. Dostane délky dvou čtverců a vrátí součet jejich ploch vypočtených funkcí plocha. Čtverec s nulovou stranou nic nepřidá.",
    "Write the wrapper. Given two square side lengths, return the sum of their areas using plocha. A zero side contributes nothing.",
    "int soucet_ploch(int prvni, int druhy)", "return plocha(prvni) + plocha(druhy);",
    [(2, 3), (1, 2), (0, 7), (0, 0)], before="int plocha(int strana) { return strana * strana; }\n\n")
add("functions", "helpers_floor", 4, "Záloha za bedny", "Crate deposit",
    "Napiš funkci _zalohu_ se dvěma vstupy, počtem a cenou za kus. Záporný počet ber jako 0. Zkouška spočte zálohu pro dvě různé sady beden.",
    "Write zalohu with quantity and unit price. Treat negative quantities as 0. The entry point totals deposits for two sets of crates.",
    "int zalohu(int pocet, int cena)", "if (pocet < 0) return 0;\nreturn pocet * cena;",
    [(3, 2), (5, 1), (-2, 7), (0, 1)], starter="return pocet * cena;",
    after="\nint uctuj(int prvni, int druhy) { return zalohu(prvni, 3) + zalohu(druhy, 2); }\n")
CHALLENGES[-1].update(entry="uctuj", signature="int uctuj(int prvni, int druhy)")
add("functions", "helpers_range", 4, "Omezení odběru", "Limiting withdrawal",
    "Dostaneš dva požadavky na odběr a dostupnou zásobu. Použij funkci mensi u každého odběru, druhý počítej až ze zbytku. Vrať zůstatek.",
    "Given two withdrawal requests and available stock, use mensi for each withdrawal. Apply the second to the remaining stock. Return the balance.",
    "int odecti(int stav, int prvni, int druhy)", "stav -= mensi(stav, prvni);\nstav -= mensi(stav, druhy);\nreturn stav;",
    [(15, 2, 3), (10, 8, 4), (7, 9, 1), (0, 0, 7), (11, 3, 5)], before="int mensi(int a, int b) { if (a < b) return a; return b; }\n\n")

add("references", "ref_swap", 6, "Výměna hodnot", "Swapping values",
    "V pomocné funkci prohoď dvě vstupní číslice v původních proměnných. Volající vrací novou levou číslici v desítkách a pravou v jednotkách. Nula je platná.",
    "In the helper, swap two input digits in the caller's variables. The caller returns the new left digit in the tens place and the right in the ones. Zero is valid.",
    "void prohod(int& leva, int& prava)", "int docasna = leva;\nleva = prava;\nprava = docasna;",
    [(3, 5), (2, 2), (7, 0), (0, 8)], starter="",
    after="\nint dvojcisli(int leva, int prava) { prohod(leva, prava); return leva * 10 + prava; }\n")
CHALLENGES[-1].update(entry="dvojcisli", signature="int dvojcisli(int leva, int prava)")
add("references", "ref_quotient", 6, "Podíl i zbytek", "Quotient and remainder",
    "Rozděl počet na plné skupiny a vrať počet skupin. Zbytek zapiš přes výstupní referenci. Dělitel je kladný a u dělitelného počtu má reference dostat 0.",
    "Return the number of complete groups and write the remainder through the output reference. The divisor is positive. Write zero when the count divides exactly.",
    "int rozdel(int pocet, int skupina, int& zbytek)", "zbytek = pocet % skupina;\nreturn pocet / skupina;",
    [(13, 3), (11, 5), (12, 4), (2, 4)], starter="return pocet / skupina;",
    after="\nint mereni(int pocet, int skupina) { int zbytek = -1; int cele = rozdel(pocet, skupina, zbytek); return cele * 100 + zbytek; }\n")
CHALLENGES[-1].update(entry="mereni", signature="int mereni(int pocet, int skupina)")
add("references", "ref_alias", 6, "Pod označením", "Under an alias",
    "Použij referenci na zvolený zásobník. Přičti dodávku jen vybranému a vrať rozdíl levého a pravého stavu. Záporná dodávka znamená odběr.",
    "Use a reference to the selected bin. Add the delivery only to that bin and return left stock minus right stock. A negative delivery removes stock.",
    "int rozdil(int levy, int pravy, bool vlevo, int dodavka)", "int& cil = vlevo ? levy : pravy;\ncil += dodavka;\nreturn levy - pravy;",
    [(4, 7, True, 2), (4, 7, False, 2), (5, 5, True, -3), (5, 5, False, 0)], starter="return levy - pravy;")

add("default_params", "default_params", 4, "Výchozí násobek", "Default multiplier",
    "Funkce poskozeni násobí sílu. Pokud volající násobek vynechá, má být 2. Výslovný násobek 0 má dát nulu.",
    "poskozeni multiplies power. Use 2 when the caller omits the multiplier. An explicit multiplier of 0 gives zero.",
    "int poskozeni(int sila, int nasobek = 2)", "return sila * nasobek;",
    [(4, 3), (3, 1), (7, 0), (0, 8)], starter="return sila * nasobek;",
    after="\nint boj(int sila, int nasobek) { return 100 * poskozeni(sila) + poskozeni(sila, nasobek); }\n")
CHALLENGES[-1].update(entry="boj", signature="int boj(int sila, int nasobek)")
CHALLENGES[-1]["starter_code"] = CHALLENGES[-1]["starter_code"].replace("nasobek = 2", "nasobek")
add("default_params", "default_fee", 4, "Výchozí poplatek", "Default fee",
    "Funkce cena vrací cenu s poplatkem. Při vynechání poplatku přidej 4 mince. Nulový výslovný poplatek nic nepřidá.",
    "cena returns the price with its fee. When the fee is omitted, add 4 coins. An explicit zero fee adds nothing.",
    "int cena(int zaklad, int poplatek = 4)", "return zaklad + poplatek;", [(5, 3), (9, 5), (5, 0), (0, 0)],
    starter="return zaklad + poplatek;",
    after="\nint oba(int zaklad, int poplatek) { return cena(zaklad) * 100 + cena(zaklad, poplatek); }\n")
CHALLENGES[-1].update(entry="oba", signature="int oba(int zaklad, int poplatek)")
CHALLENGES[-1]["starter_code"] = CHALLENGES[-1]["starter_code"].replace("poplatek = 4", "poplatek")
add("default_params", "default_caps", 4, "Výchozí rozsah", "Default range",
    "Funkce rozsah vrací šířku mezi dolní a horní mezí. Při vynechání horní meze použij 10, při vynechání obou použij dolní mez 0. Stejné meze dávají 0.",
    "rozsah returns the width between the lower and upper bounds. The upper bound defaults to 10, and the lower bound to 0 if both are omitted. Equal bounds give 0.",
    "int rozsah(int dole = 0, int nahore = 10)", "return nahore - dole;", [(3, 7), (2, 10), (6, 6), (10, 10)],
    starter="return nahore - dole;",
    after="\nint sirky(int dole, int nahore) { return 100 * rozsah() + 10 * rozsah(dole) + rozsah(dole, nahore); }\n")
CHALLENGES[-1].update(entry="sirky", signature="int sirky(int dole, int nahore)")
CHALLENGES[-1]["starter_code"] = CHALLENGES[-1]["starter_code"].replace(" = 0,", ",").replace("nahore = 10", "nahore")

add("overloading", "overloading", 4, "Dvě stupnice", "Two scales",
    "Doplň přetížení zesil pro double. Celá čísla mají bonus 1 a double se násobí 1,5. Desetinná část se musí zachovat.",
    "Add the double overload of zesil. Integers gain 1 and doubles are multiplied by 1.5. Keep the fractional part.",
    "double zesil(double hodnota)", "return hodnota * 1.5;", [(3, 2.5), (4, 2.0), (0, 0.5), (7, -1.5)],
    starter="return hodnota;", before="int zesil(int hodnota) { return hodnota + 1; }\n\n",
    after="\ndouble spoj(int cela, double desetinna) { return zesil(cela) + zesil(desetinna); }\n")
CHALLENGES[-1].update(entry="spoj", signature="double spoj(int cela, double desetinna)")
add("overloading", "overload_arity", 4, "Plocha jedné nebo dvou stran", "Area from one side or two",
    "Přetiž plocha pro jeden parametr. Jedna strana značí čtverec, dvě obdélník. Nulová strana dává nulovou plochu.",
    "Overload plocha for one argument. One side means a square and two mean a rectangle. A zero side gives zero area.",
    "int plocha(int strana)", "return strana * strana;", [(3, 2), (5, 3), (1, 0), (0, 9)],
    before="int plocha(int delka, int sirka) { return delka * sirka; }\n\n",
    after="\nint soucet(int prvni, int druhy) { return plocha(prvni) + plocha(prvni, druhy); }\n")
CHALLENGES[-1].update(entry="soucet", signature="int soucet(int prvni, int druhy)")
add("overloading", "overload_sign", 4, "Znaménko nebo příznak", "Sign or flag",
    "Přetiž znamka pro bool. Pro true vrať 4 a pro false -4. Celočíselná verze dál vrací -1, 0 nebo 1 podle znaménka.",
    "Overload znamka for bool. Return 4 for true and -4 for false. The integer overload still returns -1, 0 or 1 based on sign.",
    "int znamka(bool stav)", "if (stav) return 4;\nreturn -4;", [(3, True), (-4, True), (0, False), (2, False)],
    before="int znamka(int cislo) { return (cislo > 0) - (cislo < 0); }\n\n",
    after="\nint spolu(int cislo, bool stav) { return znamka(cislo) + znamka(stav); }\n")
CHALLENGES[-1].update(entry="spolu", signature="int spolu(int cislo, bool stav)")

add("scope", "scope_shadow", 4, "Příplatek uvnitř bloku", "Surcharge inside a block",
    "Oprav dosah proměnné. Velká zásilka stojí základ a příplatek 5, malá jen základ. I nulový základ může mít příplatek.",
    "Fix variable scope. A large shipment costs the base and a surcharge of 5. A small one costs only the base. A zero base can still incur the surcharge.",
    "int cena(int cena_zaklad, bool velka)", "int cena = cena_zaklad;\nif (velka) { cena += 5; }\nreturn cena;",
    [(9, True), (9, False), (0, True), (0, False)], starter="int cena = cena_zaklad;\nif (velka) { int cena = cena_zaklad + 5; }\nreturn cena;")
add("scope", "scope_parameter", 4, "Změna kopie", "Changing a copy",
    "Dostaneš počet a přídavek. Volání zvets vrátí zvětšenou kopii. Vrať rozdíl zvětšené a původní hodnoty. Přídavek může být záporný.",
    "Given a count and an increment, zvets returns an enlarged copy. Return the difference between the enlarged and original values. The increment can be negative.",
    "int rozdil(int pocet, int navic)", "int novy = zvets(pocet, navic);\nreturn novy - pocet;",
    [(5, 3), (6, 3), (8, -4), (2, 0)], starter="zvets(pocet, navic);\nreturn pocet;",
    before="int zvets(int pocet, int navic) { pocet += navic; return pocet; }\n\n")
add("scope", "scope_counter", 4, "Počet kousků", "Piece count",
    "Dostaneš celkovou délku a kladnou velikost kusu. Vrať počet řezů na celé kusy. Při délce menší než kus vrať 0.",
    "Given total length and positive piece size, return the number of cuts for full pieces. A length shorter than one piece gives 0.",
    "int rezy(int delka, int kus)", "int pocet = 0;\nfor (int pozice = kus; pozice <= delka; pozice += kus) ++pocet;\nreturn pocet;",
    [(10, 3), (16, 5), (3, 4), (4, 4)], starter="for (int pocet = 0; delka >= kus; ++pocet) delka -= kus;\nreturn pocet;")

add("namespace", "namespace", 4, "Dvě školy magie", "Two schools of magic",
    "Sečti výstupy sila ze jmenných prostorů ohen a led pro stejný vstup. I pro vstup 0 led přidá {a}.",
    "Add the sila results from namespaces ohen and led for the same input. Ice adds {a} even at zero input.",
    "int kombinace(int sila)", "return ohen::sila(sila) + led::sila(sila);",
    [(5,), (2,), (0,), (-3,)], starter="return ohen::sila(sila);", params={"a": [1, 9]},
    before="namespace ohen { int sila(int hodnota) { return 2 * hodnota; } }\nnamespace led { int sila(int hodnota) { return hodnota + {a}; } }\n\n")
add("namespace", "namespace_directions", 4, "Dvě soustavy", "Two coordinate systems",
    "Vrať rozdíl souřadnice v mistni a svetova. Obě soustavy mají funkci pozice. Rozliš je jmenným prostorem. Nulový vstup v obou neznamená společný počátek.",
    "Return the local coordinate minus the world coordinate. Both systems have pozice; distinguish them by namespace. Zero input need not share an origin.",
    "int odchylka(int vstup)", "return mistni::pozice(vstup) - svetova::pozice(vstup);",
    [(6,), (1,), (0,), (-8,)], starter="return mistni::pozice(vstup);",
    before="namespace mistni { int pozice(int vstup) { return vstup + 3; } }\nnamespace svetova { int pozice(int vstup) { return 2 * vstup; } }\n\n")
add("namespace", "namespace_units", 4, "Dvojí ceník", "Two price lists",
    "Dostaneš počty pro dva ceníky. Vrať celkovou cenu. Volej cena z prostoru pevny pro první a kusovy pro druhý. Pevný poplatek zahrň i při nulovém prvním počtu.",
    "Given quantities for two price lists, return the total using pevny::cena for the first and kusovy::cena for the second. Include the fixed fee even for a zero first quantity.",
    "int uctuj(int prvni, int druhy)", "return pevny::cena(prvni) + kusovy::cena(druhy);",
    [(3, 4), (1, 1), (0, 6), (4, 0)], starter="return kusovy::cena(prvni + druhy);",
    before="namespace pevny { int cena(int kusy) { return 5 + kusy; } }\nnamespace kusovy { int cena(int kusy) { return 3 * kusy; } }\n\n")

add("recursion", "rec_digit_sum", 4, "Součet číslic", "Digit sum",
    "Rekurzivně sečti desítkové číslice nezáporného celého čísla. Pro 0 vrať 0.",
    "Recursively sum the decimal digits of a nonnegative integer. Return 0 for zero.",
    "int cifry(int cislo)", "if (cislo == 0) return 0;\nreturn cislo % 10 + cifry(cislo / 10);",
    [(234,), (81,), (0,), (1009,)])
add("recursion", "rec_power", 4, "Mocnina", "Power",
    "Vrať celočíselnou mocninu základu pro nezáporný exponent pomocí rekurze. Nultá mocnina je v této úloze 1 i pro základ 0.",
    "Use recursion to return the integer power of the base for a nonnegative exponent. In this exercise the zeroth power is 1, even for base 0.",
    "int mocnina(int zaklad, int exponent)", "if (exponent == 0) return 1;\nreturn zaklad * mocnina(zaklad, exponent - 1);",
    [(3, 3), (2, 1), (0, 0), (-3, 2)], starter="return zaklad * exponent;")
add("recursion", "rec_steps", 4, "Jedním nebo dvěma kroky", "One or two steps",
    "Rekurzivně spočítej, kolika způsoby ujít zadaný počet schodů kroky po jednom nebo po dvou. Pro 0 schodů existuje jedna prázdná cesta.",
    "Recursively count ways to climb the given number of stairs using steps of one or two. Zero stairs has one empty route.",
    "int cesty(int schody)", "if (schody <= 1) return 1;\nreturn cesty(schody - 1) + cesty(schody - 2);",
    [(4,), (3,), (0,), (1,), (6,)], starter="return schody;")

add("main_cout", "cout_receipt", 4, "Dvě položky na řádku", "Two items on one line",
    "Do výstupu napiš dva zadané počty oddělené mezerou a ukonči řádek. Nulu vypiš jako 0. Funkce má vrátit 0.",
    "Print the two counts separated by a space and end the line. Print zero as 0. The function must return 0.",
    "int doklad(int prvni, int druhy)", "std::cout << prvni << ' ' << druhy << '\\n';\nreturn 0;",
    [(2, 8), (4, 7), (0, 9), (1, 0)], before="#include <iostream>\n\n",
    output=["2 8\n", "4 7\n", "0 9\n", "1 0\n"])
add("main_cout", "cout_meter", 4, "Měření s jednotkou", "Reading with unit",
    "Vypiš teplotu jako celé číslo, mezeru a C. Ukonči řádek. Záporné teploty zachovej a vrať 0.",
    "Print the temperature as an integer, a space and C. End the line. Preserve negative temperatures and return 0.",
    "int vypis(int teplota)", "std::cout << teplota << \" C\\n\";\nreturn 0;",
    [(7,), (12,), (0,), (-8,)], before="#include <iostream>\n\n",
    output=["7 C\n", "12 C\n", "0 C\n", "-8 C\n"])
add("main_cout", "cout_levels", 4, "Záznam dvou stavů", "Two readings",
    "Vypiš předchozí stav a na samostatný řádek jeho změnu do nového stavu. Ukonči oba řádky. Při poklesu vypiš zápornou změnu a vrať 0.",
    "Print the previous level and, on a separate line, its change to the new level. End both lines. Print a negative change for a drop and return 0.",
    "int zaznam(int pred, int po)", "std::cout << pred << '\\n' << po - pred << '\\n';\nreturn 0;",
    [(2, 9), (7, 7), (9, 2), (0, 1)], before="#include <iostream>\n\n",
    output=["2\n7\n", "7\n0\n", "9\n-7\n", "0\n1\n"])


# 5 – pole, vektory, řetězce a iterátory.
add("arrays", "array_select", 5, "Tři měření", "Three readings",
    "První tři vstupy jsou měření. Ze statického pole vrať hodnotu na zadaném indexu od 0 do 2. Mimo pole vrať -1.",
    "The first three inputs are readings. Return the value at the given index from 0 to 2 in a fixed array. Outside the array return -1.",
    "int zaznam(int prvni, int druhy, int treti, int index)", "if (index < 0 || index >= 3) return -1;\nreturn zaznamy[index];",
    [(2, 8, 3, 0), (3, 8, 2, 1), (2, 8, 3, 2), (3, 8, 2, 3), (2, 8, 3, -1)],
    setup="int zaznamy[3] = {prvni, druhy, treti};\n")
add("arrays", "array_max", 5, "Nejvyšší tón", "Highest reading",
    "Ulož čtyři měření do pole a vrať nejvyšší hodnotu. Pokud jsou všechna záporná, výsledek je také záporný.",
    "Store four readings in an array and return the highest. If all readings are negative, so is the result.",
    "int vrchol(int a, int b, int c, int d)", "int maximum = mereni[0];\nfor (int i = 1; i < 4; ++i) if (mereni[i] > maximum) maximum = mereni[i];\nreturn maximum;",
    [(3, 7, 1, 2), (4, 3, 2, 1), (-4, -7, -2, -3), (1, 2, 3, 9)], setup="int mereni[4] = {a, b, c, d};\n")
add("arrays", "array_ages", 5, "Posun záznamů", "Shifting readings",
    "Posuň tři hodnoty v poli o jedno místo doleva a do posledního napiš novou hodnotu. Vrať součet první a poslední hodnoty po posunu. Nula je běžná hodnota.",
    "Shift the three array values left by one and write the new value last. Return the sum of the first and last values after shifting. Zero is a regular value.",
    "int aktualizuj(int a, int b, int c, int nova)", "for (int i = 0; i < 2; ++i) mereni[i] = mereni[i + 1];\nmereni[2] = nova;\nreturn mereni[0] + mereni[2];",
    [(1, 2, 3, 9), (3, 3, 3, 3), (0, 0, 8, 0), (9, -5, 6, 1)], setup="int mereni[3] = {a, b, c};\n")

add("vector", "vector_tail", 5, "Poslední kladný vzorek", "Last positive sample",
    "Z trojice měření ulož do vektoru jen kladná v pořadí vstupu. Vrať poslední z nich. Pokud žádné neprošlo, vrať -1.",
    "Store only positive readings from the three inputs in a vector, in input order. Return the last one. If none pass, return -1.",
    "int vzorek(int prvni, int druhy, int treti)", "if (prvni > 0) vzorky.push_back(prvni);\nif (druhy > 0) vzorky.push_back(druhy);\nif (treti > 0) vzorky.push_back(treti);\nif (vzorky.empty()) return -1;\nreturn vzorky.back();",
    [(2, 3, 7), (6, -1, 4), (0, -2, 0), (7, 3, 0)], before="#include <vector>\n\n", setup="std::vector<int> vzorky;\n")
add("vector", "vector_undo", 5, "Zrušené záznamy", "Undo recent entries",
    "Trojice hodnot je uložená od nejstarší. Ze zásobníku odeber zadaný nezáporný počet hodnot od konce. Vrať součet zbytku. Při větším odběru zůstane prázdný.",
    "Three entries are stored oldest first. Remove the given nonnegative count from the end of the vector. Return the sum left. Removing too many leaves an empty vector.",
    "int zbyva(int a, int b, int c, int odeber)", "while (odeber > 0 && !data.empty()) { data.pop_back(); --odeber; }\nint soucet = 0;\nfor (int hodnota : data) soucet += hodnota;\nreturn soucet;",
    [(8, 3, 1, 1), (8, 3, 1, 2), (1, 2, 3, 6), (1, 2, 3, 0)], before="#include <vector>\n\n",
    setup="std::vector<int> data = {a, b, c};\n")
add("vector", "vector_batch", 5, "Střídavé měření", "Alternating readings",
    "Vytvoř vektor o zadané nezáporné délce. Hodnoty se střídají a začínají prvním vstupem. Vrať součet; prázdný vektor dá 0.",
    "Build a vector of the given nonnegative length with alternating readings starting from the first input. Return the sum; an empty vector gives 0.",
    "int davka(int prvni, int druhy, int pocet)", "for (int i = 0; i < pocet; ++i) hodnoty.push_back(i % 2 == 0 ? prvni : druhy);\nint soucet = 0;\nfor (int hodnota : hodnoty) soucet += hodnota;\nreturn soucet;",
    [(3, 4, 2), (3, 4, 3), (9, 8, 0), (-1, 8, 1)], before="#include <vector>\n\n", setup="std::vector<int> hodnoty;\n")

add("string", "string_tail", 5, "Útržek zprávy", "Message fragment",
    "Z řetězce \"ABCD\" vrať konec od zadané pozice od nuly. Pro pozici menší než 0 nebo od délky výš vrať prázdný řetězec.",
    "Return the tail of \"ABCD\" from the given zero-based position. Positions below 0 or at least its length give an empty string.",
    "std::string konec(int pozice)", "if (pozice < 0 || pozice >= static_cast<int>(zprava.size())) return \"\";\nreturn zprava.substr(pozice);",
    [(1,), (2,), (0,), (4,), (-1,)], starter="return zprava;",
    before="#include <string>\n\n", setup="std::string zprava = \"ABCD\";\n")
add("string", "string_join", 5, "Označení dávky", "Batch label",
    "Sestav řetězec ze zadaného počtu znaků 'X'. Pokud je příznak pravdivý, přidej na konec '!'. Při nulovém počtu bez příznaku vrať prázdný řetězec.",
    "Build a string of the given number of 'X' characters. Append '!' if the flag is true. Zero characters without the flag give an empty string.",
    "std::string stitek(int pocet, bool oznac)", "for (int i = 0; i < pocet; ++i) text += 'X';\nif (oznac) text += '!';\nreturn text;",
    [(3, True), (2, False), (0, True), (0, False)], before="#include <string>\n\n",
    setup="std::string text;\n", starter="return text;")
add("string", "string_count", 5, "Prázdná místa", "Empty slots",
    "Z řetězce \"X..X.X\" vrať počet teček před zadanou pozicí. Vstup je od 0 do délky včetně. Před pozicí 0 nejsou žádné znaky.",
    "Count dots in \"X..X.X\" before the given position. The input ranges from 0 through the string length. There are no characters before position 0.",
    "int prazdna(int pozice)", "int pocet = 0;\nfor (int i = 0; i < pozice; ++i) if (data[i] == '.') ++pocet;\nreturn pocet;",
    [(3,), (5,), (0,), (6,)], before="#include <string>\n\n", setup="std::string data = \"X..X.X\";\n")

add("iterators", "iterators", 5, "Nad hranicí", "Above the limit",
    "Projdi daný vektor iterátorem a vrať počet hodnot přísně nad hranicí. Hodnoty rovné hranici nepočítej.",
    "Traverse the given vector with an iterator and return the count strictly above the limit. Exclude values equal to the limit.",
    "int vetsi(int hranice)", "int pocet = 0;\nfor (auto it = data.begin(); it != data.end(); ++it) if (*it > hranice) ++pocet;\nreturn pocet;",
    [(4,), (0,), (9,), ("{a}",), (2,)], before="#include <vector>\n\n",
    setup="std::vector<int> data = {{a}, {b}, 5, {c}};\n", params={"a": [1, 9], "b": [1, 9], "c": [1, 9]})
add("iterators", "iterator_search", 5, "První shoda", "First match",
    "Najdi danou hodnotu ve vektoru {4, 7, 7, 9} iterátorem. Vrať index první shody od nuly, nebo -1, pokud chybí.",
    "Find the given value in the vector {4, 7, 7, 9} using an iterator. Return the first match's zero-based index, or -1 if absent.",
    "int najdi(int cil)", "int index = 0;\nfor (auto it = data.begin(); it != data.end(); ++it) {\n    if (*it == cil) return index;\n    ++index;\n}\nreturn -1;",
    [(7,), (9,), (4,), (8,)], before="#include <vector>\n\n", setup="std::vector<int> data = {4, 7, 7, 9};\n")
add("iterators", "iterator_update", 5, "Kalibrace vzorků", "Sample calibration",
    "Iterátorem zvyš každý vzorek pod mezí o 1. Vrať součet aktualizovaných vzorků. Hodnoty přesně na mezi nech stejné.",
    "Use an iterator to raise every sample below the threshold by 1. Return the updated sum. Keep samples exactly at the threshold unchanged.",
    "int oprav(int prvni, int druhy, int mez)", "for (auto it = data.begin(); it != data.end(); ++it) if (*it < mez) *it += 1;\nreturn data[0] + data[1];",
    [(3, 8, 5), (1, 2, 3), (5, 5, 5), (-1, 3, 0)], before="#include <vector>\n\n",
    setup="std::vector<int> data = {prvni, druhy};\n", starter="return data[0] + data[1];")

add("arrays_2d", "arrays_2d", 5, "Úhlopříčky", "Diagonals",
    "Podle příznaku vyber hlavní nebo vedlejší úhlopříčku zadané tabulky. Vrať její součet. Prostřední buňku vybrané úhlopříčky započti jednou.",
    "Use the flag to pick the main or opposite diagonal of the given table. Return its sum. Count the middle cell of the chosen diagonal once.",
    "int diagonala(int prvni, int stred, int posledni, bool hlavni)", "int soucet = 0;\nfor (int i = 0; i < 3; ++i) {\n    int sloupec = hlavni ? i : 2 - i;\n    soucet += mapa[i][sloupec];\n}\nreturn soucet;",
    [(1, 2, 3, True), (1, 2, 3, False), (0, 0, 0, True), (9, -10, 4, False)],
    setup="int mapa[3][3] = {{prvni, 8, 4}, {7, stred, 2}, {5, 1, posledni}};\n")
add("arrays_2d", "matrix_row", 5, "Součet řádku", "Row sum",
    "Z dvourozměrného pole vrať součet zadaného řádku. Řádky čísluj od 0. Mimo rozsah vrať -1.",
    "Sum the requested row in the two-dimensional array. Rows start at 0. Return -1 outside the array.",
    "int radek(int index, int hodnota)", "if (index < 0 || index >= 2) return -1;\nint soucet = 0;\nfor (int sloupec = 0; sloupec < 3; ++sloupec) soucet += mapa[index][sloupec];\nreturn soucet;",
    [(0, 2), (1, 5), (-1, 1), (2, 0)], setup="int mapa[2][3] = {{1, hodnota, 5}, {2, 3, 4}};\n")
add("arrays_2d", "matrix_count", 5, "Obsazené buňky", "Occupied cells",
    "V zadané tabulce vrať počet buněk s hodnotou vyšší než mez. Pro mez rovnou nejvyšší hodnotě vrať 0.",
    "Count cells in the given table whose value is greater than the limit. When the limit equals the maximum, return 0.",
    "int nad(int mez)", "int pocet = 0;\nfor (int y = 0; y < 2; ++y) {\n    for (int x = 0; x < 3; ++x) if (tabulka[y][x] > mez) ++pocet;\n}\nreturn pocet;",
    [(3,), (0,), (6,), (5,)], setup="int tabulka[2][3] = {{1, 5, 2}, {6, 1, 4}};\n")


# 6 – adresy, životnost a vlastnictví.
add("pointers", "point_select", 6, "Vybraný ukazatel", "Selected pointer",
    "Podle příznaku vyber adresu levého nebo pravého počtu. Přičti přes ukazatel 2 jen zvolené hodnotě a vrať levá minus pravá. Shodné vstupy mají výsledek 2 nebo -2.",
    "Use the flag to choose the address of the left or right count. Add 2 through the pointer and return left minus right. Equal inputs give 2 or -2.",
    "int rozdil(int leva, int prava, bool vlevo)", "int* cil = vlevo ? &leva : &prava;\n*cil += 2;\nreturn leva - prava;",
    [(3, 4, True), (3, 4, False), (5, 5, True), (0, 0, False)], starter="return leva - prava;")
add("pointers", "point_advance", 6, "Ukazatel v poli", "Pointer in an array",
    "První tři vstupy patří do pole. Posuň ukazatel na zadaný index od 0 do 2 a vrať hodnotu. Mimo pole vrať -1.",
    "The first three inputs form the array. Advance the pointer to the requested index from 0 to 2 and return its value. Outside the array return -1.",
    "int polozka(int a, int b, int c, int index)", "if (index < 0 || index >= 3) return -1;\nconst int* zacatek = hodnoty;\nreturn *(zacatek + index);",
    [(8, 3, 4, 1), (7, 3, 9, 0), (7, 3, 9, 2), (1, 2, 3, -1), (1, 2, 3, 3)],
    setup="int hodnoty[3] = {a, b, c};\n")
add("pointers", "point_swap", 6, "Přeházené hodnoty", "Adjusted values",
    "Doplň funkci prepis s ukazateli na dvě různá čísla. Do prvního zapiš součet původních hodnot, do druhého jejich rozdíl. Shodná čísla mají rozdíl 0.",
    "Complete prepis with pointers to two separate numbers. Store the sum of the original values in the first, and their difference in the second. Equal numbers have a difference of 0.",
    "void prepis(int* prvni, int* druhy)", "int puvodni = *prvni;\n*prvni = puvodni + *druhy;\n*druhy = puvodni - *druhy;",
    [(2, 3), (5, 2), (0, 0), (7, 7)], starter="",
    after="\nint uprav(int a, int b) { prepis(&a, &b); return 100 * a + b; }\n")
CHALLENGES[-1].update(entry="uprav", signature="int uprav(int a, int b)")

add("nullptr", "nullptr", 6, "Prázdný ukazatel", "Empty pointer",
    "Dostaneš stav a příznak, zda je k dispozici. Vrať hodnotu přes ukazatel, nebo -1, je-li prázdný. Dostupná nula je platná.",
    "Given a value and an availability flag, return the value through the pointer or -1 if the pointer is null. An available zero is valid.",
    "int obsah(int stav, bool dostupny)", "if (data == nullptr) return -1;\nreturn *data;",
    [(7, True), (9, False), (0, True), (0, False)], setup="int* data = dostupny ? &stav : nullptr;\n", starter="return *data;")
add("nullptr", "null_fallback", 6, "Záložní měření", "Backup reading",
    "Vyber první dostupné měření, jinak druhé. Pokud jsou oba ukazatele prázdné, vrať -1. První dostupná nula má přednost před druhou hodnotou.",
    "Return the first available reading or use the second. If both pointers are null, return -1. An available zero in the first takes priority.",
    "int vyber(int a, int b, bool prvni, bool druhy)", "if (x != nullptr) return *x;\nif (y != nullptr) return *y;\nreturn -1;",
    [(3, 9, True, True), (3, 9, False, True), (0, 6, True, True), (0, 0, False, False)],
    setup="const int* x = prvni ? &a : nullptr;\nconst int* y = druhy ? &b : nullptr;\n", starter="return *x;")
add("nullptr", "null_sum", 6, "Pár volitelných hodnot", "Two optional readings",
    "Sečti hodnoty všech neprázdných ukazatelů. Chybějící hodnotu započti jako 0. Dva prázdné ukazatele dávají 0.",
    "Sum values from the non-null pointers. Count a missing value as 0. Two null pointers give 0.",
    "int soucet(int a, int b, bool ma_a, bool ma_b)", "int soucet = 0;\nif (x != nullptr) soucet += *x;\nif (y != nullptr) soucet += *y;\nreturn soucet;",
    [(3, 6, True, True), (3, 6, False, True), (8, -8, True, False), (1, 2, False, False)],
    setup="const int* x = ma_a ? &a : nullptr;\nconst int* y = ma_b ? &b : nullptr;\n", starter="return *x + *y;")

add("heap", "heap_value", 6, "Přenesená hodnota", "Transferred value",
    "Doplň novy tak, aby vracel adresu nového int na haldě s danou hodnotou. Volající ji zvýší o 1 a uvolní. Nula je platná počáteční hodnota.",
    "Complete novy to return a new heap-allocated int with the given value. The caller adds 1 and frees it. Zero is a valid starting value.",
    "int* novy(int hodnota)", "return new int(hodnota);", [(2,), (9,), (0,), (-7,)], starter="return nullptr;",
    after="\nint zvys(int hodnota) { int* p = novy(hodnota); ++*p; int vysledek = *p; delete p; return vysledek; }\n")
CHALLENGES[-1].update(entry="zvys", signature="int zvys(int hodnota)")
add("heap", "heap_array", 6, "Dočasná měření", "Temporary readings",
    "Počet měření je 0 až 12. Vytvoř pole na haldě, naplň ho čísly od 1 včetně a vrať součet. Pole uvolni. Prázdné pole má součet 0.",
    "There are 0 to 12 readings. Allocate an array on the heap, fill it with numbers starting at 1 and return the sum. Free the array. An empty array sums to 0.",
    "int meri(int pocet)", "int* data = new int[pocet];\nfor (int i = 0; i < pocet; ++i) data[i] = i + 1;\nint soucet = 0;\nfor (int i = 0; i < pocet; ++i) soucet += data[i];\ndelete[] data;\nreturn soucet;",
    [(3,), (7,), (0,), (1,)])
add("heap", "heap_two", 6, "Dva nezávislé záznamy", "Two independent records",
    "Dvě zavolání bunka mají vrátit dvě samostatné hodnoty na haldě. Volající změní jen druhou a obě uvolní. Musí fungovat i se stejnou počáteční hodnotou.",
    "Two calls to bunka must produce separate heap values. The caller changes only the second and frees both. Equal starting values must work too.",
    "int* bunka(int hodnota)", "return new int(hodnota);", [(3, 6), (7, 1), (0, 0), (-4, -4)], starter="return nullptr;",
    after="\nint over(int a, int b) { int* x = bunka(a); int* y = bunka(b); *y += 7; int vysledek = *x - *y; delete x; delete y; return vysledek; }\n")
CHALLENGES[-1].update(entry="over", signature="int over(int a, int b)")

add("raii", "raii_early", 6, "Opuštěné měření", "Abandoned reading",
    "Drž měření v automaticky spravovaném vlastníkovi. Pokud je příznak chyby pravdivý, vrať -1 předčasně. Jinak vrať dvojnásobek měření, i pokud je 0.",
    "Keep the reading in an automatically managed owner. Return -1 early when the error flag is true. Otherwise return twice the reading, including zero.",
    "int mer(int hodnota, bool chyba)", "auto data = std::make_unique<int>(hodnota);\nif (chyba) return -1;\nreturn 2 * *data;",
    [(4, False), (4, True), (0, False), (0, True)], before="#include <memory>\n\n")
add("raii", "raii_scope", 6, "Vlastník jen v bloku", "Block-local owner",
    "Přidej uvnitř bloku dočasného sdíleného vlastníka. Vrať počet vlastníků uvnitř v desítkách a počet po bloku v jednotkách. Bez kopie mají být oba počty 1.",
    "Add a temporary shared owner inside the block. Return the owner count inside in the tens place and the count after the block in the ones. Without a copy both counts are 1.",
    "int vlastnici(int hodnota, bool sdilej)", "int uvnitr = 1;\nif (sdilej) {\n    auto kopie = vlastnik;\n    uvnitr = vlastnik.use_count();\n}\nreturn 10 * uvnitr + vlastnik.use_count();",
    [(8, False), (5, True), (0, True), (-4, False)], before="#include <memory>\n\n",
    setup="auto vlastnik = std::make_shared<int>(hodnota);\n", starter="return vlastnik.use_count();")
add("raii", "raii_reset", 6, "Předčasné uvolnění", "Early release",
    "Drž hodnotu v chytrém ukazateli. Pokud je požadavek na zrušení, uvolni ji před voláním mereni. Měření má pak vrátit -1. Uchovaná nula se počítá.",
    "Keep the value in a smart pointer. On cancellation, release it before calling mereni. The reading then returns -1. A retained zero still counts.",
    "int premer(int hodnota, bool zrus)", "auto data = std::make_unique<int>(hodnota);\nif (zrus) data.reset();\nreturn mereni(data.get());",
    [(5, False), (3, True), (0, False), (0, True)], before="#include <memory>\n\nint mereni(const int* p) { if (p == nullptr) return -1; return *p; }\n\n")

add("smart_pointers", "smart_move", 6, "Předání měření", "Handing off a reading",
    "Vytvoř výlučného vlastníka z měření a předej vlastnictví funkci spotrebuj. Funkce má ztrojnásobit hodnotu, i když jde o 0.",
    "Create a unique owner from a reading and transfer ownership to spotrebuj. The helper triples the value, including zero.",
    "int predani(int hodnota)", "auto zaznam = std::make_unique<int>(hodnota);\nreturn spotrebuj(std::move(zaznam));",
    [(7,), (3,), (0,), (-5,)], before="#include <memory>\n#include <utility>\n\nint spotrebuj(std::unique_ptr<int> p) { return 3 * *p; }\n\n")
add("smart_pointers", "smart_shared", 6, "Společný stav", "Shared state",
    "Vytvoř dva chytré ukazatele sdílející stejnou hodnotu. Druhým přičti změnu a vrať stav přečtený prvním. Záporná změna znamená úbytek.",
    "Create two smart pointers sharing one value. Add the adjustment through the second and return the value read through the first. A negative adjustment subtracts.",
    "int zmen(int stav, int zmena)", "auto prvni = std::make_shared<int>(stav);\nauto druhy = prvni;\n*druhy += zmena;\nreturn *prvni;",
    [(6, 5), (3, -2), (0, 0), (9, -9)], before="#include <memory>\n\n", starter="return stav;")
add("smart_pointers", "smart_factory", 6, "Volitelná objednávka", "Optional order",
    "Vytvoř výlučně vlastněnou hodnotu jen pro kladný počet. Pro nulu nebo záporný počet vrať prázdného vlastníka. Volající případný obsah zvýší o 2.",
    "Create a uniquely owned value for positive counts only. Return an empty owner for zero or negative counts. The caller adds 2 to an available value.",
    "std::unique_ptr<int> objednej(int pocet)", "if (pocet <= 0) { std::unique_ptr<int> prazdny; return std::move(prazdny); }\nreturn std::make_unique<int>(pocet);",
    [(3,), (9,), (0,), (-1,)], before="#include <memory>\n\n", starter="return std::make_unique<int>(pocet);",
    after="\nint zpracuj(int pocet) { auto p = objednej(pocet); if (p.get() == nullptr) return -1; return *p + 2; }\n")
CHALLENGES[-1].update(entry="zpracuj", signature="int zpracuj(int pocet)")


# 7 – rozhraní objektů, jejich životnost a dynamické chování.
add("classes", "class_two", 7, "Dva nezávislé čítače", "Two independent counters",
    "Použij dva objekty Citac a přidej do nich zadané přírůstky. Vrať levý stav minus pravý. Nulový přírůstek stav nezmění.",
    "Use two Citac objects and apply the requested increments. Return the left state minus the right. A zero increment leaves the state alone.",
    "int rozdil(int prvni, int druhy)", "Citac levy;\nCitac pravy;\nlevy.pridej(prvni);\npravy.pridej(druhy);\nreturn levy.stav() - pravy.stav();",
    [(4, 2), (2, 4), (0, 3), (0, 0)],
    before="class Citac { int hodnota = 0; public: void pridej(int zmena) { hodnota += zmena; } int stav() const { return hodnota; } };\n\n")
add("classes", "class_method", 7, "Odebrání ze zásoby", "Taking from stock",
    "Doplň metodu odeber ve třídě Sklad. Odečti nejvýš dostupný stav. Při odběru nad zásobu zůstane 0.",
    "Complete Sklad's odeber method. Subtract at most the available stock. A request above the stock leaves 0.",
    "void odeber(int kolik)", "if (kolik > zustatek) zustatek = 0;\nelse zustatek -= kolik;",
    [(9, 3), (4, 4), (3, 5), (0, 2)], starter="zustatek -= kolik;",
    before="class Sklad {\n    int zustatek;\npublic:\n    Sklad(int start) : zustatek(start) {}\n    int stav() const { return zustatek; }\n",
    after="};\n\nint zbytek(int stav, int odber) { Sklad sklad(stav); sklad.odeber(odber); return sklad.stav(); }\n")
CHALLENGES[-1].update(entry="zbytek", signature="int zbytek(int stav, int odber)")
add("classes", "class_compose", 7, "Celková kapacita", "Combined capacity",
    "Vytvoř Obdelnik pro každý ze dvou zadaných rozměrů a vrať větší plochu. Rozměr s nulovou stranou má nulovou plochu.",
    "Construct an Obdelnik for each pair of dimensions and return the larger area. A side of zero gives zero area.",
    "int vetsi(int a, int b, int c, int d)", "Obdelnik prvni(a, b);\nObdelnik druhy(c, d);\nint x = prvni.plocha();\nint y = druhy.plocha();\nreturn x > y ? x : y;",
    [(5, 2, 3, 3), (2, 3, 5, 5), (0, 8, 1, 1), (2, 3, 3, 2)],
    before="class Obdelnik { int delka, sirka; public: Obdelnik(int d, int s) : delka(d), sirka(s) {} int plocha() const { return delka * sirka; } };\n\n")

add("constructors", "ctor_order", 7, "Počáteční rozměry", "Initial dimensions",
    "Doplň konstruktor. První vstup je šířka a druhý výška. Vzorec reprezentace je 100 krát šířka plus výška. Nulovou stranu zachovej.",
    "Complete the constructor. The first input is width and the second height. The representation is 100 times width plus height. Keep zero sides.",
    "Rozmer(int s, int v) : sirka(s), vyska(v)", "",
    [(3, 7), (6, 2), (0, 8), (9, 0)], starter="",
    before="class Rozmer {\n    int sirka, vyska;\npublic:\n",
    after="    int kod() const { return sirka * 100 + vyska; }\n};\n\nint koduj(int sirka, int vyska) { return Rozmer(sirka, vyska).kod(); }\n")
CHALLENGES[-1].update(entry="koduj", signature="int koduj(int sirka, int vyska)")
CHALLENGES[-1]["starter_code"] = CHALLENGES[-1]["starter_code"].replace("sirka(s), vyska(v)", "sirka(v), vyska(s)")
add("constructors", "ctor_normalize", 7, "Počáteční stav", "Starting stock",
    "Doplň konstruktor Zasoba. Nastaví počáteční stav z jediného vstupu. Záporný stav nahraď nulou, kladný zachovej.",
    "Complete the Zasoba constructor. Set starting stock from the input. Replace negative stock with zero and preserve positive stock.",
    "Zasoba(int start) : stav(start < 0 ? 0 : start)", "",
    [(5,), (3,), (0,), (-4,)], starter="",
    before="class Zasoba {\n    int stav;\npublic:\n",
    after="    int kolik() const { return stav; }\n};\n\nint mereni(int stav) { Zasoba zasoba(stav); return zasoba.kolik(); }\n")
CHALLENGES[-1].update(entry="mereni", signature="int mereni(int stav)")
CHALLENGES[-1]["starter_code"] = CHALLENGES[-1]["starter_code"].replace("start < 0 ? 0 : start", "start")
add("constructors", "ctor_copy", 7, "Záložní čítač", "Backup counter",
    "Doplň konstruktor kopie. Nový čítač převezme původní hodnotu a přidá jeden bod. Původní objekt se nezmění, ani když začíná na 0.",
    "Complete the copy constructor. The new counter takes the original value and adds one point. The original stays the same even if it starts at 0.",
    "Citac(const Citac& jiny) : stav(jiny.stav + 1)", "",
    [(3,), (8,), (0,), (-1,)], starter="",
    before="class Citac {\n    int stav;\npublic:\n    Citac(int pocet) : stav(pocet) {}\n",
    after="    int cti() const { return stav; }\n};\n\nint porovnej(int stav) { Citac a(stav); Citac b = a; return 100 * a.cti() + b.cti(); }\n")
CHALLENGES[-1].update(entry="porovnej", signature="int porovnej(int stav)")
CHALLENGES[-1]["starter_code"] = CHALLENGES[-1]["starter_code"].replace("jiny.stav + 1", "jiny.stav")

add("encapsulation", "encapsulation", 7, "Hlídaný měšec", "Guarded purse",
    "Doplň veřejnou metodu výběru. Odeber kladnou částku nejvýš do aktuálního zůstatku. Při větší částce nebo záporném požadavku se zůstatek nemění.",
    "Complete the public withdrawal method. Subtract a positive amount no greater than the balance. Excessive or negative requests leave the balance alone.",
    "void vyber(int castka)", "if (castka > 0 && castka <= zustatek) zustatek -= castka;",
    [(12, 3), (4, 9), (6, 6), (0, -4)], starter="zustatek -= castka;",
    before="class Mesec {\n    int zustatek;\npublic:\n    Mesec(int start) : zustatek(start) {}\n",
    after="    int stav() const { return zustatek; }\n};\n\nint zbytek(int zacatek, int castka) { Mesec mesec(zacatek); mesec.vyber(castka); return mesec.stav(); }\n")
CHALLENGES[-1].update(entry="zbytek", signature="int zbytek(int zacatek, int castka)")
add("encapsulation", "encap_limit", 7, "Omezená nádrž", "Limited tank",
    "Doplň nastavení hladiny přes veřejnou metodu. Hladina nesmí klesnout pod nulu ani překročit kapacitu. Při nulové kapacitě zůstane 0.",
    "Complete the public level setter. The level cannot go below zero or above capacity. Zero capacity keeps it at 0.",
    "void nastav(int hladina)", "if (hladina < 0) stav = 0;\nelse if (hladina > objem) stav = objem;\nelse stav = hladina;",
    [(9, 5), (4, 6), (0, 8), (7, -4)], starter="stav = hladina;",
    before="class Nadrz {\n    int objem;\n    int stav = 0;\npublic:\n    Nadrz(int kapacita) : objem(kapacita) {}\n",
    after="    int cti() const { return stav; }\n};\n\nint hladina(int kapacita, int pozadavek) { Nadrz nadrz(kapacita); nadrz.nastav(pozadavek); return nadrz.cti(); }\n")
CHALLENGES[-1].update(entry="hladina", signature="int hladina(int kapacita, int pozadavek)")
add("encapsulation", "encap_key", 7, "Změna kódu", "Changing a code",
    "Doplň metodu změny soukromého kódu. Nový kód přijmi jen při správném starém kódu a nenulové nové hodnotě. Chybný pokus ponechá starý kód.",
    "Complete the method that changes the private code. Accept the new code only if the old code is correct and the new value is nonzero. A failed attempt keeps the old code.",
    "void zmen(int stary, int novy)", "if (stary == kod && novy != 0) kod = novy;",
    [(7, 7, 9), (3, 5, 9), (4, 4, 0), (0, 1, 5)], starter="kod = novy;",
    before="class Klic {\n    int kod;\npublic:\n    Klic(int start) : kod(start) {}\n",
    after="    int cti() const { return kod; }\n};\n\nint zkus(int kod, int stary, int novy) { Klic klic(kod); klic.zmen(stary, novy); return klic.cti(); }\n")
CHALLENGES[-1].update(entry="zkus", signature="int zkus(int kod, int stary, int novy)")

add("inheritance", "inherit_fee", 7, "Příplatek ke zboží", "Item surcharge",
    "Doplň výpočet ceny odvozeného typu. Použij základní cenu předka a přičti zadaný příplatek. Nulový příplatek cenu nemění.",
    "Complete the derived type's price calculation. Use the base price and add the given surcharge. A zero surcharge changes nothing.",
    "int celkem(int priplatek) const", "return cena() + priplatek;",
    [(8, 3), (4, 3), (0, 8), (9, 0)], starter="return priplatek;",
    before="class Zbozi { int hodnota; public: Zbozi(int zaklad) : hodnota(zaklad) {} int cena() const { return hodnota; } };\nclass Balik : public Zbozi {\npublic:\n    Balik(int zaklad) : Zbozi(zaklad) {}\n",
    after="};\n\nint ucet(int zaklad, int priplatek) { Balik balik(zaklad); return balik.celkem(priplatek); }\n")
CHALLENGES[-1].update(entry="ucet", signature="int ucet(int zaklad, int priplatek)")
add("inheritance", "inherit_init", 7, "Rozšířený záznam", "Extended reading",
    "Doplň konstruktor potomka. Předek uchová hodnotu a potomek odchylku. Volající vrátí jejich rozdíl i pro nulovou odchylku.",
    "Complete the derived constructor. The base stores the value and the derived part stores the offset. The caller returns their difference, including a zero offset.",
    "Presne(int hodnota, int posun) : Mereni(hodnota), odchylka(posun)", "",
    [(8, 3), (4, 7), (0, -3), (9, 0)], starter="",
    before="class Mereni { int stav; public: Mereni(int hodnota) : stav(hodnota) {} int cti() const { return stav; } };\nclass Presne : public Mereni {\n    int odchylka;\npublic:\n",
    after="    int opravene() const { return cti() - odchylka; }\n};\n\nint mer(int a, int b) { Presne data(a, b); return data.opravene(); }\n")
CHALLENGES[-1].update(entry="mer", signature="int mer(int a, int b)")
CHALLENGES[-1]["starter_code"] = CHALLENGES[-1]["starter_code"].replace("Mereni(hodnota), odchylka(posun)", "Mereni(posun), odchylka(hodnota)")
add("inheritance", "inherit_base", 7, "Rozšířené doplnění", "Extended refill",
    "Objekt Zaloha vychází ze skladu. Doplň jeho metodu pro příjem, aby přidala dvojnásobek zadané hodnoty do stavu předka. Nula zachová stav.",
    "Zaloha extends a store. Complete its receipt method so it adds twice the given quantity to the base state. Zero preserves the state.",
    "void dopln(int kolik)", "pridej(2 * kolik);", [(12, 5), (7, 1), (9, 0), (0, 0), (0, 3)], starter="pridej(kolik);",
    before="class Sklad { int stav; public: Sklad(int pocet) : stav(pocet) {} void pridej(int kolik) { stav += kolik; } int cti() const { return stav; } };\nclass Zaloha : public Sklad {\npublic:\n    Zaloha(int pocet) : Sklad(pocet) {}\n",
    after="};\n\nint stav(int start, int dodavka) { Zaloha sklad(start); sklad.dopln(dodavka); return sklad.cti(); }\n")
CHALLENGES[-1].update(entry="stav", signature="int stav(int start, int dodavka)")

add("virtual", "virtual_fee", 7, "Přepis výpočtu", "Overriding the fee",
    "Přepiš virtuální cenu pro Rychla. Rychlá dodávka stojí 2 mince za kus a 4 navíc, běžná 2 za kus. Poplatek 4 platí i při 0 kusech.",
    "Override the virtual fee for Rychla. Express costs 2 coins per item plus 4, standard costs 2 per item. The express fee applies even to zero items.",
    "int cena(int kusy) const override", "return 2 * kusy + 4;",
    [(4, True), (7, False), (0, True), (0, False)], starter="return 2 * kusy;",
    before="struct Bezna { virtual int cena(int kusy) const { return 2 * kusy; } };\nstruct Rychla : Bezna {\n",
    after="};\n\nint uctuj(int kusy, bool rychle) { Bezna a; Rychla b; if (rychle) { const Bezna& volba = b; return volba.cena(kusy); } return a.cena(kusy); }\n")
CHALLENGES[-1].update(entry="uctuj", signature="int uctuj(int kusy, bool rychle)")
add("virtual", "virtual_use", 7, "Měření přes rozhraní", "Measuring through the interface",
    "Doplň funkci pro čtení měřidla. Čti virtuální metodou, aby přímé měřidlo vrátilo vstup a posunuté vstup minus 3. Nula má u posunutého výstup -3.",
    "Complete the meter reader. Call the virtual method so a direct meter returns its input and an offset meter returns the input minus 3. An offset reading of zero gives -3.",
    "int precti(const Meridlo& data, int hodnota)", "return data.cti(hodnota);", [(7, True), (3, False), (0, True), (-4, False)],
    starter="return hodnota;",
    before="struct Meridlo { virtual int cti(int hodnota) const { return hodnota; } };\nstruct Posunute : Meridlo { int cti(int hodnota) const override { return hodnota - 3; } };\n\n",
    after="\nint stav(int hodnota, bool posun) { Meridlo a; Posunute b; if (posun) return precti(b, hodnota); return precti(a, hodnota); }\n")
CHALLENGES[-1].update(entry="stav", signature="int stav(int hodnota, bool posun)")
add("virtual", "virtual_destructor", 7, "Úklid po odvozeném objektu", "Derived object cleanup",
    "Doplň rozhraní tak, aby smazání přes základní ukazatel spustilo i úklid potomka. Potomek přičítá 7, základ 2. Běžný objekt přičítá jen 2.",
    "Complete the interface so deletion through a base pointer also runs derived cleanup. The derived type adds 7 and the base adds 2. A plain object adds only 2.",
    "virtual ~Zaklad()", "zapis += 2;", [(4, True), (7, False), (0, True), (0, False)], starter="zapis += 2;",
    before="int zapis = 0;\nstruct Zaklad {\n",
    after="};\nstruct Potomek : Zaklad { ~Potomek() { zapis += 7; } };\n\nint uklid(int start, bool potomek) { zapis = start; Zaklad* p = new Zaklad(); if (potomek) { delete p; zapis = start; p = new Potomek(); } delete p; return zapis; }\n")
CHALLENGES[-1].update(entry="uklid", signature="int uklid(int start, bool potomek)")
CHALLENGES[-1]["starter_code"] = CHALLENGES[-1]["starter_code"].replace("virtual ~Zaklad", "~Zaklad")

add("rule_of_five", "rule_of_five", 7, "Kopie truhly", "Copying a chest",
    "Doplň kopírovací konstruktor Truhla. Každá kopie musí vlastnit samostatnou hodnotu na haldě, i když původní zlato je 0.",
    "Complete Truhla's copy constructor. Each copy must own a separate heap value, even if the original gold is 0.",
    "Truhla(const Truhla& jina) : zlato(new int(*jina.zlato))", "",
    [(5, 2), (9, 3), (0, 0), (0, 6)], starter="",
    before="class Truhla {\n    int* zlato;\npublic:\n    Truhla(int pocet) : zlato(new int(pocet)) {}\n    ~Truhla() { delete zlato; }\n",
    after="    void nastav(int pocet) { *zlato = pocet; }\n    int cti() const { return *zlato; }\n};\n\nint kopie(int a, int b) { Truhla prvni(a); Truhla druha = prvni; druha.nastav(b); return 100 * prvni.cti() + druha.cti(); }\n")
CHALLENGES[-1].update(entry="kopie", signature="int kopie(int a, int b)")
CHALLENGES[-1]["starter_code"] = CHALLENGES[-1]["starter_code"].replace("new int(*jina.zlato)", "jina.zlato")
add("rule_of_five", "rule_move", 7, "Přestěhování záznamu", "Moving a record",
    "Doplň přesouvací konstruktor. Přenes vlastnictví hodnoty a původní objekt nech prázdný. I přenesená hodnota 0 má zůstat dostupná.",
    "Complete the move constructor. Transfer ownership and leave the source empty. A transferred zero remains available.",
    "Zaznam(Zaznam&& jiny) : data(jiny.data)", "jiny.data = nullptr;",
    [(5,), (9,), (0,), (-5,)], starter="",
    before="#include <utility>\n\nclass Zaznam {\n    int* data;\npublic:\n    Zaznam(int hodnota) : data(new int(hodnota)) {}\n    ~Zaznam() { delete data; }\n",
    after="    int cti() const { if (data == nullptr) return -1; return *data; }\n};\n\nint presun(int a) { Zaznam prvni(a); Zaznam druhy(std::move(prvni)); return druhy.cti() - 10 * prvni.cti(); }\n")
CHALLENGES[-1].update(entry="presun", signature="int presun(int a)")
add("rule_of_five", "rule_assign", 7, "Přiřazení záznamu", "Record assignment",
    "Doplň kopírovací přiřazení. Zkopíruj hodnotu do vlastní paměti. Při přiřazení objektu sobě hodnota zůstává stejná.",
    "Complete copy assignment. Copy the value into the object's own memory. Self-assignment keeps the value.",
    "Zaznam& operator=(const Zaznam& jiny)", "*data = *jiny.data;\nreturn *this;",
    [(4, 9, False), (2, 8, True), (0, 0, False), (0, 7, True), (1, 6, False)], starter="return *this;",
    before="class Zaznam {\n    int* data;\npublic:\n    Zaznam(int start) : data(new int(start)) {}\n    ~Zaznam() { delete data; }\n",
    after="    int cti() const { return *data; }\n};\n\nint zapis(int a, int b, bool sam) { Zaznam prvni(a); Zaznam druhy(b); if (sam) prvni = prvni; else prvni = druhy; return prvni.cti(); }\n")
CHALLENGES[-1].update(entry="zapis", signature="int zapis(int a, int b, bool sam)")

add("operator_overloading", "operator", 7, "Sčítání směrů", "Adding directions",
    "Doplň sčítání dvou směrů. Sečti každou souřadnici zvlášť. Pro opačné směry vznikne nulový vektor.",
    "Complete addition of two directions. Add coordinates independently. Opposite directions give a zero vector.",
    "Smer operator+(Smer a, Smer b)", "return Smer{a.x + b.x, a.y + b.y};",
    [(3, 4, 2, 5), (1, 0, 0, 1), (3, -2, -3, 2), (0, 0, 0, 0)],
    starter="return a;", before="struct Smer { int x; int y; };\n\n",
    after="\nint spoj(int x, int y, int dx, int dy) { Smer a{x, y}; Smer b{dx, dy}; Smer c = a + b; return 100 * c.x + c.y; }\n")
CHALLENGES[-1].update(entry="spoj", signature="int spoj(int x, int y, int dx, int dy)")
add("operator_overloading", "operator_equal", 7, "Stejný rozměr", "Equal dimensions",
    "Doplň porovnání dvou rozměrů. Šířka i výška se musejí shodovat. Přehozené nestejné strany nejsou shoda.",
    "Complete equality for two dimensions. Width and height must each match. Flipped unequal sides are not equal.",
    "bool operator==(Rozmer a, Rozmer b)", "return a.sirka == b.sirka && a.vyska == b.vyska;",
    [(3, 1, 3, 1), (5, 4, 6, 4), (3, 1, 1, 3), (0, 0, 0, 0), (3, 1, 3, 2)],
    starter="return a.sirka == b.sirka;", before="struct Rozmer { int sirka; int vyska; };\n\n",
    after="\nbool stejne(int a, int b, int c, int d) { Rozmer x{a, b}; Rozmer y{c, d}; return x == y; }\n")
CHALLENGES[-1].update(entry="stejne", signature="bool stejne(int a, int b, int c, int d)")
add("operator_overloading", "operator_less", 7, "Pořadí zakázek", "Ordering orders",
    "Doplň operátor <. Porovnej nejdřív hodinu, při stejné hodině pořadové číslo. Stejné zakázky nejsou menší jedna než druhá.",
    "Complete operator <. Compare hour first, then sequence number for the same hour. Identical orders are not less than each other.",
    "bool operator<(Zakazka a, Zakazka b)", "if (a.hodina != b.hodina) return a.hodina < b.hodina;\nreturn a.poradi < b.poradi;",
    [(9, 2, 10, 1), (7, 4, 3, 7), (8, 1, 8, 3), (3, 2, 3, 2)],
    starter="return a.hodina < b.hodina;", before="struct Zakazka { int hodina; int poradi; };\n\n",
    after="\nbool predtim(int a, int b, int c, int d) { Zakazka x{a, b}; Zakazka y{c, d}; return x < y; }\n")
CHALLENGES[-1].update(entry="predtim", signature="bool predtim(int a, int b, int c, int d)")


# 8 – generické funkce a kolekce.
add("templates", "template_larger", 8, "Maximum dvou typů", "Maximum for two types",
    "Doplň šablonu pro větší ze dvou hodnot stejného typu. Má fungovat pro celá i desetinná čísla. Pro stejné hodnoty vrať tu hodnotu.",
    "Complete the template that returns the larger of two values of the same type. Support integers and decimals. Equal values return that value.",
    "T horni(T a, T b)", "if (a < b) return b;\nreturn a;", [(1, 4, 2.5, 1.5), (5, 1, 1.25, 3.75), (0, 0, 0.5, 0.5), (-9, -4, -2.5, -1.5)],
    starter="return a;", before="template <typename T>\n",
    after="\ndouble spoj(int a, int b, double x, double y) { return horni(a, b) + horni(x, y); }\n")
CHALLENGES[-1].update(entry="spoj", signature="double spoj(int a, int b, double x, double y)")
add("templates", "template_diff", 8, "Šablona vzdálenosti", "Distance template",
    "Vrať nezápornou vzdálenost mezi dvěma čísly stejného typu. Šablona má zachovat desetiny při desetinných vstupech. Shodné hodnoty mají vzdálenost nula.",
    "Return nonnegative distance between two numbers of the same type. The template must preserve fractions for decimal inputs. Equal values have zero distance.",
    "T vzdalenost(T a, T b)", "if (a < b) return b - a;\nreturn a - b;",
    [(1, 4, 2.5, 1.5), (5, 1, 1.25, 3.75), (0, 0, 0.5, 0.5), (-9, -4, -2.25, -2.5)],
    starter="return a - b;", before="template <typename T>\n",
    after="\ndouble spolu(int a, int b, double x, double y) { return vzdalenost(a, b) + vzdalenost(x, y); }\n")
CHALLENGES[-1].update(entry="spolu", signature="double spolu(int a, int b, double x, double y)")
add("templates", "template_clamp", 8, "Omezení do intervalu", "Clamping to an interval",
    "Doplň šablonu omezeni. Hodnota pod dolní mezí dostane dolní mez, nad horní horní mez. Meze jsou v pořadí a mohou být stejné. Typ zachovej.",
    "Complete omezeni. Values below the lower bound get that bound, values above the upper bound get the upper bound. Bounds are ordered and may be equal. Preserve the type.",
    "T omezeni(T hodnota, T dole, T nahore)", "if (hodnota < dole) return dole;\nif (hodnota > nahore) return nahore;\nreturn hodnota;",
    [(1, 2, 8, 1.25), (9, 2, 8, 5.25), (6, 6, 6, 2.5), (-1, 1, 1, 2.0)], starter="return hodnota;",
    before="template <typename T>\n",
    after="\ndouble over(int cislo, int dole, int nahore, double drobne) { return omezeni(cislo, dole, nahore) + omezeni(drobne, 2.0, 4.5); }\n")
CHALLENGES[-1].update(entry="over", signature="double over(int cislo, int dole, int nahore, double drobne)")

add("lambdas", "lambda_threshold", 8, "Filtr podle meze", "Threshold filter",
    "Z trojice hodnot vrať počet pod zadanou mezí. Předávej do count_if lambdu se zachycenou mezí. Rovné hodnoty nepočítej.",
    "Count how many of the three values are below the given threshold. Pass a lambda capturing the threshold to count_if. Exclude equal values.",
    "int pod(int a, int b, int c, int mez)", "return std::count_if(data.begin(), data.end(), [mez](int x) { return x < mez; });",
    [(2, 4, 7, 5), (2, 4, 7, 4), (5, 5, 5, 5), (-1, -3, 0, 0)],
    before="#include <algorithm>\n#include <vector>\n\n", setup="std::vector<int> data = {a, b, c};\n")
add("lambdas", "lambda_apply", 8, "Přepočet vzorků", "Scaling readings",
    "Použij lambdu, která k měření přidá zadaný posun a pak hodnotu zdvojnásobí. Vrať součet dvou přepočtených měření. Nulový posun se smí použít.",
    "Use a lambda that adds the given offset to a reading and then doubles it. Return the sum of two transformed readings. Zero offset is valid.",
    "int kalibruj(int a, int b, int posun)", "auto uprav = [posun](int x) { return 2 * (x + posun); };\nreturn uprav(a) + uprav(b);",
    [(3, 5, 1), (7, 1, 3), (0, 0, 0), (3, 5, -4), (2, 4, -1)])
add("lambdas", "lambda_sort", 8, "Od nejvzdálenějšího", "Farthest first",
    "Seřaď tři hodnoty lambdou od největší vzdálenosti k nule. Při shodné vzdálenosti má přednost vyšší hodnota. Vrať první hodnotu.",
    "Sort the three values with a lambda by descending distance from zero. Break ties in favour of the higher value. Return the first value.",
    "int nejdal(int a, int b, int c)", "std::sort(data.begin(), data.end(), [](int x, int y) {\n    int ax = x < 0 ? -x : x;\n    int ay = y < 0 ? -y : y;\n    if (ax == ay) return x > y;\n    return ax > ay;\n});\nreturn data.front();",
    [(-8, 2, 3), (1, 9, -3), (-5, 3, 5), (0, 0, 0)], before="#include <algorithm>\n#include <vector>\n\n",
    setup="std::vector<int> data = {a, b, c};\n", starter="return data.front();")

add("containers", "container_set", 8, "Různá měření", "Distinct readings",
    "Vrať počet různých ze tří hodnot pomocí množiny. Nula je běžná hodnota, opakování se počítá jen jednou.",
    "Use a set to count distinct values among the three inputs. Zero is a regular value and duplicates count only once.",
    "int ruzna(int a, int b, int c)", "std::set<int> hodnoty;\nhodnoty.insert(a);\nhodnoty.insert(b);\nhodnoty.insert(c);\nreturn hodnoty.size();",
    [(1, 2, 3), (5, 5, 7), (0, 0, 0), (3, 7, 3)], before="#include <set>\n\n")
add("containers", "container_map", 8, "Četnost kódu", "Code frequency",
    "Ulož počty výskytů tří kódů do mapy. Vrať počet výskytů hledaného kódu. Chybějící kód má četnost 0.",
    "Store the frequencies of three codes in a map. Return the frequency of the requested code. A missing code has frequency 0.",
    "int cetnost(int a, int b, int c, int kod)", "std::map<int, int> cetnosti;\n++cetnosti[a];\n++cetnosti[b];\n++cetnosti[c];\nreturn cetnosti[kod];",
    [(8, 2, 8, 8), (2, 8, 5, 5), (3, 1, 2, 0), (0, 0, 0, 0)], before="#include <map>\n\n")
add("containers", "container_erase", 8, "Odebrané číslo", "Removed ID",
    "Vlož do množiny tři čísla a odeber zadané číslo. Vrať součet zbývajících různých čísel. Opakované zadané číslo nesmí zůstat.",
    "Insert three numbers into a set and remove the requested number. Return the sum of the distinct numbers remaining. No duplicate of the removed number should survive.",
    "int odeber(int a, int b, int c, int cil)", "std::set<int> hodnoty;\nhodnoty.insert(a); hodin();",
    [(2, 4, 7, 4), (3, 3, 5, 1), (0, 0, 0, 0), (3, 7, 3, 3)], before="#include <set>\n\n")
CHALLENGES[-1]["solution"] = "#include <set>\n\n" + function(
    "int odeber(int a, int b, int c, int cil)",
    "std::set<int> hodnoty;\nhodnoty.insert(a);\nhodnoty.insert(b);\nhodnoty.insert(c);\nhodnoty.erase(cil);\nint soucet = 0;\nfor (int cislo : hodnoty) soucet += cislo;\nreturn soucet;")

add("stl_algorithms", "stl_sort", 8, "Prostřední hodnota", "Middle value",
    "Seřaď tři hodnoty pomocí algoritmu standardní knihovny a vrať prostřední. Pokud jsou dvě stejné, prostřední může být stejná.",
    "Sort the three values using a standard library algorithm and return the middle one. The middle may be a duplicate.",
    "int median(int a, int b, int c)", "std::sort(data.begin(), data.end());\nreturn data[1];",
    [(3, 1, 2), (7, 8, 1), (-3, -3, 7), (0, 0, 0), (4, 9, 6)], before="#include <algorithm>\n#include <vector>\n\n",
    setup="std::vector<int> data = {a, b, c};\n", starter="return data[1];")
add("stl_algorithms", "stl_find", 8, "Místo ve frontě", "Queue position",
    "Pomocí algoritmu standardní knihovny vrať první index hledaného kódu ve frontě. Index začíná na 0. Chybějící kód vrací -1.",
    "Use a standard library algorithm to return the first index of the target code in the queue. Indexing starts at 0. A missing code returns -1.",
    "int najdi(int cil, int a, int b, int c)", "auto nalezeny = std::find(data.begin(), data.end(), cil);\nif (nalezeny == data.end()) return -1;\nreturn nalezeny - data.begin();",
    [(3, 1, 3, 4), (4, 1, 3, 4), (0, 1, 3, 4), (7, 7, 2, 7)], before="#include <algorithm>\n#include <vector>\n\n",
    setup="std::vector<int> data = {a, b, c};\n", starter="return -1;")
add("stl_algorithms", "stl_fold", 8, "Společný násobek", "Combined factor",
    "Vrať součin prvních n celých kladných čísel pomocí algoritmu pro slučování hodnot. Pro n od 0 do 8. Prázdný součin je 1.",
    "Use a standard library fold algorithm to return the product of the first n positive integers, for n from 0 to 8. The empty product is 1.",
    "int soucin(int n)", "for (int i = 1; i <= n; ++i) data.push_back(i);\nreturn std::accumulate(data.begin(), data.end(), 1, [](int a, int b) { return a * b; });",
    [(4,), (3,), (0,), (1,)], before="#include <numeric>\n#include <vector>\n\n", setup="std::vector<int> data;\n")

add("optional", "optional_value", 8, "Výsledek měření", "Reading result",
    "Doplň funkci zmer. Z platného měření vrať dostupnou hodnotu včetně nuly. Pro neplatné měření vrať prázdný optional. Volající použije náhradu -7.",
    "Complete zmer. Return an available value for a valid measurement, including zero. Return an empty optional for an invalid reading. The caller falls back to -7.",
    "std::optional<int> zmer(int hodnota, bool platne)", "if (!platne) return {};\nreturn hodnota;",
    [(5, True), (8, False), (0, True), (0, False)], starter="return hodnota;", before="#include <optional>\n\n",
    after="\nint vysledek(int hodnota, bool platne) { return zmer(hodnota, platne).value_or(-7); }\n")
CHALLENGES[-1].update(entry="vysledek", signature="int vysledek(int hodnota, bool platne)")
add("optional", "optional_pos", 8, "První kladná pozice", "First positive position",
    "Doplň hledání první kladné hodnoty ze tří vstupů. Vrať index od nuly jako optional. Nula není kladná. Bez výsledku má volající dostat -1.",
    "Complete the search for the first positive value among three inputs. Return its zero-based index as an optional. Zero is not positive. An absent result gives the caller -1.",
    "std::optional<int> pozice(int a, int b, int c)", "if (a > 0) return 0;\nif (b > 0) return 1;\nif (c > 0) return 2;\nreturn {};",
    [(-2, 0, 9), (0, 8, 7), (3, 0, 0), (0, -4, 0)], starter="return 0;", before="#include <optional>\n\n",
    after="\nint najdi(int a, int b, int c) { return pozice(a, b, c).value_or(-1); }\n")
CHALLENGES[-1].update(entry="najdi", signature="int najdi(int a, int b, int c)")
add("optional", "optional_combine", 8, "Dvě možné hodnoty", "Two possible values",
    "Sečti dvě dostupná měření. Ověř dostupnost obou hodnot v optional. Pokud alespoň jedna chybí, vrať -1. Skutečná nula je platné měření.",
    "Add two available readings. Check both optional values. If either is missing, return -1. A measured zero is valid.",
    "int soucet(int a, int b, bool ma_a, bool ma_b)", "if (!prvni.has_value() || !druhy.has_value()) return -1;\nreturn prvni.value() + druhy.value();",
    [(7, 5, True, True), (3, 4, False, True), (0, 0, True, True), (4, 2, True, False)],
    before="#include <optional>\n\n",
    setup="std::optional<int> prvni;\nstd::optional<int> druhy;\nif (ma_a) prvni = a;\nif (ma_b) druhy = b;\n", starter="return prvni.value_or(0) + druhy.value_or(0);")


# Výjimky jsou v concepts.json vedené jako „jadro“ a potřebuje je boss oblasti 9.
add("exceptions", "except_index", 8, "Chybějící záznam", "Missing record",
    "Přečti hodnotu na indexu z vektoru. Při výjimce kvůli indexu mimo rozsah vrať -1 včetně záporného indexu.",
    "Read the vector at the given index. Catch the out-of-range exception and return -1, including for negative indices.",
    "int cti(int index, int hodnota)", "try { return data.at(index); }\ncatch (const std::out_of_range&) { return -1; }",
    [(1, 7), (0, 0), (-1, 3), (3, 8)], before="#include <stdexcept>\n#include <vector>\n\n",
    setup="std::vector<int> data = {hodnota, 4, 9};\n", starter="return data.at(index);")
add("exceptions", "except_kind", 8, "Různé chyby vstupu", "Different input errors",
    "Zavolej over. Pro zápornou délku zachyť chybu neplatného vstupu a vrať -1, pro délku nad 10 chybu rozsahu a vrať -2. Platnou hodnotu vrať beze změny.",
    "Call over. Catch invalid input for negative lengths and return -1, and an out-of-range error above 10 and return -2. Return valid lengths unchanged.",
    "int popis(int delka)", "try { return over(delka); }\ncatch (const std::invalid_argument&) { return -1; }\ncatch (const std::out_of_range&) { return -2; }",
    [(4,), (0,), (-3,), (11,), (10,)], before="#include <stdexcept>\n\nint over(int delka) { if (delka < 0) throw std::invalid_argument(\"zaporne\"); if (delka > 10) throw std::out_of_range(\"dlouhe\"); return delka; }\n\n",
    starter="return over(delka);")
add("exceptions", "except_division", 8, "Odmítnuté dělení", "Rejected division",
    "Doplň del. Vrať celočíselný podíl, ale pro nulový dělitel vyhoď std::invalid_argument. Volající chybu přeloží na -9. Záporný nenulový dělitel je platný.",
    "Complete del. Return the integer quotient but throw std::invalid_argument for a zero divisor. The caller translates it to -9. A negative nonzero divisor is valid.",
    "int del(int a, int b)", "if (b == 0) throw std::invalid_argument(\"nula\");\nreturn a / b;",
    [(8, 2), (9, -2), (7, 0), (0, 2)], before="#include <stdexcept>\n\n", starter="if (b == 0) return 0;\nreturn a / b;",
    after="\nint zkus(int a, int b) { try { return del(a, b); } catch (const std::invalid_argument&) { return -9; } }\n")
CHALLENGES[-1].update(entry="zkus", signature="int zkus(int a, int b)")

"""Authored Python counterparts for campaign function exercises."""
import json
from pathlib import Path

from python_campaign import supplemental

DATA = Path(__file__).resolve().parents[2] / "game/data"
LESSONS = {
    "r1_q01": ("", "zlataki = 10\nreturn zlataki", "Vrať počet 10 pomocí proměnné.", "Return the count 10 using a variable."),
    "r1_q02": ("kusy, zaKus", "return kusy * zaKus", "Vrať počet kusů krát cenu za kus.", "Return the number of items times the unit price."),
    "r1_q03": ("a, b", "return (a + b) // 2", "Vrať průměr zaokrouhlený dolů. V Pythonu k celočíselnému dělení slouží //.", "Return the average rounded down. Use // for floor division."),
    "r1_q04": ("x", "return x / 2", "Vrať přesnou polovinu. Operátor / dává v Pythonu desetinný výsledek.", "Return the exact half. In Python / produces a floating-point result."),
    "r1_q06": ("hloubka", "return hloubka >= 3", "Vrať True, pokud je hloubka alespoň 3, jinak False.", "Return True when the depth is at least 3 and False otherwise."),
    "r1_q09": ("jablka, hrusky", "trzba = jablka * 3 + hrusky * 4\nreturn trzba % 3", "Jablko stojí 3 a hruška 4. Vrať zbytek po rozdělení tržby mezi tři osoby.", "Apples cost 3 and pears 4. Return the remainder after dividing the takings among three people."),
    "r1_road_lanterns": ("lucerny, naLucernu", "return lucerny * naLucernu", "Vrať celkovou spotřebu oleje ze spotřeby jedné lucerny a jejich počtu.", "Return total oil use from the number of lanterns and oil per lantern."),
    "r1_shrine_ward": ("sila, minimum", "return sila >= minimum", "Vrať, zda síla dosáhne požadovaného minima.", "Return whether power meets the required minimum."),
    "r1_e3": ("a, b", "return (a + b) / 2", "Vrať přesný aritmetický průměr dvou čísel.", "Return the exact arithmetic mean of the two numbers."),
    "r1_e4": ("kusy", "return kusy % 4 + 1", "Ke zbytku po rozdělení kusů do čtveřic přičti 1.", "Add 1 to the remainder after dividing the pieces into groups of four."),
    "r1_e5": ("kusy, cena", "return kusy * cena + 2", "K součinu ceny a počtu kusů přičti poplatek 2.", "Add a fee of 2 to the unit price times the quantity."),
    "r1_v1": ("", "strazni = 4\nstrazni += 2\nreturn strazni", "Hlídka měla čtyři strážné a přišli další dva. Vrať konečný počet.", "The patrol had four guards and two more joined. Return the final count."),
    "r1_v2": ("", "vojaci = 0\nvojaci += 3\nreturn vojaci", "Začni s nulou, přičti tři vojáky a vrať počet.", "Start at zero, add three soldiers, and return the count."),
    "r2_q02": ("vlci", "if vlci >= 3:\n    return 2\nreturn 1", "Při alespoň třech vlcích zvol brod (2), jinak stezku (1).", "Choose the ford (2) for at least three wolves, otherwise the path (1)."),
    "r2_q03": ("polena", "if polena == 0:\n    return 0\nelif polena <= 10:\n    return 1\nelif polena <= 25:\n    return 2\nreturn 3", "Vrať kategorii nákladu: prázdný 0, do 10 je 1, do 25 je 2, jinak 3.", "Return the load category: empty 0, up to 10 is 1, up to 25 is 2, otherwise 3."),
    "r2_q04": ("vyska, chraneny", "return vyska > 8 and not chraneny", "Kácej, jen když je strom vyšší než 8 a není chráněný.", "Cut down only trees taller than 8 that are not protected."),
    "r2_q06": ("den", "dny = {1: 5, 2: 8, 3: 12}\nreturn dny.get(den, 1)", "Najdi účinek ve slovníku. Dny 1, 2 a 3 mají hodnoty 5, 8 a 12, ostatní mají 1.", "Look up the effect. Days 1, 2 and 3 give 5, 8 and 12; other days give 1."),
    "r2_q07": ("heslo, znak", "return heslo == 42 and znak", "Pusť pouze toho, kdo zná heslo 42 a má znak.", "Allow only someone with password 42 and the badge."),
    "r2_q09": ("voda, naklad, kun", "return (voda <= 3 and naklad <= 20) or (kun and voda <= 5)", "Přechod je možný při vodě nejvýš 3 a nákladu do 20, nebo s koněm při vodě nejvýš 5.", "Cross with water up to 3 and load up to 20, or with a horse and water up to 5."),
    "r2_q10": ("vitr, dest", "return not (vitr or dest)", "Vrať True, pokud nefouká ani neprší.", "Return True if there is neither wind nor rain."),
    "r3_grand_ritual": ("kruhy, runy_v_kruhu", "pocet = 0\nfor kruh in range(kruhy):\n    for runa in range(runy_v_kruhu + kruh):\n        pocet += 1\nreturn pocet", "Spočítej runy ve všech kruzích. Každý další má o jednu runu více.", "Count the runes in all circles. Each successive circle has one additional rune."),
    "r3_q02": ("n", "soucet = 0\nfor i in range(1, n + 1):\n    soucet += i\nreturn soucet", "Sečti kameny očíslované od 1 do n včetně.", "Add the stones numbered from 1 through n."),
    "r3_q03": ("delka", "pocet = 0\nfor metr in range(delka + 1):\n    pocet += 1\nreturn pocet", "Spočítej sloupy po metrech včetně začátku a konce.", "Count one pillar per meter including both endpoints."),
    "r3_q04": ("vyska", "kroky = 0\nwhile vyska > 0:\n    vyska -= 3\n    kroky += 1\nreturn kroky", "Počítej kroky, každý sníží výšku o tři. Zastav se v údolí.", "Count steps, each lowering the height by three. Stop in the valley."),
    "r3_q05": ("ovce", "zimy = 0\nwhile ovce < 100:\n    ovce *= 2\n    zimy += 1\nreturn zimy", "Spočítej zimy potřebné k dosažení alespoň 100 ovcí. Za každou zimu se stádo zdvojnásobí.", "Count winters until there are at least 100 sheep. The flock doubles each winter."),
    "r3_q07": ("prkna", "dobrych = 0\nfor i in range(1, prkna + 1):\n    if i % 3 == 0:\n        continue\n    dobrych += 1\nreturn dobrych", "Spočítej zdravá prkna. Každé třetí prkno přeskoč.", "Count the sound planks. Skip every third plank."),
    "r3_q09": ("n", "kameny = 0\nfor rada in range(1, n + 1):\n    for kamen in range(rada):\n        kameny += 1\nreturn kameny", "Spočítej kameny v n řadách. V každé řadě je tolik kamenů, kolik je její číslo.", "Count stones in n rows. Each row has as many stones as its row number."),
    "r3_q10": ("radky, sloupce", "pocet = 0\nfor r in range(radky):\n    for s in range(sloupce):\n        pocet += 1\nreturn pocet", "Projdi obdélníkovou mapu vnořenými cykly a spočítej všechna políčka.", "Visit every cell of a rectangular map with nested loops and count them."),
    "r4_q02": ("a, b, c", "return vetsi(vetsi(a, b), c)\n\ndef vetsi(a, b):\n    if a > b:\n        return a\n    return b", "Pomocnou funkcí vyber větší ze dvou hodnot. Použij ji k nalezení největší ze tří.", "Write a helper selecting the larger of two values. Use it to find the largest of three."),
    "r4_q09": ("n", "if n <= 1:\n    return 1\nreturn n * faktorial(n - 1)", "Vypočti faktoriál rekurzí. Pro n nejvýš 1 vrať 1.", "Calculate the factorial recursively. Return 1 when n is at most 1."),
    "r4_q10": ("n", "if n <= 0:\n    return 0\nreturn n + soucet(n - 1)", "Spočítej součet 1 až n rekurzí. Pro n nejvýš 0 vrať 0.", "Recursively sum 1 through n. Return 0 when n is at most 0."),
    "r4_q11": ("n", "if n == 0:\n    return 0\nreturn 2 * hanoj(n - 1) + 1", "Použij vztah hanoj(n) = 2 × hanoj(n − 1) + 1 a základ hanoj(0) = 0.", "Use hanoj(n) = 2 × hanoj(n − 1) + 1 with base case hanoj(0) = 0."),
    "r5_q02": ("ryby", "soucet = 0\nfor hmotnost in ryby:\n    soucet += hmotnost\nreturn soucet", "Projdi seznam ryb a sečti jejich váhy.", "Visit the fish in the list and sum their weights."),
    "r5_q03": ("ryby", "nejvetsi = ryby[0]\nfor ryba in ryby:\n    if ryba > nejvetsi:\n        nejvetsi = ryba\nreturn nejvetsi", "Najdi nejvyšší váhu v neprázdném seznamu.", "Find the largest weight in a nonempty list."),
    "r5_q04": ("vahy", "celkem = 0\nfor i in range(len(vahy)):\n    celkem += vahy[i]\nreturn celkem", "Sečti váhy pytlů pomocí indexů seznamu.", "Sum the bag weights using list indices."),
    "r5_q05": ("jmena, pismeno", "pocet = 0\nfor jmeno in jmena:\n    if jmeno and jmeno[0] == pismeno:\n        pocet += 1\nreturn pocet", "Spočítej názvy začínající zadaným písmenem. Přeskoč prázdné.", "Count names starting with the given letter. Skip empty names."),
    "r5_q07": ("s", "vysledek = ''\nfor i in range(len(s) - 1, -1, -1):\n    vysledek += s[i]\nreturn vysledek", "Vrať text pozpátku. Zkus range se záporným krokem.", "Return the text backwards. Try range with a negative step."),
    "r5_q08": ("s", "for i in range(len(s)):\n    if s[i] != s[-1 - i]:\n        return False\nreturn True", "Zjisti, zda se text čte stejně zepředu i zezadu.", "Determine whether the text reads the same forward and backward."),
    "r5_q10": ("mapa", "voda = 0\nfor radek in mapa:\n    for znak in radek:\n        if znak == '~':\n            voda += 1\nreturn voda", "Spočítej vodní políčka označená ~ v každém řádku mapy.", "Count water cells marked ~ in every row of the map."),
    "r5_q11": ("bedny", "celkem = 0\nfor hmotnost in bedny:\n    if hmotnost < 0:\n        continue\n    celkem += hmotnost\nreturn celkem", "Sečti váhy beden a přeskoč neplatné záporné hodnoty.", "Sum the crate weights and skip invalid negative values."),
    "r6_q02": ("a, b", "return b * 10 + a", "Vyměň pořadí dvou hodnot. Vrať druhou krát deset plus první.", "Reverse the order of the values. Return the second times ten plus the first."),
    "r6_q04": ("k", "if k <= 0:\n    plamen = None\nelse:\n    plamen = k\nif plamen is None:\n    return 0\nreturn plamen * 2", "Nehořící plamen představ None. Hořící plamen má výsledek dvojnásobný.", "Represent a non-burning flame with None. Double the value of a burning flame."),
    "r6_q08": ("n", "ctverce = []\nfor i in range(n):\n    ctverce.append(i * i)\nsoucet = 0\nfor cislo in ctverce:\n    soucet += cislo\nreturn soucet", "Vytvoř seznam čtverců čísel od 0 do n−1 a sečti je.", "Build a list of the squares from 0 to n−1 and sum it."),
    "r7_q03": ("sila", "panos = {'sila': sila}\nreturn panos['sila'] + 1", "Ulož sílu panoše do slovníku a vrať ji zvýšenou o jedna.", "Store the squire's strength in a dictionary and return that value plus one."),
    "r7_q11": ("barva", "prapor = {'barva': barva}\nreturn prapor['barva'] * 2", "Zapiš barvu do slovníku a sečti barvu dvou stejných praporů.", "Record the color in a dictionary and add the colors of the two matching banners."),
    "r8_q02": ("a, b, c", "return 10 * nejvetsi([a, b, c]) + len(nejvetsi(['a', 'bb', 'ccc']))\n\ndef nejvetsi(v):\n    nej = v[0]\n    for hodnota in v:\n        if hodnota > nej:\n            nej = hodnota\n    return nej", "Najdi největší prvek pro čísla i text. Vrať desetinásobek maxima z a, b, c plus délku abecedně posledního z textů a, bb a ccc.", "Find a maximum for both numbers and text. Return ten times the maximum of a, b, c plus the length of the alphabetically last of a, bb and ccc."),
    "r8_q09": ("vize", "unikatni = []\nfor vize_id in vize:\n    if vize_id not in unikatni:\n        unikatni.append(vize_id)\nreturn len(unikatni)", "Vrať počet různých vizí. Každé číslo počítej jen jednou.", "Return the number of distinct visions. Count each number only once."),
    "r8_q11": ("runy", "soucet = 0\nfor runa in runy:\n    soucet += runa * runa\nreturn soucet", "Sečti druhé mocniny všech run.", "Sum the squares of all runes."),
    "r9_q04": ("mapa, i", "if 0 <= i < len(mapa):\n    return mapa[i]\nreturn -1", "Před přístupem k políčku ověř rozsah indexu. Mimo mapu vrať −1.", "Check the index before reading the tile. Return −1 outside the map."),
    "r9_q05": ("kameny", "soucet = 0\nfor kamen in kameny:\n    soucet += kamen\nreturn soucet", "Sečti hodnoty všech kamenů u brány.", "Sum the values of all stones by the gate."),
    "r9_q09": ("pocet", "kroky = 0\nfor i in range(1, pocet + 1):\n    kroky += i\nreturn kroky", "Sečti kroky od 1 do zadaného počtu včetně.", "Sum steps from 1 through the given count."),
}

def chapter_trial(entry, args, body, cs, en, cases, prerequisite=""):
    return {
        "type": "write_function", "code_language": "python", "entry": entry, "constraints": {},
        "prerequisites": [prerequisite] if prerequisite else [],
        "signature": f"def {entry}({args}):", "starter_code": function(entry, args, "pass"),
        "solution": function(entry, args, body), "own_story": {"cs": cs, "en": en},
        "tests": [{"args": arguments, "expect": result, "visible": i < 2}
                  for i, (arguments, result) in enumerate(cases)],
    }


def python_chapters():
    v = chapter_trial
    return {
        "r10_kovarna": v("zapali", "palivo", "return palivo > 0",
            "Vrať True, pokud je v kovárně kladné množství paliva.", "Return True when the forge has positive fuel.",
            [([3], True), ([0], False), ([-1], False)]),
        "r10_q01": v("precti", "text", "return int(text)",
            "Převeď číselný štítek z textu na celé číslo pomocí int().", "Convert the numeric label from text to an integer with int().",
            [(["3"], 3), (["-7"], -7), (["0009"], 9)], "r10_kovarna"),
        "r10_boss": v("objednavka", "kusy, cena, poplatek", "if kusy <= 0:\n    return 0\nreturn kusy * cena + poplatek",
            "Spočítej cenu objednávky včetně pevného poplatku. Prázdná objednávka stojí 0.", "Return total order cost with a flat fee. An empty order costs zero.",
            [([3, 10, 5], 35), ([0, 10, 5], 0), ([8, 4, 1], 33)], "r10_q01"),
        "r11_q01": v("oznac", "jmeno", "return 'runy:' + jmeno",
            "Připoj ke jménu předponu runy: bez mezery.", "Prefix the name with runy: and no space.",
            [(["led"], "runy:led"), ([""], "runy:"), (["ohen"], "runy:ohen")]),
        "r11_boss": v("obsah", "tituly, hledany", "for i in range(len(tituly)):\n    if tituly[i] == hledany:\n        return i\nreturn -1",
            "Najdi index prvního výskytu hledaného názvu v seznamu. Chybějící název označ −1.", "Find the index of the first matching title, or −1 if it is missing.",
            [([["a", "b"], "b"], 1), ([["x", "x"], "x"], 0), ([[], "a"], -1)], "r11_q01"),
        "r12_q01": v("zasoba", "baliky", "total = 0\nfor balik in baliky:\n    total += balik\nreturn total",
            "Sečti počet surovin ve všech balících.", "Sum the amount of supplies in all packages.",
            [([[1, 4, 8]], 13), ([[]], 0), ([[12]], 12)]),
        "r12_boss": v("sklad", "objednavky, limit", "total = 0\nfor obj in objednavky:\n    if obj > 0 and total + obj <= limit:\n        total += obj\nreturn total",
            "Procházej objednávky v pořadí. Přijmi kladnou objednávku jen tehdy, když se vejde do zbývající kapacity.", "Process orders in order, accepting a positive order only if it fits the remaining capacity.",
            [([[2, 8, 3], 7], 5), ([[4, 1], 4], 4), ([[-2, 5, 2, 1], 6], 6)], "r12_q01"),
        "r13_q01": v("bezpecna_runa", "hodnoty, i", "if 0 <= i < len(hodnoty):\n    return hodnoty[i]\nreturn 0",
            "Načti runu podle nezáporného indexu. Mimo seznam vrať 0.", "Read the rune at a nonnegative index, or return 0 outside the list.",
            [([[7, 9], 1], 9), ([[4], -1], 0), ([[], 4], 0)]),
        "r13_boss": v("vzor", "hodnoty", "original = []\nfor hodnota in hodnoty:\n    if hodnota not in original:\n        original.append(hodnota)\nreturn original",
            "Vrať nový seznam bez duplicit. Zachovej pořadí prvního výskytu.", "Return a new list with duplicates removed, retaining first-occurrence order.",
            [([[2, 1, 2]], [2, 1]), ([[]], []), ([[7, 3, 7, 3, 2]], [7, 3, 2])], "r13_q01"),
        "r14_q01": v("pocet", "druhy, druh", "soucet = 0\nfor polozka in druhy:\n    if polozka == druh:\n        soucet += 1\nreturn soucet",
            "Spočítej výskyty požadovaného druhu v seznamu.", "Count occurrences of the requested type in the list.",
            [([["a", "b", "a"], "a"], 2), ([[], "a"], 0), ([["a", "b"], "c"], 0)]),
        "r14_boss": v("vyber", "hodnoty, prahy", "splneno = 0\nfor prah in prahy:\n    for hodnota in hodnoty:\n        if hodnota >= prah:\n            splneno += 1\n            break\nreturn splneno",
            "Za každý práh započítej bod, pokud ho alespoň jedna hodnota dosahuje. Prahy se hodnotí nezávisle.", "Score one point for each threshold reached by at least one value. Evaluate thresholds independently.",
            [([[1, 3], [2, 5, 3]], 2), ([[], [0, 1]], 0), ([[-1], [-2, 2]], 1)], "r14_q01"),
        "r15_q01": v("v_mezich", "x, minimum, maximum", "return minimum <= x <= maximum",
            "Vrať, zda je x v uzavřeném rozsahu.", "Return whether x belongs in the inclusive range.",
            [([2, 2, 4], True), ([5, 2, 4], False), ([-1, -3, -1], True)]),
        "r15_boss": v("kontrola", "vstupy, minimum, maximum", "chyby = []\nfor i in range(len(vstupy)):\n    if not minimum <= vstupy[i] <= maximum:\n        chyby.append(i)\nreturn chyby",
            "Jako výsledek kontroly vrať seznam indexů všech neplatných měření.", "Return a list of the indices of all out-of-range readings.",
            [([[2, 5, 8], 3, 6], [0, 2]), ([[], 0, 1], []), ([[1, 3, 2], 1, 3], [])], "r15_q01"),
        "r16_q01": v("etiketa", "udaje, klic", "return udaje.get(klic, 'nezname')",
            "Načti štítek ze slovníku. Když klíč chybí, vrať text nezname.", "Look up a label in a dictionary. Return the string nezname when the key is absent.",
            [([{"runa": "led"}, "runa"], "led"), ([{}, "runa"], "nezname"), ([{"a": "x", "b": "y"}, "b"], "y")]),
        "r16_boss": v("vedeni", "kandidati, minimum", "nej = ''\nskore = minimum\nfor kandidat in kandidati:\n    body = kandidat['body']\n    if body >= minimum and (not nej or body > skore):\n        nej = kandidat['jmeno']\n        skore = body\nreturn nej",
            "Vrať jméno kandidáta s nejvyšším skóre nejméně minimum. Při shodě rozhodne první. Pokud nikdo nevyhoví, vrať prázdný text.", "Return the name of the highest-scoring candidate meeting minimum. Keep the first on a tie, or return an empty string if none qualify.",
            [([[{"jmeno": "Ada", "body": 6}, {"jmeno": "Lexa", "body": 6}], 5], "Ada"), ([[], 4], ""), ([[{"jmeno": "x", "body": 2}], 5], "")], "r16_q01"),
        "r17_q01": v("zkratka", "schvaleni", "for hlas in schvaleni:\n    if not hlas:\n        return False\nreturn len(schvaleni) > 0",
            "Rada schválí návrh, jen pokud všichni hlasují pro a někdo hlasoval.", "Approve only if at least one person votes and every vote is in favor.",
            [([[True, True]], True), ([[True, False]], False), ([[]], False)]),
        "r17_boss": v("zapis", "navrhy, minimum", "prijate = []\nfor navrh in navrhy:\n    pro = 0\n    for hlas in navrh['hlasy']:\n        if hlas:\n            pro += 1\n    if pro >= minimum:\n        prijate.append(navrh['nazev'])\nreturn prijate",
            "Vrať názvy návrhů s dostatečným počtem hlasů pro. Zachovej pořadí projednání.", "Return the names of proposals with enough yes votes, in their original order.",
            [([[{"nazev": "most", "hlasy": [True, False]}, {"nazev": "les", "hlasy": [True, True]}], 2], ["les"]),
             ([[], 1], []), ([[{"nazev": "brana", "hlasy": [True, False, True]}], 2], ["brana"])], "r17_q01"),
    }

def function(entry, args, body):
    primary, divider, helper = body.partition("\n\ndef ")
    return (f"def {entry}({args}):\n" + "".join(f"    {line}\n" for line in primary.splitlines())
            + (divider + helper + "\n" if divider else ""))

def main():
    variants = {}
    for qid, (args, body, cs, en) in LESSONS.items():
        original = json.loads((DATA / "quests" / (qid + ".json")).read_text(encoding="utf-8"))
        entry = original["entry"]
        variants[qid] = {
            "type": "write_function", "code_language": "python", "constraints": {},
            "signature": f"def {entry}({args}):",
            "starter_code": function(entry, args, "pass"),
            "solution": function(entry, args, body),
            "own_story": {"cs": cs, "en": en},
        }
    variants.update(python_chapters())
    variants["r1_q08"] = chapter_trial("cvicne", "damage", "return 0",
        "Zneškodni cvičný zásah. Funkce má vrátit výsledné poškození 0 pro každou vstupní hodnotu.",
        "Neutralize the training hit. Return zero damage for every input.",
        [([10], 0), ([12], 0), ([80], 0)], "r1_q07")
    for qid, entry, body, choice in [
        ("r1_q05", "ukaz", "a = 7\na = a % 3\nprint(a)", "1"),
        ("r1_e2", "hadej", "a = 7 // 2\nprint(a)", "3"),
        ("r1_c1", "cedulka", "pocet = 3\npismeno = 'B'\nprint(pismeno)\nprint(pocet * 2)", "B\n6"),
    ]:
        variants[qid] = {"type": "predict_output", "code_language": "python", "entry": entry, "code": function(entry, "", body),
                         "solution": choice, "own_story": {"cs": "Předpověz, co funkce vypíše.", "en": "Predict what the function prints."}}
    demo = function("ukazka", "", "print(7 // 2)\nprint(7 / 2)\nprint(7 % 2)")
    variants["r1_e1"] = {"type": "demo", "code_language": "python", "starter_code": demo, "solution": demo, "constraints": {},
                        "own_story": {"cs": "Porovnej výsledek //, / a % v Pythonu.", "en": "Compare the results of //, / and % in Python."}}
    defs = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in (DATA / "quests").glob("*.json")}
    variants.update(supplemental(defs, function, chapter_trial))
    for qid, titles in {
        "r10_kovarna": ("Kovárna Pythonu", "Python Forge"),
        "r10_main": ("Brána Programů","Program Gate"),
        "r11_main": ("Město Funkčních Cechů","City of Function Guilds"),
        "r12_main": ("Sklady Algoritmů","Algorithm Warehouses"),
        "r16_main": ("Akademie Pythonu","Python Academy"),
    }.items():
        variants.setdefault(qid, {})["own_title"] = dict(zip(("cs","en"), titles))
    for qid, variant in variants.items():
        if variant.get("code_language") and variant.get("type", defs[qid]["type"]) in {"demo", "predict_output"}:
            variant["tests"] = []
    (DATA / "python_quests.json").write_text(json.dumps(variants, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

if __name__ == "__main__":
    main()

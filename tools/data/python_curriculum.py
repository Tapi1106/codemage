"""Shared Python lessons for the codex, knowledge tree, and review board."""
import json
from python_quests import DATA, function

# One primary topic per world region, plus foundational topics in the early maps.
TOPICS = [
    (1,"variables","Proměnné a výrazy","Variables and expressions",
     "Přiřazením = pojmenuješ hodnotu. Def zavede funkci a return vrátí její výsledek.",
     "Assignment gives a value a name. Define a function with def and send its result back with return.",
     "hodnota = {v}\nreturn hodnota + 2","n","return n + 2","Přičti k n dvě.","Add two to n.",5,["7","5","3"]),
    (1,"integer_division","Dělení a zbytek","Division and remainder",
     "Dělení / vrací desetinný výsledek. Operátor // zaokrouhluje dolů a % vrací zbytek.",
     "Division with / returns a float. // rounds down, and % returns a remainder.",
     "return {v} // 2","n","return n // 2","Rozděl n na dvě stejné celé hromádky a vrať velikost jedné.","Divide n into two equal whole piles and return one pile's size.",5,["2","2.5","3"]),
    (1,"modulo","Zbytek po dělení","Remainders",
     "Operátor % vrací zbytek. Sudé číslo má zbytek po dělení dvěma rovný nule.",
     "The % operator returns the remainder. An even number has remainder zero when divided by two.",
     "return {v} % 3","n","return n % 3","Rozděl n po třech a vrať počet zbylých kusů.","Group n into threes and return the leftover count.",7,["1","2","3"]),
    (2,"conditions","Podmínky a pravdivost","Conditions and truthiness",
     "Tělo if je odsazené. Pokud podmínka neplatí, lze přidat elif nebo else. Prázdný seznam a nula jsou nepravdivé.",
     "Indent the if body. Add elif or else for other cases. An empty list and zero are falsey.",
     "if {v} >= 3:\n    return 1\nreturn 0","n","if n >= 3:\n    return 1\nreturn 0","Vrať 1 od tří včetně, jinak 0.","Return 1 from three upward, and 0 otherwise.",3,["1","0","3"]),
    (2,"short_circuit","Krátké vyhodnocení","Short circuit",
     "U and se druhá část vyhodnotí až při pravdivé první části. Můžeš tím ochránit třeba dělení nulou.",
     "With and, the right side is evaluated only if the left side is truthy. This can guard division by zero.",
     "return {v} > 0 and 12 // {v} > 2","n","return n > 0 and 12 // n > 2","Ověř, že n je kladné a 12 // n je větší než 2.","Check that n is positive and 12 // n is greater than 2.",0,["False","True","ZeroDivisionError"]),
    (3,"loops","Cykly a rozsahy","Loops and ranges",
     "For prochází hodnoty. Range(n) začíná nulou a n už neobsahuje. While kontroluje podmínku před každým průchodem.",
     "For visits values. range(n) starts at zero and excludes n. While checks its condition before each iteration.",
     "s = 0\nfor i in range({v}):\n    s += i\nreturn s","n","s = 0\nfor i in range(n):\n    s += i\nreturn s","Sečti čísla z range(n).","Sum the numbers in range(n).",4,["6","10","4"]),
    (4,"functions","Funkce a návrat hodnoty","Functions and return values",
     "Každé volání má vlastní parametry a místní proměnné. Volající může použít hodnotu za return v dalším výpočtu.",
     "Every call has its own parameters and local variables. The caller can use the returned value in another calculation.",
     "return dvojnasobek({v})\n\ndef dvojnasobek(x):\n    return x * 2","n","return dvojnasobek(n)\n\ndef dvojnasobek(x):\n    return x * 2","Zavolej pomocnou funkci, která hodnotu zdvojnásobí.","Call a helper that doubles the value.",4,["8","4","2"]),
    (4,"recursion","Rekurze","Recursion",
     "Funkce může volat sama sebe. Každé volání se musí blížit základnímu případu, který už dál nevolá.",
     "A function can call itself. Every call must approach a base case that makes no further call.",
     "return soucet({v})\n\ndef soucet(n):\n    if n <= 0:\n        return 0\n    return n + soucet(n - 1)","n","if n <= 0:\n    return 0\nreturn cviceni(n - 1) + n","Sečti čísla od 1 do n rekurzí.","Sum 1 through n recursively.",3,["6","3","0"]),
    (5,"arrays","Seznamy a indexy","Lists and indices",
     "První prvek seznamu má index 0, poslední lze číst indexem −1. Append přidá hodnotu na konec.",
     "The first list item has index 0 and the last can be read with index −1. Append adds a value at the end.",
     "barvy = [1, 2]\nbarvy.append({v})\nreturn barvy[-1]","n","hodnoty = [1, 2]\nhodnoty.append(n)\nreturn hodnoty[-1]","Přidej n na konec seznamu a vrať poslední číslo.","Append n to the list and return the last number.",7,["7","1","2"]),
    (5,"string","Řetězce","Strings",
     "Řetězec je posloupnost znaků. Operátor + spojí dva řetězce. Číslo nejdřív převeď pomocí str().",
     "A string is a sequence of characters. + joins two strings. Convert a number to text first with str().",
     "return 'runa-' + str({v})","n","return 'runa-' + str(n)","Vytvoř text s předponou runa- a číslem n.","Build text using the prefix runa- and the number n.",5,["runa-5","5","runa-"]),
    (6,"py_aliases","Sdílené seznamy a None","Shared lists and None",
     "Přiřazení seznamu vytváří druhé jméno pro tentýž seznam. Nový seznam vytvoříš zvlášť. None značí chybějící hodnotu.",
     "Assigning a list creates another name for the same list. Construct a new list for independent data. None represents absence.",
     "prvni = [1]\ndruhy = prvni\ndruhy[0] = {v}\nreturn prvni[0]","n","a = [0]\nb = a\nb[0] = n\nreturn a[0]","Přes druhé jméno nastav první prvek na n a vrať ho z původního seznamu.","Set the first item to n through an alias and return it through the original name.",8,["8","1","None"]),
    (7,"py_records","Slovníky jako záznamy","Dictionaries as records",
     "Slovník pojmenovává hodnoty klíči. Přístup d[k] očekává existující klíč. D.get(k, výchozí) má záložní hodnotu.",
     "Dictionary keys name values. d[k] expects an existing key. d.get(k, default) provides a fallback.",
     "stit = {'odolnost': {v}}\nreturn stit.get('odolnost', 0)","n","stit = {'odolnost': n}\nreturn stit.get('odolnost', 0)","Vytvoř slovník odolnost → n a vrať hodnotu z klíče odolnost.","Build a dictionary mapping odolnost to n and return its value.",9,["9","0","None"]),
    (7,"familiar","Stav pomocníka","Familiar state",
     "Použij world.summon() v cast. Hra pak volá update(owl, world, state). Slovník state patří jedné sově a přežije mezi jednotlivými voláními.",
     "Call world.summon() in cast. The game calls update(owl, world, state). A state dictionary belongs to one owl and persists between calls.",
     "state = {}\nfor i in range({v}):\n    state['volani'] = state.get('volani', 0) + 1\nreturn state.get('volani', 0)","n","state = {}\nfor i in range(n):\n    state['volani'] = state.get('volani', 0) + 1\nreturn state.get('volani', 0)",
     "Ulož počet volání do slovníku a vrať ho.","Track the call count in a dictionary and return it.",3,["3","2","0"]),
    (8,"py_sorting","Řazení a četnosti","Sorting and frequencies",
     "Sorted vytvoří seřazený seznam. Slovník použij k počítání četností, například d[k] = d.get(k, 0) + 1.",
     "sorted returns a sorted list. Count frequencies in a dictionary with d[k] = d.get(k, 0) + 1.",
     "return sorted([9, {v}, 1])[1]","n","return sorted([9, n, 1])[1]","Seřaď 9, n, 1 a vrať prostřední hodnotu.","Sort 9, n, and 1, then return the middle value.",4,["4","9","1"]),
    (9,"exceptions","Výjimky","Exceptions",
     "Try zkouší kód, except zachytí pojmenovanou výjimku a finally provede úklid.",
     "try runs code, except catches a named exception, and finally performs cleanup.",
     "try:\n    return 12 // {v}\nexcept ZeroDivisionError:\n    return 0","n","try:\n    return 12 // n\nexcept ZeroDivisionError:\n    return 0","Vrať 12 // n, při ZeroDivisionError vrať 0.","Return 12 // n, or 0 on ZeroDivisionError.",0,["0","12","ZeroDivisionError"]),
    (10,"py_input","Vstup, výstup a převod","Input, output and conversion",
     "Input vrací text bez konce řádku, int ho převádí na číslo a print vypíše hodnotu.",
     "input returns text without the line ending, int converts it to a number, and print displays a value.",
     "print(int(str({v})) + 1)","n","return int(str(n)) + 1","Převeď n na text a zpět na číslo, pak přičti 1.","Convert n to text and back to a number, then add 1.",6,["7","61","6"]),
    (11,"py_helpers","Pomocné funkce a rozhraní","Helpers and interfaces",
     "Rozděl program na menší funkce. Jejich jméno, parametry a návratová hodnota tvoří rozhraní.",
     "Split a program into small functions. Their names, parameters, and return values define an interface.",
     "return poplatek({v})\n\ndef poplatek(cena):\n    return cena // 10","n","return poplatek(n)\n\ndef poplatek(cena):\n    return cena // 10","Vypočti desetinový poplatek pomocnou funkcí.","Compute a one-tenth fee with a helper function.",39,["3","4","39"]),
    (12,"py_algorithms","Vyhledávání a součty","Search and sums",
     "Rozmysli si, co lze spočítat jednou předem. Prefixové součty umožní rychle sečíst úsek.",
     "Look for work you can do once up front. Prefix sums let you add a segment quickly.",
     "prefix = [0, 3, 5, 5 + {v}]\nreturn prefix[3] - prefix[1]","n","prefix = [0, 3, 5, 5 + n]\nreturn prefix[3] - prefix[1]","Odečti od třetího prefixu první a vrať součet úseku.","Subtract the first prefix from the third to sum the segment.",7,["9","12","7"]),
    (13,"py_mutability","Změny kolekcí","Collection mutation",
     "Změna položky upraví původní seznam. Při stavbě samostatného výsledku vytvoř nový seznam a plň ho.",
     "Updating an item mutates its list. To build an independent result, create a fresh list and populate it.",
     "vstup = [2, {v}]\nkopie = []\nfor x in vstup:\n    kopie.append(x)\nkopie[1] = 0\nreturn vstup[1]","n","vstup = [n]\nkopie = [vstup[0]]\nkopie[0] = 0\nreturn vstup[0]","Vytvoř nezávislou kopii seznamu s n a změň jen kopii. Vrať původní hodnotu.","Make an independent copy of a list holding n, change only the copy, and return the original.",6,["6","0","None"]),
    (14,"py_cleanup","Chyby a úklid","Errors and cleanup",
     "Finally běží při běžném návratu i při zachytitelné výjimce. Úklid patří sem, pokud na něm záleží v obou případech.",
     "finally runs on a normal exit and during a catchable exception. Put cleanup here if both cases need it.",
     "stav = 0\ntry:\n    if {v} == 0:\n        raise ValueError('chyba')\nexcept ValueError:\n    stav = 2\nfinally:\n    stav += 1\nreturn stav","n","stav = 0\ntry:\n    if n == 0:\n        raise ValueError('chyba')\nexcept ValueError:\n    stav = 2\nfinally:\n    stav += 1\nreturn stav","Při n = 0 nastav stav 2 přes výjimku, pak u obou větví přičti 1 ve finally.","When n is zero, set state to 2 through an exception, then add 1 in finally in both cases.",0,["3","2","1"]),
    (15,"py_testing","Ladění a hraniční testy","Debugging and boundary tests",
     "Dobrý test kontroluje běžný případ i hranice. Assert zastaví Python, když podmínka testu neplatí.",
     "A good test checks normal cases and boundaries. assert stops Python when a test condition is false.",
     "minuta = {v} % 60\nassert 0 <= minuta < 60\nreturn minuta","n","minuta = n % 60\nassert 0 <= minuta < 60\nreturn minuta","Vypočti zbytek po dělení 60, ověř rozsah pomocí assert a vrať minutu.","Find the remainder modulo 60, assert its range, and return the minute.",60,["0","60","1"]),
    (16,"py_pipeline","Skládání zpracování","Processing pipelines",
     "Nejdřív rozhodni, které hodnoty projdou filtrem, pak je převeď a ulož do nového seznamu.",
     "Choose which values pass the filter, transform those values, and store them in a new list.",
     "vysledek = []\nfor x in [1, {v}, 9]:\n    if x >= 5:\n        vysledek.append(x * 2)\nreturn len(vysledek)","n","vysledek = []\nfor x in [1, n, 9]:\n    if x >= 5:\n        vysledek.append(x * 2)\nreturn len(vysledek)","Vyfiltruj hodnoty alespoň 5, zdvojnásob je a vrať počet výsledků.","Filter values at least 5, double them, and return the result count.",7,["2","3","1"]),
    (17,"py_project","Mistrovské dílo","Masterwork",
     "Rozděl projekt podle odpovědností. Připrav vstup, napiš čistou funkci pro výpočet a ověř ji hraničními testy.",
     "Divide a project by responsibility. Prepare input, implement a pure calculation, and check its boundaries.",
     "return plati({v}, 5)\n\ndef plati(hlasy, minimum):\n    return hlasy >= minimum","n","return plati(n, 5)\n\ndef plati(hlasy, minimum):\n    return hlasy >= minimum","Použij pomocnou funkci pro schválení od pěti hlasů.","Use a helper to approve proposals at five votes or more.",5,["True","False","None"]),
]

def loc(cs, en):
    return {"cs":cs,"en":en}


def main():
    original = json.loads((DATA / "knowledge/concepts.json").read_text(encoding="utf-8"))
    lessons, concepts, templates = {}, [], []
    primary = {}
    regions = original["regions"]
    for index, names in {
            6:("Propast Ozvěn","Abyss of Echoes"), 7:("Citadela Záznamů","Citadel of Records"),
            8:("Věž Algoritmů","Tower of Algorithms"), 10:("Brána Programů","Program Gate"),
            11:("Město Funkčních Cechů","City of Function Guilds"), 12:("Sklady Algoritmů","Algorithm Warehouses"),
            16:("Akademie Pythonu","Python Academy")}.items():
        regions[original["region_order"][index-1]] = loc(*names)
    previous = ""
    for region,id,cs,en,desc,desc_en,example,args,body,task,task_en,start,options in TOPICS:
        primary.setdefault(str(region),id)
        code = function("ukazka","",example)
        concepts.append({"id":id,"region":original["region_order"][region-1],"name":loc(cs,en),
                         "requires":[previous] if previous else [],"main":True})
        previous = id
        lessons[id] = {"title":loc(cs,en),"text":loc(desc,desc_en),"tip":loc(desc,desc_en),
            "mistake":loc("Zkontroluj odsazení a vyzkoušej hraniční hodnotu.", "Check indentation and try a boundary case."),
            "example":{"code":code,"entry":"ukazka","start":start,"note":loc("Změň vstup a sleduj výsledek.","Change the input and observe the result.")},
            "question":{"q":loc(f"Co vrátí ukázka pro vstup {start}?",f"What does the example return for input {start}?"),
                        "options":options,"correct":0,"why":loc(desc,desc_en)}}
        source = function("cviceni",args,body)
        templates.append({"id":"py_"+id,"code_language": "python","entry":"cviceni","phase":min(region,8),"concepts":[id],
            "signature":f"def cviceni({args}):","title":loc(cs,en),"story":loc(task,task_en),
            "starter_code":function("cviceni",args,"pass"),"solution":source,
            "params":{"a":[0,3],"b":[4,8],"c":[9,12]},
            "tests":[{"args":[f"{{{name}}}"],"visible":i < 2} for i,name in enumerate("abc")]})
    data = {"lessons": lessons, "aliases":{"expressions":"variables","vector":"arrays","game_vs_cpp":"variables",
            "hacking":"conditions","nested_loops":"loops","logic":"short_circuit","string_index":"string"},
            "primary":primary,"concepts":concepts,"regions":regions,"region_order":original["region_order"],"challenges":templates}
    (DATA / "knowledge/python.json").write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8",newline="\n")


if __name__ == "__main__":
    main()

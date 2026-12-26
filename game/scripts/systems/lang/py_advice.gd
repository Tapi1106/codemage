extends RefCounted
## Vysvětlení chyb běhu v jazyce hry. Python hlásí chybu anglicky, hra k ní přidá, co se stalo a co s tím.

const O := preload("res://scripts/systems/lang/py_objects.gd")
const Library := preload("res://scripts/systems/lang/py_modules.gd")

## Vzor zprávy -> [česky, anglicky, rada česky, rada anglicky]. $1, $2 jsou skupiny vzoru.
const MESSAGES := {
	"^invalid literal for int\\(\\) with base \\d+: (.*)": ["Text $1 není celé číslo.", "The text $1 is not a whole number.",
		"Zkontroluj, co do int() posíláš, nebo chybu zachyť přes try a except ValueError.", "Check what you pass to int(), or catch the error with try and except ValueError."],
	"^could not convert string to float: (.*)": ["Text $1 není číslo.", "The text $1 is not a number.",
		"Desetinná čísla mají tečku, ne čárku.", "Decimal numbers use a point, not a comma."],
	"^not enough values to unpack \\(expected (?:at least )?(\\d+), got (\\d+)\\)": ["Vlevo je proměnných $1, ale hodnot přišlo jen $2.", "There are $1 variables on the left but only $2 values.",
		"Vypiš si, co je napravo od =.", "Print what is on the right side of =."],
	"^too many values to unpack \\(expected (\\d+)\\)": ["Hodnot je víc než proměnných vlevo ($1).", "There are more values than variables on the left ($1).",
		"Přidej proměnné, nebo zbytek seber hvězdičkou: a, *zbytek = data.", "Add variables, or collect the rest with a star: a, *rest = data."],
	"index out of range": ["Tolik prvků tam není.", "There are not that many items.",
		"Indexy začínají nulou a poslední je len(x) - 1.", "Indices start at zero and the last one is len(x) - 1."],
	"^list assignment index": ["Na tomto místě v seznamu nic není.", "There is nothing at this position in the list.",
		"Nový prvek přidej přes append().", "Add a new item with append()."],
	"^pop from an? empty": ["Kolekce je prázdná.", "The collection is empty.", "Nejdřív ověř, že v ní něco je.", "Check that it is not empty first."],
	"^(can only concatenate str|unsupported operand type\\(s\\) for \\+: '(?:int|float)' and 'str')": ["Text jde spojit jen s textem.", "Text can only be joined with text.",
		"Převeď číslo přes str(x), nebo použij f-string: f\"{x} bodů\".", "Convert the number with str(x), or use an f-string: f\"{x} points\"."],
	"^unsupported operand type\\(s\\) for (\\S+)(?: or pow\\(\\))?: '(.+)' and '(.+)'": ["Operátor $1 nejde použít mezi typy $2 a $3.", "Operator $1 does not work between $2 and $3.",
		"Zkontroluj typy obou hodnot. None často znamená, že funkce nic nevrátila.", "Check the types of both values. None often means that a function returned nothing."],
	"^can only concatenate (\\w+) \\(not \"(.+)\"\\)": ["K hodnotě typu $1 nejde přičíst $2.", "You cannot add $2 to $1.",
		"Obě hodnoty musí být stejného typu.", "Both values must have the same type."],
	"^'(.+)' not supported between instances of '(.+)' and '(.+)'": ["Typy $2 a $3 nejde porovnat pomocí $1.", "Types $2 and $3 cannot be compared with $1.",
		"Převeď obě hodnoty na stejný typ, například int(text).", "Convert both values to the same type, for example int(text)."],
	"^'(.+)' object is not callable": ["Hodnota typu $1 není funkce, takže za ní nemůžou být kulaté závorky.", "A value of type $1 is not a function, so it cannot be followed by parentheses.",
		"Nepřepsal sis jméno funkce svou proměnnou?", "Did you overwrite a function name with your variable?"],
	"^'NoneType' object is not (iterable|subscriptable)": ["Hodnota je None, takže v ní nic není.", "The value is None, so there is nothing inside.",
		"Vrací funkce výsledek přes return? Metody jako sort() vrací None.", "Does the function return a result? Methods like sort() return None."],
	"^cannot unpack non-iterable (.+) object": ["Hodnotu typu $1 nejde rozdělit do víc proměnných.", "A value of type $1 cannot be split into several variables.",
		"Napravo od = musí být n-tice nebo seznam.", "The right side of = must be a tuple or a list."],
	"^'(.+)' object is not iterable": ["Hodnotu typu $1 nejde procházet.", "A value of type $1 cannot be looped over.",
		"Pro opakování podle čísla použij range(n).", "To repeat something n times use range(n)."],
	"^'(.+)' object is not subscriptable": ["Hodnota typu $1 nemá prvky, ke kterým vedou hranaté závorky.", "A value of type $1 has no items for square brackets.",
		"Zkontroluj, co je v proměnné.", "Check what the variable holds."],
	"^'(.+)' object does not support item assignment": ["Hodnotu typu $1 nejde měnit po částech.", "A value of type $1 cannot be changed piece by piece.",
		"Text a n-tice jsou neměnné, vytvoř z nich novou hodnotu.", "Strings and tuples are immutable, build a new value."],
	"^(list|tuple|string) indices must be integers": ["Pořadí prvku musí být celé číslo.", "The position of an item must be a whole number.",
		"Převeď index přes int(), nebo procházej prvky přímo: for x in data.", "Convert the index with int(), or loop over the items: for x in data."],
	"^unhashable type: '(.+)'": ["Hodnota typu $1 se může změnit, proto nesmí být klíčem slovníku ani prvkem množiny.", "A value of type $1 can change, so it cannot be a dictionary key or a set item.",
		"Místo seznamu použij n-tici: tuple(x).", "Use a tuple instead of a list: tuple(x)."],
	"object cannot be interpreted as an integer": ["Tady musí být celé číslo.", "A whole number is needed here.",
		"Převeď hodnotu přes int(). Dělení / vrací vždy desetinné číslo, celé vrací //.", "Convert the value with int(). Division / always returns a decimal number, // returns a whole one."],
	"missing (\\d+) required (?:positional|keyword-only) arguments?: (.+)": ["Při volání chybí hodnota pro $2.", "The call is missing a value for $2.",
		"Přidej ji do závorek. U metod nezapomeň na self v hlavičce.", "Add it in the parentheses. Methods need self in their header."],
	"takes (.+) positional arguments? but (\\d+) .*given": ["Funkce čeká jiný počet hodnot, dostala jich $2.", "The function expects a different number of values, it got $2.",
		"Metoda ve třídě potřebuje jako první parametr self.", "A method in a class needs self as its first parameter."],
	"^(.+)\\(\\) takes no arguments": ["Třída $1 nemá __init__, který by hodnoty přijal.", "Class $1 has no __init__ that takes values.",
		"Přidej do třídy def __init__(self, ...). Podtržítka jsou dvě na každé straně.", "Add def __init__(self, ...) to the class. There are two underscores on each side."],
	"unexpected keyword argument '(.+)'": ["Parametr $1 funkce nezná.", "The function has no parameter $1.", "Zkontroluj jméno parametru.", "Check the name of the parameter."],
	"^'(.+)' is an invalid keyword argument": ["Parametr $1 funkce nezná.", "The function has no parameter $1.", "Zkontroluj jméno parametru.", "Check the name of the parameter."],
	"^cannot access local variable '(.+)' where": ["Proměnná $1 je místní, protože se do ní ve funkci ukládá, ale hodnotu ještě nemá.", "Variable $1 is local because the function assigns to it, but it has no value yet.",
		"Nastav ji na začátku funkce. Když má být společná pro celý program, napiš global $1.", "Set it at the start of the function. If it should be shared with the whole program, write global $1."],
	"dictionary changed size during iteration|Set changed size during iteration": ["Kolekce se měnila, zatímco ji cyklus procházel.", "The collection changed while the loop was going through it.",
		"Procházej kopii: for x in list(data).", "Loop over a copy: for x in list(data)."],
	"(division|modulo) by zero|float modulo|float divmod": ["Dělí se nulou.", "The program divides by zero.", "Před dělením ověř, že dělitel není 0.", "Check that the divisor is not 0."],
	"^maximum recursion depth exceeded": ["Funkce volá sama sebe příliš mnohokrát.", "The function calls itself too many times.",
		"Doplň podmínku, která rekurzi ukončí.", "Add a condition that ends the recursion."],
	"^No module named": ["Tento modul ve hře není.", "This module is not available in the game.",
		"Použij modul standardní knihovny, který hra zná, nebo přidej vlastní soubor.", "Use a standard library module the game knows, or add your own file."],
	"^cannot import name '(.+?)' from '(.+?)'": ["V modulu $2 není nic jménem $1.", "Module $2 has nothing named $1.", "Zkontroluj jméno. Nedovážejí se dva soubory navzájem?", "Check the name. Do two files import each other?"],
	"^EOF when reading a line": ["Program čeká další vstup, ale žádný už není.", "The program expects more input but there is none.",
		"Doplň řádky do vstupu programu.", "Add lines to the program input."],
	"No such file or directory: (.+)": ["Soubor $1 neexistuje.", "File $1 does not exist.", "Zkontroluj název virtuálního souboru, nebo ho nejdřív vytvoř přes open(jméno, \"w\").", "Check the virtual filename, or create it first with open(name, \"w\")."],
	"^Can't instantiate abstract class (.+) without an implementation for abstract methods? (.+)": ["Třída $1 je abstraktní, chybí jí $2.", "Class $1 is abstract, it is missing $2.",
		"Doplň chybějící metody v potomkovi.", "Add the missing methods in the subclass."],
	"^substring not found": ["Hledaný text tam není.", "The text is not there.", "Metoda find() vrátí -1 místo chyby.", "The method find() returns -1 instead of an error."],
	"is not in list$|x not in list": ["Hledaná hodnota v seznamu není.", "The value is not in the list.", "Nejdřív ověř: if x in data.", "Check first: if x in data."],
	"^math domain error|expected a nonnegative input": ["Pro tuto hodnotu funkce nemá výsledek.", "The function has no result for this value.", "Zkontroluj, jestli hodnota není záporná.", "Check that the value is not negative."],
	"^No active exception to reraise": ["Samotné raise funguje jen uvnitř except.", "A bare raise only works inside except.", "Napiš, jakou výjimku vyvolat.", "Say which exception to raise."],
	"^exceptions must derive from BaseException": ["Vyvolat jde jen výjimku, ne obyčejnou hodnotu.", "Only an exception can be raised, not a plain value.", "Napiš například raise ValueError(\"text\").", "Write for example raise ValueError(\"text\")."],
}
const TYPES := {
	"KeyError": ["Tento klíč ve slovníku není.", "This key is not in the dictionary.", "Použij data.get(klíč, výchozí), nebo ověř if klíč in data.", "Use data.get(key, default), or check if key in data."],
	"AssertionError": ["Podmínka za assert neplatí.", "The condition after assert is not true.", "Porovnej skutečnou hodnotu s očekávanou.", "Compare the actual value with the expected one."],
	"StopIteration": ["Iterátor už nemá další hodnotu.", "The iterator has no more values.", "Použij next(it, výchozí), nebo cyklus for.", "Use next(it, default), or a for loop."],
	"RecursionError": ["Funkce volá sama sebe příliš mnohokrát.", "The function calls itself too many times.", "Doplň podmínku, která rekurzi ukončí.", "Add a condition that ends the recursion."],
	"MemoryError": ["Výsledek je pro hru příliš velký.", "The result is too large for the game.", "Zmenši počet prvků nebo délku textu.", "Use fewer items or a shorter text."],
	"OverflowError": ["Číslo je příliš velké.", "The number is too large.", "Zkontroluj, jestli nemá být menší.", "Check whether it should be smaller."],
	"SystemExit": ["Program se sám ukončil s chybou.", "The program ended itself with an error.", "Úspěšný konec je sys.exit() bez hodnoty.", "A successful end is sys.exit() without a value."],
	"NotImplementedError": ["Tato část programu ještě není napsaná.", "This part of the program is not written yet.", "Doplň tělo metody.", "Fill in the body of the method."],
	"ValueError": ["", "", "Funkce dostala správný typ, ale nevhodnou hodnotu. Vypiš si ji přes print().", "The function got the right type but an unsuitable value. Print it to check."],
	"TypeError": ["", "", "Hodnota má jiný typ, než operace čeká. Zjisti ho přes print(type(x)).", "The value has a different type than expected. Check it with print(type(x))."],
	"IndexError": ["", "", "Indexy začínají nulou a poslední je len(x) - 1.", "Indices start at zero and the last one is len(x) - 1."],
}
## Jména z jiných jazyků a co místo nich píše Python.
const FOREIGN := {"true": "True", "false": "False", "null": "None", "nullptr": "None", "none": "None", "undefined": "None", "TRUE": "True", "FALSE": "False",
	"this": "self", "string": "str", "integer": "int", "double": "float", "boolean": "bool", "array": "list", "printf": "print", "println": "print",
	"cout": "print", "console": "print", "length": "len", "size": "len", "elseif": "elif", "vector": "list", "map": "dict", "char": "str"}

static var _patterns := {}


## [česky, anglicky, rada česky, rada anglicky] k výjimce s danou zprávou.
static func explain(rt: Object, error: O.Exc, text: String) -> Array:
	if error.cls.user:
		return ["", "", "Program vyvolal výjimku %s a nikdo ji nezachytil." % error.cls.name, "The program raised %s and nothing caught it." % error.cls.name]
	if error.cls == O.types.NameError and error.info is String:
		return _unknown_name(rt, error, error.info)
	if error.cls == O.types.AttributeError and error.info is Array:
		return _unknown_attribute(rt, error.info[0], error.info[1])
	if error.cls == O.types.UnboundLocalError and error.info is String and rt.builtins.has(error.info):
		return ["%s je vestavěná funkce, ale ve funkci se do stejného jména ukládá." % error.info, "%s is a built-in function, but this function assigns to the same name." % error.info,
			"Pojmenuj proměnnou jinak.", "Give the variable another name."]
	if _patterns.is_empty():
		for pattern: String in MESSAGES:
			_patterns[pattern] = RegEx.create_from_string(pattern)
	for pattern: String in MESSAGES:
		var found: RegExMatch = _patterns[pattern].search(text)
		if found != null:
			return MESSAGES[pattern].map(func(part: String) -> String:
				for i in range(1, found.get_group_count() + 1):
					part = part.replace("$%d" % i, found.get_string(i))
				return part)
	for type: O.Type in error.cls.mro:
		if TYPES.has(type.name):
			return TYPES[type.name]
	return ["", "", "Program narazil na chybu %s. Zachytit ji jde přes try a except." % error.cls.name, "The program hit %s. You can catch it with try and except." % error.cls.name]


static func _unknown_name(rt: Object, error: O.Exc, name: String) -> Array:
	var cs := "Jméno %s program nezná." % name
	var en := "The program does not know the name %s." % name
	if FOREIGN.has(name):
		return [cs, en, "V Pythonu se píše %s." % FOREIGN[name], "Python uses %s." % FOREIGN[name]]
	if Library.known(name):
		return [cs, en, "Přidej na začátek programu import %s." % name, "Add import %s at the top of the program." % name]
	var names := {}
	if error.place != null:
		names.merge(error.place.names)
	for module: O.Module in rt.modules.values():
		if module.path != "":
			names.merge(module.d)
	var similar := closest(name, names.keys())
	if similar == "":
		similar = closest(name, rt.builtins.keys())
	if similar != "":
		return [cs, en, "Nemělo tam být %s?" % similar, "Did you mean %s?" % similar]
	return [cs, en, "Nejdřív do něj ulož hodnotu, nebo ho dej do uvozovek, jestli má být text.", "Assign a value to it first, or put it in quotes if it should be text."]


static func _unknown_attribute(rt: Object, object: Variant, name: String) -> Array:
	if object == null:
		return ["Hodnota je None, takže nemá %s." % name, "The value is None, so it has no %s." % name,
			"Vrací funkce výsledek přes return? Nepřítel může chybět, ověř if enemy is not None.", "Does the function return a result? An enemy can be missing, check if enemy is not None."]
	var cs := "Atribut ani metodu %s tato hodnota nemá." % name
	var en := "This value has no attribute or method %s." % name
	var instead: Dictionary = {"list": {"push": "append", "add": "append", "length": "len", "size": "len", "join": "str.join"}, "str": {"length": "len", "size": "len", "contains": "in", "append": "+="},
		"dict": {"has_key": "in", "contains": "in", "add": "[]", "length": "len"}, "set": {"append": "add", "push": "add"}, "tuple": {"append": "list"}}.get(rt.type_name(object), {})
	var similar: String = instead[name] if instead.has(name) else closest(name, rt.names_of(object))
	if similar == "":
		return [cs, en, "Zkontroluj jméno. Seznam všech ukáže print(dir(x)).", "Check the name. print(dir(x)) lists all of them."]
	return [cs, en, "Nemělo tam být %s?" % similar, "Did you mean %s?" % similar]


## Nejpodobnější jméno, nebo prázdný text.
static func closest(name: String, names: Array) -> String:
	var best := ""
	var score := 0.5
	for other: Variant in names:
		if not other is String or other == name or other.begins_with("__") and not name.begins_with("_"):
			continue
		var likeness: float = 0.95 if other.to_lower() == name.to_lower() else name.similarity(other)
		if likeness < 0.6 and absi(other.length() - name.length()) <= 1 and name.length() > 2 and _one_apart(name, other):
			likeness = 0.6
		if likeness > score:
			score = likeness
			best = other
	return best


## Liší se jména jen jedním písmenem?
static func _one_apart(a: String, b: String) -> bool:
	var from := 0
	while from < mini(a.length(), b.length()) and a[from] == b[from]:
		from += 1
	var end := 0
	while end < mini(a.length(), b.length()) - from and a[-1 - end] == b[-1 - end]:
		end += 1
	return maxi(a.length(), b.length()) - from - end <= 1

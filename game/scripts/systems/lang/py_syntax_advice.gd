extends RefCounted
## Srozumitelné hlášky k chybám zápisu. unexpected() dostane tokeny a místo, kde čtení skončilo, a vrátí
## [česky, anglicky, rada česky, rada anglicky, druh chyby].

const KEYWORDS := preload("res://scripts/systems/lang/py_lexer.gd").KEYWORDS
## Slova z jiných jazyků na začátku řádku.
const FOREIGN := {
	"function": ["Funkce se v Pythonu zapisuje slovem def.", "Python defines functions with def."],
	"func": ["Funkce se v Pythonu zapisuje slovem def.", "Python defines functions with def."],
	"fn": ["Funkce se v Pythonu zapisuje slovem def.", "Python defines functions with def."],
	"var": ["Proměnnou stačí přiřadit, bez slova var: x = 3.", "Just assign the variable, without var: x = 3."],
	"let": ["Proměnnou stačí přiřadit, bez slova let: x = 3.", "Just assign the variable, without let: x = 3."],
	"const": ["Proměnnou stačí přiřadit, bez slova const: X = 3.", "Just assign the variable, without const: X = 3."],
	"int": ["Typ se před proměnnou nepíše: x = 3.", "The type is not written before the variable: x = 3."],
	"elseif": ["Další podmínka se píše elif.", "Write another condition as elif."],
	"elsif": ["Další podmínka se píše elif.", "Write another condition as elif."],
	"switch": ["Místo switch má Python match a case.", "Python has match and case instead of switch."],
	"foreach": ["Cyklus se píše for x in seznam:", "Write the loop as for x in items:"],
	"catch": ["Výjimku zachytí except.", "Exceptions are caught with except."],
	"throw": ["Výjimku vyvolá raise.", "Exceptions are raised with raise."],
}


static func unexpected(tokens: Array, at: int) -> Array:
	var tok: Array = tokens[at]
	var type: String = tok[0]
	var before: Array = tokens[at - 1] if at > 0 else ["NEWLINE", null, 0, 0, 0]
	var first := at
	while first > 0 and not tokens[first - 1][0] in ["NEWLINE", "INDENT", "DEDENT", ";"]:
		first -= 1
	var start: Array = tokens[first]
	var word: String = start[1] if start[0] == "NAME" else ""
	if first < at:
		if word in ["print", "exec"] and at == first + 1:
			return _made("U funkce print chybí závorky.", "Missing parentheses in call to '%s'. Did you mean %s(...)?" % [word, word],
				"Napiš %s(…)." % word, "Write %s(…)." % word)
		if FOREIGN.has(word) and (at == first + 1 or type == ":" or type == "{"):
			return _made("Slovo %s tady Python nezná." % word, "invalid syntax", FOREIGN[word][0], FOREIGN[word][1])
		if KEYWORDS.has(word.to_lower()) and not KEYWORDS.has(word):
			return _made("%s se píše malými písmeny." % word, "invalid syntax", "Napiš %s." % word.to_lower(), "Write %s." % word.to_lower())
		if start[0] == "else" and type == "if":
			return _made("Místo else if se píše elif.", "expected ':'", "Napiš elif podmínka:", "Write elif condition:")
	if type == "NEWLINE" or type == "END":
		if before[0] == "+" and at > 1 and tokens[at - 2][0] == "+" or before[0] == "-" and at > 1 and tokens[at - 2][0] == "-":
			var sign: String = before[0]
			return _made("Zápis x%s%s Python nemá." % [sign, sign], "invalid syntax", "Piš x %s= 1." % sign, "Write x %s= 1." % sign)
		if before[0] in ["else", "try", "finally"]:
			return _made("Na konci řádku chybí dvojtečka.", "expected ':'", "Napiš %s:" % before[0], "Write %s:" % before[0])
		return _made("Řádek končí uprostřed příkazu.", "invalid syntax", "Doplň, co má být za %s." % shown(before), "Add what belongs after %s." % shown(before))
	if type in ["elif", "else", "except", "finally"] and at == first:
		var owner: String = {"elif": "if", "else": "if", "except": "try", "finally": "try"}[type]
		return _made("%s nemá svůj začátek %s." % [type, owner], "invalid syntax", "Zarovnej ho přesně pod %s, ke kterému patří." % owner, "Align it exactly with the %s it belongs to." % owner)
	if type == "=":
		return _made("Tady nejde přiřazovat.", "invalid syntax. Maybe you meant '==' or ':=' instead of '='?", "Pro porovnání použij ==.", "Use == to compare.")
	if (type == "&" or type == "|") and before[0] == type:
		var right := "and" if type == "&" else "or"
		return _made("Znak %s%s Python nemá." % [type, type], "invalid syntax", "Napiš %s." % right, "Write %s." % right)
	if type == "INDENT":
		return ["Řádek je odsazený, i když nepatří do bloku.", "unexpected indent", "Zarovnej ho s předchozím řádkem.", "Align it with the previous line.", "IndentationError"]
	if type == "{" :
		return _made("Blok se v Pythonu do {} nezavírá.", "invalid syntax", "Hlavičku ukonči dvojtečkou a blok odsaď.", "End the header with a colon and indent the block.")
	if KEYWORDS.has(type):
		return _made("Slovo %s tady nedává smysl." % type, "invalid syntax", "Nechybí před ním část výrazu nebo nový řádek?", "Is a part of the expression or a new line missing before it?")
	if type == "NAME" and tok[1] == "case" or word == "match" and at == first + 1:
		return _made("match nebo case tady nedává smysl.", "invalid syntax", "Za match hodnota: patří odsazené řádky case vzor:", "match value: is followed by indented lines case pattern:")
	if type == ")" and before[0] in [",", "("] or type == "]" or type == "}":
		return _made("Závorka %s tady nedává smysl." % type, "invalid syntax", "Nechybí před ní hodnota?", "Is a value missing before it?")
	return _made("%s tady nedává smysl." % shown(tok), "invalid syntax", "Nechybí před tím operátor, čárka nebo nový řádek?", "Is an operator, a comma or a new line missing before it?")


static func _made(cs: String, en: String, hint_cs: String, hint_en: String) -> Array:
	return [cs, en, hint_cs, hint_en, "SyntaxError"]


## Token tak, jak ho hráč napsal.
static func shown(tok: Array) -> String:
	match tok[0]:
		"STRING":
			return "\"%s\"" % str(tok[1]).left(20).c_escape()
		"FSTRING":
			return "f\"…\""
		"NEWLINE", "END":
			return "…"
		"INDENT", "DEDENT":
			return "…"
		"NUMBER":
			return str(tok[1]) if not tok[1] is PackedInt32Array else "…"
	return "„%s“" % tok[1]

extends RefCounted
## Rozdělí skript SQL na slova, čísla, texty a operátory.

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Numbers = preload("res://scripts/systems/lang/sql_numbers.gd")

enum { WORD, NAME, NUMBER, TEXT, OPERATOR, END }     ## NAME je jméno v uvozovkách

const OPERATORS := ["||", "<<", ">>", "<=", ">=", "<>", "!=", "==", "+", "-", "*", "/", "%", "&", "|", "~", "<", ">", "=",
	"(", ")", ",", ".", ";"]
const FOREIGN := {
	"&&": ["V SQL se spojení podmínek píše AND.", "SQL joins conditions with AND."],
	"->": ["Šipka -> tu nefunguje.", "The arrow -> is not supported here."],
	"!": ["V SQL se zápor píše NOT, například NOT a = 1.", "SQL writes negation as NOT, for example NOT a = 1."],
	"#": ["Poznámka v SQL začíná dvěma pomlčkami --.", "An SQL comment starts with two dashes --."],
	"?": ["Parametry ? tu nejsou. Napiš přímo hodnotu.", "Parameters ? are not available. Write the value itself."],
	":": ["Parametry s dvojtečkou tu nejsou. Napiš přímo hodnotu.", "Parameters with a colon are not available. Write the value itself."],
	"@": ["Proměnné se zavináčem SQLite nemá. Napiš přímo hodnotu.", "SQLite has no variables with @. Write the value itself."],
	"$": ["Parametry $ tu nejsou. Napiš přímo hodnotu.", "Parameters $ are not available. Write the value itself."],
	"{": ["Bloky se v SQL nepíšou do složených závorek.", "SQL does not use braces for blocks."],
}
## Operátory s prohozenými znaky, které jinak v SQL vedle sebe být nemohou.
const SWAPPED := {"=!": "!=", "=<": "<=", "=>": ">="}


## Slovo skriptu. upper je klíčové slovo velkými písmeny, start a end jsou místa v textu.
class Token extends RefCounted:
	var kind: int
	var text: String
	var upper: String
	var value: Variant
	var line: int
	var col: int
	var len: int
	var start: int
	var end: int

	func place() -> Dictionary:
		return {"line": line, "col": col, "len": len}


var _rt: Runtime
var _code := ""
var _at := 0
var _line := 1
var _line_start := 0
var _tokens: Array[Token] = []


## Prázdné pole znamená nahlášenou chybu.
func scan(rt: Runtime, code: String) -> Array[Token]:
	_rt = rt
	_code = code
	while _at < code.length():
		var c := code[_at]
		if c == "\n":
			_at += 1
			_line += 1
			_line_start = _at
		elif c in [" ", "\t", "\r", "\f", "﻿"]:
			_at += 1
		elif c == "-" and code.substr(_at, 2) == "--":
			var end := code.find("\n", _at)
			_at = end if end >= 0 else code.length()
		elif c == "/" and code.substr(_at, 2) == "/*":
			var end := code.find("*/", _at + 2)
			if end < 0:
				return _fail(2, "Poznámka /* nemá konec.", "The comment /* has no end.", "Ukonči ji znaky */.", "Close it with */.")
			_skip_to(end + 2)
		elif not _token(c):
			return []
	_add(END, _at, null)
	return _tokens


func _skip_to(end: int) -> void:
	while _at < end:
		if _code[_at] == "\n":
			_line += 1
			_line_start = _at + 1
		_at += 1


func _add(kind: int, end: int, value: Variant) -> void:
	var token := Token.new()
	token.kind = kind
	token.start = _at
	token.end = end
	token.text = _code.substr(_at, end - _at)
	token.upper = token.text.to_upper() if kind == WORD or kind == OPERATOR else ""
	token.value = value
	token.line = _line
	token.col = _at - _line_start + 1
	token.len = maxi(end - _at, 1)
	_tokens.append(token)
	_skip_to(end)


func _fail(length: int, cs: String, en: String, hint_cs := "", hint_en := "") -> Array[Token]:
	_rt.report(_line, _at - _line_start + 1, length, "syntax", cs, en, hint_cs, hint_en)
	return []


static func _letter(c: int) -> bool:
	return (c >= 65 and c <= 90) or (c >= 97 and c <= 122) or c == 95 or (c > 127 and not c in [0x201e, 0x201c, 0x201d, 0x2018, 0x2019, 0x201a, 0xa0])


static func _digit(c: int) -> bool:
	return c >= 48 and c <= 57


func _token(c: String) -> bool:
	var code := c.unicode_at(0)
	if _letter(code):
		if c in ["x", "X"] and _code.substr(_at + 1, 1) == "'":
			_fail(2, "Binární hodnoty x'…' tu nejsou.", "Binary values x'…' are not supported.")
			return false
		var end := _at + 1
		while end < _code.length() and (_letter(_code.unicode_at(end)) or _digit(_code.unicode_at(end)) or _code[end] == "$"):
			end += 1
		_add(WORD, end, null)
		return true
	if _digit(code) or (c == "." and _at + 1 < _code.length() and _digit(_code.unicode_at(_at + 1))):
		return _number()
	match c:
		"'":
			return _quoted("'", TEXT)
		"\"", "`":
			return _quoted(c, NAME)
		"[":
			return _quoted("]", NAME)
	var pair := _code.substr(_at, 2)
	if SWAPPED.has(pair):
		_fail(2, "Operátor %s SQL nemá." % pair, "SQL has no operator %s." % pair, "Piš %s." % SWAPPED[pair], "Write %s." % SWAPPED[pair])
		return false
	for operator: String in OPERATORS:
		if _code.substr(_at, operator.length()) == operator and not _code.substr(_at, 2) in ["->"]:
			_add(OPERATOR, _at + operator.length(), null)
			return true
	for foreign: String in FOREIGN:
		if _code.substr(_at, foreign.length()) == foreign:
			_fail(foreign.length(), FOREIGN[foreign][0], FOREIGN[foreign][1])
			return false
	if code in [0x201e, 0x201c, 0x201d, 0x2018, 0x2019, 0x201a]:
		_fail(1, "Tohle není programátorský apostrof.", "This is not a plain apostrophe.", "Text piš do rovných apostrofů: 'text'.", "Write text in straight apostrophes: 'text'.")
	else:
		_fail(1, "Znak „%s“ do SQL nepatří." % c, "The character \"%s\" does not belong in SQL." % c)
	return false


func _quoted(quote: String, kind: int) -> bool:
	var end := _at + 1
	var value := ""
	while end < _code.length():
		var next := _code.find(quote, end)
		if next < 0:
			break
		value += _code.substr(end, next - end)
		if quote == "]" or _code.substr(next + 1, 1) != quote:
			if kind == NAME and value.is_empty():
				break
			_add(kind, next + 1, value)
			return true
		value += quote
		end = next + 2
	if kind == TEXT:
		_fail(1, "Textu chybí koncový apostrof.", "The text is missing its closing apostrophe.",
			"Ukonči ho znakem '. Apostrof uvnitř textu se píše dvakrát: 'O''Neil'.", "Close it with '. Write an apostrophe inside the text twice: 'O''Neil'.")
	else:
		_fail(1, "Jménu v uvozovkách chybí konec.", "The quoted name has no end.", "Doplň uvozovky. Text patří do apostrofů.", "Add the closing quote. Text belongs in apostrophes.")
	return false


func _number() -> bool:
	var end := _at
	var length := _code.length()
	var hex := _code.substr(_at, 2).to_lower() == "0x"
	if hex:
		end += 2
		while end < length and _code[end].is_valid_hex_number():
			end += 1
	else:
		while end < length and (_digit(_code.unicode_at(end)) or _separator(end)):
			end += 1
		if end < length and _code[end] == ".":
			end += 1
			while end < length and (_digit(_code.unicode_at(end)) or _separator(end)):
				end += 1
		if end < length and _code[end] in ["e", "E"]:
			var after := end + 1
			if after < length and _code[after] in ["+", "-"]:
				after += 1
			if after < length and _digit(_code.unicode_at(after)):
				end = after
				while end < length and _digit(_code.unicode_at(end)):
					end += 1
	if end < length and (_letter(_code.unicode_at(end)) or _digit(_code.unicode_at(end))) or (hex and end - _at < 3):
		while end < length and (_letter(_code.unicode_at(end)) or _digit(_code.unicode_at(end))):
			end += 1
		_fail(end - _at, "„%s“ není číslo ani jméno." % _code.substr(_at, end - _at), "\"%s\" is neither a number nor a name." % _code.substr(_at, end - _at),
			"Jméno nesmí začínat číslicí. Text patří do apostrofů.", "A name cannot start with a digit. Text belongs in apostrophes.")
		return false
	var text := _code.substr(_at, end - _at).replace("_", "")
	if hex:
		if text.length() > 18:
			_fail(end - _at, "Šestnáctkové číslo je příliš velké.", "The hexadecimal number is too large.")
			return false
		var value := 0
		for digit in text.substr(2):
			value = (value << 4) | digit.hex_to_int()
		_add(NUMBER, end, value)
		return true
	var parsed := Numbers.parse_float(text)
	var whole := Numbers.parse_int(text)
	_add(NUMBER, end, whole.value if parsed.form == 1 and whole.state == 0 else parsed.value)
	return true


func _separator(at: int) -> bool:
	return _code[at] == "_" and at + 1 < _code.length() and _digit(_code.unicode_at(at + 1)) and at > 0 and _digit(_code.unicode_at(at - 1))

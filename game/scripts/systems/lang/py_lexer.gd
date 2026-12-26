extends RefCounted
## Rozdělí zdrojový text Pythonu na tokeny. Token je pole [druh, hodnota, řádek, sloupec, délka]. Druh operátoru a klíčového
## slova je jejich zápis ("+=", "if"), ostatní mají druh velkými písmeny: NAME, NUMBER, STRING, FSTRING, NEWLINE, INDENT, DEDENT, END.
## Řádky a sloupce se počítají od 1. První chyba skončí v failure a čtení se zastaví.

const Big := preload("res://scripts/systems/lang/js_bigint.gd")
const Num := preload("res://scripts/systems/lang/js_number.gd")
const Numbers := preload("res://scripts/systems/lang/py_numbers.gd")

const KEYWORDS := {
	"False": 1, "None": 1, "True": 1, "and": 1, "as": 1, "assert": 1, "async": 1, "await": 1, "break": 1, "class": 1, "continue": 1,
	"def": 1, "del": 1, "elif": 1, "else": 1, "except": 1, "finally": 1, "for": 1, "from": 1, "global": 1, "if": 1, "import": 1,
	"in": 1, "is": 1, "lambda": 1, "nonlocal": 1, "not": 1, "or": 1, "pass": 1, "raise": 1, "return": 1, "try": 1, "while": 1,
	"with": 1, "yield": 1,
}
const OPERATORS := {
	"**=": 1, "//=": 1, ">>=": 1, "<<=": 1, "...": 1, "!=": 1, "==": 1, "<=": 1, ">=": 1, "->": 1, "+=": 1, "-=": 1, "*=": 1,
	"/=": 1, "%=": 1, "&=": 1, "|=": 1, "^=": 1, "@=": 1, ":=": 1, "**": 1, "//": 1, "<<": 1, ">>": 1, "+": 1, "-": 1, "*": 1, "/": 1,
	"%": 1, "@": 1, "&": 1, "|": 1, "^": 1, "~": 1, "<": 1, ">": 1, "=": 1, "(": 1, ")": 1, "[": 1, "]": 1, "{": 1, "}": 1, ",": 1,
	":": 1, ".": 1, ";": 1,
}
const CLOSING := {"(": ")", "[": "]", "{": "}"}
const ESCAPES := {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", "'": "'", '"': '"', "b": "\b", "f": "\f", "a": "\a", "v": "\v"}
## Jména znaků pro \N{…}: celou tabulku Unicode hra nemá, tyhle se objevují v učebnicích.
const CHARACTER_NAMES := {
	"BULLET": 0x2022, "DEGREE SIGN": 0xB0, "EURO SIGN": 0x20AC, "POUND SIGN": 0xA3, "COPYRIGHT SIGN": 0xA9, "EM DASH": 0x2014,
	"EN DASH": 0x2013, "HORIZONTAL ELLIPSIS": 0x2026, "CHECK MARK": 0x2713, "HEAVY CHECK MARK": 0x2714, "BALLOT X": 0x2717,
	"BLACK STAR": 0x2605, "WHITE STAR": 0x2606, "BLACK HEART SUIT": 0x2665, "SNOWMAN": 0x2603, "GREEK SMALL LETTER ALPHA": 0x3B1,
	"GREEK SMALL LETTER BETA": 0x3B2, "GREEK SMALL LETTER PI": 0x3C0, "GREEK CAPITAL LETTER OMEGA": 0x3A9, "INFINITY": 0x221E,
	"RIGHTWARDS ARROW": 0x2192, "LEFTWARDS ARROW": 0x2190, "UPWARDS ARROW": 0x2191, "DOWNWARDS ARROW": 0x2193, "SNAKE": 0x1F40D,
	"MULTIPLICATION SIGN": 0xD7, "DIVISION SIGN": 0xF7, "NO-BREAK SPACE": 0xA0, "LATIN SMALL LETTER E WITH ACUTE": 0xE9,
}
const MAX_NESTING := 90             ## závorek v sobě, dál by nestačil zásobník parseru
const TAB := 8
const SMART_QUOTES := "“”„‟‘’‚«»"

static var _name := RegEx.create_from_string("(*UCP)\\G[^\\W\\d]\\w*")
static var _number := RegEx.create_from_string(
	"\\G(?:0[xX][0-9a-fA-F_]*|0[bB][0-9_]*|0[oO][0-9_]*|(?:[0-9][0-9_]*(?:\\.[0-9_]*)?|\\.[0-9][0-9_]*)(?:[eE][+-]?[0-9][0-9_]*)?)")
static var _valid := RegEx.create_from_string(
	"^(?:0[xX](?:_?[0-9a-fA-F])+|0[bB](?:_?[01])+|0[oO](?:_?[0-7])+|(?:[0-9](?:_?[0-9])*)?(?:\\.(?:[0-9](?:_?[0-9])*)?)?(?:[eE][+-]?[0-9](?:_?[0-9])*)?)$")

var tokens: Array = []
var failure: Array = []             ## [řádek, sloupec, délka, druh, česky, anglicky, rada česky, rada anglicky]
var _text := ""
var _size := 0
var _at := 0
var _line := 1
var _line_start := 0
var _open: Array = []               ## otevřené závorky [znak, řádek, sloupec]


func read(text: String) -> void:
	_text = text
	_size = text.length()
	var indents := [0]
	var columns := [0]              ## odsazení, když je tabulátor jedna mezera; odhalí míchání tabulátorů a mezer
	var fresh := true               ## začátek logického řádku
	while failure.is_empty():
		_skip_blanks()
		if _at >= _size:
			break
		var c := _text[_at]
		if c == "\n":
			if _open.is_empty() and not fresh:
				_add("NEWLINE", null, 1)
				fresh = true
			_new_line()
			continue
		if fresh:
			fresh = false
			_indent(indents, columns)
			if not failure.is_empty():
				return
		_token()
	if not failure.is_empty():
		return
	if not _open.is_empty():
		var bracket: Array = _open.back()
		fail(bracket[1], bracket[2], 1, "SyntaxError", "Neuzavřená závorka '%s'." % bracket[0], "'%s' was never closed" % bracket[0],
			"Doplň %s." % CLOSING[bracket[0]], "Add %s." % CLOSING[bracket[0]])
		return
	if not fresh:
		_add("NEWLINE", null, 1)
	for i in indents.size() - 1:
		_add("DEDENT", null, 1)
	_add("END", null, 1)


func fail(line: int, col: int, length: int, kind: String, cs: String, en: String, hint_cs: String, hint_en: String) -> void:
	if failure.is_empty():
		failure = [line, col, length, kind, cs, en, hint_cs, hint_en]


func _fail_here(length: int, cs: String, en: String, hint_cs: String, hint_en: String) -> void:
	fail(_line, _column(), length, "SyntaxError", cs, en, hint_cs, hint_en)


func _column() -> int:
	return _at - _line_start + 1


func _add(kind: String, value: Variant, length: int) -> void:
	tokens.append([kind, value, _line, _column(), length])


func _new_line() -> void:
	_at += 1
	_line += 1
	_line_start = _at


## Přeskočí mezery, komentáře a konce řádků za zpětným lomítkem.
func _skip_blanks() -> void:
	while _at < _size:
		var c := _text[_at]
		if c == " " or c == "\t" or c == "\r" or c == "\f":
			_at += 1
		elif c == "#":
			_at = _text.find("\n", _at)
			if _at < 0:
				_at = _size
		elif c == "\\" and _at + 1 < _size and _text[_at + 1] == "\n":
			_at += 1
			_new_line()
		else:
			return


func _indent(indents: Array, columns: Array) -> void:
	var width := 0
	var plain := 0
	for i in range(_line_start, _at):
		width = (width / TAB + 1) * TAB if _text[i] == "\t" else width + 1
		plain += 1
	if width > indents.back():
		if plain <= columns.back():
			_mixed_tabs()
			return
		indents.append(width)
		columns.append(plain)
		_add("INDENT", null, 1)
		return
	while width < indents.back():
		indents.pop_back()
		columns.pop_back()
		_add("DEDENT", null, 1)
	if width != indents.back():
		fail(_line, _column(), 1, "IndentationError", "Odsazení nesouhlasí s žádným předchozím blokem.",
			"unindent does not match any outer indentation level",
			"Zarovnej začátek řádku s řádkem, ke kterému patří.", "Align the start of the line with the line it belongs to.")
	elif plain != columns.back():
		_mixed_tabs()


func _mixed_tabs() -> void:
	fail(_line, 1, 1, "TabError", "Odsazení míchá tabulátory a mezery.", "inconsistent use of tabs and spaces in indentation",
		"Odsazuj všude čtyřmi mezerami.", "Use four spaces everywhere.")


func _token() -> void:
	var c := _text[_at]
	var code := _text.unicode_at(_at)
	if (c >= "0" and c <= "9") or (c == "." and _at + 1 < _size and _text[_at + 1] >= "0" and _text[_at + 1] <= "9"):
		_read_number()
		return
	if c == "'" or c == '"':
		_read_string("")
		return
	var word := _name.search(_text, _at) if code > 127 or c == "_" or (c >= "a" and c <= "z") or (c >= "A" and c <= "Z") else null
	if word != null:
		var name := word.get_string()
		var after := _at + name.length()
		if name.length() <= 2 and after < _size and (_text[after] == "'" or _text[after] == '"') and name.to_lower() in ["r", "f", "rf", "fr", "u", "b", "br", "rb"]:
			_read_string(name.to_lower())
			return
		_add(name if KEYWORDS.has(name) else "NAME", name, name.length())
		_at = after
		return
	for length in [3, 2, 1]:
		var op := _text.substr(_at, length)
		if op.length() == length and OPERATORS.has(op):
			if length == 1 and not _bracket(op):
				return
			_add(op, op, length)
			_at += length
			return
	if c in SMART_QUOTES:
		_fail_here(1, "Typografická uvozovka %s." % c, "invalid character '%s' (U+%04X)" % [c, code],
			"Text piš do rovných uvozovek \"…\" nebo '…'.", "Write text in straight quotes \"…\" or '…'.")
	elif c == "!":
		_fail_here(1, "Vykřičník tu nic neznamená.", "invalid syntax", "Zápor se píše not, nerovnost !=.", "Write not for negation and != for inequality.")
	elif c == "?":
		_fail_here(1, "Otazník Python nezná.", "invalid syntax", "Podmíněný výraz se píše a if podmínka else b.", "Write a conditional expression as a if condition else b.")
	elif c == "$":
		_fail_here(1, "Znak $ Python nezná.", "invalid syntax", "Proměnnou piš jen jménem, v textu f\"{jmeno}\".", "Write just the variable name, in text f\"{name}\".")
	elif c == "\\":
		_fail_here(1, "Za zpětným lomítkem nesmí být nic.", "unexpected character after line continuation character",
			"Smaž znaky i mezery za \\ na konci řádku.", "Remove the characters and spaces after \\ at the end of the line.")
	else:
		_fail_here(1, "Neznámý znak '%s'." % c, "invalid character '%s' (U+%04X)" % [c, code], "Smaž ho nebo ho dej do uvozovek.", "Remove it or put it in quotes.")


## Hlídá páry závorek. false = chyba.
func _bracket(c: String) -> bool:
	if CLOSING.has(c):
		_open.append([c, _line, _column()])
		if _open.size() > MAX_NESTING:
			_fail_here(1, "Příliš mnoho závorek v sobě.", "too many nested parentheses", "Ulož část výrazu do proměnné.", "Store a part of the expression in a variable.")
			return false
	elif c == ")" or c == "]" or c == "}":
		if _open.is_empty():
			_fail_here(1, "Závorka '%s' nemá svou začínající." % c, "unmatched '%s'" % c, "Smaž ji, nebo doplň začínající.", "Remove it or add the opening one.")
			return false
		var last: Array = _open.pop_back()
		if CLOSING[last[0]] != c:
			_fail_here(1, "Závorka '%s' nepatří k '%s'." % [c, last[0]], "closing parenthesis '%s' does not match opening parenthesis '%s'" % [c, last[0]],
				"Závorku %s uzavři znakem %s." % [last[0], CLOSING[last[0]]], "Close %s with %s." % [last[0], CLOSING[last[0]]])
			return false
	return true


# ---------------------------------------------------------------- čísla

func _read_number() -> void:
	var text := _number.search(_text, _at).get_string()
	var after := _at + text.length()
	var next := _text[after] if after < _size else ""
	if next == "j" or next == "J":
		_fail_here(text.length() + 1, "Komplexní čísla hra neumí.", "complex numbers are not supported in the game",
			"Ulož reálnou a imaginární část zvlášť.", "Store the real and the imaginary part separately.")
		return
	if next != "" and (next == "_" or next >= "0" and next <= "9" or next.is_valid_identifier()):
		var word := _name.search(_text, after)
		if not (word != null and word.get_string() in ["and", "or", "if", "else", "in", "is", "for", "not"]):
			_fail_here(text.length() + 1, "Jméno nesmí začínat číslicí.", "invalid decimal literal",
				"Začni jméno písmenem, násobení piš hvězdičkou.", "Start the name with a letter, write multiplication with an asterisk.")
			return
	if _valid.search(text) == null:
		_fail_here(text.length(), "Neplatný zápis čísla.", "invalid number literal", "Podtržítko smí být jen mezi číslicemi.", "An underscore may only be between digits.")
		return
	var digits := text.replace("_", "")
	var value: Variant
	var base: int = {"0x": 16, "0b": 2, "0o": 8}.get(digits.left(2).to_lower(), 10)
	if base != 10:
		value = Numbers.from_base(digits.substr(2).to_lower(), base)
	elif digits.contains(".") or digits.to_lower().contains("e"):
		value = Num.parse(digits)
	elif digits.length() > 1 and digits[0] == "0" and digits.lstrip("0") != "":
		_fail_here(text.length(), "Celé číslo nesmí začínat nulou.",
			"leading zeros in decimal integer literals are not permitted; use an 0o prefix for octal integers", "Smaž nuly na začátku.", "Remove the zeros at the start.")
		return
	else:
		value = int(digits) if digits.length() < 19 else Numbers.trim(Big.from_digits(digits))
	_add("NUMBER", value, text.length())
	_at = after


# ---------------------------------------------------------------- texty

func _read_string(prefix: String) -> void:
	var line := _line
	var col := _column()
	var start := _at
	if prefix.contains("b"):
		_fail_here(prefix.length(), "Bajty b\"…\" hra neumí.", "bytes literals are not supported in the game", "Použij obyčejný text.", "Use a normal string.")
		return
	_at += prefix.length()
	var quote := _text[_at]
	if _text.substr(_at, 3) == quote.repeat(3):
		quote = quote.repeat(3)
	_at += quote.length()
	var raw := prefix.contains("r")
	var out: Variant = _read_fields(quote, raw, line, col) if prefix.contains("f") else _read_text(quote, raw, line, col, false)
	if failure.is_empty():
		tokens.append(["FSTRING" if prefix.contains("f") else "STRING", out, line, col, _at - start if line == _line else 1])


## Text do koncové uvozovky; v f-stringu i do první závorky {.
func _read_text(quote: String, raw: bool, line: int, col: int, fields: bool, spec := false) -> String:
	var parts := PackedStringArray()
	var from := _at
	while _at < _size:
		var c := _text[_at]
		if c == quote[0] and (quote.length() == 1 or _text.substr(_at, 3) == quote):
			parts.append(_text.substr(from, _at - from))
			if not fields:
				_at += quote.length()
			return "".join(parts)
		if c == "\n":
			if quote.length() == 1 or spec:
				break
			_new_line()
		elif c == "\\" and _at + 1 < _size:
			if raw:
				_at += 1
				if _text[_at] == "\n":
					_new_line()
				else:
					_at += 1
				continue
			parts.append(_text.substr(from, _at - from))
			parts.append(_read_escape())
			if not failure.is_empty():
				return ""
			from = _at
		elif fields and (c == "{" or c == "}"):
			if not spec and _text.substr(_at, 2) == c + c:
				parts.append(_text.substr(from, _at + 1 - from))
				_at += 2
				from = _at
				continue
			parts.append(_text.substr(from, _at - from))
			return "".join(parts)
		else:
			_at += 1
	var long := quote.length() == 3
	fail(line, col, 1, "SyntaxError", "Neukončený text.", "unterminated %s%sstring literal (detected at line %d)" % ["triple-quoted " if long else "", "f-" if fields else "", _line],
		"Doplň na konec %s." % quote, "Add %s at the end." % quote)
	return ""


## Zpětné lomítko a znaky za ním.
func _read_escape() -> String:
	var c := _text[_at + 1]
	if c == "\n":
		_at += 1
		_new_line()
		return ""
	if ESCAPES.has(c):
		_at += 2
		return ESCAPES[c]
	var code := -1
	if c >= "0" and c <= "7":
		var length := 1
		while length < 3 and _at + 1 + length < _size and _text[_at + 1 + length] >= "0" and _text[_at + 1 + length] <= "7":
			length += 1
		code = 0
		for i in length:
			code = code * 8 + _text.unicode_at(_at + 1 + i) - 48
		_at += 1 + length
	elif c == "x" or c == "u" or c == "U":
		var length: int = {"x": 2, "u": 4, "U": 8}[c]
		var digits := _text.substr(_at + 2, length)
		if digits.length() != length or not digits.is_valid_hex_number() or digits[0] in "+-":
			_fail_here(2 + length, "Za \\%s patří %d šestnáctkových číslic." % [c, length],
				"(unicode error) 'unicodeescape' codec can't decode bytes: truncated \\%s escape" % (c + "X".repeat(length)),
				"Zpětné lomítko v textu piš zdvojené: \\\\.", "Write a backslash in text doubled: \\\\.")
			return ""
		code = digits.hex_to_int()
		_at += 2 + length
	elif c == "N" and _at + 2 < _size and _text[_at + 2] == "{":
		var end := _text.find("}", _at)
		var name := _text.substr(_at + 3, end - _at - 3).to_upper() if end > 0 else ""
		if not CHARACTER_NAMES.has(name):
			_fail_here(3, "Znak se jménem „%s“ hra nezná." % name.left(40), "(unicode error) 'unicodeescape' codec can't decode bytes: unknown Unicode character name",
				"Napiš znak přímo nebo jeho číslo \\u….", "Write the character itself or its number \\u….")
			return ""
		code = CHARACTER_NAMES[name]
		_at = end + 1
	else:
		_at += 2                      # neznámá dvojice zůstane beze změny, jen CPython na ni upozorní
		return "\\" + c
	if code == 0 or code > 0x10FFFF or (code >= 0xD800 and code <= 0xDFFF):
		_fail_here(1, "Znak s číslem %d hra neumí." % code, "character number %d is not supported in the game" % code, "Použij jiný znak.", "Use another character.")
		return ""
	return String.chr(code)


## Části f-stringu: texty a slovníky {tokens, conversion, spec, debug, line, col}.
func _read_fields(quote: String, raw: bool, line: int, col: int, spec := false) -> Array:
	var parts := []
	while failure.is_empty():
		var text := _read_text(quote, raw, line, col, true, spec)
		if not failure.is_empty():
			break
		if text != "":
			parts.append(text)
		var c := _text[_at]
		if c == "{":
			parts.append(_read_field(quote, raw, line, col))
		elif c == "}":
			if spec:
				break
			_fail_here(1, "V f-stringu je } navíc.", "f-string: single '}' is not allowed", "Závorku v textu piš zdvojenou: }}.", "Write a brace in text doubled: }}.")
		else:
			if not spec:
				_at += quote.length()
			break
	return parts


func _read_field(quote: String, raw: bool, line: int, col: int) -> Dictionary:
	var field := {"line": _line, "col": _column(), "conversion": "", "spec": [], "debug": ""}
	var outer_tokens := tokens
	var outer_open := _open
	tokens = []
	_open = []
	_at += 1
	var from := _at
	while failure.is_empty():
		_skip_blanks()
		if _at >= _size:
			_fail_here(1, "V f-stringu chybí }.", "f-string: expecting '}'", "Doplň } za výraz.", "Add } after the expression.")
			break
		var c := _text[_at]
		if c == "\n":
			_new_line()
			continue
		if _open.is_empty():
			if c == "}" or c == ":" or (c == "!" and _text.substr(_at, 2) != "!="):
				break
			if c == "=" and _text.substr(_at, 2) != "==" and not tokens.is_empty():
				_at += 1
				_skip_blanks()
				if _at < _size and _text[_at] in "}:!":
					field.debug = _text.substr(from, _at - from)
					break
				_fail_here(1, "V f-stringu nejde přiřazovat.", "f-string: expecting '!', or ':', or '}'", "Pro porovnání použij ==.", "Use == to compare.")
				break
			if c == quote[0] and quote.length() == 1 and _is_closing(quote):
				_fail_here(1, "V f-stringu chybí }.", "f-string: expecting '}'", "Doplň } za výraz.", "Add } after the expression.")
				break
		_token()
	if failure.is_empty() and tokens.is_empty():
		_fail_here(1, "V {} chybí výraz.", "f-string: valid expression required before '}'", "Napiš do závorek proměnnou, nebo je zdvoj: {{}}.", "Put a variable in the braces or double them: {{}}.")
	_add("NEWLINE", null, 1)
	_add("END", null, 1)
	field.tokens = tokens
	tokens = outer_tokens
	_open = outer_open
	if not failure.is_empty():
		return field
	if _text[_at] == "!":
		field.conversion = _text.substr(_at + 1, 1)
		if not field.conversion in ["r", "s", "a"]:
			_fail_here(2, "Za ! patří r, s nebo a.", "f-string: invalid conversion character '%s': expected 's', 'r', or 'a'" % field.conversion, "Napiš třeba {x!r}.", "Write for example {x!r}.")
			return field
		_at += 2
	if _at < _size and _text[_at] == ":":
		_at += 1
		field.spec = _read_fields(quote, raw, line, col, true)
		if not failure.is_empty():
			return field
	elif field.debug != "" and field.conversion == "":
		field.conversion = "r"
	if _at >= _size or _text[_at] != "}":
		_fail_here(1, "V f-stringu chybí }.", "f-string: expecting '}'", "Doplň } za výraz.", "Add } after the expression.")
		return field
	_at += 1
	return field


## Je uvozovka koncem f-stringu? Od verze 3.12 smí být stejná i uvnitř závorek, rozhodne tedy zbytek řádku.
func _is_closing(quote: String) -> bool:
	var end := _text.find("\n", _at)
	var rest := _text.substr(_at + 1, (end if end >= 0 else _size) - _at - 1)
	return not rest.contains(quote)

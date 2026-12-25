extends RefCounted
## Rozdělí kód JavaScriptu na tokeny a spáruje závorky. Chyby hlásí přes report() interpretu a po první skončí.

const Num := preload("res://scripts/systems/lang/js_number.gd")

const Big := preload("res://scripts/systems/lang/js_bigint.gd")
const Regex := preload("res://scripts/systems/lang/js_regex.gd")
const Texts := preload("res://scripts/systems/lang/js_text.gd")

enum { NUMBER, TEXT, TEMPLATE, WORD, KEYWORD, PRIVATE, MARK, REGEX, END }

const KEYWORDS := ["break", "case", "catch", "class", "const", "continue", "debugger", "default", "delete", "do", "else",
	"enum", "export", "extends", "false", "finally", "for", "function", "if", "import", "in", "instanceof", "new", "null",
	"return", "super", "switch", "this", "throw", "true", "try", "typeof", "var", "void", "while", "with", "yield", "let",
	"static", "await", "implements", "interface", "package", "private", "protected", "public"]
## Od nejdelších, aby >>>= nevyšlo jako > a >>=.
const MARKS := [">>>=", "...", "===", "!==", "**=", "<<=", ">>=", ">>>", "&&=", "||=", "??=", "=>", "==", "!=", "<=", ">=",
	"&&", "||", "??", "?.", "++", "--", "+=", "-=", "*=", "/=", "%=", "&=", "|=", "^=", "<<", ">>", "**", "{", "}", "(", ")",
	"[", "]", ";", ",", "<", ">", "+", "-", "*", "/", "%", "&", "|", "^", "!", "~", "?", ":", "=", "."]
const CLOSING := {"(": ")", "[": "]", "{": "}"}
const ESCAPES := {"n": "\n", "t": "\t", "r": "\r", "b": "\b", "f": "\f", "v": "\v"}
const MAX_NESTING := 200


class Token extends RefCounted:
	var type: int
	var text: String                ## u textů už bez uvozovek a únikových znaků
	var number: Variant = 0.0       ## float, nebo BigInt
	var raw := ""                   ## kus šablony, jak je napsaný; u regulárního výrazu jeho přepínače
	var line: int
	var col: int
	var from: int
	var to: int
	var newline := false            ## před tokenem je konec řádku
	var match := -1                 ## u závorky číslo tokenu, který ji uzavírá
	var opens := false              ## první kus šablonového textu
	var last := true                ## u kusu šablony: tady text končí


var tokens: Array[Token] = []
var _rt
var _code := ""
var _at := 0
var _line := 1
var _line_start := 0
var _newline := false
var _open: Array = []               ## čísla tokenů otevřených závorek a šablon
var _opened := -1                   ## číslo otevírací závorky k té naposledy uzavřené
var _failed := false
var _marks := {}                    ## první znak -> operátory


func scan(code: String, rt) -> Array[Token]:
	_code = code
	_rt = rt
	for mark in MARKS:
		_marks.get_or_add(mark[0], []).append(mark)
	var reserved := Texts.find_reserved(code)
	if reserved >= 0:
		_line = code.count("\n", 0, reserved) + 1
		_line_start = code.rfind("\n", reserved) + 1
		_at = reserved
		_fail(1, "character", "Tenhle zvláštní znak (U+%X) tady nejde použít." % code.unicode_at(reserved), "This special character (U+%X) cannot be used here." % code.unicode_at(reserved), "Smaž ho.", "Delete it.")
	while not _failed:
		_skip_blank()
		if _failed or _at >= _code.length():
			break
		_next()
	if not _failed and not _open.is_empty():
		_unclosed(tokens[_open.back()])
	_add(END, "", _at)
	return tokens


func _add(type: int, text: String, from: int) -> Token:
	var token := Token.new()
	token.type = type
	token.text = text
	token.from = from
	token.to = _at
	token.line = _line
	token.col = from - _line_start + 1
	token.newline = _newline
	_newline = false
	tokens.append(token)
	return token


func _fail(length: int, code: String, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	if not _failed:
		_failed = true
		_rt.report(_line, _at - _line_start + 1, length, code, cs, en, hint_cs, hint_en)


func _skip_blank() -> void:
	var size := _code.length()
	while _at < size:
		var c := _code.unicode_at(_at)
		if c == 10:
			_at += 1
			_line += 1
			_line_start = _at
			_newline = true
		elif c == 32 or c == 9 or c == 13 or c == 11 or c == 12 or c == 0xA0 or c == 0xFEFF:
			_at += 1
		elif c == 47 and _at + 1 < size and _code.unicode_at(_at + 1) == 47:
			var end := _code.find("\n", _at)
			_at = end if end >= 0 else size
		elif c == 47 and _at + 1 < size and _code.unicode_at(_at + 1) == 42:
			var end := _code.find("*/", _at + 2)
			if end < 0:
				_fail(2, "comment", "Komentář /* není ukončený.", "The comment /* is never closed.", "Doplň na konec */.", "Add */ at the end.")
				return
			for i in range(_at, end):
				if _code.unicode_at(i) == 10:
					_line += 1
					_line_start = i + 1
					_newline = true
			_at = end + 2
		else:
			return


func _next() -> void:
	var from := _at
	var c := _code[_at]
	if _starts_name(c):
		var word := _word()
		_add(KEYWORD if word in KEYWORDS else WORD, word, from)
	elif c >= "0" and c <= "9" or (c == "." and _at + 1 < _code.length() and _code[_at + 1] >= "0" and _code[_at + 1] <= "9"):
		_number()
	elif c == '"' or c == "'":
		_text(c)
	elif c == "`":
		_open_template()
	elif c == "#" and _at + 1 < _code.length() and _starts_name(_code[_at + 1]):
		_at += 1
		var word := _word()
		_add(PRIVATE, "#" + word, from)
	elif c == "}" and not _open.is_empty() and tokens[_open.back()].type == TEMPLATE:
		_at += 1
		_template(tokens[_open.back()])
	else:
		_mark(c)


static func _starts_name(c: String) -> bool:
	var code := c.unicode_at(0)
	if code < 128:
		return (code >= 97 and code <= 122) or (code >= 65 and code <= 90) or code == 95 or code == 36
	return c.is_valid_unicode_identifier()


func _word() -> String:
	var from := _at
	_at += 1
	while _at < _code.length():
		var c := _code.unicode_at(_at)
		if not ((c >= 97 and c <= 122) or (c >= 65 and c <= 90) or (c >= 48 and c <= 57) or c == 95 or c == 36
				or (c >= 128 and c != 0xA0 and ("a" + _code[_at]).is_valid_unicode_identifier())):
			break
		_at += 1
	return _code.substr(from, _at - from)


func _number() -> void:
	var from := _at
	var base := 10
	if _code[_at] == "0" and _at + 1 < _code.length():
		base = {"x": 16, "b": 2, "o": 8}.get(_code[_at + 1].to_lower(), 10)
	var digits := ""
	var value := 0.0
	if base != 10:
		_at += 2
		digits = _digits(base)
		for digit in digits:
			value = value * base + Num.DIGITS.find(digit.to_lower())
	else:
		digits = _digits(10)
		if digits.length() > 1 and digits[0] == "0":
			_at = from
			_fail(digits.length(), "number", "Celé číslo nesmí začínat nulou.", "A whole number must not start with zero.", "Napiš %s." % digits.lstrip("0"), "Write %s." % digits.lstrip("0"))
			return
		if _at < _code.length() and _code[_at] == ".":
			_at += 1
			digits += "." + _digits(10)
		if _at < _code.length() and _code[_at] in ["e", "E"]:
			_at += 1
			var sign_text := ""
			if _at < _code.length() and _code[_at] in ["+", "-"]:
				sign_text = _code[_at]
				_at += 1
			var exponent := _digits(10)
			if exponent.is_empty():
				digits = ""
			digits += "e" + sign_text + exponent
		value = Num.parse(digits)
	var text := _code.substr(from, _at - from)
	if _at < _code.length() and _code[_at] == "n":
		var whole: Variant = Big.from_text(_code.substr(from, 2) + digits if base != 10 else digits)
		if whole != null and not digits.is_empty():
			_at += 1
			_add(NUMBER, text + "n", from).number = whole
			return
	if digits.trim_prefix(".").is_empty() or digits.begins_with("e") or (_at < _code.length() and (_starts_name(_code[_at]) or (_code[_at] >= "0" and _code[_at] <= "9"))):
		_at = from
		_fail(text.length() + 1, "number", "Tohle není platné číslo ani jméno: %s" % (text + _code.substr(from + text.length(), 1)),
			"This is not a valid number or name: %s" % (text + _code.substr(from + text.length(), 1)), "Jméno nesmí začínat číslicí.", "A name must not start with a digit.")
		return
	_add(NUMBER, text, from).number = value


func _digits(base: int) -> String:
	var out := ""
	while _at < _code.length():
		var c := _code[_at]
		if c == "_" and not out.is_empty() and _at + 1 < _code.length() and Num.DIGITS.left(base).contains(_code[_at + 1].to_lower()):
			_at += 1
			continue
		if not Num.DIGITS.left(base).contains(c.to_lower()):
			break
		out += c
		_at += 1
	return out


func _text(quote: String) -> void:
	var from := _at
	_at += 1
	var out := ""
	var plain := _at                ## začátek ještě nepřepsaného úseku
	while true:
		if _at >= _code.length() or _code[_at] == "\n":
			_at = from
			_fail(1, "text", "Text není ukončený.", "The text is never closed.", "Doplň na konec textu %s." % quote, "Add %s at the end of the text." % quote)
			return
		var c := _code[_at]
		if c == quote:
			break
		if c == "\\":
			out += _code.substr(plain, _at - plain) + _escape()
			if _failed:
				return
			plain = _at
		else:
			_at += 1
	out += _code.substr(plain, _at - plain)
	_at += 1
	_add(TEXT, Texts.mended(out), from)


## Únikový znak; _at stojí na zpětném lomítku a skončí za ním.
func _escape() -> String:
	var size := _code.length()
	var c := _code[_at + 1] if _at + 1 < size else ""
	if c == "\n":
		_at += 2
		_line += 1
		_line_start = _at
		return ""
	if c == "u" or c == "x":
		var hex := ""
		var length := 4
		if c == "x":
			hex = _code.substr(_at + 2, 2)
			length = 4
		elif _at + 2 < size and _code[_at + 2] == "{":
			var end := _code.find("}", _at)
			hex = _code.substr(_at + 3, end - _at - 3) if end > 0 and end - _at <= 9 else ""
			length = hex.length() + 4
		else:
			hex = _code.substr(_at + 2, 4) if _at + 6 <= size else ""
			length = 6
		var value := hex.hex_to_int() if hex.is_valid_hex_number() else -1
		if value < 0 or value > 0x10FFFF or hex[0] in ["-", "+"] or (c == "x" and hex.length() < 2) or Texts.is_reserved(value):
			_fail(2, "text", "Únikový znak \\%s tady nejde přečíst." % c, "The escape \\%s cannot be read here." % c, "Piš třeba \\u0041 nebo znak napiš přímo.", "Write for example \\u0041, or type the character itself.")
			return ""
		_at += length
		return Texts.from_code(value)
	if c == "0" and not (_at + 2 < size and _code[_at + 2] >= "0" and _code[_at + 2] <= "9"):
		_at += 2
		return Texts.from_code(0)
	if c >= "0" and c <= "9":
		_fail(2, "text", "Únikový znak \\%s tady nejde použít." % c, "The escape \\%s cannot be used here." % c, "Zpětné lomítko v textu se píše \\\\.", "A backslash in a text is written as \\\\.")
		return ""
	_at += 2
	return ESCAPES.get(c, c)


func _open_template() -> void:
	_at += 1
	_template(null)


## Kus šablonového textu do ${ nebo do zpětné uvozovky. opening je první kus téže šablony.
func _template(opening: Token) -> void:
	var from := _at - 1
	var line := _line
	var col := from - _line_start + 1
	var out := ""
	var plain := _at
	while true:
		if _at >= _code.length():
			var first := opening if opening != null else null
			_line = first.line if first != null else line
			_line_start = 0
			_at = (first.col if first != null else col) - 1
			_fail(1, "text", "Šablonový text není ukončený.", "The template text is never closed.", "Doplň na konec zpětnou uvozovku `.", "Add a backtick ` at the end.")
			return
		var c := _code[_at]
		if c == "`" or (c == "$" and _at + 1 < _code.length() and _code[_at + 1] == "{"):
			break
		if c == "\\":
			out += _code.substr(plain, _at - plain) + _escape()
			if _failed:
				return
			plain = _at
			continue
		_at += 1
		if c == "\n":
			_line += 1
			_line_start = _at
	out += _code.substr(plain, _at - plain)
	var ends := _code[_at] == "`"
	_at += 1 if ends else 2
	var token := _add(TEMPLATE, Texts.mended(out), from)
	token.line = line
	token.col = col
	token.last = ends
	token.raw = _code.substr(from + 1, _at - from - (2 if ends else 3))
	token.opens = opening == null
	if opening != null:
		opening.match = tokens.size() - 1
		_open.pop_back()
	if not ends:
		_push(tokens.size() - 1)


func _push(index: int) -> void:
	_open.append(index)
	if _open.size() > MAX_NESTING:
		_at = tokens[index].from
		_fail(1, "nesting", "Závorky jsou vnořené příliš hluboko.", "The brackets are nested too deeply.", "Rozděl kód do proměnných a funkcí.", "Split the code into variables and functions.")


func _mark(c: String) -> void:
	var from := _at
	if c == "/" and _regex_here():
		_regex()
		return
	for mark: String in _marks.get(c, []):
		if _code.substr(_at, mark.length()) == mark:
			# a?.5:b je podmíněný výraz, ne řetěz ?.
			if mark == "?." and _at + 2 < _code.length() and _code[_at + 2] >= "0" and _code[_at + 2] <= "9":
				continue
			_at += mark.length()
			_add(MARK, mark, from)
			if CLOSING.has(mark):
				_push(tokens.size() - 1)
			elif mark in [")", "]", "}"]:
				_close(mark)
			return
	if c in ["„", "“", "”", "‚", "‘", "’"]:
		_fail(1, "character", "Tyhle uvozovky JavaScript nezná: %s" % c, "JavaScript does not know these quotes: %s" % c, "Použij rovné uvozovky \" nebo '.", "Use straight quotes \" or '.")
	else:
		_fail(1, "character", "Znak %s sem nepatří." % c, "The character %s does not belong here." % c, "Smaž ho, nebo ho dej do textu v uvozovkách.", "Delete it, or put it inside a quoted text.")


func _regex() -> void:
	var from := _at
	var in_class := false
	var end := _at + 1
	while end < _code.length() and _code[end] != "\n" and (in_class or _code[end] != "/"):
		if _code[end] == "\\":
			end += 1
		elif _code[end] == "[":
			in_class = true
		elif _code[end] == "]":
			in_class = false
		end += 1
	if end >= _code.length() or _code[end] == "\n":
		_fail(1, "regex", "Regulární výraz není ukončený.", "The regular expression is never closed.", "Doplň na konec /. Dělení potřebuje číslo i vlevo.", "Add / at the end. A division needs a number on its left.")
		return
	var pattern := _code.substr(from + 1, end - from - 1)
	_at = end + 1
	var flags := ""
	while _at < _code.length() and (_starts_name(_code[_at]) or (_code[_at] >= "0" and _code[_at] <= "9")):
		flags += _code[_at]
		_at += 1
	var problem := Regex.problem(pattern, flags)
	if not problem.is_empty():
		_at = from
		_fail(end - from + 1 + flags.length(), "regex", "Regulární výraz je zapsaný špatně: %s." % problem[1], "The regular expression is wrong: %s." % problem[2])
		return
	_add(REGEX, pattern, from).raw = flags


func _regex_here() -> bool:
	if tokens.is_empty():
		return true
	var last := tokens.back() as Token
	if last.type == KEYWORD:
		return not last.text in ["this", "super", "null", "true", "false"]
	if last.text == ")" and last.type == MARK and _opened > 0:
		# Za if (…), while (…) a for (…) začíná příkaz, dělit tam nejde.
		var member := _opened > 1 and tokens[_opened - 2].text in [".", "?."]
		return tokens[_opened - 1].type == KEYWORD and tokens[_opened - 1].text in ["if", "while", "for"] and not member
	return last.type == MARK and not last.text in [")", "]", "}", "++", "--"]


func _close(mark: String) -> void:
	var token := tokens.back() as Token
	if _open.is_empty():
		_at = token.from
		_fail(1, "bracket", "Závorka %s je tu navíc." % mark, "There is an extra bracket %s." % mark, "Chybí k ní otevírací závorka, nebo ji smaž.", "Its opening bracket is missing, or delete it.")
		return
	var opening := tokens[_open.back()]
	if opening.type == TEMPLATE or CLOSING[opening.text] != mark:
		_unclosed(opening, token)
		return
	opening.match = tokens.size() - 1
	_opened = _open.pop_back()


## Neuzavřená závorka; found je jiná závorka, která na jejím místě stojí.
func _unclosed(opening: Token, found: Token = null) -> void:
	if _failed:
		return
	_failed = true
	var closing: String = "}" if opening.type == TEMPLATE else CLOSING[opening.text]
	var name := "${" if opening.type == TEMPLATE else opening.text
	var at := found if found != null else opening
	_rt.report(at.line, at.col, 1, "bracket", "Závorka %s z řádku %d není uzavřená." % [name, opening.line], "The bracket %s from line %d is not closed." % [name, opening.line],
		"Doplň %s%s." % [closing, " před %s" % found.text if found != null else ""], "Add %s%s." % [closing, " before %s" % found.text if found != null else ""])

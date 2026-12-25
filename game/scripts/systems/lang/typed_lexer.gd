extends RefCounted
## Rozdělí kód C# nebo Javy na slova a znaky. Vložené výrazy v $"…" se rozdělí rovnou na místě, aby chyba uvnitř
## ukazovala na správný sloupec.

const Num = preload("res://scripts/systems/lang/js_number.gd")
const PATTERN := r"""\G(?:[ \t\r\f]+|\n|//[^\n]*|/\*|[\p{L}_][\p{L}\p{N}_]*|0[xX][a-fA-F0-9_]*[lLuU]{0,2}|0[bB][01_]*[lLuU]{0,2}|(?:\d[\d_]*(?:\.\d[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?\d+)?[lLdDfFmMuU]{0,2}|\?\?=|>>>=|<<=|\.\.\.|\.\.|\+\+|--|=>|->|::|\?\?|\?\.(?!\d)|&&|\|\||[-+*/%!=<>&|^]=|<<|.)"""
const JAVA_KEYWORDS := ["abstract", "assert", "boolean", "break", "byte", "case", "catch", "char", "class", "const", "continue",
	"default", "do", "double", "else", "enum", "extends", "final", "finally", "float", "for", "goto", "if", "implements", "import",
	"instanceof", "int", "interface", "long", "native", "new", "package", "private", "protected", "public", "return", "short",
	"static", "strictfp", "super", "switch", "synchronized", "this", "throw", "throws", "transient", "try", "void", "volatile",
	"while", "true", "false", "null", "_"]
const CSHARP_KEYWORDS := ["abstract", "as", "base", "bool", "break", "byte", "case", "catch", "char", "checked", "class", "const",
	"continue", "decimal", "default", "delegate", "do", "double", "else", "enum", "event", "explicit", "extern", "false", "finally",
	"fixed", "float", "for", "foreach", "goto", "if", "implicit", "in", "int", "interface", "internal", "is", "lock", "long",
	"namespace", "new", "null", "object", "operator", "out", "override", "params", "private", "protected", "public", "readonly",
	"ref", "return", "sbyte", "sealed", "short", "sizeof", "stackalloc", "static", "string", "struct", "switch", "this", "throw",
	"true", "try", "typeof", "uint", "ulong", "unchecked", "unsafe", "ushort", "using", "virtual", "void", "volatile", "while"]
const MAX_NESTING := 120
const MAX_BRACKETS := 150

enum {WORD, KEYWORD, NUMBER, TEXT, CHAR, HOLES, MARK, END}


class Token extends RefCounted:
	var s := ""
	var kind := MARK
	var l := 1
	var c := 1
	var stop := 0                   ## pozice za slovem v původním textu
	var value: Variant = null
	var type := ""


static var _shapes := RegEx.create_from_string(PATTERN)
static var _keywords := {true: _set_of(JAVA_KEYWORDS), false: _set_of(CSHARP_KEYWORDS)}

var rt: RefCounted
var java := false
var bad := false
var tokens: Array[Token] = []
var index := 0
var _code := ""
var _line := 1
var _line_start := 0


static func _set_of(words: Array) -> Dictionary:
	var out := {}
	for word in words:
		out[word] = true
	return out


# ---------------------------------------------------------------- hlášky

func fail(t: Token, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	if not bad:
		if hint_cs == "":
			hint_cs = "Zkontroluj zápis na označeném místě."
			hint_en = "Check the code at the marked place."
		rt.report(t.l, t.c, maxi(t.s.length(), 1), "syntax", cs, en, hint_cs, hint_en)
	bad = true


func fail_at(pos: int, length: int, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	var t := _token(MARK, "x".repeat(length), pos)
	fail(t, cs, en, hint_cs, hint_en)


# ---------------------------------------------------------------- rozdělení textu

func lex(code: String) -> void:
	_code = code
	_line = 1
	_line_start = 0
	_scan(0, false)
	var end := _token(END, "", mini(code.length(), code.length()))
	tokens.append(end)


func _token(kind: int, s: String, pos: int) -> Token:
	var t := Token.new()
	t.kind = kind
	t.s = s
	t.l = _line
	t.c = pos - _line_start + 1
	t.stop = pos + s.length()
	return t


## Čte od pos; uvnitř vloženého výrazu skončí před }, : nebo na konci textu. Vrací, kde skončil.
func _scan(pos: int, hole: bool) -> int:
	var words: Dictionary = _keywords[java]
	var depth := 0
	var size := _code.length()
	while pos < size and not bad:
		var ch := _code[pos]
		if hole and depth == 0 and (ch == "}" or (ch == ":" and _code.substr(pos, 2) != "::")):
			return pos
		if ch == '"' or ch == "'" or (not java and (ch == "$" or ch == "@")):
			var after := _quoted(pos)
			if after > pos:
				pos = after
				continue
		var found := _shapes.search(_code, pos)
		if found == null or found.get_end() <= pos:
			fail_at(pos, 1, "Neznámý znak.", "Unknown character.")
			break
		var s := found.get_string()
		if ch == "\n":
			_line += 1
			_line_start = pos + 1
		elif ch == "#" and not java and _code.substr(_line_start, pos - _line_start).strip_edges() == "":
			var end := _code.find("\n", pos)      # #region, #nullable a podobné řádky
			pos = size if end < 0 else end
			continue
		elif s == "/*":
			var end := _code.find("*/", pos + 2)
			if end < 0:
				fail_at(pos, 2, "Komentáři chybí konec */.", "The comment is missing its closing */.", "Doplň */.", "Add */.")
				break
			_count_lines(pos, end)
			pos = end + 2
			continue
		elif ch != " " and ch != "\t" and ch != "\r" and ch != "\f" and not s.begins_with("//"):
			var t := _token(MARK, s, pos)
			if ch == "_" or s.is_valid_unicode_identifier():
				t.kind = KEYWORD if words.has(s) else WORD
			elif ch.is_valid_int() or (ch == "." and s.length() > 1 and s[1].is_valid_int()):
				_number(t, _code.substr(pos + s.length(), 1))
			elif ch in "([{":
				depth += 1
				if depth > MAX_BRACKETS:         # hned, hledání konce závorek by u takového kódu trvalo dlouho
					fail(t, "Kód je příliš vnořený.", "The code is nested too deeply.", "Rozděl ho na menší části.", "Split it into smaller parts.")
			elif ch in ")]}":
				depth -= 1
			elif s.length() == 1 and not ch in ".,;:?=<>+-*/%&|^!~@":
				fail(t, "Znak „%s“ sem nepatří." % s, "The character '%s' does not belong here." % s, "Smaž ho.", "Delete it.")
			tokens.append(t)
		pos += s.length()
	return pos


func _count_lines(from: int, to: int) -> void:
	var at := _code.find("\n", from)
	while at >= 0 and at < to:
		_line += 1
		_line_start = at + 1
		at = _code.find("\n", at + 1)


func _number(t: Token, next: String) -> void:
	var s := t.s.to_lower().replace("_", "")
	t.kind = NUMBER
	if next != "" and next.is_valid_unicode_identifier():
		fail(t, "Číslo a jméno se nesmí spojit.", "A number and a name cannot be joined.", "Jméno nesmí začínat číslicí.", "A name cannot start with a digit.")
		return
	var hexadecimal := s.begins_with("0x")
	var binary := s.begins_with("0b")
	var body := s.substr(2) if hexadecimal or binary else s
	var suffix := ""
	var letters := "lu" if hexadecimal or binary else ("lfd" if java else "lufdm")
	while body != "" and body[-1] in letters:
		suffix = body[-1] + suffix
		body = body.left(-1)
	if java and "u" in suffix or suffix.length() > 1 and suffix not in ["ul", "lu"] or body == "" or (java and "m" in body):
		fail(t, "Takhle se číslo nepíše.", "This is not a valid number.")
		return
	var real := not (hexadecimal or binary) and (suffix in ["f", "d", "m"] or "." in body or "e" in body)
	if real:
		if suffix == "m":
			t.type = "decimal"
			t.value = body
			return
		t.type = "float" if suffix == "f" else "double"
		t.value = Num.parse(body)
		if not is_finite(t.value):
			fail(t, "Číslo je mimo rozsah %s." % t.type, "The number is outside the range of %s." % t.type)
		return
	if java and body.length() > 1 and body[0] == "0" and not (hexadecimal or binary):
		body = body.lstrip("0")
		var octal := 0
		for digit in body:
			if digit > "7":
				fail(t, "Číslo s nulou na začátku je v osmičkové soustavě.", "A number starting with zero is octal.", "Smaž nulu na začátku.", "Remove the leading zero.")
				return
			octal = octal * 8 + int(digit)
		t.type = "long" if suffix == "l" else "int"
		t.value = octal
		return
	var digits := body.lstrip("0")
	var limit := 16 if hexadecimal else (64 if binary else 19)
	if digits.length() > limit or (not hexadecimal and not binary and digits.length() == 19 and digits > "9223372036854775808"):
		fail(t, "Číslo je příliš velké.", "The number is too large.", "Vejde se nejvýš 9223372036854775807.", "The largest value is 9223372036854775807.")
		return
	var value := 0
	if hexadecimal:
		for digit in digits:
			value = (value << 4) | digit.hex_to_int()
	elif binary:
		for digit in digits:
			value = (value << 1) | int(digit)
	else:
		if digits == "9223372036854775808":
			t.type = "min_long"         # platí jen se znaménkem minus
			t.value = -9223372036854775807 - 1
			if java and suffix != "l":
				fail(t, "Číslo je mimo rozsah int.", "The number is outside the int range.", "Pro long přidej L.", "Add L for long.")
			return
		value = digits.to_int()
	t.value = value
	if suffix == "l":
		t.type = "long"
	elif suffix == "u":
		t.type = "uint" if value >= 0 and value <= 4294967295 else "ulong"
	elif suffix != "":
		t.type = "ulong"
	elif java:
		t.type = "int"
		if value < 0 or value > 4294967295 or (value > 2147483648 and not (hexadecimal or binary)):
			fail(t, "Číslo je mimo rozsah int.", "The number is outside the int range.", "Pro long přidej L.", "Add L for long.")
		elif hexadecimal or binary:
			t.value = value - 4294967296 if value > 2147483647 else value
		elif value == 2147483648:
			t.type = "min_int"          # platí jen se znaménkem minus
	elif value < 0:
		t.type = "ulong"
	else:
		t.type = "int" if value <= 2147483647 else ("uint" if value <= 4294967295 else "long")


# ---------------------------------------------------------------- texty a znaky

## Text nebo znak na pozici pos. Vrací pozici za ním, nebo pos, když tu žádný nezačíná.
func _quoted(pos: int) -> int:
	var ch := _code[pos]
	if ch == "'":
		return _character(pos)
	var at := pos
	var holes := false
	var verbatim := false
	while not java and at < _code.length() and _code[at] in "$@":
		if _code[at] == "$":
			holes = true
		else:
			verbatim = true
		at += 1
	if at >= _code.length() or _code[at] != '"':
		if verbatim and not holes and at < _code.length() and at == pos + 1:
			var found := _shapes.search(_code, at)           # @class je jméno
			if found != null and found.get_string().is_valid_unicode_identifier():
				tokens.append(_token(WORD, found.get_string(), pos))
				return found.get_end()
		return pos
	var t := _token(HOLES if holes else TEXT, _code.substr(pos, at + 1 - pos), pos)
	if (_code[pos] + _code[pos + 1] == "$$" or at - pos > 2) and _code.substr(at, 3) != '"""':
		fail(t, "Před uvozovku patří jen jeden znak $.", "Only one $ belongs before the quote.", "Napiš $\"…\".", "Write $\"…\".")
		return at
	if _code.substr(at, 3) == '"""':
		return _raw(t, at, pos)
	var parts := []
	var text := ""
	at += 1
	while true:
		if at >= _code.length() or (_code[at] == "\n" and not verbatim):
			t.s = _code.substr(pos, mini(at, _code.length()) - pos)
			fail(t, "Textu chybí koncová uvozovka.", "The text is missing its closing quote.", "Doplň \" na konec textu.", "Add \" at the end of the text.")
			return at
		var c := _code[at]
		if c == '"':
			if verbatim and _code.substr(at, 2) == '""':
				text += '"'
				at += 2
				continue
			break
		if c == "\n":
			_line += 1
			_line_start = at + 1
		if c == "\\" and not verbatim:
			var step := _escape(at)
			if bad:
				return at
			text += step[0]
			at = step[1]
			continue
		if holes and c in "{}":
			if _code.substr(at, 2) == c + c:
				text += c
				at += 2
				continue
			if c == "}":
				fail_at(at, 1, "Závorka } nemá začátek.", "The bracket } has no opening bracket.", "Samotnou závorku v $\"…\" piš dvakrát.", "Write a plain bracket in $\"…\" twice.")
				return at
			parts.append(text)
			text = ""
			at = _hole(parts, at)
			if bad:
				return at
			continue
		text += c
		at += 1
	return _finish(t, parts, text, pos, at + 1)


func _finish(t: Token, parts: Array, text: String, from: int, to: int) -> int:
	t.s = _code.substr(from, to - from)
	if t.kind == HOLES:
		parts.append(text)
		t.value = parts
	else:
		t.value = text
	t.stop = to
	tokens.append(t)
	return to


## Vložený výraz: do parts přidá {tokens, format}.
func _hole(parts: Array, at: int) -> int:
	var outside := tokens
	tokens = []
	var open := _token(MARK, "{", at)
	var end := _scan(at + 1, true)
	var format := ""
	var inside := tokens
	tokens = outside
	if bad:
		return end
	if end < _code.length() and _code[end] == ":":
		var close := _code.find("}", end)
		format = _code.substr(end + 1, close - end - 1) if close >= 0 else ""
		end = close if close >= 0 else _code.length()
	if end >= _code.length():
		fail(open, "Vloženému výrazu chybí }.", "The inserted expression is missing }.", "Doplň }.", "Add }.")
		return end
	inside.append(_token(END, "", end))
	parts.append({"tokens": inside, "format": format})
	return end + 1


## Textový blok Javy nebo surový text C#.
func _raw(t: Token, at: int, from: int) -> int:
	var quotes := 3
	while not java and at + quotes < _code.length() and _code[at + quotes] == '"':
		quotes += 1
	var close := '"'.repeat(quotes)
	var start := at + quotes
	var end := _code.find(close, start)
	while java and end > 0 and _code[end - 1] == "\\":
		end = _code.find(close, end + 1)
	if end < 0:
		fail(t, "Textu chybí koncové uvozovky.", "The text is missing its closing quotes.", "Doplň %s." % close, "Add %s." % close)
		return _code.length()
	var body := _code.substr(start, end - start)
	var many := "\n" in body
	if java and not many:
		fail(t, "Textový blok začíná na novém řádku.", "A text block starts on a new line.", "Za \"\"\" odřádkuj.", "Start a new line after \"\"\".")
		return end
	if t.kind == HOLES:
		return _raw_holes(t, body, start, from, end + quotes)
	if many:
		_count_lines(from, end)
		body = _dedent(body, java)
	if java:
		var text := ""
		var saved := [_code, _line, _line_start]
		_code = body
		var i := 0
		while i < body.length() and not bad:
			if body[i] == "\\":
				var step := _escape(i)
				text += step[0] if not step.is_empty() else ""
				i = step[1] if not step.is_empty() else body.length()
			else:
				text += body[i]
				i += 1
		_code = saved[0]
		body = text
	return _finish(t, [], body, from, end + quotes)


func _raw_holes(t: Token, body: String, start: int, from: int, to: int) -> int:
	var parts := []
	var indent := ""
	if "\n" in body:
		indent = body.substr(body.rfind("\n") + 1)
	var text := ""
	var at := start
	var stop := start + body.length()
	while at < stop and not bad:
		if _code[at] == "{":
			parts.append(text)
			text = ""
			at = _hole(parts, at)
			continue
		if _code[at] == "\n":
			_line += 1
			_line_start = at + 1
			if text != "" or not parts.is_empty():
				text += "\n"
			at += 1
			if _code.substr(at, indent.length()) == indent:
				at += indent.length()
			continue
		text += _code[at]
		at += 1
	if "\n" in body:
		text = text.trim_suffix("\n")
	return _finish(t, parts, text, from, to)


## Odebere společné odsazení. Java zachová poslední konec řádku, C# ne.
func _dedent(body: String, keep_end: bool) -> String:
	var lines := body.split("\n")
	lines.remove_at(0)
	var least := 1 << 20
	for i in lines.size():
		if lines[i].strip_edges() != "" or i == lines.size() - 1:
			least = mini(least, lines[i].length() - lines[i].strip_edges(true, false).length())
	for i in lines.size():
		lines[i] = lines[i].substr(least) if lines[i].strip_edges() != "" else ""
		if keep_end:
			lines[i] = lines[i].strip_edges(false, true) if not lines[i].ends_with("\\") else lines[i]
	var last := lines[-1]
	if last == "" and not keep_end:
		lines.remove_at(lines.size() - 1)
	return "\n".join(lines)


func _character(pos: int) -> int:
	var t := _token(CHAR, "'", pos)
	var at := pos + 1
	var text := ""
	while at < _code.length() and _code[at] != "'" and _code[at] != "\n":
		if _code[at] == "\\":
			var step := _escape(at)
			if bad:
				return at
			text += step[0] if step[0] != "" else char(0xE000)
			at = step[1]
		else:
			text += _code[at]
			at += 1
	t.s = _code.substr(pos, at + 1 - pos)
	if at >= _code.length() or _code[at] == "\n":
		fail(t, "Znaku chybí koncový apostrof.", "The character is missing its closing quote.", "Znak piš jako 'a'.", "Write a character as 'a'.")
		return at
	if text.length() != 1:
		fail(t, "Mezi apostrofy patří právě jeden znak.", "Exactly one character belongs between the single quotes.",
			"Text piš do uvozovek \"…\".", "Write text in double quotes \"…\".")
		return at
	t.value = text.unicode_at(0) if text.unicode_at(0) != 0xE000 else 0
	t.stop = at + 1
	tokens.append(t)
	return at + 1


## Únikový znak na pozici at: [text, pozice za ním].
func _escape(at: int) -> Array:
	var c := _code.substr(at + 1, 1)
	var simple := {"n": "\n", "t": "\t", "r": "\r", "\"": "\"", "'": "'", "\\": "\\", "b": char(8), "f": char(12)}
	if java:
		simple["s"] = " "
		simple["\n"] = ""
	else:
		simple.merge({"a": char(7), "v": char(11), "e": char(27)})
	if simple.has(c):
		return [simple[c], at + 2]
	if c == "0" and not java:
		return ["", at + 2]
	if java and c >= "0" and c <= "7" and c != "":
		var end := at + 1
		var value := 0
		while end < _code.length() and end < at + 4 and _code[end] >= "0" and _code[end] <= "7" and value * 8 + int(_code[end]) < 256:
			value = value * 8 + int(_code[end])
			end += 1
		return [char(value) if value else "", end]
	if c == "u" or (c == "x" and not java) or (c == "U" and not java):
		var start := at + 2
		while java and _code.substr(start, 1) == "u":
			start += 1
		var length := 8 if c == "U" else 4
		var digits := ""
		while digits.length() < length and _code.substr(start + digits.length(), 1).is_valid_hex_number():
			digits += _code[start + digits.length()]
		if digits != "" and (digits.length() == length or c == "x"):
			var value := digits.hex_to_int()
			if value >= 0xD800 and value < 0xDC00:       # dvojice zastupuje jeden znak
				var second := _code.substr(start + digits.length(), 6)
				if second.begins_with("\\u") and second.substr(2).is_valid_hex_number():
					value = 0x10000 + ((value - 0xD800) << 10) + (second.substr(2).hex_to_int() - 0xDC00)
					return [char(value), start + digits.length() + 6]
			if value > 0 and (value < 0xD800 or value > 0xDFFF) and value < 0x110000:
				return [char(value), start + digits.length()]
			return ["", start + digits.length()]
	fail_at(at, 2, "Neznámý únikový znak \\%s." % c, "Unknown escape sequence \\%s." % c, "Zpětné lomítko v textu piš dvakrát: \\\\.", "Write a backslash in text twice: \\\\.")
	return ["", at + 2]


# ---------------------------------------------------------------- čtení slov

func here(offset := 0) -> Token:
	return tokens[clampi(index + offset, 0, tokens.size() - 1)]


func peek(offset := 0) -> String:
	if bad:
		return ""
	var t := tokens[mini(index + offset, tokens.size() - 1)]
	return t.s if t.kind != TEXT and t.kind != CHAR and t.kind != HOLES else "\""


func take() -> Token:
	var t := here()
	index += 1
	return t


func eat(s: String) -> bool:
	if bad or peek() != s:
		return false
	index += 1
	return true


func need(s: String) -> void:
	if not eat(s):
		missing(s)


func missing(s: String) -> void:
	var t := here()
	if index > 0 and (s == ";" or t.kind == END or here(-1).l < t.l):
		var last := here(-1)
		t = Token.new()
		t.l = last.l
		t.c = last.c + last.s.length()
		if "\n" in last.s:
			t.l += last.s.count("\n")
			t.c = last.s.length() - last.s.rfind("\n")
	fail(t, "Chybí „%s“." % s, "Missing '%s'." % s, "Doplň %s." % s, "Add %s." % s)


func is_word(offset := 0) -> bool:
	return here(offset).kind == WORD and not bad


## Jméno, které si zvolil hráč.
func ident() -> String:
	var t := here()
	if t.kind == WORD:
		index += 1
		return t.s
	if t.kind == KEYWORD:
		fail(t, "Slovo %s patří jazyku, jméno z něj být nemůže." % t.s, "%s is a reserved word, it cannot be a name." % t.s,
			"Zvol jiné jméno.", "Choose another name.")
	elif t.kind == NUMBER:
		fail(t, "Tady patří jméno, ne číslo.", "A name belongs here, not a number.", "Jméno začíná písmenem.", "A name starts with a letter.")
	else:
		var last := here(-1) if index > 0 else t
		if t.kind == END or last.l < t.l:
			var place := Token.new()
			place.l = last.l
			place.c = last.c + last.s.length()
			t = place
		fail(t, "Chybí název.", "Expected a name.", "Doplň jméno.", "Add a name.")
	return ""

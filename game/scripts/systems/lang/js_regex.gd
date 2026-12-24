extends RefCounted
## Regulární výrazy JavaScriptu nad třídou RegEx z Godotu (PCRE). Zápis se nejdřív ověří a přeloží: co obě řeči chápou
## jinak (\d, \s, \b, ., ^, $, prázdný odkaz na skupinu, [^]), se rozepíše přesně podle JavaScriptu.
## PCRE počítá pokusy pro každé místo textu zvlášť, takže .*x by nad dlouhým textem hledalo minuty. Začátek hledání proto
## posouvá sám výraz (\G…*?\K) a strop pokusů platí pro celé hledání.
## Bez přepínače u hledá JavaScript po 16bitových kódech; text i zápis se na ně převedou přes Texts.split_halves.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Texts := preload("res://scripts/systems/lang/js_text.gd")

const FLAGS := "dgimsuvy"
const WORD := "A-Za-z0-9_"
const NOT_WORD := "\\x{0}-/:-@\\x5b-\\x5e\\x60{-\\x{10ffff}"
const NOT_DIGIT := "\\x{0}-/:-\\x{10ffff}"
const SPACE := "\\x09-\\x0d\\x20\\x{a0}\\x{1680}\\x{2000}-\\x{200a}\\x{2028}\\x{2029}\\x{202f}\\x{205f}\\x{3000}\\x{feff}"
const NOT_SPACE := "\\x{0}-\\x08\\x0e-\\x1f\\x21-\\x{9f}\\x{a1}-\\x{167f}\\x{1681}-\\x{1fff}\\x{200b}-\\x{2027}\\x{202a}-\\x{202e}\\x{2030}-\\x{205e}\\x{2060}-\\x{2fff}\\x{3001}-\\x{fefe}\\x{ff00}-\\x{10ffff}"
const LINE_END := "\\n\\r\\x{2028}\\x{2029}"
const CONTROLS := {"n": "\\n", "r": "\\r", "t": "\\t", "v": "\\x0b", "f": "\\f"}
## Strop pokusů napoprvé, podruhé…, a kolik kroků další pokus stojí; potom se hledání vzdá.
const TRIES := {1000: 0, 4000: 15, 20000: 100, 200000: 700, 2000000: 3000}
const MAX_KEPT := 200               ## kolik přeložených výrazů si běh pamatuje
const MAX_PATTERN := 5000           ## nejdelší zápis; delší by se překládal příliš dlouho


const DOUBLED := "&!#$%*+,.:;<=>?@^`~"  ## s přepínačem v nesmí stát v [ ] dvakrát za sebou

## Hotový výraz. Hledá se vždy celým výrazem, nebo (pro příznak y) jen od daného místa.
class Translated extends RefCounted:
	var start := ""                 ## nastavení na začátku výrazu
	var body := ""
	var groups := 0
	var names := {}                 ## jméno skupiny -> číslo
	var global := false
	var sticky := false
	var unicode := false
	var plain := false              ## bez opakování a skupin, na každém místě skončí po pár znacích
	var looks := false              ## opakování za sebou a výhled (?=…), jehož průchod se do pokusů nepočítá
	var repeats_group := false      ## odkaz na skupinu, ten porovnává celý její text
	var _made := {}

	func regex(limit: int, at_start: bool) -> RegEx:
		var key := limit * 2 + int(at_start)
		if not _made.has(key):
			# Druhá možnost uspěje na konci textu, když první nenajde nic. Bez výsledku tak zůstane jen vyčerpaný strop.
			var shape := "\\G(?:%s|())" if at_start else ("%s|(?![\\x{0}-\\x{10ffff}])()" if plain else "\\G[\\x{0}-\\x{10ffff}]*?\\K(?:%s|\\z())")
			_made[key] = RegEx.create_from_string("(*LIMIT_MATCH=%d)(*NO_AUTO_POSSESS)%s%s" % [limit, start, shape % body], false)
		return _made[key]


# ---------------------------------------------------------------- překlad zápisu

var _text := ""
var _i := 0
var _out := ""
var _unicode := false
var _sets := false                  ## přepínač v: v hranatých závorkách mají některé znaky další význam
var _multiline := false
var _dot_all := false
var _groups := 0
var _names := {}
var _error: Array = []
var _open := 0


## Chyba v zápisu jako [zpráva Node, česky, anglicky], jinak prázdné pole.
static func problem(pattern: String, flags: String) -> Array:
	for i in flags.length():
		if not FLAGS.contains(flags[i]) or flags.find(flags[i]) != i or (flags.contains("u") and flags.contains("v")):
			return ["Invalid flags supplied to RegExp constructor '%s'" % flags, "přepínače %s neplatí" % flags, "the flags %s are not valid" % flags]
	if flags.contains("d"):
		return ["Invalid flags supplied to RegExp constructor '%s'" % flags, "přepínač d s pozicemi skupin tady neumím", "the flag d with group positions is not supported here"]
	var reader := new()
	reader._translate(pattern, flags)
	if reader._error.is_empty() and not reader._engine(flags).regex(1000, false).is_valid():
		reader._fail("Invalid regular expression", "tenhle zápis neumím", "this pattern is not supported")
	if not reader._error.is_empty():
		reader._error[0] = "Invalid regular expression: /%s/%s: %s" % [pattern, flags, reader._error[0]]
	return reader._error


static func compile(pattern: String, flags: String) -> Translated:
	var reader := new()
	reader._translate(pattern, flags)
	return reader._engine(flags)


func _engine(flags: String) -> Translated:
	var out := Translated.new()
	var start := ""
	if flags.contains("i"):
		for i in _text.length():
			if _text.unicode_at(i) > 127 or _text[i] == "\\":
				start = "(*UTF)(*UCP)"
				break
		start += "(?i)"
	out.start = start
	out.body = "(?:%s)" % _out
	var repeats := _text.contains("*") or _text.contains("+") or _text.contains("{")
	out.plain = not (repeats or _text.length() > 60 or _text.contains("(") or _text.contains("?") or _text.contains("|"))
	out.looks = repeats and (_out.contains("(?=") or _out.contains("(?!"))
	out.repeats_group = _out.contains("(?(")
	out.unicode = _unicode
	out.groups = _groups
	out.names = _names
	out.global = flags.contains("g")
	out.sticky = flags.contains("y")
	return out


func _fail(message: String, cs: String, en: String) -> void:
	if _error.is_empty():
		_error = [message, cs, en]
	_i = _text.length()


func _peek(offset := 0) -> String:
	return _text[_i + offset] if _i + offset < _text.length() else ""


func _translate(pattern: String, flags: String) -> void:
	_sets = flags.contains("v")
	_unicode = flags.contains("u") or _sets
	_text = pattern if _unicode else Texts.split_units(pattern)
	_multiline = flags.contains("m")
	_dot_all = flags.contains("s")
	_find_groups()
	var number := 0
	var repeatable := false         ## před místem je něco, co jde opakovat
	var stack := []                 ## otevřené skupiny: jde je opakovat?
	while _i < _text.length():
		var c := _text[_i]
		_i += 1
		match c:
			"\\":
				if _i >= _text.length():
					_fail("\\ at end of pattern", "na konci je samotné \\", "there is a lone \\ at the end")
					return
				repeatable = _escape()
			"[":
				_class()
				repeatable = true
			"(":
				repeatable = false
				if _peek() == "?":
					var opening := _group_start()
					stack.append(not opening in ["(?=", "(?!", "(?<=", "(?<!"])
					if opening == "(":
						number += 1
					_out += opening
				else:
					stack.append(true)
					_out += "("
			")":
				if stack.is_empty():
					_fail("Unmatched ')'", "závorka ) je navíc", "there is an extra )")
					return
				repeatable = stack.pop_back()
				_out += ")"
			"|":
				_out += "|"
				repeatable = false
			"*", "+", "?":
				if not repeatable:
					_nothing_to_repeat()
					return
				_out += c
				_lazy()
				repeatable = false
			"{":
				var count := _count()
				if count.is_empty():
					if _unicode:
						_fail("Lone quantifier brackets" if repeatable else "Nothing to repeat", "{ potřebuje zpětné lomítko: \\{", "{ needs a backslash: \\{")
					_out += "\\{"
					repeatable = true
				elif not repeatable:
					_nothing_to_repeat()
					return
				else:
					_out += count
					_lazy()
					repeatable = false
			".":
				_out += "[\\x{0}-\\x{10ffff}]" if _dot_all else "[^%s]" % LINE_END
				repeatable = true
			"^":
				_out += "(?<![^%s])" % LINE_END if _multiline else "\\A"
				repeatable = false
			"$":
				_out += "(?![^%s])" % LINE_END if _multiline else "\\z"
				repeatable = false
			_:
				if _unicode and c in ["]", "}"]:
					_fail("Lone quantifier brackets", "%s potřebuje zpětné lomítko: \\%s" % [c, c], "%s needs a backslash: \\%s" % [c, c])
				_out += _literal(c.unicode_at(0))
				repeatable = true
	if not stack.is_empty():
		_fail("Unterminated group", "chybí závorka )", "a ) is missing")


func _nothing_to_repeat() -> void:
	_fail("Nothing to repeat", "před *, + nebo ? není co opakovat", "there is nothing to repeat before *, + or ?")


func _lazy() -> void:
	if _peek() == "?":
		_i += 1
		_out += "?"


static func _literal(code: int) -> String:
	code = Texts.stored(code)
	return String.chr(code) if (code >= 48 and code <= 57) or (code >= 65 and code <= 90) or (code >= 97 and code <= 122) else "\\x{%x}" % code


## Spočítá skupiny předem, protože odkaz \2 smí stát i před druhou skupinou.
func _find_groups() -> void:
	var in_class := false
	var i := 0
	while i < _text.length():
		var c := _text[i]
		if c == "\\":
			i += 1
		elif in_class:
			in_class = c != "]"
		elif c == "[":
			in_class = true
		elif c == "(":
			var named := _text.substr(i + 1, 2) == "?<" and not _text.substr(i + 3, 1) in ["=", "!"]
			if named or _text.substr(i + 1, 1) != "?":
				_groups += 1
			if named:
				var end := _text.find(">", i)
				var name := _text.substr(i + 3, end - i - 3) if end > 0 else ""
				if not name.replace("$", "_").is_valid_unicode_identifier():
					_fail("Invalid capture group name", "jméno skupiny není platné", "the name of the group is not valid")
				elif _names.has(name):
					_fail("Duplicate capture group name", "skupina %s je tu dvakrát" % name, "the group %s is here twice" % name)
				_names[name] = _groups
		i += 1


## Začátek závorky s otazníkem, _i stojí na něm.
func _group_start() -> String:
	for opening in ["?:", "?=", "?!", "?<=", "?<!"]:
		if _text.substr(_i, opening.length()) == opening:
			_i += opening.length()
			return "(" + opening
	if _peek(1) == "<":
		_i = _text.find(">", _i) + 1
		return "("
	var end := _i + 1
	while end < _text.length() and _text[end] in ["i", "m", "s", "-"]:
		end += 1
	if end > _i + 1 and _text.substr(end, 1) == ":" and _text.substr(_i + 1, end - _i - 1) in ["i", "-i"]:
		var opening := "(" + _text.substr(_i, end - _i + 1)
		_i = end + 1
		return opening
	_fail("Invalid group", "závorce (? chybí platné pokračování", "the bracket (? has no valid continuation")
	return "("


## {2}, {2,} nebo {2,5} za otevírací závorkou; jinak prázdný text a nic nepřečte.
func _count() -> String:
	var end := _text.find("}", _i)
	var parts := _text.substr(_i, end - _i).split(",") if end > 0 else PackedStringArray()
	if parts.is_empty() or parts.size() > 2 or not _is_number(parts[0]) or (parts.size() == 2 and not parts[1].is_empty() and not _is_number(parts[1])):
		return ""
	if parts.size() == 2 and not parts[1].is_empty() and parts[1].to_int() < parts[0].to_int():
		_fail("numbers out of order in {} quantifier", "v { } je první číslo větší než druhé", "the first number in { } is larger than the second")
	_i = end + 1
	return "{%s}" % ",".join(parts)


static func _is_number(text: String) -> bool:
	return not text.is_empty() and text.length() < 7 and text.is_valid_int() and not text[0] in ["+", "-"]


## Únikový znak mimo hranaté závorky, _i stojí za lomítkem. Vrací, jestli ho jde opakovat.
func _escape() -> bool:
	var c := _peek()
	match c:
		"d": _out += "[0-9]"
		"D": _out += "[^0-9]"
		"w": _out += "[%s]" % WORD
		"W": _out += "[^%s]" % WORD
		"s": _out += "[%s]" % SPACE
		"S": _out += "[^%s]" % SPACE
		"b", "B":
			var before := ["(?<=[%s])" % WORD, "(?<![%s])" % WORD]
			var after := ["(?=[%s])" % WORD, "(?![%s])" % WORD]
			var other := 1 if c == "b" else 0
			_out += "(?:%s%s|%s%s)" % [before[0], after[other], before[1], after[1 - other]]
			_i += 1
			return false
		"k":
			if _names.is_empty() and not _unicode:
				_out += "k"
			else:
				var end := _text.find(">", _i)
				var name := _text.substr(_i + 2, end - _i - 2) if _peek(1) == "<" and end > 0 else ""
				if not _names.has(name):
					_fail("Invalid named reference" if name.is_empty() else "Invalid named capture referenced", "\\k potřebuje jméno skupiny: \\k<jmeno>", "\\k needs the name of a group: \\k<name>")
					return true
				_out += "(?(%d)\\%d)" % [_names[name], _names[name]]
				_i = end
		_:
			if c >= "1" and c <= "9":
				var end := _i
				while end < _text.length() and _text[end] >= "0" and _text[end] <= "9":
					end += 1
				var number := _text.substr(_i, end - _i).to_int()
				if number > _groups:
					_fail("Invalid escape", "skupina \\%d neexistuje" % number, "there is no group \\%d" % number)
					return true
				_out += "(?(%d)(?:\\g{%d}))" % [number, number]
				_i = end
				return true
			if c in ["p", "P"] and _unicode:
				_out += _property()
				return true
			_out += _literal(_escaped_code())
			return true
	_i += 1
	return true


## \p{L}, \p{Lu}, \p{Script=Latin}…
func _property() -> String:
	var kind := _peek()
	var end := _text.find("}", _i)
	var name := _text.substr(_i + 2, end - _i - 2) if _peek(1) == "{" and end > 0 else ""
	name = name.get_slice("=", 1) if name.begins_with("Script=") or name.begins_with("sc=") or name.begins_with("General_Category=") else name
	name = {"Letter": "L", "Uppercase_Letter": "Lu", "Lowercase_Letter": "Ll", "Number": "N", "Decimal_Number": "Nd", "Punctuation": "P", "Symbol": "S",
		"Separator": "Z", "Mark": "M"}.get(name, name)
	if name.is_empty() or not name.replace("_", "").is_valid_ascii_identifier():
		_fail("Invalid property name", "\\p potřebuje druh znaku, třeba \\p{L}", "\\p needs a kind of character, for example \\p{L}")
		return ""
	_i = end + 1
	return "\\%s{%s}" % [kind, name]


## Kód jednoho znaku zapsaného za lomítkem; _i skončí za ním.
func _escaped_code() -> int:
	var c := _peek()
	_i += 1
	match c:
		"n": return 10
		"r": return 13
		"t": return 9
		"v": return 11
		"f": return 12
		"0": return 0
		"c":
			if _peek().to_lower() >= "a" and _peek().to_lower() <= "z" and not _peek().is_empty():
				_i += 1
				return _text.unicode_at(_i - 1) % 32
			_i -= 1
			return 92
		"x":
			return _hex(2, c)
		"u":
			if _peek() == "{" and _unicode:
				var end := _text.find("}", _i)
				var digits := _text.substr(_i + 1, end - _i - 1) if end > 0 else ""
				if digits.is_valid_hex_number() and digits.hex_to_int() <= 0x10FFFF:
					_i = end + 1
					return digits.hex_to_int()
				_fail("Invalid Unicode escape", "\\u{…} potřebuje číslo znaku", "\\u{…} needs a character number")
				return 0
			var code := _hex(4, c)
			if _unicode and code >= 0xD800 and code < 0xDC00 and _peek() == "\\" and _peek(1) == "u":
				var from := _i
				_i += 2
				var low := _hex(4, c)
				if low >= 0xDC00 and low < 0xE000:
					return 0x10000 + ((code - 0xD800) << 10) + low - 0xDC00
				_i = from
			return code
	if _unicode and not "^$\\.*+?()[]{}|/-".contains(c):
		_fail("Invalid escape", "\\%s tu nemá význam" % c, "\\%s has no meaning here" % c)
	return c.unicode_at(0)


func _hex(count: int, letter: String) -> int:
	var digits := _text.substr(_i, count)
	if digits.length() < count or not digits.is_valid_hex_number() or digits[0] in ["-", "+"]:
		if _unicode:
			_fail("Invalid Unicode escape", "za \\%s chybí číslo znaku" % letter, "the character number after \\%s is missing" % letter)
		return letter.unicode_at(0)
	_i += count
	return digits.hex_to_int()


func _class() -> void:
	var negative := _peek() == "^"
	if negative:
		_i += 1
	var out := ""
	while _peek() != "]":
		if _i >= _text.length():
			_fail("Unterminated character class", "chybí závorka ]", "a ] is missing")
			return
		var from: Variant = _class_atom()
		if _peek() == "-" and _peek(1) != "]" and _i + 1 < _text.length():
			_i += 1
			var to: Variant = _class_atom()
			if from is int and to is int:
				if from > to:
					_fail("Range out of order in character class", "rozsah v [ ] je obráceně", "a range in [ ] is the wrong way round")
				out += "\\x{%x}-\\x{%x}" % [Texts.stored(from) if from > 0 else 0, Texts.stored(to)] + ("\\x{e7ff}" if from == 0 else "")
				continue
			out += _class_part(from) + "\\x{2d}" + _class_part(to)
		else:
			out += _class_part(from)
	_i += 1
	if out.is_empty():
		_out += "[\\x{0}-\\x{10ffff}]" if negative else "(?!)"
	else:
		_out += "[%s%s]" % ["^" if negative else "", out]


static func _class_part(atom: Variant) -> String:
	return "\\x{%x}" % Texts.stored(atom) if atom is int else atom


## Kód znaku, nebo text množiny jako \d.
func _class_atom() -> Variant:
	var c := _peek()
	_i += 1
	if c != "\\":
		if _sets and ("()[]{}/-|".contains(c) or (DOUBLED.contains(c) and _peek() == c)):
			_fail("Invalid character in character class", "s přepínačem v potřebuje %s v [ ] zpětné lomítko, počítání s množinami znaků tady neumím" % c,
				"with the flag v, %s inside [ ] needs a backslash; operations with character sets are not supported here" % c)
		return c.unicode_at(0) if not c.is_empty() else 0
	c = _peek()
	if _sets and not c.is_empty() and (DOUBLED + "-").contains(c):
		_i += 1
		return c.unicode_at(0)
	var sets := {"d": "0-9", "D": NOT_DIGIT, "w": WORD, "W": NOT_WORD, "s": SPACE, "S": NOT_SPACE, "b": 8}
	if sets.has(c):
		_i += 1
		return sets[c]
	if c in ["p", "P"] and _unicode:
		return _property()
	return _escaped_code() if not c.is_empty() else 0


# ---------------------------------------------------------------- objekt RegExp

static func create(rt, pattern: String, flags: String) -> V.JsRegExp:
	var key := pattern + "/" + flags
	if not rt._patterns.has(key):
		if rt._patterns.size() >= MAX_KEPT:
			rt._patterns.clear()
		rt._patterns[key] = compile(pattern, flags)
	var out := V.JsRegExp.new(rt.Builtins.REGEXP)
	out.source = pattern
	out.flags = flags
	out.engine = rt._patterns[key]
	out.hidden = {"lastIndex": 0.0}
	rt._heap.append(out)
	return out


## RegExp(zápis, přepínače) za běhu.
static func build(rt, args: Array, proto: V.JsObject) -> Variant:
	var from: Variant = args[0] if not args.is_empty() else null
	var pattern: String = from.source if from is V.JsRegExp else ("" if from == null else rt.to_text(from))
	var given: Variant = args[1] if args.size() > 1 else null
	var flags: String = rt.to_text(given) if given != null else (from.flags if from is V.JsRegExp else "")
	if rt._failed or not rt.charge(pattern.length() * 32):
		return null
	if pattern.length() > MAX_PATTERN:
		rt.abort("Regulární výraz je příliš dlouhý, nejvýš smí mít %d znaků." % MAX_PATTERN, "The regular expression is too long; the limit is %d characters." % MAX_PATTERN)
		return null
	pattern = pattern.replace("\n", "\\n") if not pattern.is_empty() else "(?:)"
	var clean := ""
	for i in pattern.length():
		clean += "\\/" if pattern[i] == "/" and (i == 0 or pattern[i - 1] != "\\") and not from is V.JsRegExp else pattern[i]
	var wrong := problem(pattern, flags) if not rt._patterns.has(clean + "/" + flags) else []
	if not wrong.is_empty():
		rt.throw_js("SyntaxError", wrong[0], "Regulární výraz je zapsaný špatně: %s." % wrong[1], "The regular expression is wrong: %s." % wrong[2])
		return null
	var out := create(rt, clean, "".join(Array(FLAGS.split("")).filter(func(flag): return flags.contains(flag))))
	out.proto = proto
	return out


## Text, ve kterém se hledá: bez přepínače u je každý znak nad U+FFFF rozdělený na dvě půlky.
static func _subject(rt, re: V.JsRegExp, text: String) -> String:
	return text if re.engine.unicode else Texts.split_halves(rt, text)


## Pozice v prohledávaném textu na pozici JavaScriptu.
static func _units(re: V.JsRegExp, subject: String, at: int) -> float:
	return float(Texts.to_units(subject, at) if re.engine.unicode else at)


## Kus prohledávaného textu, ve kterém půlky vedle sebe zase tvoří jeden znak.
static func _piece(re: V.JsRegExp, subject: String, text: String, piece: String) -> String:
	return piece if re.engine.unicode or subject.length() == text.length() else Texts.join_halves(piece)


## Najde výraz od pozice from (počítané po znacích Godotu), nebo vrátí null.
static func _find(rt, re: V.JsRegExp, text: String, from: int, sticky := false) -> RegExMatch:
	if from > text.length() or rt._failed or not rt.tick():
		return null
	var engine: Translated = re.engine
	var left := text.length() - from
	if engine.looks and not rt.charge(left * left >> 11):
		return null
	var weight := 1 + left / 1024 if engine.repeats_group else 1
	for tries: int in TRIES:
		if not rt.charge(TRIES[tries] * 32):
			return null
		var found: RegExMatch = engine.regex(maxi(tries / weight, 1000), sticky).search(text, from)
		if found != null:
			var missing := found.get_start(engine.groups + 1) >= 0
			if engine.plain:
				rt.charge((left if missing else found.get_start() - from) >> 2)
			return found if not missing else null
	rt.abort("Regulární výraz /%s/ zkouší příliš mnoho možností." % re.source, "The regular expression /%s/ tries too many possibilities." % re.source,
		"Vyhni se opakování v opakování, třeba (a+)+.", "Avoid a repetition inside a repetition, such as (a+)+.")
	return null


## Všechny výskyty od pozice from.
static func _find_all(rt, re: V.JsRegExp, text: String, from := 0) -> Array:
	var out := []
	var sticky: bool = re.engine.sticky
	while rt.fits_items(out.size() + 1):
		var found := _find(rt, re, text, from, sticky)
		if found == null:
			break
		out.append(found)
		from = found.get_end() if found.get_end() > found.get_start() else found.get_end() + 1
	return out if not rt._failed else []


## Text skupiny, nebo undefined, když se nepoužila. Skupina 0 je celý nález.
static func _group(re: V.JsRegExp, subject: String, text: String, found: RegExMatch, at: int) -> Variant:
	return _piece(re, subject, text, found.get_string(at)) if found.get_start(at) >= 0 else null


static func _all_groups(rt, re: V.JsRegExp, subject: String, text: String, found: RegExMatch) -> Array:
	rt.charge(re.engine.groups * 16 + found.get_end() - found.get_start())
	return range(re.engine.groups + 1).map(func(i): return _group(re, subject, text, found, i))


static func _named(rt, re: V.JsRegExp, groups: Array) -> Variant:
	if re.engine.names.is_empty():
		return null
	var out: V.JsObject = rt.new_object()
	out.proto = null
	for name in re.engine.names:
		out.props[name] = groups[re.engine.names[name]]
	return out


## Pole, které vrací exec: celý text, skupiny a k tomu index, input a groups.
static func _match_object(rt, re: V.JsRegExp, subject: String, text: String, found: RegExMatch) -> V.JsArray:
	var groups := _all_groups(rt, re, subject, text, found)
	var out: V.JsArray = rt.new_array(groups)
	out.props = {"index": _units(re, subject, found.get_start()), "input": text, "groups": _named(rt, re, groups)}
	return out


## Kde má hledání začít: s příznakem g nebo y od lastIndex. -1 znamená až za koncem textu.
static func _start(rt, re: V.JsRegExp, subject: String) -> int:
	var from: int = maxi(rt.to_whole(re.hidden["lastIndex"]), 0)
	if from > (Texts.length(subject) if re.engine.unicode else subject.length()):
		return -1
	return Texts.from_units(subject, from) if re.engine.unicode else from


## Další výskyt; s příznakem g nebo y pokračuje od lastIndex.
static func _step(rt, re: V.JsRegExp, subject: String) -> RegExMatch:
	var moves: bool = re.engine.global or re.engine.sticky
	var from := _start(rt, re, subject) if moves else 0
	var found: RegExMatch = _find(rt, re, subject, from, re.engine.sticky) if from >= 0 else null
	if moves and not rt._failed:
		re.hidden["lastIndex"] = _units(re, subject, found.get_end()) if found != null else 0.0
	return found


static func exec(rt, re: V.JsRegExp, text: String) -> Variant:
	var subject := _subject(rt, re, text)
	var found := _step(rt, re, subject)
	return _match_object(rt, re, subject, text, found) if found != null else V.NULL


static func test(rt, re: V.JsRegExp, text: String) -> bool:
	return _step(rt, re, _subject(rt, re, text)) != null


static func find_first(rt, re: V.JsRegExp, text: String) -> float:
	var subject := _subject(rt, re, text)
	var found := _find(rt, re, subject, 0, re.engine.sticky)
	return _units(re, subject, found.get_start()) if found != null else -1.0


static func match_text(rt, re: V.JsRegExp, text: String) -> Variant:
	if not re.engine.global:
		return exec(rt, re, text)
	re.hidden["lastIndex"] = 0.0
	var subject := _subject(rt, re, text)
	var all := _find_all(rt, re, subject)
	return rt.new_array(all.map(func(found): return _group(re, subject, text, found, 0))) if not all.is_empty() else V.NULL


static func match_all(rt, re: V.JsRegExp, text: String) -> Variant:
	if not re.engine.global:
		rt.throw_js("TypeError", "String.prototype.matchAll called with a non-global RegExp argument", "matchAll potřebuje výraz s přepínačem g.", "matchAll needs an expression with the flag g.",
			"Napiš /…/g.", "Write /…/g.")
		return null
	var subject := _subject(rt, re, text)
	var from := _start(rt, re, subject)
	var out := []
	for found in (_find_all(rt, re, subject, from) if from >= 0 else []):
		out.append(_match_object(rt, re, subject, text, found))
		if rt._failed:
			return null
	return rt.Builtins.new_iterator(rt, "RegExp String Iterator", rt.new_array(out), "values")


static func replace(rt, re: V.JsRegExp, text: String, by: Variant) -> Variant:
	var pattern: String = "" if by is V.JsFunction else rt.to_text(by)
	var subject := _subject(rt, re, text)
	var all: Array = []
	if re.engine.global:
		all = _find_all(rt, re, subject)
		re.hidden["lastIndex"] = 0.0
	else:
		var found := _step(rt, re, subject) if re.engine.sticky else _find(rt, re, subject, 0)
		all = [found] if found != null else []
	if all.is_empty():
		return text if not rt._failed else null
	var out := ""
	var done := 0
	for found: RegExMatch in all:
		var piece := pattern
		if by is V.JsFunction:
			var groups := _all_groups(rt, re, subject, text, found)
			var args := groups + [_units(re, subject, found.get_start()), text]
			if not re.engine.names.is_empty():
				args.append(_named(rt, re, groups))
			piece = rt.to_text(rt.call_function(by, null, args))
		elif pattern.contains("$"):
			piece = Texts.expand(rt, pattern, func(mark: String) -> Variant: return _mark(re, subject, found, mark))
		out += subject.substr(done, found.get_start() - done) + piece
		done = found.get_end()
		if rt._failed or not rt.charge_text(out.length()) or not rt.tick() or not rt.fits_text(out):
			return null
	out += subject.substr(done)
	if not rt.fits_text(out):
		return null
	return Texts.mend(rt, out) if subject.length() == text.length() else Texts.join_halves(out)


## Zástupné znaky v náhradě: $1, $<jméno>, $&, $`, $' a $$. Viz Texts.expand.
static func _mark(re: V.JsRegExp, subject: String, found: RegExMatch, mark: String) -> Variant:
	match mark[0]:
		"$": return ["$", 1]
		"&": return [found.get_string(), 1]
		"`": return [subject.left(found.get_start()), 1]
		"'": return [subject.substr(found.get_end()), 1]
		"<":
			var end := mark.find(">")
			if re.engine.names.is_empty() or end < 0:
				return null
			var name := mark.substr(1, end - 1)
			return [found.get_string(re.engine.names[name]) if re.engine.names.has(name) else "", end + 1]
	for count: int in [2, 1]:
		var digits := mark.left(count)
		if digits.length() == count and digits.is_valid_int() and not digits[0] in ["-", "+"] and int(digits) > 0 and int(digits) <= re.engine.groups:
			return [found.get_string(int(digits)), count]
	return null


## Nejvýš limit částí.
static func split(rt, re: V.JsRegExp, text: String, limit: int) -> Array:
	if text.is_empty():
		return [] if _find(rt, re, text, 0) != null else [""]
	var subject := _subject(rt, re, text)
	var out := []
	var from := 0
	var at := 0
	while at < subject.length() and out.size() < limit and rt.fits_items(out.size() + 1):
		var found := _find(rt, re, subject, at)
		if found == null or found.get_start() >= subject.length():
			break
		if found.get_end() == from:
			at = maxi(found.get_start(), at) + 1
			continue
		out.append(_piece(re, subject, text, subject.substr(from, found.get_start() - from)))
		if re.engine.groups > 0:
			out.append_array(_all_groups(rt, re, subject, text, found).slice(1))
		from = found.get_end()
		at = from
	out.append(_piece(re, subject, text, subject.substr(from)))
	return out


# ---------------------------------------------------------------- metody RegExp.prototype

static func arg(args: Array, at: int) -> Variant:
	return args[at] if at < args.size() else null


static func regexp_exec(rt, this: V.JsRegExp, args: Array) -> Variant:
	var text: String = rt.to_text(arg(args, 0))
	return exec(rt, this, text) if not rt._failed else null


static func regexp_test(rt, this: V.JsRegExp, args: Array) -> Variant:
	var text: String = rt.to_text(arg(args, 0))
	return test(rt, this, text) if not rt._failed else null


static func regexp_toString(_rt, this: V.JsRegExp, _args: Array) -> Variant:
	return "/%s/%s" % [this.source, this.flags]


## Vlastnosti jako source, flags nebo global.
static func regexp_property(_rt, this: V.JsRegExp, _args: Array, what: String) -> Variant:
	match what:
		"source": return this.source
		"flags": return this.flags
	return this.flags.contains({"global": "g", "ignoreCase": "i", "multiline": "m", "dotAll": "s", "unicode": "u", "sticky": "y", "hasIndices": "d"}[what])

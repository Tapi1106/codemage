extends RefCounted
## Modul re nad výrazy PCRE2 z Godotu. RegEx.search vrátí null, i když jen došel limit hledání. Aby se to nespletlo
## s "nenalezeno", má každý výraz navíc větev, která uspěje na konci textu: když chybí i ona, došel limit.

const O := preload("res://scripts/systems/lang/py_objects.gd")
const Base := preload("res://scripts/systems/lang/py_type_object.gd")
const FAIL := O.FAIL
const FLAGS := {"A": 256, "ASCII": 256, "I": 2, "IGNORECASE": 2, "M": 8, "MULTILINE": 8, "S": 16, "DOTALL": 16, "X": 64, "VERBOSE": 64, "U": 32, "UNICODE": 32}
const LIMITS: Array[int] = [5000, 150000, 2000000]     ## kolik pokusů smí hledání udělat; další stupeň stojí víc kroků
const PRICES: Array[int] = [0, 1500, 80000]
const END := "konec_textu_hry"

static var PATTERN := O.builtin("Pattern", null, "re")
static var MATCH := O.builtin("Match", null, "re")
static var _cache := {}             ## [výraz, příznaky] -> Pattern
static var _reference := RegEx.create_from_string("\\\\(?:g<([^>]*)>|([0-9][0-9]?)|([abfnrtv\\\\])|([a-zA-Z]))")


class Pattern extends O.Obj:
	var source := ""
	var flags := 0
	var groups := 0
	var names := {}                 ## jméno skupiny -> číslo
	var made := {}                  ## [tvar, stupeň limitu] -> RegEx
	var repeats := false            ## má opakování, takže hledání může být kvadratické


class Match extends O.Obj:
	var of: Pattern
	var found: RegExMatch
	var text := ""
	var pos := 0

	func group(i: int) -> Variant:
		return found.get_string(i) if found.get_start(i) >= 0 else null


static func content(rt: Object) -> Dictionary:
	var out := {}
	out.merge(FLAGS)
	out["Pattern"] = PATTERN
	out["Match"] = MATCH
	for name: String in ["search", "match", "fullmatch", "findall", "finditer"]:
		out[name] = O.native(name, func(inner, a, k):
			var pattern: Variant = compile(inner, a[0], Base.option(a, 2, k, "flags", 0))
			return pattern if pattern is Vector2i else _METHODS[name].call(inner, [pattern, a[1]], null), 2, 3, ["flags"])
	out["compile"] = O.native("compile", func(inner, a, k): return compile(inner, a[0], Base.option(a, 1, k, "flags", 0)), 1, 2, ["flags"])
	for name: String in ["sub", "subn"]:
		out[name] = O.native(name, func(inner, a, k):
			var pattern: Variant = compile(inner, a[0], Base.option(a, 4, k, "flags", 0))
			return pattern if pattern is Vector2i else _substitute(inner, [pattern, a[1], a[2], Base.option(a, 3, k, "count", 0)], null, name == "subn"), 3, 5, ["count", "flags"])
	out["split"] = O.native("split", func(inner, a, k):
		var pattern: Variant = compile(inner, a[0], Base.option(a, 3, k, "flags", 0))
		return pattern if pattern is Vector2i else _split(inner, [pattern, a[1], Base.option(a, 2, k, "maxsplit", 0)], null), 2, 4, ["maxsplit", "flags"])
	out["escape"] = O.native("escape", _escape, 1, 1)
	out["purge"] = O.native("purge", func(_inner, _a, _k): return null)
	return out


static var _METHODS := _install()


static func _install() -> Dictionary:
	var table := {"search": _search.bind("search"), "match": _search.bind("match"), "fullmatch": _search.bind("fullmatch"),
		"findall": _findall, "finditer": _finditer}
	O.methods(PATTERN, {
		"search": [table.search, 1, 3], "match": [table["match"], 1, 3], "fullmatch": [table.fullmatch, 1, 3],
		"findall": [table.findall, 1, 3], "finditer": [table.finditer, 1, 3],
		"sub": [_substitute.bind(false), 2, 3, ["count"]], "subn": [_substitute.bind(true), 2, 3, ["count"]],
		"split": [_split, 1, 2, ["maxsplit"]],
	})
	O.slots(PATTERN, {
		"pattern": func(_rt, x): return x.source,
		"flags": func(_rt, x): return x.flags | 32,
		"groups": func(_rt, x): return x.groups,
		"groupindex": func(_rt, x): return O.dict(x.names.duplicate()),
	})
	PATTERN.show = func(rt, x): return "re.compile(%s)" % rt.quote(x.source)
	O.methods(MATCH, {
		"group": [_group, 0, -1],
		"groups": [func(_rt, a, k): return O.tuple(_all(a[0], Base.option(a, 1, k, "default"))), 0, 1, ["default"]],
		"groupdict": [func(_rt, a, k):
			var out := O.dict()
			for name: String in a[0].of.names:
				var value: Variant = a[0].group(a[0].of.names[name])
				out.m[name] = value if value != null else Base.option(a, 1, k, "default")
			return out, 0, 1, ["default"]],
		"start": [_place.bind(0), 0, 1],
		"end": [_place.bind(1), 0, 1],
		"span": [_place.bind(2), 0, 1],
		"expand": [func(rt, a, _k): return _expand(rt, a[0], a[1]), 1],
		"__getitem__": [_group, 1],
	})
	O.slots(MATCH, {
		"string": func(_rt, x): return x.text,
		"re": func(_rt, x): return x.of,
		"pos": func(_rt, x): return x.pos,
		"endpos": func(_rt, x): return x.text.length(),
		"lastindex": func(_rt, x): return _last(x),
		"lastgroup": func(_rt, x): return x.of.names.find_key(_last(x)),
	})
	MATCH.show = func(rt, x): return "<re.Match object; span=(%d, %d), match=%s>" % [x.found.get_start(), x.found.get_end(), rt.quote(x.found.get_string())]
	return table


# ---------------------------------------------------------------- překlad výrazu

static func compile(rt: Object, source: Variant, flags: Variant) -> Variant:
	if source is Pattern:
		return source
	source = rt.plain(source)
	if not source is String:
		return rt.fail("TypeError", "first argument must be string or compiled pattern")
	if not flags is int:
		return rt.fail("TypeError", "unsupported operand type(s) for &: '%s' and 'int'" % rt.type_name(flags))
	var key := [source, flags]
	if _cache.has(key):
		return _cache[key]
	if source.length() > 4000 or not rt.work(source.length()):
		return FAIL if rt._failed else _error(rt, "pattern is too long for the game", source)
	var out := Pattern.new()
	out.cls = PATTERN
	out.source = source
	out.flags = flags
	var regex := _regex(out, "search", 0)
	if not regex.is_valid():
		return _error(rt, _reason(source), source)
	out.groups = regex.get_group_count() - 1
	out.names = _group_names(source, flags & 64 != 0 or source.begins_with("(?x"))
	out.repeats = source.contains("*") or source.contains("+") or source.contains("{")
	if _cache.size() > 200:
		_cache.clear()
	_cache[key] = out
	return out


## Čísla pojmenovaných skupin. RegEx je prozradí jen u skupin, které zrovna něco našly.
static func _group_names(source: String, verbose: bool) -> Dictionary:
	var out := {}
	var count := 0
	var i := 0
	while i < source.length():
		var c := source[i]
		if c == "\\":
			i += 1
		elif c == "[":                # skupina znaků; ] hned na začátku do ní patří
			i += 2 if source.substr(i + 1, 1) == "^" else 1
			i += 1
			while i < source.length() and source[i] != "]":
				i += 2 if source[i] == "\\" else 1
		elif c == "#" and verbose:
			while i < source.length() and source[i] != "\n":
				i += 1
		elif c == "(":
			if source.substr(i + 1, 3) == "?P<":
				count += 1
				out[source.substr(i + 4, source.find(">", i) - i - 4)] = count
			elif source.substr(i + 1, 1) != "?":
				count += 1
		i += 1
	return out


static func _regex(pattern: Pattern, shape: String, tier: int) -> RegEx:
	var key := [shape, tier]
	if not pattern.made.has(key):
		var inside := "(?:%s%s)" % [_translate(pattern.source, pattern.flags), "\n" if pattern.flags & 64 else ""]
		match shape:
			"match":
				inside = "\\G" + inside
			"fullmatch":
				inside = "\\G" + inside + "\\z"
			"advance":               # po prázdném nálezu nesmí hned následovat další na stejném místě
				inside += "(?!\\G)"
		pattern.made[key] = RegEx.create_from_string("(*LIMIT_MATCH=%d)%s%s|(?<%s>\\z)" % [LIMITS[tier], "" if pattern.flags & 256 else "(*UCP)", inside, END], false)
	return pattern.made[key]


## Zápis Pythonu, který PCRE2 zná jinak.
static func _translate(source: String, flags: int) -> String:
	var out := ""
	for pair: Array in [[2, "i"], [8, "m"], [16, "s"], [64, "x"]]:
		if flags & pair[0]:
			out += pair[1]
	out = "(?%s)" % out if out != "" else ""
	if not source.contains("\\Z") and not source.contains("{,"):
		return out + source
	var i := 0
	while i < source.length():
		if source[i] == "\\":
			out += "\\z" if source.substr(i, 2) == "\\Z" else source.substr(i, 2)
			i += 2
			continue
		out += "{0," if source.substr(i, 2) == "{," else source[i]
		i += 2 if source.substr(i, 2) == "{," else 1
	return out


static func _error(rt: Object, text: String, _source: String) -> Variant:
	var module: Variant = rt.import_module("re")
	return FAIL if module is Vector2i else rt.fail(module.d.error, text)


static func _reason(source: String) -> String:
	var depth := 0
	var square := -1
	var i := 0
	while i < source.length():
		var c := source[i]
		if c == "\\":
			if i == source.length() - 1:
				return "bad escape (end of pattern) at position %d" % i
			i += 1
		elif square >= 0:
			if c == "]" and i > square + 1:
				square = -1
		elif c == "[":
			square = i
		elif c == "(":
			depth += 1
		elif c == ")":
			depth -= 1
			if depth < 0:
				return "unbalanced parenthesis at position %d" % i
		elif c in "*+?" and (i == 0 or source[i - 1] in "(|"):
			return "nothing to repeat at position %d" % i
		i += 1
	if square >= 0:
		return "unterminated character set at position %d" % square
	return "missing ), unterminated subpattern" if depth > 0 else "invalid regular expression"


# ---------------------------------------------------------------- hledání

## Najde další výskyt: Match, null, nebo FAIL.
static func _find(rt: Object, pattern: Pattern, text: String, from: int, shape: String) -> Variant:
	if not rt.work(24 + ((text.length() - from) >> 4)):
		return FAIL
	for tier in LIMITS.size():
		if not rt.work(PRICES[tier]):
			return FAIL
		var found := _regex(pattern, shape, tier).search(text, from)
		if found == null:
			continue
		if pattern.repeats and shape in ["search", "advance"]:   # každý začátek mohl projít zbytek textu
			if not rt.work((found.get_start() - from) * (text.length() - from) >> 9):
				return FAIL
		if found.names.has(END) and found.get_start(pattern.groups + 1) >= 0:
			return null
		var out := Match.new()
		out.cls = MATCH
		out.of = pattern
		out.found = found
		out.text = text
		out.pos = from
		return out
	return rt.fail("RuntimeError", "the regular expression needs too many attempts for this text")


## Text a začátek z argumentů metody: [text, od], nebo FAIL.
static func _subject(rt: Object, args: Array) -> Variant:
	var text: Variant = rt.plain(args[1])
	if not text is String:
		return rt.fail("TypeError", "expected string or bytes-like object, got '%s'" % rt.type_name(text))
	var from: int = clampi(args[2], 0, text.length()) if args.size() > 2 and args[2] is int else 0
	return [text.left(args[3]) if args.size() > 3 and args[3] is int else text, from]


static func _search(rt: Object, args: Array, _kw: Variant, shape: String) -> Variant:
	var subject: Variant = _subject(rt, args)
	return subject if subject is Vector2i else _find(rt, args[0], subject[0], subject[1], shape)


## Všechny výskyty za sebou, nebo FAIL.
static func _every(rt: Object, pattern: Pattern, text: String, from := 0, most := 0) -> Variant:
	var out: Array = []
	var shape := "search"
	while from <= text.length() and (most <= 0 or out.size() < most):
		var found: Variant = _find(rt, pattern, text, from, shape)
		if found == null:
			break
		if found is Vector2i:
			return found
		out.append(found)
		from = found.found.get_end()
		shape = "advance" if found.found.get_start() == from else "search"
	return out


static func _findall(rt: Object, args: Array, _kw: Variant) -> Variant:
	var subject: Variant = _subject(rt, args)
	var all: Variant = subject if subject is Vector2i else _every(rt, args[0], subject[0], subject[1])
	if all is Vector2i:
		return all
	return rt.new_list(all.map(func(one: Match) -> Variant:
		if one.of.groups < 2:
			return one.found.get_string(one.of.groups)
		return O.tuple(_all(one, ""))))


static func _finditer(rt: Object, args: Array, _kw: Variant) -> Variant:
	var subject: Variant = _subject(rt, args)
	var all: Variant = subject if subject is Vector2i else _every(rt, args[0], subject[0], subject[1])
	return all if all is Vector2i else rt.iterate(O.list(all))


static func _split(rt: Object, args: Array, kw: Variant) -> Variant:
	var subject: Variant = _subject(rt, args.slice(0, 2))
	var most: Variant = Base.option(args, 2, kw, "maxsplit", 0)
	var all: Variant = subject if subject is Vector2i else _every(rt, args[0], subject[0], 0, most)
	if all is Vector2i:
		return all
	var out: Array = []
	var at := 0
	for one: Match in all:
		out.append(one.text.substr(at, one.found.get_start() - at))
		out.append_array(_all(one, null))
		at = one.found.get_end()
	out.append(subject[0].substr(at))
	return rt.new_list(out)


static func _substitute(rt: Object, args: Array, kw: Variant, counted: bool) -> Variant:
	var subject: Variant = _subject(rt, [args[0], args[2]])
	var most: Variant = Base.option(args, 3, kw, "count", 0)
	var all: Variant = subject if subject is Vector2i else _every(rt, args[0], subject[0], 0, most)
	if all is Vector2i:
		return all
	var out := PackedStringArray()
	var at := 0
	var size := 0
	var by: Variant = rt.plain(args[1])
	for one: Match in all:
		out.append(one.text.substr(at, one.found.get_start() - at))
		var part: Variant = (_expand(rt, one, by) if by.contains("\\") else by) if by is String else rt.call_now(by, [one])
		if part is Vector2i:
			return part
		if part != null:
			if not part is String:
				return rt.fail("TypeError", "expected str instance, %s found" % rt.type_name(part))
			out.append(part)
			size += part.length()
			if not rt.roomy_text(size) or not rt.work(part.length() >> 5):
				return FAIL
		at = one.found.get_end()
	out.append(subject[0].substr(at))
	return O.tuple(["".join(out), all.size()]) if counted else "".join(out)


static func _expand(rt: Object, one: Match, template: String) -> Variant:
	var out := PackedStringArray()
	var at := 0
	for found in _reference.search_all(template):
		out.append(template.substr(at, found.get_start() - at))
		at = found.get_end()
		if found.get_string(3) != "":
			out.append({"a": "\u0007", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t", "v": "\u000b", "\\": "\\"}[found.get_string(3)])
		elif found.get_string(4) != "":
			return _error(rt, "bad escape \\%s at position %d" % [found.get_string(4), found.get_start()], template)
		elif found.get_string(2) == "0":
			out.append(String.chr(0))
		else:
			var name := found.get_string(1) + found.get_string(2)
			var i := _number(one, name.to_int() if name.is_valid_int() else name)
			if i < 0:
				return _error(rt, "invalid group reference %s at position %d" % [name, found.get_start() + 1], template) if name.is_valid_int() \
					else rt.fail("IndexError", "unknown group name '%s'" % name)
			var value: Variant = one.group(i)
			out.append(value if value != null else "")
	out.append(template.substr(at))
	return "".join(out)


static func _escape(rt: Object, args: Array, _kw: Variant) -> Variant:
	var text: Variant = rt.plain(args[0])
	if not text is String:
		return rt.fail("TypeError", "expected string, got %s" % rt.type_name(text))
	var out := ""
	for c: String in text:
		out += "\\" + c if c in "()[]{}?*+-|^$\\.&~# \t\n\r\u000b\f" else c
	return out if rt.work(text.length()) else FAIL


# ---------------------------------------------------------------- výsledek

static func _number(one: Match, key: Variant) -> int:
	if key is String:
		return one.of.names.get(key, -1)
	return key if key is int and key >= 0 and key <= one.of.groups else -1


static func _all(one: Match, missing: Variant) -> Array:
	var out: Array = []
	for i in range(1, one.of.groups + 1):
		var value: Variant = one.group(i)
		out.append(value if value != null else missing)
	return out


static func _last(one: Match) -> Variant:
	var best: Variant = null
	for i in range(1, one.of.groups + 1):
		if one.found.get_start(i) >= 0 and (best == null or one.found.get_end(i) > one.found.get_end(best)):
			best = i
	return best


static func _group(rt: Object, args: Array, _kw: Variant) -> Variant:
	var out: Array = []
	for key: Variant in (args.slice(1) if args.size() > 1 else [0]):
		var i := _number(args[0], key)
		if i < 0:
			return rt.fail("IndexError", "no such group")
		out.append(args[0].group(i))
	return out[0] if out.size() == 1 else O.tuple(out)


static func _place(rt: Object, args: Array, _kw: Variant, which: int) -> Variant:
	var i := _number(args[0], args[1] if args.size() > 1 else 0)
	if i < 0:
		return rt.fail("IndexError", "no such group")
	var found: RegExMatch = args[0].found
	return found.get_start(i) if which == 0 else (found.get_end(i) if which == 1 else O.tuple([found.get_start(i), found.get_end(i)]))

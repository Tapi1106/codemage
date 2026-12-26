extends RefCounted
## Typ str a jeho metody. Každá metoda dostane text jako první argument; potomek str se nejdřív rozbalí.

const O := preload("res://scripts/systems/lang/py_objects.gd")
const N := preload("res://scripts/systems/lang/py_numbers.gd")
const Base := preload("res://scripts/systems/lang/py_type_object.gd")
const FAIL := O.FAIL

static var _words := RegEx.create_from_string("(*UCP)\\S+")
static var _lines := RegEx.create_from_string("[^\\n\\r\\x{b}\\x{c}\\x{1c}-\\x{1e}\\x{85}\\x{2028}\\x{2029}]*(?:\\r\\n|[\\n\\r\\x{b}\\x{c}\\x{1c}-\\x{1e}\\x{85}\\x{2028}\\x{2029}]|\\z)")
static var _classes := {
	"isalpha": RegEx.create_from_string("^\\p{L}+\\z"),
	"isalnum": RegEx.create_from_string("^[\\p{L}\\p{N}]+\\z"),
	"isdigit": RegEx.create_from_string("^[\\p{Nd}²³¹⁰⁴-⁹₀-₉①-⑨]+\\z"),
	"isdecimal": RegEx.create_from_string("^\\p{Nd}+\\z"),
	"isnumeric": RegEx.create_from_string("^\\p{N}+\\z"),
	"isprintable": RegEx.create_from_string("^[^\\p{C}\\p{Zl}\\p{Zp}\\p{Zs}]*\\z"),
	"isidentifier": RegEx.create_from_string("^[\\p{L}_][\\p{L}\\p{N}\\p{Mn}\\p{Mc}_]*\\z"),
}


static func install() -> void:
	O.STR.make = func(rt, args, kw):
		if args.is_empty():
			return kw.object if kw != null and kw.has("object") else ""
		if args.size() > 1 or kw != null and not kw.is_empty():
			return rt.fail("TypeError", "decoding to str: need a bytes-like object, %s found" % rt.type_name(args[0]))
		return rt.enter_text(args[0], false)
	var table := {
		"join": [_join, 1],
		"format": [func(rt, s, a, k): return rt.format_text(s, a, k), 0, -1, ["*"]],
		"format_map": [func(rt, s, a, _k): return rt.format_text(s, [], a[0]), 1],
		"replace": [_replace, 2, 3],
		"split": [_split.bind(false), 0, 2, ["sep", "maxsplit"]],
		"rsplit": [_split.bind(true), 0, 2, ["sep", "maxsplit"]],
		"splitlines": [_splitlines, 0, 1, ["keepends"]],
		"strip": [_strip.bind(true, true), 0, 1],
		"lstrip": [_strip.bind(true, false), 0, 1],
		"rstrip": [_strip.bind(false, true), 0, 1],
		"upper": [func(_rt, s, _a, _k): return s.to_upper().replace("ß", "SS")],
		"lower": [func(_rt, s, _a, _k): return s.to_lower()],
		"casefold": [func(_rt, s, _a, _k): return s.to_lower().replace("ß", "ss")],
		"capitalize": [func(_rt, s, _a, _k): return s.left(1).to_upper() + s.substr(1).to_lower()],
		"title": [_title],
		"swapcase": [_swapcase],
		"find": [_find.bind("find"), 1, 3],
		"rfind": [_find.bind("rfind"), 1, 3],
		"index": [_find.bind("index"), 1, 3],
		"rindex": [_find.bind("rindex"), 1, 3],
		"count": [_find.bind("count"), 1, 3],
		"startswith": [_starts.bind(true), 1, 3],
		"endswith": [_starts.bind(false), 1, 3],
		"removeprefix": [func(rt, s, a, _k): return s.trim_prefix(a[0]) if _is_text(rt, a[0], "removeprefix() argument must be str") else FAIL, 1],
		"removesuffix": [func(rt, s, a, _k): return s.trim_suffix(a[0]) if _is_text(rt, a[0], "removesuffix() argument must be str") else FAIL, 1],
		"center": [_justify.bind("^"), 1, 2],
		"ljust": [_justify.bind("<"), 1, 2],
		"rjust": [_justify.bind(">"), 1, 2],
		"zfill": [_zfill, 1],
		"partition": [_partition.bind(false), 1],
		"rpartition": [_partition.bind(true), 1],
		"expandtabs": [_expandtabs, 0, 1, ["tabsize"]],
		"translate": [_translate, 1],
		"islower": [func(_rt, s, _a, _k): return s == s.to_lower() and s != s.to_upper()],
		"isupper": [func(_rt, s, _a, _k): return s == s.to_upper() and s != s.to_lower()],
		"istitle": [_istitle],
		"isspace": [func(_rt, s, _a, _k): return s != "" and N.strip(s) == ""],
		"isascii": [func(_rt, s, _a, _k): return s.to_utf8_buffer().size() == s.length()],
	}
	for name: String in _classes:
		var pattern: RegEx = _classes[name]
		table[name] = [func(_rt, s, _a, _k): return pattern.search(s.replace(" ", "") if name == "isprintable" else s) != null]
	for name: String in table:
		var fn: Callable = table[name][0]
		table[name][0] = func(rt, args, kw):
			var text: String = rt.plain(args[0])
			return fn.call(rt, text, args.slice(1), kw) if rt.work(6 + (text.length() >> 4)) else FAIL
	O.methods(O.STR, table)
	O.STR.ns["maketrans"] = O.wrapped("maketrans", _maketrans, O.STATICMETHOD, 1, 3)
	Base.operators(O.STR, ["add", "mul", "mod"], ["mul", "mod"])
	Base.container(O.STR)


static func _is_text(rt: Object, value: Variant, message: String) -> bool:
	if value is String:
		return true
	rt.fail("TypeError", "%s, not %s" % [message, "None" if value == null else rt.type_name(value)])
	return false


static func _join(rt: Object, text: String, args: Array, _kw: Variant) -> Variant:
	var items: Variant = rt.collect(args[0])
	if items is Vector2i:
		return rt.fail("TypeError", "can only join an iterable") if rt.exc != null and is_same(rt.exc.info, args[0]) and rt.caught("TypeError") else FAIL
	var size: int = text.length() * maxi(items.size() - 1, 0)
	if not rt.work(items.size()):
		return FAIL
	for i in items.size():
		if not items[i] is String:
			items[i] = rt.plain(items[i])
			if not items[i] is String:
				return rt.fail("TypeError", "sequence item %d: expected str instance, %s found" % [i, rt.type_name(items[i])], items[i])
		size += items[i].length()
	return text.join(PackedStringArray(items)) if rt.roomy_text(size) else FAIL


static func _replace(rt: Object, text: String, args: Array, _kw: Variant) -> Variant:
	var old: Variant = rt.plain(args[0])
	var new: Variant = rt.plain(args[1])
	if not _is_text(rt, old, "replace() argument 1 must be str") or not _is_text(rt, new, "replace() argument 2 must be str"):
		return FAIL
	var limit: Variant = rt.small_index(args[2]) if args.size() > 2 else -1
	if limit is Vector2i:
		return limit
	var found: int = text.count(old) if old != "" else text.length() + 1
	if limit >= 0:
		found = mini(found, limit)
	if found == 0:
		return text
	if not rt.roomy_text(text.length() + found * maxi(new.length() - old.length(), 0)):
		return FAIL
	if old == "":
		var out := PackedStringArray()
		for i in text.length() + 1:
			out.append((new if i < found else "") + text.substr(i, 1))
		return "".join(out)
	return text.replace(old, new) if limit < 0 else new.join(text.split(old, true, limit))


static func _split(rt: Object, text: String, args: Array, kw: Variant, backwards: bool) -> Variant:
	var mark: Variant = rt.plain(Base.option(args, 0, kw, "sep"))
	var limit: Variant = rt.small_index(Base.option(args, 1, kw, "maxsplit", -1))
	if limit is Vector2i:
		return limit
	if mark == null:
		var words := _words.search_all(text)
		var parts: Array = []
		if limit < 0 or words.size() <= limit:
			for word in words:
				parts.append(word.get_string())
		elif backwards:
			var cut := words.size() - int(limit)
			if cut > 0:
				parts.append(text.left(words[cut - 1].get_end()))
			for i in range(cut, words.size()):
				parts.append(words[i].get_string())
		else:
			for i in limit:
				parts.append(words[i].get_string())
			parts.append(text.substr(words[limit].get_start()))
		return rt.new_list(parts) if rt.roomy(parts.size()) else FAIL
	if not _is_text(rt, mark, "must be str or None"):
		return FAIL
	if mark == "":
		return rt.fail("ValueError", "empty separator")
	if limit == 0:
		return rt.new_list([text])
	limit = maxi(limit, 0)
	if not rt.roomy(text.count(mark) + 1):
		return FAIL
	return rt.new_list(Array(text.rsplit(mark, true, limit) if backwards else text.split(mark, true, limit)))


static func _splitlines(rt: Object, text: String, args: Array, kw: Variant) -> Variant:
	var keep: Variant = rt.truth(Base.option(args, 0, kw, "keepends", false))
	var out: Array = []
	for found in _lines.search_all(text):
		var line := found.get_string()
		if line == "":
			continue
		var end := line.length()
		if not keep:
			if line.ends_with("\r\n"):
				end -= 2
			elif found.get_end() < text.length() or N.strip(line.right(1)) == "" and line.right(1) != " " and line.right(1) != "\t":
				end -= 1
		out.append(line.left(end))
	return rt.new_list(out) if rt.roomy(out.size()) else FAIL


static func _strip(rt: Object, text: String, args: Array, _kw: Variant, left: bool, right: bool) -> Variant:
	var from := 0
	var to := text.length()
	if args.is_empty() or args[0] == null:
		while left and from < to and N.is_space(text.unicode_at(from)):
			from += 1
		while right and to > from and N.is_space(text.unicode_at(to - 1)):
			to -= 1
	else:
		var marks: Variant = rt.plain(args[0])
		if not marks is String:
			return rt.fail("TypeError", "strip arg must be None or str")
		while left and from < to and marks.contains(text[from]):
			from += 1
		while right and to > from and marks.contains(text[to - 1]):
			to -= 1
	return text.substr(from, to - from)


static func _title(_rt: Object, text: String, _args: Array, _kw: Variant) -> Variant:
	var out := PackedStringArray()
	var inside := false
	for c in text:
		out.append(c.to_lower() if inside else c.to_upper())
		inside = c.to_lower() != c.to_upper()
	return "".join(out)


static func _swapcase(_rt: Object, text: String, _args: Array, _kw: Variant) -> Variant:
	var out := PackedStringArray()
	for c in text:
		out.append(c.to_upper() if c != c.to_upper() else c.to_lower())
	return "".join(out)


static func _istitle(_rt: Object, text: String, _args: Array, _kw: Variant) -> Variant:
	var inside := false
	var any := false
	for c in text:
		if c.to_lower() == c.to_upper():
			inside = false
			continue
		if (c == c.to_upper()) == inside:
			return false
		inside = true
		any = true
	return any


## Meze start a end jako u výřezu: [od, do], nebo FAIL.
static func bounds(rt: Object, args: Array, at: int, size: int) -> Variant:
	var out := [0, size]
	for i in 2:
		if at + i < args.size() and args[at + i] != null:
			var value: Variant = rt.small_index(args[at + i], "slice indices must be integers or None or have an __index__ method")
			if value is Vector2i:
				return value
			if value < 0:
				value = maxi(value + size, 0)
			out[i] = value if i == 0 else mini(value, size)
	return out


static func _find(rt: Object, text: String, args: Array, _kw: Variant, how: String) -> Variant:
	var wanted: Variant = rt.plain(args[0])
	if not _is_text(rt, wanted, "must be str"):
		return FAIL
	var range_of: Variant = bounds(rt, args, 1, text.length())
	if range_of is Vector2i or not rt.work(text.length() >> 4):
		return FAIL
	var from: int = range_of[0]
	var to: int = range_of[1]
	var at := -1
	if from <= to:
		if how == "count":
			return text.count(wanted, from, to) if wanted != "" and to > from else (0 if wanted != "" else to - from + 1)
		if wanted == "":
			at = to if how[0] == "r" else from
		elif how[0] == "r":
			var part := text.substr(from, to - from).rfind(wanted)
			at = part + from if part >= 0 else -1
		else:
			at = text.find(wanted, from)
			if at + wanted.length() > to:
				at = -1
	if at < 0:
		if how == "count":
			return 0
		if how.ends_with("index"):
			return rt.fail("ValueError", "substring not found", wanted)
	return at


static func _starts(rt: Object, text: String, args: Array, _kw: Variant, start: bool) -> Variant:
	var name := "startswith" if start else "endswith"
	var range_of: Variant = bounds(rt, args, 1, text.length())
	if range_of is Vector2i:
		return FAIL
	var part := text.substr(range_of[0], maxi(range_of[1] - range_of[0], 0))
	var options: Array = args[0].a if args[0] is O.Tuple else [args[0]]
	for one: Variant in options:
		one = rt.plain(one)
		if not one is String:
			if args[0] is O.Tuple:
				return rt.fail("TypeError", "tuple for %s must only contain str, not %s" % [name, rt.type_name(one)])
			return rt.fail("TypeError", "%s first arg must be str or a tuple of str, not %s" % [name, rt.type_name(one)])
		if range_of[0] <= range_of[1] and (part.begins_with(one) if start else part.ends_with(one)):
			return true
	return false


static func _justify(rt: Object, text: String, args: Array, _kw: Variant, align: String) -> Variant:
	var width: Variant = rt.small_index(args[0])
	var fill: Variant = rt.plain(args[1]) if args.size() > 1 else " "
	if width is Vector2i:
		return width
	if not fill is String:
		return rt.fail("TypeError", "The fill character must be a unicode character, not %s" % rt.type_name(fill))
	if fill.length() != 1:
		return rt.fail("TypeError", "The fill character must be exactly one character long")
	var rest: int = width - text.length()
	if rest <= 0:
		return text
	if not rt.roomy_text(width):
		return FAIL
	var left: int = 0 if align == "<" else (rest if align == ">" else rest / 2 + (rest & width & 1))
	return fill.repeat(left) + text + fill.repeat(rest - left)


static func _zfill(rt: Object, text: String, args: Array, _kw: Variant) -> Variant:
	var width: Variant = rt.small_index(args[0])
	if width is Vector2i or not rt.roomy_text(maxi(width, 0)):
		return FAIL
	var sign := text.left(1) if text.begins_with("-") or text.begins_with("+") else ""
	return sign + "0".repeat(maxi(width - text.length(), 0)) + text.substr(sign.length())


static func _partition(rt: Object, text: String, args: Array, _kw: Variant, backwards: bool) -> Variant:
	var mark: Variant = rt.plain(args[0])
	if not _is_text(rt, mark, "must be str"):
		return FAIL
	if mark == "":
		return rt.fail("ValueError", "empty separator")
	var at := text.rfind(mark) if backwards else text.find(mark)
	if at < 0:
		return O.tuple(["", "", text] if backwards else [text, "", ""])
	return O.tuple([text.left(at), mark, text.substr(at + mark.length())])


static func _expandtabs(rt: Object, text: String, args: Array, kw: Variant) -> Variant:
	var size: Variant = rt.small_index(Base.option(args, 0, kw, "tabsize", 8))
	if size is Vector2i or not rt.roomy_text(text.length() + text.count("\t") * maxi(size, 0)):
		return FAIL
	var out := PackedStringArray()
	var column := 0
	for c in text:
		if c == "\t":
			var gap: int = size - column % size if size > 0 else 0
			out.append(" ".repeat(gap))
			column += gap
		else:
			out.append(c)
			column = 0 if c == "\n" or c == "\r" else column + 1
	return "".join(out)


static func _translate(rt: Object, text: String, args: Array, _kw: Variant) -> Variant:
	var out := PackedStringArray()
	if not rt.work(text.length()):
		return FAIL
	for i in text.length():
		var code := text.unicode_at(i)
		var found: Variant = rt.dict_get(args[0], code) if args[0] is O.Dict and not args[0].cls.user else rt.item(args[0], code)
		if found is Vector2i:
			if found == FAIL and not rt.caught("LookupError"):
				return FAIL
			out.append(text[i])
		elif found is int:
			out.append(String.chr(found))
		elif found is String:
			out.append(found)
		elif found != null:
			return rt.fail("TypeError", "character mapping must return integer, None or str")
	var joined := "".join(out)
	return joined if rt.roomy_text(joined.length()) else FAIL


static func _maketrans(rt: Object, args: Array, _kw: Variant) -> Variant:
	var out := O.dict()
	if args.size() == 1:
		if not args[0] is O.Dict:
			return rt.fail("TypeError", "if you give only one argument to maketrans it must be a dict")
		for key: Variant in args[0].m:
			if key is String and key.length() != 1:
				return rt.fail("ValueError", "string keys in translate table must be of length 1")
			out.m[key.unicode_at(0) if key is String else key] = args[0].m[key]
		return out
	for one: Variant in args:
		if not _is_text(rt, one, "maketrans() argument must be str"):
			return FAIL
	if args[0].length() != args[1].length():
		return rt.fail("ValueError", "the first two maketrans arguments must have equal length")
	for i in args[0].length():
		out.m[args[0].unicode_at(i)] = args[1].unicode_at(i)
	if args.size() > 2:
		for i in args[2].length():
			out.m[args[2].unicode_at(i)] = null
	return out

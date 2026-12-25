extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: String.

const Text = preload("res://scripts/systems/lang/typed_lib_text.gd")
const SPACES := " \t\n\r"


## CharSequence může být i StringBuilder.
static func _s(o: Variant) -> String:
	return o.d if o is Holder else (o.s if o is JStr else o)


## Hledaný text: String, char nebo v Javě číslo znaku.
static func _part(v: Variant) -> String:
	return String.chr(v.x) if v is Vector2i else (String.chr(v) if v is int else v)


static func _short(rt, s: String) -> Variant:
	if s.length() > rt.MAX_TEXT:
		rt.too_long()
		return null
	return s


static func _outside(rt, message: String, at: int, size: int) -> Variant:
	rt.fail("StringIndexOutOfBoundsException" if rt.java else "ArgumentOutOfRangeException", message, "Pozice %d je mimo text o délce %d." % [at, size],
		"The position %d is outside a text of length %d." % [at, size], "Platné pozice jsou 0 až %d." % (size - 1) if size > 0 else "Text je prázdný.", "Valid positions are 0 to %d." % (size - 1) if size > 0 else "The text is empty.")
	return null


## Délka v jednotkách UTF-16: emoji jsou dvě.
static func _size(s: String) -> int:
	return s.to_utf16_buffer().size() >> 1


static func _missing(rt, name: String) -> bool:
	if rt.java:
		rt.null_error()
	else:
		rt.fail("ArgumentNullException", "Value cannot be null. (Parameter '%s')" % name, "Hledaný text je null.", "The text to find is null.")
	return true


# ---------------------------------------------------------------- C# i Java

static func str_newRepeat(rt, _o, a: Array) -> Variant:
	if a[1] < 0:
		return _outside(rt, "'count' must be non-negative. (Parameter 'count')", a[1], 0)
	if a[1] > rt.MAX_TEXT:
		rt.too_long()
		return null
	return _part(a[0]).repeat(a[1])


static func str_newChars(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		if rt.java:
			rt.null_error()
		return "" if not rt.java else null
	if a.size() > 1 and (a[1] < 0 or a[2] < 0 or a[1] + a[2] > a[0].a.size()):
		return _outside(rt, "Range [%d, %d + %d) out of bounds for length %d" % [a[1], a[1], a[2], a[0].a.size()] if rt.java else "startIndex ('%d') must be less than or equal to '%d'. (Parameter 'startIndex')\nActual value was %d." % [a[1], a[0].a.size() - a[2], a[1]], a[1] + a[2], a[0].a.size())
	var data: Array = a[0].a if a.size() == 1 else a[0].a.slice(a[1], a[1] + a[2])
	rt.spend(data.size() >> 6)
	return "".join(data.map(func(c): return rt.char_text(c.x)))


static func jstr_contentEquals(rt, o, a: Array) -> Variant:
	if a[0] == null:
		rt.null_error()
		return null
	return rt.text(o) == rt.text(a[0])


static func str_ofChars(rt, o, a: Array) -> Variant:
	return str_newChars(rt, o, a)


static func str_length(_rt, o, _a: Array) -> Variant:
	return _size(o)


static func str_item(rt, o, a: Array) -> Variant:
	if a[0] < 0 or a[0] >= o.length():
		rt.fail("IndexOutOfRangeException", "Index was outside the bounds of the array.", "Pozice %d je mimo text o délce %d." % [a[0], o.length()],
			"The position %d is outside a text of length %d." % [a[0], o.length()], "Platné pozice jsou 0 až Length - 1.", "Valid positions are 0 to Length - 1.")
		return null
	return Vector2i(o.unicode_at(a[0]), 1)


static func str_substring(rt, o, a: Array) -> Variant:
	var size: int = o.length()
	var from: int = a[0]
	if from < 0:
		return _outside(rt, "StartIndex cannot be less than zero. (Parameter 'startIndex')", from, size)
	if from > size:
		return _outside(rt, "startIndex cannot be larger than length of string. (Parameter 'startIndex')", from, size)
	if a.size() == 1:
		return o.substr(from)
	if a[1] < 0:
		return _outside(rt, "Length cannot be less than zero. (Parameter 'length')", a[1], size)
	if from + a[1] > size:
		return _outside(rt, "Index and length must refer to a location within the string. (Parameter 'length')", from + a[1], size)
	return o.substr(from, a[1])


static func str_indexOf(rt, o, a: Array) -> Variant:
	if a[0] == null and _missing(rt, "value"):
		return null
	var from: int = a[1] if a.size() > 1 else 0
	if not rt.java and (from < 0 or from > o.length()):
		return _outside(rt, "Index was out of range. Must be non-negative and less than or equal to the size of the collection. (Parameter 'startIndex')", from, o.length())
	from = maxi(from, 0)
	var what := _part(a[0])
	if what == "":
		return mini(from, o.length())
	if not rt.search(o.length(), what.length()):
		return null
	return o.find(what, from) if from < o.length() else -1


static func str_lastIndexOf(rt, o, a: Array) -> Variant:
	if a[0] == null and _missing(rt, "value"):
		return null
	var what := _part(a[0])
	if not rt.search(o.length(), what.length()):
		return null
	if a.size() > 1:
		if a[1] < 0:
			return -1
		return o.left(a[1] + what.length()).rfind(what)
	return o.length() if what == "" else o.rfind(what)


static func str_contains(rt, o, a: Array) -> Variant:
	if a[0] == null and _missing(rt, "value"):
		return null
	var what := _s(a[0]) if a[0] is Holder else _part(a[0])
	if not rt.search(o.length(), what.length()):
		return null
	if a.size() > 1 and _ignores(a[1]):
		return what.to_lower() in o.to_lower()
	return what == "" or what in o


static func str_startsWith(rt, o, a: Array) -> Variant:
	if a[0] == null and _missing(rt, "value"):
		return null
	var what := _part(a[0])
	if a.size() > 1:
		if a[1] is int:
			return a[1] >= 0 and a[1] <= o.length() and o.substr(a[1]).begins_with(what)
		if _ignores(a[1]):
			return o.to_lower().begins_with(what.to_lower())
	return o.begins_with(what)


static func str_endsWith(rt, o, a: Array) -> Variant:
	if a[0] == null and _missing(rt, "value"):
		return null
	var what := _part(a[0])
	if a.size() > 1 and _ignores(a[1]):
		return o.to_lower().ends_with(what.to_lower())
	return o.ends_with(what)


static func str_toUpper(_rt, o, _a: Array) -> Variant:
	return o.to_upper()


static func str_toLower(_rt, o, _a: Array) -> Variant:
	return o.to_lower()


static func _stripped(o: String, a: Array, left: bool, right: bool) -> String:
	var chars := SPACES + "\v\f \u0085"
	if not a.is_empty() and not a[0].a.is_empty():
		chars = "".join(a[0].a.map(func(c): return String.chr(c.x)))
	if left:
		o = o.lstrip(chars)
	return o.rstrip(chars) if right else o


static func str_trim(_rt, o, a: Array) -> Variant:
	return _stripped(o, a, true, true)


static func str_trimStart(_rt, o, a: Array) -> Variant:
	return _stripped(o, a, true, false)


static func str_trimEnd(_rt, o, a: Array) -> Variant:
	return _stripped(o, a, false, true)


static func str_replace(rt, o, a: Array) -> Variant:
	if (a[0] == null or rt.java and a[1] == null) and _missing(rt, "oldValue"):
		return null
	var what := _s(a[0]) if a[0] is Holder else _part(a[0])
	var by: String = "" if a[1] == null else (_s(a[1]) if a[1] is Holder else _part(a[1]))
	if what == "":
		if not rt.java:
			rt.fail("ArgumentException", "The value cannot be an empty string. (Parameter 'oldValue')", "Prázdný text nejde nahradit.", "An empty text cannot be replaced.")
			return null
		if not rt.spend(o.length() >> 5):
			return null
		return _short(rt, by + by.join(o.split("")) + (by if o != "" else ""))
	if not rt.search(o.length(), what.length()):
		return null
	if a.size() > 2 and _ignores(a[2]):
		return _short(rt, o.replacen(what, by))
	return _short(rt, o.replace(what, by))


static func str_toCharArray(rt, o, a: Array) -> Variant:
	var s: String = o.substr(a[0], a[1]) if a.size() > 1 else o
	return rt.new_array(rt.L.array(rt.L.char_t), rt.letters(s))


static func str_clone(_rt, o, _a: Array) -> Variant:
	return o


## Spojí hodnoty oddělovačem.
static func joined(rt, separator: String, items: Array) -> Variant:
	var parts := PackedStringArray()
	var size := 0
	for x in items:
		parts.append(rt.text(x))
		size += parts[-1].length() + separator.length()
		if size > rt.MAX_TEXT:
			rt.too_long()
		if not rt.spend():
			return null
	return separator.join(parts)


static func str_join(rt, _o, a: Array) -> Variant:
	if a[1] == null or rt.java and a[0] == null:
		_missing(rt, "values")
		return null
	return joined(rt, rt.text(a[0]), rt.all(a[1]))


# ---------------------------------------------------------------- jen C#

static func _ignores(v: Variant) -> bool:
	return v is EnumVal and v.v % 2 == 1 or v is bool and v


static func str_indexOfCompare(rt, o, a: Array) -> Variant:
	if a[0] == null and _missing(rt, "value"):
		return null
	return o.findn(a[0]) if _ignores(a[1]) and a[0] != "" else str_indexOf(rt, o, [a[0]])


static func str_indexOfAny(rt, o, a: Array) -> Variant:
	if not rt.spend(o.length() >> 6):
		return null
	for i in o.length():
		if Vector2i(o.unicode_at(i), 1) in a[0].a:
			return i
	return -1


static func str_insert(rt, o, a: Array) -> Variant:
	if a[1] == null and _missing(rt, "value"):
		return null
	if a[0] < 0 or a[0] > o.length():
		return _outside(rt, "Specified argument was out of the range of valid values. (Parameter 'startIndex')", a[0], o.length())
	return _short(rt, o.insert(a[0], a[1]))


static func str_remove(rt, o, a: Array) -> Variant:
	var size: int = o.length()
	if a[0] < 0:
		return _outside(rt, "StartIndex cannot be less than zero. (Parameter 'startIndex')", a[0], size)
	if a.size() == 1:
		if a[0] > size:
			return _outside(rt, "startIndex must be less than length of string. (Parameter 'startIndex')", a[0], size)
		return o.left(a[0])
	if a[1] < 0 or a[0] + a[1] > size:
		return _outside(rt, "Index and count must refer to a location within the string. (Parameter 'count')", a[0] + a[1], size)
	return o.left(a[0]) + o.substr(a[0] + a[1])


static func _pad(rt, o: String, a: Array) -> int:
	if a[0] > rt.MAX_TEXT:
		rt.too_long()
		return 0
	return maxi(a[0] - o.length(), 0)


static func str_padLeft(rt, o, a: Array) -> Variant:
	return (_part(a[1]) if a.size() > 1 else " ").repeat(_pad(rt, o, a)) + o


static func str_padRight(rt, o, a: Array) -> Variant:
	return o + (_part(a[1]) if a.size() > 1 else " ").repeat(_pad(rt, o, a))


## Rozdělí text podle nejbližšího z oddělovačů. count je nejvyšší počet částí.
static func _pieces(rt, o: String, separators: Array, count: int, options: int) -> Variant:
	var out := []
	var from := 0
	if count == 0:
		return _texts(rt, [])
	separators = separators.filter(func(s): return s != "") if not separators.is_empty() else Array((SPACES + " ").split(""))
	var next := separators.map(func(s): return o.find(s))
	while count < 0 or out.size() < count - 1:
		var best := -1
		for i in separators.size():
			if next[i] >= 0 and next[i] < from:
				next[i] = o.find(separators[i], from)
			if next[i] >= 0 and (best < 0 or next[i] < next[best]):
				best = i
		if best < 0 or not rt.spend(1 + (separators.size() >> 4)):
			break
		_add_piece(out, o.substr(from, next[best] - from), options)
		from = next[best] + separators[best].length()
	_add_piece(out, o.substr(from), options)
	return _texts(rt, out)


static func _add_piece(out: Array, s: String, options: int) -> void:
	if options & 2:
		s = _stripped(s, [], true, true)
	if s != "" or not options & 1:
		out.append(s)


static func _texts(rt, data: Array) -> Variant:
	return rt.new_array(rt.L.array(rt.L.string_t), data) if rt.reserve(data.size()) else null


static func _separators(v: Variant) -> Array:
	if v is Arr:
		return v.a.filter(func(x): return x != null).map(_part)
	return [] if v == null else [_part(v)]


static func str_split(rt, o, a: Array) -> Variant:
	return _pieces(rt, o, _separators(a[0]), -1, 0)


static func str_splitOptions(rt, o, a: Array) -> Variant:
	return _pieces(rt, o, _separators(a[0]), -1, a[1].v if a.size() > 1 else 0)


static func str_splitCount(rt, o, a: Array) -> Variant:
	return _pieces(rt, o, _separators(a[0]), a[1], a[2].v if a.size() > 2 else 0)


static func str_equals(rt, o, a: Array) -> Variant:
	return str_sameWith(rt, null, [o, a[0], a[1]])


static func str_sameWith(_rt, _o, a: Array) -> Variant:
	if a[0] == null or a[1] == null:
		return a[0] == null and a[1] == null
	return a[0].to_lower() == a[1].to_lower() if _ignores(a[2]) else a[0] == a[1]


static func str_isNullOrEmpty(_rt, _o, a: Array) -> Variant:
	return a[0] == null or a[0] == ""


static func str_isNullOrWhiteSpace(_rt, _o, a: Array) -> Variant:
	return a[0] == null or a[0].strip_edges() == ""


static func str_concat(rt, o, a: Array) -> Variant:
	if rt.java:
		if a[0] == null:
			rt.null_error()
			return null
		return _short(rt, o + a[0])
	return _short(rt, "".join(a.map(func(x): return rt.text(x))))


static func str_concatAll(rt, _o, a: Array) -> Variant:
	return joined(rt, "", rt.all(a[0]))


static func str_joinPart(rt, _o, a: Array) -> Variant:
	return joined(rt, a[0], a[1].a.slice(a[2], a[2] + a[3]))


static func str_format(rt, _o, a: Array) -> Variant:
	return Text.composite(rt, a[0], a[1].a)


static func str_formatBy(rt, _o, a: Array) -> Variant:
	return Text.composite(rt, a[1], a[2].a)


static func str_compare(rt, o, a: Array) -> Variant:
	return str_compareWith(rt, o, a)


static func str_compareWith(rt, _o, a: Array) -> Variant:
	if a[0] == null or a[1] == null:
		return int(a[0] != null) - int(a[1] != null)
	var x: String = a[0]
	var y: String = a[1]
	if a.size() > 2 and _ignores(a[2]):
		x = x.to_lower()
		y = y.to_lower()
	if a.size() > 2 and a[2] is EnumVal and a[2].v >= 4:
		return rt.compare_code(x, y)
	return rt.collate(x, y)


static func str_compareOrdinal(rt, _o, a: Array) -> Variant:
	if a[0] == null or a[1] == null:
		return int(a[0] != null) - int(a[1] != null)
	return rt.compare_code(a[0], a[1])


# ---------------------------------------------------------------- jen Java

static func jstr_new(_rt, _o, a: Array) -> Variant:
	return JStr.new("" if a.is_empty() else _s(a[0]))


static func jstr_length(_rt, o, _a: Array) -> Variant:
	return _size(_s(o))


static func jstr_charAt(rt, o, a: Array) -> Variant:
	var s := _s(o)
	if a[0] < 0 or a[0] >= s.length():
		return _outside(rt, "Index %d out of bounds for length %d" % [a[0], s.length()], a[0], s.length())
	return Vector2i(s.unicode_at(a[0]), 1)


static func jstr_codePointAt(rt, o, a: Array) -> Variant:
	var c: Variant = jstr_charAt(rt, o, a)
	return c.x if c != null else null


static func jstr_isEmpty(_rt, o, _a: Array) -> Variant:
	return _s(o) == ""


static func jstr_isBlank(_rt, o, _a: Array) -> Variant:
	return o.strip_edges() == ""


static func jstr_substring(rt, o, a: Array) -> Variant:
	var s := _s(o)
	var end: int = a[1] if a.size() > 1 else s.length()
	if a[0] < 0 or end > s.length() or a[0] > end:
		return _outside(rt, "Range [%d, %d) out of bounds for length %d" % [a[0], end, s.length()], a[0] if a[0] < 0 or a[0] > s.length() else end, s.length())
	return s.substr(a[0], end - a[0])


static func jstr_chars(rt, o, _a: Array) -> Variant:
	var s := _s(o)
	return rt.new_seq(func(r):
		var data := []
		r.spend(s.length() >> 6)
		for i in s.length():
			data.append(s.unicode_at(i))
		return r.iterate(r.new_array(null, data)))


static func jstr_lines(rt, o, _a: Array) -> Variant:
	var data := Array(o.replace("\r\n", "\n").split("\n"))
	rt.spend(data.size() >> 4)
	if data[-1] == "":
		data.pop_back()
	return rt.new_seq(func(r): return r.iterate(r.new_array(null, data)))


static func jstr_repeat(rt, o, a: Array) -> Variant:
	if a[0] < 0:
		rt.fail("IllegalArgumentException", "count is negative: %d" % a[0], "Text nejde opakovat %d krát." % a[0], "A text cannot be repeated %d times." % a[0])
		return null
	if o.length() * a[0] > rt.MAX_TEXT:
		rt.too_long()
		return null
	return o.repeat(a[0])


static func jstr_compareToIgnoreCase(rt, o, a: Array) -> Variant:
	return rt.compare_code(o.to_upper().to_lower(), a[0].to_upper().to_lower())


static func jstr_equalsIgnoreCase(_rt, o, a: Array) -> Variant:
	return a[0] != null and o.to_lower() == a[0].to_lower()


static func jstr_intern(_rt, o, _a: Array) -> Variant:
	return o


static func jstr_formatted(rt, o, a: Array) -> Variant:
	return Text.formatter(rt, o, a[0].a)


static func jstr_format(rt, _o, a: Array) -> Variant:
	return Text.formatter(rt, a[0], a[1].a)


static func jstr_valueOf(rt, _o, a: Array) -> Variant:
	return rt.text(a[0])


static func jstr_indent(rt, o, a: Array) -> Variant:
	var lines := Array(o.split("\n"))
	rt.spend(lines.size())
	if lines[-1] == "":
		lines.pop_back()
	return "".join(lines.map(func(s): return " ".repeat(maxi(a[0], 0)) + (s if a[0] >= 0 else s.substr(mini(-a[0], s.length() - s.lstrip(" ").length()))) + "\n"))


## Regulární výraz Javy. null = zapsaný špatně.
static func _regex(rt, pattern: String, whole := false) -> RegEx:
	var known: Dictionary = rt._found.get_or_add("regex", {})
	var key := pattern + ("$" if whole else "")
	if not known.has(key):
		var r := RegEx.new()
		known[key] = r if r.compile("^(?:%s)\\z" % pattern if whole else pattern, false) == OK else null
	if known[key] == null:
		rt.fail("IllegalArgumentException", "Bad pattern near index 0\n%s" % pattern, "Regulární výraz „%s“ je zapsaný špatně." % pattern, "The regular expression \"%s\" is written wrong." % pattern,
			"Znaky . | * + ? ( ) [ { mají zvláštní význam, piš před ně \\\\.", "The characters . | * + ? ( ) [ { are special, write \\\\ before them.")
	return known[key]


## Výraz, který zkouší příliš mnoho možností, by hru zdržel; čas nad běžnou mez stojí kroky.
static func _timed(rt, work: Callable) -> Variant:
	var start := Time.get_ticks_usec()
	var out: Variant = work.call()
	var spent := Time.get_ticks_usec() - start
	if spent > 3000:
		rt.spend(spent >> 5)
	return out


static func jstr_matches(rt, o, a: Array) -> Variant:
	var r := _regex(rt, a[0], true)
	return r != null and _timed(rt, func(): return r.search(o)) != null


static func jstr_replaceAll(rt, o, a: Array) -> Variant:
	var r := _regex(rt, a[0])
	return _short(rt, _timed(rt, func(): return r.sub(o, a[1], true))) if r != null else null


static func jstr_replaceFirst(rt, o, a: Array) -> Variant:
	var r := _regex(rt, a[0])
	return _timed(rt, func(): return r.sub(o, a[1], false)) if r != null else null


static func jstr_split(rt, o, a: Array) -> Variant:
	var limit: int = a[1] if a.size() > 1 else 0
	var out := []
	var from := 0
	if a[0].length() == 1 and not a[0] in ".$|()[{^?*+\\":
		while limit <= 0 or out.size() < limit - 1:
			var at: int = o.find(a[0], from)
			if at < 0:
				break
			out.append(o.substr(from, at - from))
			from = at + 1
			if not rt.spend():
				return null
	else:
		var r := _regex(rt, a[0])
		if r == null:
			return null
		var hits: Array = _timed(rt, func(): return r.search_all(o))
		rt.spend(hits.size() >> 2)
		for m: RegExMatch in hits:
			if limit > 0 and out.size() >= limit - 1:
				break
			if m.get_end() == m.get_start() and (m.get_start() == 0 or m.get_start() >= o.length()) or m.get_end() == 0:
				continue
			out.append(o.substr(from, m.get_start() - from))
			from = m.get_end()
	if from == 0 and out.is_empty():
		return _texts(rt, [o])
	out.append(o.substr(from))
	while limit == 0 and not out.is_empty() and out[-1] == "":
		out.pop_back()
	return _texts(rt, out.map(func(s): return JStr.new(s)))

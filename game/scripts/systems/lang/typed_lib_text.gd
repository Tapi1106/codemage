extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: formátování, StringBuilder, StringJoiner a znaky.

const Format = preload("res://scripts/systems/lang/typed_format.gd")
const Decimal = preload("res://scripts/systems/lang/typed_decimal.gd")


# ---------------------------------------------------------------- string.Format

static func composite(rt, format: Variant, items: Array) -> Variant:
	if format == null:
		rt.fail("ArgumentNullException", "Value cannot be null. (Parameter 'format')", "Formát je null.", "The format is null.")
		return null
	var s: String = format
	var out := ""
	var i := 0
	while i < s.length():
		var c := s[i]
		if c in "{}" and i + 1 < s.length() and s[i + 1] == c:
			out += c
			i += 2
			continue
		if c == "}":
			return _bad_format(rt, "Input string was not in a correct format. Failure to parse near offset %d. Unexpected closing brace without a corresponding opening brace." % (i + 1))
		if c != "{":
			out += c
			i += 1
			continue
		var end := s.find("}", i)
		if end < 0:
			return _bad_format(rt, "Input string was not in a correct format. Failure to parse near offset %d. Format item ends prematurely." % s.length())
		var hole := s.substr(i + 1, end - i - 1)
		var spec := hole.substr(hole.find(":") + 1) if ":" in hole else ""
		var head := hole.get_slice(":", 0)
		var number := head.get_slice(",", 0).strip_edges()
		if not number.is_valid_int() or number[0] in "+-":
			return _bad_format(rt, "Input string was not in a correct format. Failure to parse near offset %d. Expected an ASCII digit." % (i + 1))
		if number.to_int() >= items.size():
			return _bad_format(rt, "Index (zero based) must be greater than or equal to zero and less than the size of the argument list.")
		var part: String = rt.formatted(items[number.to_int()], spec)
		var width := head.get_slice(",", 1).strip_edges().to_int() if "," in head else 0
		out += part.rpad(mini(-width, rt.MAX_TEXT)) if width < 0 else part.lpad(mini(width, rt.MAX_TEXT))
		if rt._failed:
			return null
		if out.length() > rt.MAX_TEXT:
			rt.too_long()
			return null
		i = end + 1
	return out


static func _bad_format(rt, message: String) -> Variant:
	rt.fail("FormatException", message, "Formát textu nesedí s hodnotami.", "The text format does not fit the values.", "Čísla ve složených závorkách začínají nulou.", "The numbers in braces start at zero.")
	return null


# ---------------------------------------------------------------- String.format Javy

static func formatter(rt, format: Variant, items: Array) -> Variant:
	if format == null:
		rt.null_error()
		return null
	var s: String = format
	var out := ""
	var i := 0
	var next := 0
	while i < s.length():
		var at := s.find("%", i)
		if at < 0:
			out += s.substr(i)
			break
		out += s.substr(i, at - i)
		var spec := _specification(s, at + 1)
		i = spec.end
		if i >= s.length() or not s[i] in "dfsSbBcCxXoeEgGn%hH":
			_unknown_conversion(rt, s[i] if i < s.length() else "%")
			return null
		var kind := s[i]
		i += 1
		var part := "\n" if kind == "n" else kind
		if not kind in "n%":
			var index: int = spec.index
			if index < 0:
				index = next
				next += 1
			if index >= items.size():
				rt.fail("MissingFormatArgumentException", "Format specifier '%s'" % s.substr(at, i - at), "Pro %s chybí hodnota." % s.substr(at, i - at), "There is no value for %s." % s.substr(at, i - at),
					"Za formátem musí být tolik hodnot, kolik je v něm %.", "The format needs as many values as it has % signs.")
				return null
			part = _converted(rt, kind, spec, items[index])
		if rt._failed:
			return null
		out += _padded(part, spec, mini(spec.width, rt.MAX_TEXT))
		if out.length() > rt.MAX_TEXT:
			rt.too_long()
			return null
	return out


## Přečte 1$, příznaky, šířku a počet míst. end je místo písmene.
static func _specification(s: String, i: int) -> Dictionary:
	var spec := {"flags": "", "width": 0, "places": -1, "index": -1, "end": i}
	var start := i
	i = _after_digits(s, i)
	if i < s.length() and s[i] == "$":
		spec.index = s.substr(start, i - start).to_int() - 1
		i += 1
	else:
		i = start
	while i < s.length() and s[i] in "-#+ 0,(":
		spec.flags += s[i]
		i += 1
	start = i
	i = _after_digits(s, i)
	spec.width = s.substr(start, i - start).to_int()
	if i < s.length() and s[i] == ".":
		start = i + 1
		i = _after_digits(s, start)
		spec.places = s.substr(start, i - start).to_int()
	spec.end = i
	return spec


static func _after_digits(s: String, i: int) -> int:
	while i < s.length() and s[i] in "0123456789":
		i += 1
	return i


static func _unknown_conversion(rt, c: String) -> void:
	rt.fail("UnknownFormatConversionException", "Conversion = '%s'" % c, "Za %% patří d, f, s, c, b nebo n, ne „%s“." % c, "%% must be followed by d, f, s, c, b or n, not \"%s\"." % c,
		"Samotné procento se píše %%.", "A plain percent sign is written %%.")


static func _padded(part: String, spec: Dictionary, width: int) -> String:
	if "-" in spec.flags:
		return part.rpad(width)
	if "0" in spec.flags and part != "" and not part.begins_with("NaN") and not "Inf" in part:
		var sign_size := 1 if part[0] in "+- (" else 0
		return part.left(sign_size) + part.substr(sign_size).lpad(width - sign_size, "0")
	return part.lpad(width)


static func _converted(rt, kind: String, spec: Dictionary, v: Variant) -> String:
	var low := kind.to_lower()
	var plain: Variant = v.v if v is Boxed else v
	var out := ""
	if low == "b":
		out = "false" if v == null else (str(v) if v is bool else "true")
	elif v == null:
		out = "null"
	elif low == "s":
		out = rt.text(v)
		if spec.places >= 0:
			out = out.left(spec.places)
	elif low == "h":
		out = "%x" % (rt.hash_of(v) & 4294967295)
	elif low == "c" and (v is Vector2i or plain is int):
		out = rt.char_text(v.x if v is Vector2i else plain)
	elif low in ["d", "x", "o"] and (plain is int or v is Decimal.Big and v.kind == 1):
		return _whole(plain, low, kind, spec, v is Boxed and v.t.name == "long")
	elif low in ["f", "e", "g"] and (v is float or v is Vector3 or v is Decimal.Big and v.kind == 2):
		out = _decimal(rt, v, low, spec)
	else:
		var type: String = rt.type_name(rt.type_of_value(v))
		rt.fail("IllegalFormatConversionException", "%s != %s" % [kind, type], "%%%s se k hodnotě typu %s nehodí." % [kind, rt.L.show(rt.type_of_value(v))],
			"%%%s does not fit a value of type %s." % [kind, rt.L.show(rt.type_of_value(v))], "Celá čísla vypisuje %d, desetinná %.2f, cokoli %s.", "Use %d for whole numbers, %.2f for decimal numbers and %s for anything.")
		return ""
	return out.to_upper() if kind != low else out


static func _whole(v: Variant, low: String, kind: String, spec: Dictionary, long: bool) -> String:
	if low == "d":
		var digits: String = Format.exact(v)[0].rpad(Format.exact(v)[1], "0")
		return _signed(Format.grouped(digits) if "," in spec.flags else digits, Format.is_negative(v), spec)
	var n: int = v if v is int else int(Decimal.to_whole(v))
	if n < 0 and not long:
		n &= 4294967295
	var out := Format.based(n, 16 if low == "x" else 8)
	if "#" in spec.flags:
		out = ("0x" if low == "x" else "0") + out
	return out.to_upper() if kind == "X" else out


static func _signed(digits: String, negative: bool, spec: Dictionary) -> String:
	if negative:
		return "(" + digits + ")" if "(" in spec.flags else "-" + digits
	return "+" + digits if "+" in spec.flags else (" " + digits if " " in spec.flags else digits)


static func _decimal(rt, v: Variant, low: String, spec: Dictionary) -> String:
	var x: float = 0.0 if v is Decimal.Big else (float(v.x) if v is Vector3 else v)
	if is_nan(x):
		return "NaN"
	rt.spend_exponent(x)
	var negative := Format.is_negative(v)
	if is_inf(x):
		return _signed("Infinity", negative, spec)
	var places: int = spec.places if spec.places >= 0 else 6
	if places > rt.MAX_TEXT:
		rt.too_long()
		return ""
	var out := ""
	match low:
		"f":
			var parts := Format.java_fixed(v, places)
			out = (Format.grouped(parts[0]) if "," in spec.flags else parts[0]) + ("." + parts[1] if places > 0 else "")
		"e":
			out = Format.java_scientific(v, places)
		_:
			out = Format.java_general(v, places)
	return _signed(out, negative, spec)


# ---------------------------------------------------------------- StringBuilder

static func _built(rt, o: Holder, s: String) -> Holder:
	if s.length() > rt.MAX_TEXT:
		rt.too_long()
	else:
		o.d = s
	return o


static func _shown(rt, v: Variant) -> String:
	if v is Arr and v.t != null and v.t.args[0].name == "char":
		return "".join(v.a.map(func(c): return rt.char_text(c.x)))
	return rt.text(v)


static func _outside(rt, message: String, at: int, size: int) -> Variant:
	rt.fail("StringIndexOutOfBoundsException" if rt.java else "ArgumentOutOfRangeException", message, "Pozice %d je mimo text o délce %d." % [at, size],
		"The position %d is outside a text of length %d." % [at, size])
	return null


static func sb_new(rt, _o, a: Array) -> Variant:
	return rt.new_holder("", rt.text(a[0]) if not a.is_empty() and not a[0] is int and a[0] != null else "")


static func sb_append(rt, o, a: Array) -> Variant:
	return _built(rt, o, o.d + _shown(rt, a[0]))


static func sb_appendRepeat(rt, o, a: Array) -> Variant:
	if a[1] < 0:
		return _outside(rt, "Specified argument was out of the range of valid values. (Parameter 'repeatCount')", a[1], o.d.length())
	if a[1] * rt.text(a[0]).length() > rt.MAX_TEXT:
		rt.too_long()
		return null
	return _built(rt, o, o.d + rt.text(a[0]).repeat(a[1]))


static func sb_appendPart(rt, o, a: Array) -> Variant:
	return _built(rt, o, o.d + a[0].substr(a[1], a[2]))


static func sb_appendLine(rt, o, a: Array) -> Variant:
	return _built(rt, o, o.d + (rt.text(a[0]) if not a.is_empty() else "") + "\n")


static func sb_appendFormat(rt, o, a: Array) -> Variant:
	var s: Variant = composite(rt, a[0], a[1].a)
	return _built(rt, o, o.d + s) if s != null else null


static func sb_appendJoin(rt, o, a: Array) -> Variant:
	var parts := PackedStringArray()
	for x in rt.all(a[1]):
		parts.append(rt.text(x))
		if not rt.spend():
			return null
	return _built(rt, o, o.d + rt.text(a[0]).join(parts))


static func sb_insert(rt, o, a: Array) -> Variant:
	if a[0] < 0 or a[0] > o.d.length():
		return _outside(rt, "Range [%d, %d) out of bounds for length %d" % [a[0], o.d.length(), o.d.length()] if rt.java else "Index was out of range. Must be non-negative and less than or equal to the size of the collection. (Parameter 'index')", a[0], o.d.length())
	return _built(rt, o, o.d.insert(a[0], _shown(rt, a[1])))


static func sb_remove(rt, o, a: Array) -> Variant:
	if a[0] < 0 or a[1] < 0 or a[0] + a[1] > o.d.length():
		return _outside(rt, "Index was out of range. Must be non-negative and less than or equal to the size of the collection. (Parameter '%s')" % ("index" if a[0] < 0 else "length"), a[0] + a[1], o.d.length())
	return _built(rt, o, o.d.left(a[0]) + o.d.substr(a[0] + a[1]))


static func sb_replace(rt, o, a: Array) -> Variant:
	var what: String = rt.text(a[0])
	return _built(rt, o, o.d.replace(what, rt.text(a[1]))) if rt.search(o.d.length(), what.length()) else null


static func sb_clear(rt, o, _a: Array) -> Variant:
	return _built(rt, o, "")


static func sb_toString(rt, o, a: Array) -> Variant:
	if a.size() == 2:
		if a[0] < 0 or a[1] < 0 or a[0] + a[1] > o.d.length():
			return _outside(rt, "Index and length must refer to a location within the string. (Parameter 'length')", a[0] + a[1], o.d.length())
		return o.d.substr(a[0], a[1])
	return o.d


static func sb_equals(_rt, o, a: Array) -> Variant:
	return a[0] != null and o.d == a[0].d


static func sb_length(_rt, o, _a: Array) -> Variant:
	return o.d.length()


static func sb_set_length(rt, o, a: Array) -> Variant:
	if a[0] > rt.MAX_TEXT:
		rt.too_long()
		return null
	return _built(rt, o, o.d.left(maxi(a[0], 0)).rpad(a[0], "�"))


static func sb_capacity(_rt, o, _a: Array) -> Variant:
	return maxi(16, o.d.length())


static func sb_item(rt, o, a: Array) -> Variant:
	if a[0] < 0 or a[0] >= o.d.length():
		rt.array_bounds(a[0], o.d.length())
		return null
	return Vector2i(o.d.unicode_at(a[0]), 1)


static func sb_set_item(rt, o, a: Array) -> Variant:
	if a[0] < 0 or a[0] >= o.d.length():
		return _outside(rt, "Index was out of range. Must be non-negative and less than the size of the collection. (Parameter 'index')", a[0], o.d.length())
	o.d = o.d.left(a[0]) + rt.text(a[1]) + o.d.substr(a[0] + 1)
	return null


static func jsb_appendPart(rt, o, a: Array) -> Variant:
	return _built(rt, o, o.d + rt.text(a[0]).substr(a[1], a[2] - a[1]))


static func jsb_repeat(rt, o, a: Array) -> Variant:
	return sb_appendRepeat(rt, o, [rt.text(a[0]) if not a[0] is int else String.chr(a[0]), a[1]])


static func jsb_reverse(rt, o, _a: Array) -> Variant:
	return _built(rt, o, o.d.reverse())


static func _index(rt, o: Holder, at: int) -> bool:
	if at >= 0 and at < o.d.length():
		return true
	_outside(rt, "Index %d out of bounds for length %d" % [at, o.d.length()], at, o.d.length())
	return false


static func jsb_charAt(rt, o, a: Array) -> Variant:
	return Vector2i(o.d.unicode_at(a[0]), 1) if _index(rt, o, a[0]) else null


static func jsb_deleteCharAt(rt, o, a: Array) -> Variant:
	return _built(rt, o, o.d.left(a[0]) + o.d.substr(a[0] + 1)) if _index(rt, o, a[0]) else null


static func jsb_setCharAt(rt, o, a: Array) -> Variant:
	if _index(rt, o, a[0]):
		o.d = o.d.left(a[0]) + rt.text(a[1]) + o.d.substr(a[0] + 1)
	return null


static func jsb_delete(rt, o, a: Array) -> Variant:
	return jsb_replace(rt, o, [a[0], a[1], ""])


static func jsb_replace(rt, o, a: Array) -> Variant:
	var end := mini(a[1], o.d.length())
	if a[0] < 0 or a[0] > end:
		return _outside(rt, "Range [%d, %d) out of bounds for length %d" % [a[0], end, o.d.length()], a[0], o.d.length())
	return _built(rt, o, o.d.left(a[0]) + rt.text(a[2]) + o.d.substr(end))


static func jsb_setLength(rt, o, a: Array) -> Variant:
	if a[0] < 0:
		return _outside(rt, "String index out of range: %d" % a[0], a[0], o.d.length())
	sb_set_length(rt, o, a)
	return null


static func jsb_indexOf(rt, o, a: Array) -> Variant:
	if not rt.search(o.d.length(), a[0].length()):
		return null
	return o.d.find(a[0], a[1] if a.size() > 1 else 0) if a[0] != "" else 0


static func jsb_lastIndexOf(rt, o, a: Array) -> Variant:
	return o.d.rfind(a[0]) if rt.search(o.d.length(), a[0].length()) else null


static func jsb_lastIndexOfFrom(_rt, o, a: Array) -> Variant:
	return -1 if a[1] < 0 else o.d.left(a[1] + a[0].length()).rfind(a[0])


static func jsb_substring(rt, o, a: Array) -> Variant:
	var end: int = a[1] if a.size() > 1 else o.d.length()
	if a[0] < 0 or end > o.d.length() or a[0] > end:
		return _outside(rt, "Range [%d, %d) out of bounds for length %d" % [a[0], end, o.d.length()], a[0], o.d.length())
	return o.d.substr(a[0], end - a[0])


## Data spojovače: části, oddělovač, začátek a konec, případně text pro prázdný.
static func joiner_new(rt, _o, a: Array) -> Variant:
	var out: Holder = rt.new_holder("", [])
	out.e = [rt.text(a[0]), rt.text(a[1]) if a.size() > 1 else "", rt.text(a[2]) if a.size() > 1 else ""]
	return out


static func joiner_add(rt, o, a: Array) -> Variant:
	o.d.append(rt.text(a[0]))
	return o


static func joiner_toString(rt, o, _a: Array) -> Variant:
	return rt.joiner_text(o)


static func joiner_setEmptyValue(rt, o, a: Array) -> Variant:
	o.e = o.e.slice(0, 3) + [rt.text(a[0])]
	return o


static func joiner_length(rt, o, _a: Array) -> Variant:
	return rt.joiner_text(o).length()


# ---------------------------------------------------------------- znaky

static func _code(v: Variant) -> int:
	return v.x if v is Vector2i else v


static func letter(c: int) -> bool:
	if c < 128:
		return c >= 97 and c <= 122 or c >= 65 and c <= 90
	var s := String.chr(c)
	return s.to_upper() != s.to_lower() or c >= 0x370 and c < 0x2000 or c in [0xAA, 0xBA, 0xDF] or c >= 0x3040 and c < 0xD7FF


static func digit(c: int) -> bool:
	return c >= 48 and c <= 57


static func chr_isLetter(_rt, _o, a: Array) -> Variant:
	return letter(_code(a[0]))


static func chr_isDigit(_rt, _o, a: Array) -> Variant:
	return digit(_code(a[0]))


static func chr_isLetterOrDigit(_rt, _o, a: Array) -> Variant:
	return letter(_code(a[0])) or digit(_code(a[0]))


static func chr_isWhiteSpace(rt, _o, a: Array) -> Variant:
	var c := _code(a[0])
	return c >= 9 and c <= 13 or c == 32 or not rt.java and c in [0x85, 0xA0] or c >= 0x2000 and c <= 0x200A or rt.java and c >= 28 and c <= 31


static func chr_isUpper(_rt, _o, a: Array) -> Variant:
	var s := String.chr(_code(a[0]))
	return s.to_lower() != s and s.to_upper() == s


static func chr_isLower(_rt, _o, a: Array) -> Variant:
	var s := String.chr(_code(a[0]))
	return s.to_upper() != s and s.to_lower() == s or s == "ß"


static func chr_isPunctuation(_rt, _o, a: Array) -> Variant:
	return String.chr(_code(a[0])) in "!\"#%&'()*,-./:;?@[\\]_{}„“”‚‘’–—…«»§¿¡"


static func chr_isSymbol(_rt, _o, a: Array) -> Variant:
	return String.chr(_code(a[0])) in "$+<=>^`|~°©®±€£¥×÷¬→←"


static func chr_isControl(_rt, _o, a: Array) -> Variant:
	var c := _code(a[0])
	return c < 32 or c >= 127 and c < 160


static func chr_isSeparator(_rt, _o, a: Array) -> Variant:
	return _code(a[0]) in [32, 160]


static func chr_toUpper(_rt, _o, a: Array) -> Variant:
	var s := String.chr(a[0].x).to_upper()
	return Vector2i(s.unicode_at(0), 1) if s.length() == 1 else a[0]


static func chr_toLower(_rt, _o, a: Array) -> Variant:
	var s := String.chr(a[0].x).to_lower()
	return Vector2i(s.unicode_at(0), 1) if s.length() == 1 else a[0]


static func chr_getNumericValue(_rt, _o, a: Array) -> Variant:
	return float(a[0].x - 48) if digit(a[0].x) else -1.0


static func chr_parse(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		rt.fail("ArgumentNullException", "Value cannot be null. (Parameter 's')", "Text je null.", "The text is null.")
		return null
	if a[0].length() != 1:
		rt.fail("FormatException", "String must be exactly one character long.", "Text musí mít právě jeden znak.", "The text must have exactly one character.")
		return null
	return Vector2i(a[0].unicode_at(0), 1)


static func chr_tryParse(_rt, _o, a: Array) -> Variant:
	var ok: bool = a[0] != null and a[0].length() == 1
	a[1][0] = Vector2i(a[0].unicode_at(0), 1) if ok else Vector2i(0, 1)
	return ok


static func chr_isAsciiDigit(_rt, _o, a: Array) -> Variant:
	return digit(a[0].x)


static func chr_isAsciiLetter(_rt, _o, a: Array) -> Variant:
	return a[0].x < 128 and letter(a[0].x)


static func chr_isAsciiLetterOrDigit(_rt, _o, a: Array) -> Variant:
	return a[0].x < 128 and (letter(a[0].x) or digit(a[0].x))


static func chr_isAsciiLetterUpper(_rt, _o, a: Array) -> Variant:
	return a[0].x >= 65 and a[0].x <= 90


static func chr_isAsciiLetterLower(_rt, _o, a: Array) -> Variant:
	return a[0].x >= 97 and a[0].x <= 122


static func chr_isBetween(_rt, _o, a: Array) -> Variant:
	return a[0].x >= a[1].x and a[0].x <= a[2].x


static func chr_isLetterAt(_rt, _o, a: Array) -> Variant:
	return letter(a[0].unicode_at(a[1]))


static func chr_isDigitAt(_rt, _o, a: Array) -> Variant:
	return digit(a[0].unicode_at(a[1]))


static func jchr_getNumericValue(_rt, _o, a: Array) -> Variant:
	return _digit_of(_code(a[0]), 36)


static func _digit_of(c: int, base: int) -> int:
	var v := c - 48 if digit(c) else (c - 87 if c >= 97 and c <= 122 else (c - 55 if c >= 65 and c <= 90 else -1))
	return v if v < base else -1


static func jchr_digit(_rt, _o, a: Array) -> Variant:
	return _digit_of(a[0].x, a[1])


static func jchr_forDigit(_rt, _o, a: Array) -> Variant:
	return Vector2i("0123456789abcdefghijklmnopqrstuvwxyz".unicode_at(a[0]) if a[0] >= 0 and a[0] < a[1] else 0, 1)


static func jchr_toUpperCode(_rt, _o, a: Array) -> Variant:
	return String.chr(a[0]).to_upper().unicode_at(0)


static func jchr_toLowerCode(_rt, _o, a: Array) -> Variant:
	return String.chr(a[0]).to_lower().unicode_at(0)


static func jchr_fromCode(_rt, _o, a: Array) -> Variant:
	return String.chr(a[0])


static func jchr_toChars(rt, _o, a: Array) -> Variant:
	return rt.new_array(rt.L.array(rt.L.char_t), [Vector2i(a[0], 1)])


static func jchr_compare(_rt, o, a: Array) -> Variant:
	return a[0].x - a[1].x if o == null else o.x - a[0].x

extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C#: části textů a seznamů, bajty a jejich zápisy, MathF, doplňky front, množin a rozsahů.

const C = preload("res://scripts/systems/lang/typed_collections.gd")
const Lists = preload("res://scripts/systems/lang/typed_lib_lists.gd")
const Queues = preload("res://scripts/systems/lang/typed_lib_queues.gd")
const Console = preload("res://scripts/systems/lang/typed_lib_console.gd")
const Numbers = preload("res://scripts/systems/lang/typed_lib_numbers.gd")
const Maths = preload("res://scripts/systems/lang/typed_lib_math.gd")
const Decimal = preload("res://scripts/systems/lang/typed_decimal.gd")
const Bigs = preload("res://scripts/systems/lang/typed_lib_bigs.gd")
const Bits = preload("res://scripts/systems/lang/typed_lib_bits.gd")
const Big = Decimal.Big


# ---------------------------------------------------------------- texty

static func _text_part(v: Variant) -> String:
	return String.chr(v.x) if v is Vector2i else (String.chr(v) if v is int else v)


static func _bad_place(rt, name: String) -> Variant:
	rt.fail("ArgumentOutOfRangeException", "Index was out of range. Must be non-negative and less than or equal to the size of the collection. (Parameter 'startIndex')" if name == "startIndex" else "Count must be positive and count must refer to a location within the string/array/collection. (Parameter 'count')",
		"Část sahá mimo text.", "The part reaches outside the text.")
	return null


## Hledání jen v části textu: v C# od místa a s délkou, v Javě od–do.
static func str_indexOfPart(rt, o, a: Array) -> Variant:
	var end: int = a[2] if rt.java else a[1] + a[2]
	if rt.java and (a[1] < 0 or end > o.length() or a[1] > end):
		rt.fail("StringIndexOutOfBoundsException", "begin %d, end %d, length %d" % [a[1], end, o.length()], "Část sahá mimo text.", "The part reaches outside the text.")
		return null
	if a[1] < 0 or a[1] > o.length():
		return _bad_place(rt, "startIndex")
	if a[2] < 0 or end > o.length():
		return _bad_place(rt, "count")
	var what := _text_part(a[0])
	if not rt.search(end - a[1], what.length()):
		return null
	var at: int = o.substr(a[1], end - a[1]).find(what) if what != "" else 0
	return at + a[1] if at >= 0 else -1


## Hledání odzadu od daného místa: nález musí celý ležet před ním.
static func str_lastIndexOfPart(rt, o, a: Array) -> Variant:
	if o == "":
		return -1
	if a[1] < 0 or a[1] > o.length() or a[1] == o.length() and a[0] is Vector2i:
		rt.fail("ArgumentOutOfRangeException", "Index was out of range. Must be non-negative and less than or equal to the size of the collection. (Parameter 'startIndex')" if a[0] is String else "Index was out of range. Must be non-negative and less than the size of the collection. (Parameter 'startIndex')", "Místo leží mimo text.", "The place is outside the text.")
		return null
	var what := _text_part(a[0])
	return o.left(a[1] + 1).rfind(what) if rt.search(o.length(), what.length()) else null


static func str_lastIndexOfAny(rt, o, a: Array) -> Variant:
	if not rt.spend(o.length() >> 6):
		return null
	for i in range(o.length() - 1, -1, -1):
		if Vector2i(o.unicode_at(i), 1) in a[0].a:
			return i
	return -1


static func str_replaceLineEndings(_rt, o, a: Array) -> Variant:
	return o.replace("\r\n", "\n").replace("\r", "\n").replace("\n", a[0] if not a.is_empty() else "\n")


static func str_tryCopyTo(rt, o, a: Array) -> Variant:
	if a[0] < 0 or a[2] < 0 or a[3] < 0 or a[0] + a[3] > o.length() or a[2] + a[3] > a[1].a.size():
		return _bad_place(rt, "startIndex")
	for i in a[3]:
		a[1].a[a[2] + i] = Vector2i(o.unicode_at(a[0] + i), 1)
	return null


static func sb_insertTimes(rt, o, a: Array) -> Variant:
	if a[0] < 0 or a[0] > o.d.length():
		return _bad_place(rt, "startIndex")
	if a[2] < 0:
		return _bad_place(rt, "count")
	var s: String = a[1] if a[1] != null else ""
	if o.d.length() + s.length() * a[2] > rt.MAX_TEXT:
		rt.too_long()
		return null
	o.d = o.d.insert(a[0], s.repeat(a[2]))
	return o


# ---------------------------------------------------------------- bajty

static func _bytes(rt, x: Arr) -> PackedByteArray:
	return PackedByteArray(x.a if rt.spend(x.a.size() >> 4) else [])


static func _array(rt, data: PackedByteArray) -> Variant:
	return rt.new_array(rt._want, Array(data)) if rt.spend(data.size() >> 4) and rt.reserve(data.size()) else null


static func enc_getBytes(rt, _o, a: Array) -> Variant:
	return _array(rt, a[0].to_utf8_buffer()) if not Lists.missing(rt, a[0], "s") else null


static func enc_getByteCount(rt, _o, a: Array) -> Variant:
	return a[0].to_utf8_buffer().size() if not Lists.missing(rt, a[0], "s") else null


static func enc_getString(rt, _o, a: Array) -> Variant:
	return _bytes(rt, a[0]).get_string_from_utf8() if not Lists.missing(rt, a[0], "bytes") else null


## getBytes Javy: bajty jsou se znaménkem.
static func jstr_getBytes(rt, o, _a: Array) -> Variant:
	var data: PackedByteArray = o.to_utf8_buffer()
	if not rt.spend(data.size() >> 4) or not rt.reserve(data.size()):
		return null
	return rt.new_array(rt._want, Array(data).map(func(x): return x - 256 if x > 127 else x))


static func jstr_newBytes(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]) or not rt.spend(a[0].a.size() >> 4):
		return null
	return PackedByteArray(a[0].a.map(func(x): return x & 255)).get_string_from_utf8()


static func jstr_transform(rt, o, a: Array) -> Variant:
	return rt.call_fn(a[0], [JStr.new(o)])


static func conv_toBase64(rt, _o, a: Array) -> Variant:
	return Marshalls.raw_to_base64(_bytes(rt, a[0])) if not Lists.missing(rt, a[0], "inArray") else null


static func conv_fromBase64(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "s"):
		return null
	var s: String = a[0].replace(" ", "").replace("\n", "").replace("\r", "").replace("\t", "")
	var body := s.trim_suffix("=").trim_suffix("=")
	var good := s.length() % 4 == 0
	for c in body:
		good = good and c in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
	if not good:
		rt.fail("FormatException", "The input is not a valid Base-64 string as it contains a non-base 64 character, more than two padding characters, or an illegal character among the padding characters.", "Text není zápis Base64.", "The text is not valid Base64.")
		return null
	return _array(rt, Marshalls.base64_to_raw(s) if s != "" else PackedByteArray())


static func conv_toHex(rt, _o, a: Array) -> Variant:
	return _bytes(rt, a[0]).hex_encode().to_upper() if not Lists.missing(rt, a[0], "inArray") else null


static func conv_fromHex(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "s"):
		return null
	if a[0].length() % 2 == 1 or a[0] != "" and not a[0].is_valid_hex_number():
		rt.fail("FormatException", "The input is not a valid hex string as its length is not a multiple of 2." if a[0].length() % 2 == 1 else "The input is not a valid hex string as it contains a non-hex character.", "Text není zápis bajtů v šestnáctkové soustavě.", "The text is not valid hexadecimal.")
		return null
	return _array(rt, a[0].hex_decode())


static func conv_anyFloat(rt, o, a: Array) -> Variant:
	var v: Variant = Numbers.conv_anyDouble(rt, o, a)
	return Vector3(v, 0, 0) if v != null else null


# ---------------------------------------------------------------- čísla

static func _single(v: Variant) -> Variant:
	return Vector3(v, 0, 0)


## Funkce MathF počítají jako Math, výsledek se zaokrouhlí na float.
static func mathf_sin(rt, o, a: Array) -> Variant:
	return _single(Maths.math_sin(rt, o, [a[0].x]))


static func mathf_cos(rt, o, a: Array) -> Variant:
	return _single(Maths.math_cos(rt, o, [a[0].x]))


static func mathf_tan(rt, o, a: Array) -> Variant:
	return _single(Maths.math_tan(rt, o, [a[0].x]))


static func mathf_asin(rt, o, a: Array) -> Variant:
	return _single(Maths.math_asin(rt, o, [a[0].x]))


static func mathf_acos(rt, o, a: Array) -> Variant:
	return _single(Maths.math_acos(rt, o, [a[0].x]))


static func mathf_atan(rt, o, a: Array) -> Variant:
	return _single(Maths.math_atan(rt, o, [a[0].x]))


static func mathf_atan2(rt, o, a: Array) -> Variant:
	return _single(Maths.math_atan2(rt, o, [a[0].x, a[1].x]))


static func mathf_exp(rt, o, a: Array) -> Variant:
	return _single(Maths.math_exp(rt, o, [a[0].x]))


static func mathf_log(rt, o, a: Array) -> Variant:
	return _single(Maths.math_log(rt, o, a.map(func(x): return x.x)))


static func mathf_log10(rt, o, a: Array) -> Variant:
	return _single(Maths.math_log10(rt, o, [a[0].x]))


static func mathf_log2(rt, o, a: Array) -> Variant:
	return _single(Maths.math_log2(rt, o, [a[0].x]))


static func mathf_cbrt(rt, o, a: Array) -> Variant:
	return _single(Maths.math_cbrt(rt, o, [a[0].x]))


static func mathf_truncate(rt, o, a: Array) -> Variant:
	return _single(Maths.math_truncate(rt, o, [a[0].x]))


static func mathf_sign(rt, o, a: Array) -> Variant:
	return Maths.math_sign(rt, o, [float(a[0].x)])


static func mathf_roundTo(rt, _o, a: Array) -> Variant:
	if a[1] < 0 or a[1] > 6:
		rt.fail("ArgumentOutOfRangeException", "Rounding digits must be between 0 and 6, inclusive. (Parameter 'digits')", "Počet míst musí být 0 až 6.", "The number of digits must be 0 to 6.")
		return null
	var power := float("1" + "0".repeat(a[1]))
	return _single(Numbers.half_even(Vector3(a[0].x * power, 0, 0).x) / power) if absf(a[0].x) < 1e8 else a[0]


static func math_copySign(_rt, _o, a: Array) -> Variant:
	var minus: bool = a[1] < 0.0 or a[1] == 0.0 and 1.0 / a[1] < 0.0
	return -absf(a[0]) if minus else absf(a[0])


static func math_fma(_rt, _o, a: Array) -> Variant:
	var whole: float = a[0] * a[1]
	# Zbytek po zaokrouhlení součinu (Dekker) dá výsledek s jediným zaokrouhlením ve všech běžných případech.
	var x: float = 134217729.0 * a[0]
	var y: float = 134217729.0 * a[1]
	var xh: float = x - (x - a[0])
	var yh: float = y - (y - a[1])
	var rest: float = (a[0] - xh) * (a[1] - yh) - (((whole - xh * yh) - (a[0] - xh) * yh) - xh * (a[1] - yh))
	var sum: float = whole + a[2]
	if not is_finite(sum) or not is_finite(rest):
		return sum
	var part: float = sum - whole
	return sum + (((whole - (sum - part)) + (a[2] - part)) + rest)


static func math_log1p(_rt, _o, a: Array) -> Variant:
	var x: float = a[0]
	if absf(x) > 0.01:
		var u := 1.0 + x
		return Maths.math_log(null, null, [u]) + (x - (u - 1.0)) / u
	var out := 0.0
	for i in range(12, 0, -1):
		out = x * ((1.0 if i % 2 == 1 else -1.0) / i + out)
	return out if x != 0.0 else x


static func math_expm1(_rt, _o, a: Array) -> Variant:
	var x: float = a[0]
	if absf(x) > 0.01:
		return Maths.math_exp(null, null, [x]) - 1.0
	var out := 1.0
	for i in range(12, 1, -1):
		out = 1.0 + x / i * out
	return x * out


static func math_divRemLong(rt, _o, a: Array) -> Variant:
	if a[1] == 0:
		rt.divided_by_zero()
		return null
	if a[1] == -1 and a[0] == -9223372036854775808:
		rt.fail("OverflowException", "Arithmetic operation resulted in an overflow.", "Výsledek se do typu nevejde.", "The result does not fit in the type.")
		return null
	var out := Tup.new()
	out.t = rt._want
	out.a = [-a[0], 0] if a[1] == -1 else [a[0] / a[1], a[0] % a[1]]
	return out


static func num_isWhole(_rt, _o, a: Array) -> Variant:
	return is_finite(a[0]) and floorf(a[0]) == a[0]


static func num_isNegativeReal(_rt, _o, a: Array) -> Variant:
	return a[0] < 0.0 or a[0] == 0.0 and 1.0 / a[0] < 0.0


static func num_isPositiveReal(rt, o, a: Array) -> Variant:
	return not num_isNegativeReal(rt, o, a)


static func dec_compare(_rt, _o, a: Array) -> Variant:
	return Decimal.order(a[0], a[1])


## Stejný postup jako v .NET: logaritmus horních 64 bitů a k němu zbylé bity.
static func _big_log(rt, x: Big, base: float) -> Variant:
	if x.neg or x.m.is_empty():
		return NAN if x.neg else -INF
	var small: Variant = Decimal.to_whole(x)
	if small != null and small <= 2147483647:
		return Maths.math_log(rt, null, [float(small), base])
	var bits: int = Bigs.big_bitLength(rt, x, [])
	var top: Variant = Bits.big_shiftRight(rt, x, [bits - 64])
	return Maths.math_log(rt, null, [Decimal.to_float(top), base]) + (bits - 64) / Maths.math_log(rt, null, [base, 2.0]) if top != null else null


static func bigint_log(rt, _o, a: Array) -> Variant:
	return _big_log(rt, a[0], a[1] if a.size() > 1 else 2.718281828459045)


static func bigint_log10(rt, _o, a: Array) -> Variant:
	return _big_log(rt, a[0], 10.0)


static func bigint_isPow2(rt, o, _a: Array) -> Variant:
	return not o.neg and Bits.big_bitCount(rt, o, []) == 1


static func bigint_divRem(rt, _o, a: Array) -> Variant:
	var type: Type = rt._want
	var out := Tup.new()
	out.t = type
	out.a = [Bigs.bigint_over(rt, null, a), Bigs.bigint_rest(rt, null, a)]
	return out if not rt._failed else null


static func bigint_divRemOut(rt, _o, a: Array) -> Variant:
	var out: Variant = Bigs.bigint_over(rt, null, a)
	a[2][0] = Bigs.bigint_rest(rt, null, a)
	return out


static func dec_add(rt, _o, a: Array) -> Variant:
	return rt.decimal_op("+", a[0], a[1])


static func dec_subtract(rt, _o, a: Array) -> Variant:
	return rt.decimal_op("-", a[0], a[1])


static func dec_multiply(rt, _o, a: Array) -> Variant:
	return rt.decimal_op("*", a[0], a[1])


static func dec_divide(rt, _o, a: Array) -> Variant:
	return rt.decimal_op("/", a[0], a[1])


static func dec_remainder(rt, _o, a: Array) -> Variant:
	return rt.decimal_op("%", a[0], a[1])


static func dec_negate(_rt, _o, a: Array) -> Variant:
	return Decimal.negated(a[0])


# ---------------------------------------------------------------- seznamy, pole, fronty a množiny

static func _missed(rt, name: String) -> Variant:
	rt.fail("ArgumentOutOfRangeException", "Index was out of range. Must be non-negative and less than or equal to the size of the collection. (Parameter 'startIndex')" if name == "startIndex" else "Count must be positive and count must refer to a location within the string/array/collection. (Parameter 'count')",
		"Část sahá mimo kolekci.", "The part reaches outside the collection.")
	return null


static func list_indexOfPart(rt, o, a: Array) -> Variant:
	if a[1] < 0 or a[1] > o.a.size():
		return _missed(rt, "startIndex")
	if a[2] < 0 or a[1] + a[2] > o.a.size():
		return _missed(rt, "count")
	var at := Lists.find(rt, o.a.slice(a[1], a[1] + a[2]), a[0], 0)
	return at + a[1] if at >= 0 else -1


static func list_lastIndexOfFrom(rt, o, a: Array) -> Variant:
	if o.a.is_empty():
		return -1
	return Lists.find(rt, o.a, a[0], a[1], -1) if a[1] >= 0 and a[1] < o.a.size() else _missed(rt, "startIndex")


static func _where(rt, data: Array, from: int, f: Variant) -> Variant:
	if from < 0 or from > data.size():
		return _missed(rt, "startIndex")
	var at := Lists.index_where(rt, data.slice(from), f)
	return at + from if at >= 0 else -1


static func list_findIndexFrom(rt, o, a: Array) -> Variant:
	return _where(rt, o.a, a[0], a[1])


static func array_findIndexFrom(rt, _o, a: Array) -> Variant:
	return _where(rt, a[0].a, a[1], a[2]) if not Lists.missing(rt, a[0], "array") else null


static func array_lastIndexOfFrom(rt, _o, a: Array) -> Variant:
	return list_lastIndexOfFrom(rt, a[0], a.slice(1)) if not Lists.missing(rt, a[0], "array") else null


static func list_binarySearchBy(rt, o, a: Array) -> Variant:
	return Lists.search(rt, o.a, a[0], a[1])


static func array_binarySearchBy(rt, _o, a: Array) -> Variant:
	return Lists.search(rt, a[0].a, a[1], a[2]) if not Lists.missing(rt, a[0], "array") else null


static func list_sortPart(rt, o, a: Array) -> Variant:
	if not Lists._range(rt, o, a[0], a[1]) or not rt.spend(a[1] >> 3):
		return null
	var part: Array = o.a.slice(a[0], a[0] + a[1])
	Lists.sort(rt, part, a[2])
	for i in part.size():
		o.a[a[0] + i] = part[i]
	if o is Lst:
		o.version += 1
	return null


static func links_findLast(rt, o, a: Array) -> Variant:
	var n: C.Link = o.last
	while n != null and rt.spend():
		if rt.equal(n.value, a[0]):
			return n
		n = n.prev
	return null


static func heap_dequeueEnqueue(rt, o, a: Array) -> Variant:
	if o.a.is_empty():
		return Queues.heap_dequeue(rt, o, [])
	var out: Variant = o.a[0]
	Queues._four_down(rt, o, a[0], a[1])
	o.version += 1
	return out


static func heap_enqueueRange(rt, o, a: Array) -> Variant:
	for x in rt.all(a[0]):
		if rt._failed:
			return null
		Queues.heap_enqueue(rt, o, x.a if a.size() == 1 else [x, a[1]])
	return null


static func map_indexOfValue(rt, o, a: Array) -> Variant:
	var data: Array = o.m.list(rt)
	for i in data.size():
		if not rt.spend() or rt.equal(data[i].value, a[0]):
			return i
	return -1


static func range_getOffsetAndLength(rt, o, a: Array) -> Variant:
	var from: int = a[0] - o.d[0] if o.d[1] else o.d[0]
	var to: int = a[0] - o.d[2] if o.d[3] else o.d[2]
	if from < 0 or to > a[0] or from > to:
		rt.fail("ArgumentOutOfRangeException", "Specified argument was out of the range of valid values. (Parameter 'length')", "Rozsah je mimo délku %d." % a[0], "The range is outside the length %d." % a[0])
		return null
	var out := Tup.new()
	out.t = rt._want
	out.a = [from, to - from]
	return out


static func random_nextSingle(rt, o, _a: Array) -> Variant:
	return Vector3(Console.random_nextDouble(rt, o, []), 0, 0)


static func random_nextInt64Any(rt, o, a: Array) -> Variant:
	return Console.random_nextInt64(rt, o, [0, a[0]]) if not a.is_empty() else (Console.sharp_wide(rt, o) >> 1) & 9223372036854775807


static func console_number(_rt, _o, _a: Array) -> Variant:
	return 0


static func set_console_number(_rt, _o, _a: Array) -> Variant:
	return null


static func set_console_width(_rt, _o, _a: Array) -> Variant:
	return null


static func set_console_height(_rt, _o, _a: Array) -> Variant:
	return null


static func console_width(_rt, _o, _a: Array) -> Variant:
	return 80


static func console_height(_rt, _o, _a: Array) -> Variant:
	return 25


# ---------------------------------------------------------------- drobnosti

static func net_radians(_rt, _o, a: Array) -> Variant:
	return a[0] * PI / 180.0


static func net_degrees(_rt, _o, a: Array) -> Variant:
	return a[0] * 180.0 / PI


static func net_acosh(_rt, _o, a: Array) -> Variant:
	return acosh(a[0]) if a[0] >= 1.0 else NAN


static func net_asinh(_rt, _o, a: Array) -> Variant:
	var x := absf(a[0])
	if x < 0.0000000037 or not is_finite(x):
		return a[0]
	var out: float = Maths.math_log(null, null, [2.0 * x + 1.0 / (sqrt(x * x + 1.0) + x)]) if x > 2.0 else math_log1p(null, null, [x + x * x / (1.0 + sqrt(1.0 + x * x))])
	return -out if a[0] < 0.0 else out


static func net_atanh(_rt, _o, a: Array) -> Variant:
	var x := absf(a[0])
	if x >= 1.0 or is_nan(x) or x < 0.0000000037:
		return a[0] if x < 1.0 else (a[0] * INF if x == 1.0 else NAN)
	var out: float = 0.5 * math_log1p(null, null, [2.0 * x + 2.0 * x * x / (1.0 - x) if x < 0.5 else 2.0 * x / (1.0 - x)])
	return -out if a[0] < 0.0 else out


static func net_decToInt(rt, _o, a: Array) -> Variant:
	var v: Variant = Decimal.to_whole(Decimal.rounded(a[0], 0, 2))
	return v if v != null and Decimal.in_range(v, "int") else Numbers.too_large(rt, "an Int32")


static func net_minusOne(_rt, _o, _a: Array) -> Variant:
	return Decimal.of_int(-1)


static func net_second(_rt, _o, a: Array) -> Variant:
	return a[1]


static func net_toDecimal(rt, o, a: Array) -> Variant:
	var v: Variant = a[0].v if a[0] is Boxed else a[0]
	if v is String:
		return Numbers.dec_parse(rt, o, [v])
	if v is bool:
		v = int(v)
	return rt.cast_number(v if v != null else 0, "", "decimal", false)


static func net_log2(_rt, _o, a: Array) -> Variant:
	return 63 - Bits._leading(a[0], 64) if a[0] != 0 else 0


static func net_roundUp(_rt, _o, a: Array) -> Variant:
	var out := 1
	while out < a[0]:
		out <<= 1
	return out & 4294967295 if a[0] > 0 else 0


static func num_infinityFloat(_rt, _o, _a: Array) -> Variant:
	return Vector3(INF, 0, 0)


static func num_negativeInfinityFloat(_rt, _o, _a: Array) -> Variant:
	return Vector3(-INF, 0, 0)


static func index_first(rt, _o, _a: Array) -> Variant:
	return rt.end_index(0, false, rt._want)


static func index_end(rt, _o, _a: Array) -> Variant:
	return rt.end_index(0, true, rt._want)


static func range_all(rt, _o, _a: Array) -> Variant:
	return rt.new_holder("Range", [0, false, 0, true])


static func range_startAt(rt, _o, a: Array) -> Variant:
	return rt.new_holder("Range", a[0].d + [0, true])


static func range_endAt(rt, _o, a: Array) -> Variant:
	return rt.new_holder("Range", [0, false] + a[0].d)


static func array_sortRangeBy(rt, _o, a: Array) -> Variant:
	return list_sortPart(rt, a[0], a.slice(1)) if not Lists.missing(rt, a[0], "array") else null


# ---------------------------------------------------------------- drobnosti Javy

static func jstr_regionMatches(_rt, o, a: Array) -> Variant:
	var same_case: bool = not a[0] is bool or not a[0]
	if a[0] is bool:
		a = a.slice(1)
	if a[0] < 0 or a[2] < 0 or a[0] + a[3] > o.length() or a[2] + a[3] > a[1].length():
		return false
	var x: String = o.substr(a[0], maxi(a[3], 0))
	var y: String = a[1].substr(a[2], maxi(a[3], 0))
	return x == y if same_case else x.to_lower() == y.to_lower()


static func jstr_charset(rt, _o, _a: Array) -> Variant:
	return rt.new_holder("Charset")


## Zabalená malá čísla nesou svůj typ, rovnají se jen stejnému.
static func jnum_equalsShort(_rt, o, a: Array) -> Variant:
	return a[0] is Boxed and a[0].t.key == "Short" and a[0].v == o


static func jnum_equalsByte(_rt, o, a: Array) -> Variant:
	return a[0] is Boxed and a[0].t.key == "Byte" and a[0].v == o


static func jnum_unsignedShort(_rt, _o, a: Array) -> Variant:
	return a[0] & 65535


static func jnum_doubleToLongBits(_rt, _o, a: Array) -> Variant:
	var data := PackedByteArray()
	data.resize(8)
	data.encode_double(0, a[0])
	return data.decode_s64(0) if not is_nan(a[0]) else 9221120237041090560


static func jnum_longBitsToDouble(_rt, _o, a: Array) -> Variant:
	var data := PackedByteArray()
	data.resize(8)
	data.encode_s64(0, a[0])
	return data.decode_double(0)


static func jmath_nextUp(rt, o, a: Array) -> Variant:
	if a[0] == 0.0:
		return 4.9406564584124654e-324
	if is_nan(a[0]) or a[0] == INF:
		return a[0]
	return jnum_longBitsToDouble(rt, o, [jnum_doubleToLongBits(rt, o, a) + (1 if a[0] > 0.0 else -1)])


static func jmath_ulp(rt, o, a: Array) -> Variant:
	var x := absf(a[0])
	if not is_finite(x):
		return x
	if x == 1.7976931348623157e308:
		return 1.99584030953472e292
	return jmath_nextUp(rt, o, [x]) - x


static func jmath_signumFloat(_rt, _o, a: Array) -> Variant:
	return Vector3(signf(a[0].x), 0, 0) if a[0].x != 0.0 and not is_nan(a[0].x) else a[0]


static func jmath_ceilMod(rt, _o, a: Array) -> Variant:
	if a[1] == 0:
		rt.divided_by_zero()
		return null
	var r: int = 0 if a[1] == -1 else a[0] % a[1]
	return r - a[1] if r != 0 and (r ^ a[1]) >= 0 else r

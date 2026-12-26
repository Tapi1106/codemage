extends RefCounted
## Čísla Pythonu. Celé číslo v 64 bitech je int, větší PackedInt32Array podle js_bigint.gd; trim() vrací vždy ten menší tvar,
## takže stejná čísla mají stejný zápis. Funkce s rt účtují kroky za práci s obřími čísly a při chybě vrací FAIL.

const O := preload("res://scripts/systems/lang/py_objects.gd")
const Big := preload("res://scripts/systems/lang/js_bigint.gd")
const Num := preload("res://scripts/systems/lang/js_number.gd")
const Precise := preload("res://scripts/systems/lang/js_precise.gd")

const FAIL := O.FAIL
const MIN_INT := -9223372036854775807 - 1
const MAX_INT := 9223372036854775807
const EXACT := 9007199254740992            ## 2^53, do té meze je celé číslo ve float přesné
const PRIME := 2305843009213693951         ## 2^61 - 1, modul hash()
const WORD := 30                           ## bitů ve slově při bitových operacích s velkými čísly
const WORD_MASK := (1 << WORD) - 1
const MAX_TEXT_DIGITS := 4300

static var _limits := [Big.from_digits("-9223372036854775808"), Big.from_digits("9223372036854775807")]


# ---------------------------------------------------------------- převody

static func trim(value: PackedInt32Array) -> Variant:
	if value.size() < 4:
		return Big.to_int(value)
	if value.size() == 4 and (value[3] < 92233 or (Big.compare(value, _limits[0]) >= 0 and Big.compare(value, _limits[1]) <= 0)):
		return ((value[3] * Big.BASE + value[2]) * Big.BASE + value[1]) * value[0]
	return value


static func big(value: Variant) -> PackedInt32Array:
	return Big.from_int(value) if value is int else value


## Výsledek s velkými čísly, nebo výjimka, když je delší, než hra unese.
static func _made(rt: Object, value: PackedInt32Array) -> Variant:
	if value.size() > Big.MAX_LIMBS or value.is_empty():
		return rt.fail("OverflowError", "integer is too large for the game (limit is %d digits)" % ((Big.MAX_LIMBS - 1) * Big.DIGITS))
	return trim(value)


static func from_float(value: float) -> Variant:
	return int(value) if absf(value) < 9.2e18 else trim(Big.from_float(value))


static func to_float(rt: Object, value: Variant) -> Variant:
	if value is PackedInt32Array:
		var out := Big.to_float(value)
		return rt.fail("OverflowError", "int too large to convert to float") if is_inf(out) else out
	return float(value)


## Číslo ze zápisu v dané soustavě (malá písmena, bez předpony), UNSET když zápis nesedí.
static func from_base(digits: String, base: int) -> Variant:
	if digits.is_empty():
		return O.UNSET
	if digits.length() <= 12:
		var out := 0
		for i in digits.length():
			var digit := Num.DIGITS.find(digits[i])
			if digit < 0 or digit >= base:
				return O.UNSET
			out = out * base + digit
		return out
	var made: Variant = Big._from_base(digits, base)
	return O.UNSET if made == null else trim(made)


## int(text, base): mezery kolem, znaménko, podtržítka mezi číslicemi, předpona. UNSET, když text číslo není.
static func parse_int(text: String, base := 10) -> Variant:
	text = strip(text).to_lower()
	var minus := text.begins_with("-")
	if minus or text.begins_with("+"):
		text = text.substr(1)
	var prefix: int = {"0x": 16, "0b": 2, "0o": 8}.get(text.left(2), 0)
	if prefix > 0 and (base == 0 or base == prefix):
		text = text.substr(2).trim_prefix("_")
		base = prefix
	elif base == 0:
		base = 10
		if text.length() > 1 and text[0] == "0" and text.replace("0", "").replace("_", "") != "":
			return O.UNSET
	if text.is_empty() or text.begins_with("_") or text.ends_with("_") or text.contains("__"):
		return O.UNSET
	text = text.replace("_", "")
	if base != 10:
		var out: Variant = from_base(text, base)
		return negate(out) if minus and not out is Vector2i else out
	for i in text.length():
		var code := text.unicode_at(i)
		if code < 48 or code > 57:
			return O.UNSET
	if text.length() < 19:
		return -int(text) if minus else int(text)
	return trim(Big.from_digits(("-" if minus else "") + text))


static var _float_text := RegEx.create_from_string("^[+-]?(?:\\d+(?:_\\d+)*(?:\\.(?:\\d+(?:_\\d+)*)?)?|\\.\\d+(?:_\\d+)*)(?:e[+-]?\\d+(?:_\\d+)*)?$")


static func parse_float(text: String) -> Variant:
	text = strip(text).to_lower()
	var plain := text.trim_prefix("-") if text.begins_with("-") else text.trim_prefix("+")
	var minus := text.begins_with("-")
	if plain == "inf" or plain == "infinity":
		return -INF if minus else INF
	if plain == "nan":
		return NAN
	if _float_text.search(text) == null:
		return O.UNSET
	var out := Num.parse(plain.replace("_", ""))
	return -out if minus else out


## Ořízne bílé znaky jako str.strip().
static func strip(text: String) -> String:
	var from := 0
	var to := text.length()
	while from < to and is_space(text.unicode_at(from)):
		from += 1
	while to > from and is_space(text.unicode_at(to - 1)):
		to -= 1
	return text.substr(from, to - from)


static func is_space(code: int) -> bool:
	return code == 32 or (code >= 9 and code <= 13) or (code >= 28 and code <= 31) or code == 0x85 or code == 0xA0 \
		or code == 0x1680 or (code >= 0x2000 and code <= 0x200A) or code == 0x2028 or code == 0x2029 or code == 0x202F or code == 0x205F or code == 0x3000


static func int_text(rt: Object, value: Variant) -> Variant:
	if value is int:
		return str(value)
	if value.size() > MAX_TEXT_DIGITS / Big.DIGITS + 1:
		var length: int = (value.size() - 2) * Big.DIGITS + str(value[-1]).length()
		if length > MAX_TEXT_DIGITS:
			return rt.fail("ValueError", "Exceeds the limit (%d digits) for integer string conversion; use sys.set_int_max_str_digits() to increase the limit" % MAX_TEXT_DIGITS)
	return Big.to_text(value)


static func float_text(value: float) -> String:
	if is_nan(value):
		return "nan"
	if is_inf(value):
		return "inf" if value > 0 else "-inf"
	if value == floorf(value) and absf(value) < 1e15:
		return ("-0" if value == 0.0 and 1.0 / value < 0.0 else str(int(value))) + ".0"
	var decimal := Num.shortest(absf(value))
	var digits: String = decimal[0]
	var point: int = decimal[1]
	var out: String
	if point > 16 or point < -3:
		var exponent := point - 1
		out = "%s%se%s%02d" % [digits[0], "." + digits.substr(1) if digits.length() > 1 else "", "-" if exponent < 0 else "+", absi(exponent)]
	elif point <= 0:
		out = "0." + "0".repeat(-point) + digits
	elif digits.length() <= point:
		out = digits + "0".repeat(point - digits.length()) + ".0"
	else:
		out = digits.left(point) + "." + digits.substr(point)
	return "-" + out if value < 0 else out


## Zápis celého čísla v soustavě 2, 8 nebo 16, bez předpony.
static func based(value: Variant, base: int) -> String:
	if value is PackedInt32Array or value == MIN_INT:
		return Big.to_base(big(value), base)
	if value == 0:
		return "0"
	var rest := absi(value)
	var out := ""
	while rest > 0:
		out = Num.DIGITS[rest % base] + out
		rest /= base
	return "-" + out if value < 0 else out


# ---------------------------------------------------------------- celá čísla

static func negate(a: Variant) -> Variant:
	return trim(Big.negate(big(a))) if a is PackedInt32Array or a == MIN_INT else -a


static func add(rt: Object, a: Variant, b: Variant) -> Variant:
	if a is int and b is int:
		var c: int = a + b
		if ((a ^ c) & (b ^ c)) >= 0:
			return c
	return _made(rt, Big.add(big(a), big(b)))


static func sub(rt: Object, a: Variant, b: Variant) -> Variant:
	if a is int and b is int:
		var c: int = a - b
		if ((a ^ b) & (a ^ c)) >= 0:
			return c
	return _made(rt, Big.sub(big(a), big(b)))


static func mul(rt: Object, a: Variant, b: Variant) -> Variant:
	if a is int and b is int:
		if a < 2147483648 and a > -2147483648 and b < 2147483648 and b > -2147483648:
			return a * b
		if absf(float(a) * float(b)) < 9.2e18:
			return a * b
	var x := big(a)
	var y := big(b)
	if not rt.work(x.size() * y.size() / 4):
		return FAIL
	return _made(rt, Big.mul(x, y))


## [podíl dolů, zbytek se znaménkem dělitele]
static func divide(rt: Object, a: Variant, b: Variant) -> Variant:
	if b is int and b == 0:
		return rt.fail("ZeroDivisionError", "integer division or modulo by zero")
	if a is int and b is int and not (b == -1 and a == MIN_INT):
		var quotient: int = a / b
		var rest: int = a % b
		if rest != 0 and (rest < 0) != (b < 0):
			return [quotient - 1, rest + b]
		return [quotient, rest]
	var x := big(a)
	var y := big(b)
	if not rt.work(maxi(x.size() - y.size() + 1, 1) * y.size() / 4):
		return FAIL
	var parts := Big.divide(x, y)
	if parts[1][0] * y[0] < 0:
		return [trim(Big.add(parts[0], Big.from_int(-1))), trim(Big.add(parts[1], y))]
	return [trim(parts[0]), trim(parts[1])]


static func floor_div(rt: Object, a: Variant, b: Variant) -> Variant:
	var out: Variant = divide(rt, a, b)
	return FAIL if out is Vector2i else out[0]


static func modulo(rt: Object, a: Variant, b: Variant) -> Variant:
	if b is int and b == 0:
		return rt.fail("ZeroDivisionError", "integer modulo by zero")
	var out: Variant = divide(rt, a, b)
	return FAIL if out is Vector2i else out[1]


## a / b dvou celých čísel jako nejbližší float.
static func true_div(rt: Object, a: Variant, b: Variant) -> Variant:
	if b is int and b == 0:
		return rt.fail("ZeroDivisionError", "division by zero")
	if a is int and b is int and absi(a) <= EXACT and absi(b) <= EXACT and a != MIN_INT and b != MIN_INT:
		return float(a) / float(b)
	var x := big(a)
	var y := big(b)
	if x.size() == 1:
		return 0.0
	# Dvacet pět platných číslic podílu a jedna navíc za zbytek určí zaokrouhlení přesně.
	var shift := maxi((y.size() - x.size()) * Big.DIGITS + 25, 0)
	var parts := Big.divide(Big.mul(x, Big.power(Big.from_int(10), shift)), y)
	var digits := Big.to_text(parts[0]).trim_prefix("-") + ("1" if parts[1].size() > 1 else "0")
	var out := Num.parse(digits + "e" + str(-shift - 1))
	if is_inf(out):
		return rt.fail("OverflowError", "integer division result too large for a float")
	return -out if x[0] * y[0] < 0 else out


static func power(rt: Object, a: Variant, b: Variant) -> Variant:
	if b is int and b < 0:
		if a is int and a == 0:
			return rt.fail("ZeroDivisionError", "0.0 cannot be raised to a negative power")
		var base: Variant = to_float(rt, a)
		return FAIL if base is Vector2i else float_power(rt, base, float(b))
	if a is int and (a == 0 or a == 1 or a == -1):
		if b is int and b == 0:
			return 1
		return a if a >= 0 or modulo(rt, b, 2) == 1 else 1
	if b is PackedInt32Array:
		return _made(rt, PackedInt32Array())
	if a is int and log(absf(float(a))) * b < 43.5:
		var out := 1
		for i in b:
			out *= a
		return out
	var size := Big.power_size(big(a), b)
	if size > Big.MAX_LIMBS + 1:
		return _made(rt, PackedInt32Array())
	if not rt.work(size * size / 3):
		return FAIL
	return _made(rt, Big.power(big(a), b))


## pow(a, b, m)
static func power_mod(rt: Object, a: Variant, b: Variant, m: Variant) -> Variant:
	if m is int and m == 0:
		return rt.fail("ValueError", "pow() 3rd argument cannot be 0")
	if (b is int and b < 0) or (b is PackedInt32Array and b[0] < 0):
		a = _inverse(rt, a, m)
		if a is Vector2i:
			return FAIL
		b = negate(b)
	var out: Variant = modulo(rt, 1, m)
	var base: Variant = modulo(rt, a, m)
	while not (b is int and b == 0):
		var parts: Variant = divide(rt, b, 2)
		if parts[1] == 1:
			out = mul(rt, out, base)
			out = FAIL if out is Vector2i else modulo(rt, out, m)
		b = parts[0]
		if not (b is int and b == 0):
			base = mul(rt, base, base)
			base = FAIL if base is Vector2i else modulo(rt, base, m)
		if out is Vector2i or base is Vector2i or not rt.work(4):
			return FAIL
	return out


static func _inverse(rt: Object, a: Variant, m: Variant) -> Variant:
	var old: Variant = modulo(rt, a, m)
	var rest: Variant = m
	var old_factor: Variant = 1
	var factor: Variant = 0
	while not (rest is int and rest == 0):
		var parts: Variant = divide(rt, old, rest)
		if parts is Vector2i:
			return FAIL
		old = rest
		rest = parts[1]
		var next: Variant = sub(rt, old_factor, mul(rt, parts[0], factor))
		old_factor = factor
		factor = next
	if not (old is int and absi(old) == 1):
		return rt.fail("ValueError", "base is not invertible for the given modulus")
	return modulo(rt, old_factor if old == 1 else negate(old_factor), m)


static func compare(a: Variant, b: Variant) -> int:
	if a is int and b is int:
		return -1 if a < b else int(a > b)
	return Big.compare(big(a), big(b))


## Porovná celé číslo s float beze ztráty; NAN volající vyloučil.
static func compare_float(a: Variant, b: float) -> int:
	if a is int and absi(a) <= EXACT and a != MIN_INT:
		return -1 if a < b else int(a > b)
	if is_inf(b):
		return -1 if b > 0 else 1
	var order := compare(a, from_float(b))
	return order if order != 0 or b == floorf(b) else (-1 if b > 0 else 1)


# ---------------------------------------------------------------- bity

static func shift_left(rt: Object, a: Variant, b: Variant) -> Variant:
	if b is int and b < 0 or b is PackedInt32Array and b[0] < 0:
		return rt.fail("ValueError", "negative shift count")
	if a is int and b is int:
		if a == 0:
			return 0
		if b < 63 and absi(a) < (1 << (62 - b)) and a != MIN_INT:
			return a << b if a > 0 else -(-a << b)
	var factor: Variant = power(rt, 2, b)
	return FAIL if factor is Vector2i else mul(rt, a, factor)


static func shift_right(rt: Object, a: Variant, b: Variant) -> Variant:
	if b is int and b < 0 or b is PackedInt32Array and b[0] < 0:
		return rt.fail("ValueError", "negative shift count")
	if a is int:
		return a >> mini(b, 63) if b is int else (-1 if a < 0 else 0)
	if b is PackedInt32Array or b > Big.MAX_LIMBS * 24:
		return -1 if a[0] < 0 else 0
	return floor_div(rt, a, power(rt, 2, b))


## Slova po 30 bitech ve dvojkovém doplňku, od nejnižšího.
static func _words(value: Variant) -> PackedInt64Array:
	var out := PackedInt64Array()
	var negative: bool = value < 0 if value is int else value[0] < 0
	var rest := big(value)
	if negative:
		rest = Big.negate(Big.add(rest, Big.from_int(1)))
	while rest.size() > 1:
		var parts := Big._divide_small(rest, 1 << WORD)
		out.append(parts[1] if not negative else parts[1] ^ WORD_MASK)
		rest = parts[0]
	return out


static func bits(rt: Object, op: String, a: Variant, b: Variant) -> Variant:
	if a is int and b is int:
		match op:
			"&":
				return a & b
			"|":
				return a | b
		return a ^ b
	var x := _words(a)
	var y := _words(b)
	if not rt.work((x.size() + y.size()) * 8):
		return FAIL
	var fill_x := WORD_MASK if compare(a, 0) < 0 else 0
	var fill_y := WORD_MASK if compare(b, 0) < 0 else 0
	var words := PackedInt64Array()
	for i in maxi(x.size(), y.size()) + 1:
		var p := x[i] if i < x.size() else fill_x
		var q := y[i] if i < y.size() else fill_y
		words.append(p & q if op == "&" else (p | q if op == "|" else p ^ q))
	var negative := words[-1] == WORD_MASK
	var out := Big.ZERO
	var step := Big.from_int(1 << WORD)
	for i in range(words.size() - 1, -1, -1):
		out = Big.add(Big.mul(out, step), Big.from_int(words[i] ^ WORD_MASK if negative else words[i]))
	return trim(Big.sub(Big.negate(out), Big.from_int(1)) if negative else out)


static func bit_length(value: Variant) -> int:
	return based(value, 2).trim_prefix("-").length() if not (value is int and value == 0) else 0


# ---------------------------------------------------------------- desetinná čísla

static func float_divide(rt: Object, a: float, b: float, message: String) -> Variant:
	if b == 0.0:
		return rt.fail("ZeroDivisionError", message)
	var rest := fmod(a, b)
	var quotient := (a - rest) / b
	if rest != 0.0:
		if (b < 0.0) != (rest < 0.0):
			rest += b
			quotient -= 1.0
	else:
		rest = -0.0 if b < 0.0 else 0.0
	if quotient != 0.0:
		var whole := floorf(quotient)
		quotient = whole + 1.0 if quotient - whole > 0.5 else whole
	else:
		quotient = -0.0 if (a < 0.0) != (b < 0.0) else 0.0
	return [quotient, rest]


static func float_power(rt: Object, a: float, b: float) -> Variant:
	if b == 0.0 or a == 1.0:
		return 1.0
	if is_nan(a) or is_nan(b):
		return NAN
	var whole := b == floorf(b)
	if a == 0.0 and b < 0.0:
		return rt.fail("ZeroDivisionError", "0.0 cannot be raised to a negative power")
	if a < 0.0 and is_finite(a) and is_finite(b) and not whole:
		return rt.fail("ValueError", "complex numbers are not supported in the game")
	if is_inf(b):
		if absf(a) == 1.0:
			return 1.0
		return INF if (absf(a) > 1.0) == (b > 0.0) else 0.0
	var out: float = Precise.power(a, b) if is_finite(a) else pow(a, b)
	if is_inf(out) and is_finite(a):
		return rt.fail_with("OverflowError", [34, "Numerical result out of range"])
	return out


## round(x) bez počtu míst: polovina k sudému.
static func round_whole(value: float) -> Variant:
	var low := floorf(value)
	var rest := value - low
	if rest > 0.5 or (rest == 0.5 and fmod(low, 2.0) != 0.0):
		low += 1.0
	return from_float(low)


static func round_places(value: float, places: int) -> float:
	if not is_finite(value) or value == 0.0 or places > 330:
		return value
	if places < -330:
		return 0.0
	var parts := Num._bits(absf(value))
	var exact := Num.exact_digits(parts[0], parts[1])
	var count: int = exact[1] + places
	if count < 0:
		return -0.0 if value < 0 else 0.0
	var rounded := Num.round_digits(exact, count, true)
	if count == 0 and rounded[0] == "1" and exact[0] == "5":
		rounded = ["0", 1]
	var out := Num.parse("%se%d" % [rounded[0], rounded[1] - rounded[0].length()])
	return -out if value < 0 else out


## round(int, -n)
static func round_int(rt: Object, value: Variant, places: int) -> Variant:
	if places >= 0:
		return value
	var unit: Variant = power(rt, 10, -places)
	if unit is Vector2i:
		return FAIL
	var parts: Variant = divide(rt, value, unit)
	if parts is Vector2i:
		return FAIL
	var order := compare(mul(rt, parts[1], 2), unit)
	var up: bool = order > 0 or (order == 0 and modulo(rt, parts[0], 2) == 1)
	return mul(rt, add(rt, parts[0], 1) if up else parts[0], unit)


# ---------------------------------------------------------------- hash

static func _rotate(value: int, by: int) -> int:
	by = posmod(by, 61)
	return ((value << by) & PRIME) | (value >> (61 - by))


static func hash_int(value: Variant) -> int:
	var out: int
	if value is int:
		out = value % PRIME
	else:
		out = 0
		for i in range(value.size() - 1, 0, -1):
			# out * 10^7 mod 2^61-1 bez přetečení: po částech 10^7 = 0x989680
			var high := out >> 32
			var low := out & 0xFFFFFFFF
			out = (_rotate(high * Big.BASE % PRIME, 32) + low * Big.BASE % PRIME) % PRIME
			out = (out + value[i]) % PRIME
		out *= value[0]
	return -2 if out == -1 else out


static func hash_float(value: float) -> int:
	if is_inf(value):
		return 314159 if value > 0 else -314159
	if is_nan(value):
		return 0
	if value == floorf(value):
		return hash_int(from_float(value))
	var parts := Num._bits(absf(value))
	var out := _rotate(int(parts[0]) % PRIME, parts[1])
	out = -out if value < 0 else out
	return -2 if out == -1 else out


## Hash n-tice z hashů prvků (xxHash jako v CPythonu).
static func hash_tuple(hashes: Array) -> int:
	var out := 2870177450012600261
	for lane: int in hashes:
		out += lane * -4417276706812531889
		out = (out << 31) | ((out >> 33) & 0x7FFFFFFF)
		out *= -7046029288634856825
	out += hashes.size() ^ (2870177450012600261 ^ 3527539)
	return 1546275796 if out == -1 else out

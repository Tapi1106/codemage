extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: bity celých čísel, čísla bez znaménka, bity a zápisy velkých čísel, přesnost BigDecimal.

const Bigs = preload("res://scripts/systems/lang/typed_lib_bigs.gd")
const Numbers = preload("res://scripts/systems/lang/typed_lib_numbers.gd")
const Decimal = preload("res://scripts/systems/lang/typed_decimal.gd")
const Big = Decimal.Big
const UNIT_BITS := 30
const DIGITS := "0123456789abcdefghijklmnopqrstuvwxyz"


# ---------------------------------------------------------------- int a long

static func _width(rt, name := "long") -> int:
	return 64 if rt._want.name in ["long", "ulong"] or name == "wide" else 32


static func _fitted(v: int, bits: int, rt) -> int:
	if bits == 64:
		return v
	return v & 4294967295 if rt._want.name == "uint" else wrap32(v)


## Bitový posun doprava bez znaménka.
static func _down(v: int, by: int) -> int:
	return v if by == 0 else (v >> by) & ((1 << (64 - by)) - 1)


static func _rotated(rt, v: int, by: int) -> int:
	var bits := _width(rt)
	by = posmod(by, bits)
	if bits == 64:
		return (v << by) | _down(v, 64 - by) if by > 0 else v
	v &= 4294967295
	return _fitted((v << by) | (v >> (32 - by)), 32, rt)


static func bits_rotateLeft(rt, _o, a: Array) -> Variant:
	return _rotated(rt, a[0], a[1])


static func bits_rotateRight(rt, _o, a: Array) -> Variant:
	return _rotated(rt, a[0], -a[1])


static func bits_lowest(_rt, _o, a: Array) -> Variant:
	return a[0] & -a[0] if a[0] != -2147483648 else a[0]


static func _leading(v: int, bits: int) -> int:
	for i in bits:
		if (v >> (bits - 1 - i)) & 1:
			return i
	return bits


static func _trailing(v: int, bits: int) -> int:
	for i in bits:
		if (v >> i) & 1:
			return i
	return bits


static func bits_highestLong(_rt, _o, a: Array) -> Variant:
	return 1 << (63 - _leading(a[0], 64)) if a[0] != 0 else 0


static func bits_leading(_rt, _o, a: Array) -> Variant:
	return _leading(a[0], 32)


static func bits_leadingLong(_rt, _o, a: Array) -> Variant:
	return _leading(a[0], 64)


static func bits_trailing(_rt, _o, a: Array) -> Variant:
	return _trailing(a[0], 32)


static func bits_trailingLong(_rt, _o, a: Array) -> Variant:
	return _trailing(a[0], 64)


static func bits_count(_rt, _o, a: Array) -> Variant:
	var out := 0
	for i in 32:
		out += (a[0] >> i) & 1
	return out


static func bits_countLong(_rt, _o, a: Array) -> Variant:
	var out := 0
	for i in 64:
		out += (a[0] >> i) & 1
	return out


static func bits_log2(rt, _o, a: Array) -> Variant:
	if a[0] < 0 and rt._want.name != "ulong":
		rt.fail("ArgumentOutOfRangeException", "Non-negative number required. (Parameter 'value')", "Logaritmus záporného čísla neexistuje.", "A negative number has no logarithm.")
		return null
	return 63 - _leading(a[0], 64) if a[0] != 0 else 0


static func bits_reverseBytes(rt, _o, a: Array) -> Variant:
	var bits := _width(rt)
	var out := 0
	for i in bits / 8:
		out = out << 8 | (a[0] >> (i * 8)) & 255
	return _fitted(out, bits, rt)


static func bits_reverseLong(_rt, _o, a: Array) -> Variant:
	var out := 0
	for i in 64:
		out = out << 1 | (a[0] >> i) & 1
	return out


static func bits_unsignedText(_rt, _o, a: Array) -> Variant:
	return str(a[0] & 4294967295)


static func bits_unsignedTextLong(_rt, _o, a: Array) -> Variant:
	return unsigned_text(a[0])


static func bits_toLong(_rt, _o, a: Array) -> Variant:
	return a[0] & 4294967295


static func bits_compareUnsigned(_rt, _o, a: Array) -> Variant:
	var x: int = a[0] ^ (1 << 63)
	var y: int = a[1] ^ (1 << 63)
	return signi(int(x > y) - int(x < y))


static func bits_divideUnsigned(rt, _o, a: Array) -> Variant:
	return _unsigned_part(rt, a, false)


static func bits_remainderUnsigned(rt, _o, a: Array) -> Variant:
	return _unsigned_part(rt, a, true)


static func _unsigned_part(rt, a: Array, rest: bool) -> Variant:
	if a[1] == 0:
		rt.fail("ArithmeticException", "/ by zero", "Dělení nulou.", "Division by zero.")
		return null
	var x: int = a[0] & 4294967295
	var y: int = a[1] & 4294967295
	return wrap32(x % y if rest else x / y)


static func bits_parseUnsigned(rt, _o, a: Array) -> Variant:
	var base: int = a[1] if a.size() > 1 else 10
	var v: Variant = Numbers.jnum_parseBaseLong(rt, null, [a[0], base])
	if v == null:
		return null
	if v < 0 or v > 4294967295:
		Numbers.bad_number(rt, a[0], base)
		return null
	return wrap32(v)


## Integer.decode: 0x a # znamenají šestnáctkovou soustavu, 0 na začátku osmičkovou.
static func bits_decode(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		rt.null_error()
		return null
	var s: String = a[0]
	var sign := "-" if s.begins_with("-") else ""
	s = s.trim_prefix("-") if sign != "" else s.trim_prefix("+")
	var base := 10
	for start in ["0x", "0X", "#", "0"]:
		if s.begins_with(start) and s.length() > start.length():
			base = 16 if start != "0" else 8
			s = s.substr(start.length())
			break
	return Numbers.jnum_parseBase(rt, null, [sign + s, base])


# ---------------------------------------------------------------- bity BigInteger

static func _whole(n: int) -> Big:
	return Decimal.of_int(n, 1)


static func _two_to(rt, n: int) -> Variant:
	return Bigs.big_pow(rt, _whole(2), [n])


## Podíl zaokrouhlený dolů: posun doprava zachová znaménko jako u int.
static func _floored(rt, x: Variant, by: Variant) -> Variant:
	var out: Variant = Bigs._calculated(rt, "/", x, by)
	if out == null or not x.neg:
		return out
	return out if Decimal.compare_big(Bigs._calculated(rt, "*", out, by), x) == 0 else Bigs._calculated(rt, "-", out, _whole(1))


static func big_shiftLeft(rt, o, a: Array) -> Variant:
	if a[0] < 0:
		return _floored(rt, o, _two_to(rt, -a[0]))
	return Bigs._calculated(rt, "*", o, _two_to(rt, a[0]))


static func big_shiftRight(rt, o, a: Array) -> Variant:
	return big_shiftLeft(rt, o, [-a[0]])


## Číslo rozdělené po 30 bitech, záporné ve dvojkovém doplňku (poslední díl se opakuje donekonečna).
static func _units(rt, o: Big) -> Array:
	var x: Variant = o if not o.neg else Bigs._calculated(rt, "-", Decimal.negated(o), _whole(1))
	var unit := _whole(1 << UNIT_BITS)
	var out := []
	while x != null and not x.m.is_empty() and rt.spend():
		out.append(Decimal.to_whole(Bigs._calculated(rt, "%", x, unit)))
		x = Bigs._calculated(rt, "/", x, unit)
	out.append(0)
	if o.neg:
		out = out.map(func(v): return v ^ ((1 << UNIT_BITS) - 1))
	return out


static func _from_units(rt, units: Array) -> Variant:
	var full := (1 << UNIT_BITS) - 1
	var neg: bool = units[-1] == full
	var out: Variant = _whole(0)
	var unit := _whole(1 << UNIT_BITS)
	for i in range(units.size() - 1, -1, -1):
		out = Bigs._calculated(rt, "+", Bigs._calculated(rt, "*", out, unit), _whole(units[i] ^ full if neg else units[i]))
	return Bigs._calculated(rt, "-", Decimal.negated(out), _whole(1)) if neg and out != null else out


static func _together(rt, x: Variant, y: Variant, by: Callable) -> Variant:
	if y == null:
		rt.null_error()
		return null
	var p := _units(rt, x)
	var q := _units(rt, y)
	var out := []
	for i in maxi(p.size(), q.size()):
		out.append(by.call(p[mini(i, p.size() - 1)], q[mini(i, q.size() - 1)]))
	return _from_units(rt, out)


static func big_and(rt, o, a: Array) -> Variant:
	return _together(rt, o, a[0], func(x, y): return x & y)


static func big_or(rt, o, a: Array) -> Variant:
	return _together(rt, o, a[0], func(x, y): return x | y)


static func big_xor(rt, o, a: Array) -> Variant:
	return _together(rt, o, a[0], func(x, y): return x ^ y)


static func big_not(rt, o, _a: Array) -> Variant:
	return Bigs._calculated(rt, "-", Decimal.negated(o), _whole(1))


static func big_testBit(rt, o, a: Array) -> Variant:
	if a[0] < 0:
		return Bigs._math_error(rt, "Negative bit address", "Pořadí bitu nesmí být záporné.", "The position of a bit cannot be negative.")
	var units := _units(rt, o)
	return units[mini(a[0] / UNIT_BITS, units.size() - 1)] >> (a[0] % UNIT_BITS) & 1 == 1


static func big_setBit(rt, o, a: Array) -> Variant:
	return big_or(rt, o, [_two_to(rt, a[0])])


static func big_flipBit(rt, o, a: Array) -> Variant:
	return big_xor(rt, o, [_two_to(rt, a[0])])


static func big_clearBit(rt, o, a: Array) -> Variant:
	return big_flipBit(rt, o, a) if big_testBit(rt, o, a) else o


static func big_bitCount(rt, o, _a: Array) -> Variant:
	var out := 0
	for x: int in _units(rt, o):
		if o.neg:
			x ^= (1 << UNIT_BITS) - 1
		while x > 0:
			out += x & 1
			x >>= 1
	return out


static func big_divideAndRemainder(rt, o, a: Array) -> Variant:
	var type: Type = rt._want
	if a[0] == null or a[0].m.is_empty():
		return Bigs.big_remainder(rt, o, a)
	return rt.new_array(type, [Bigs._calculated(rt, "/", o, a[0]), Bigs._calculated(rt, "%", o, a[0])])


static func big_modInverse(rt, o, a: Array) -> Variant:
	var by: Variant = a[0]
	if by == null or by.neg or by.m.is_empty():
		return Bigs.big_mod(rt, o, a)
	var x: Variant = Bigs.big_mod(rt, o, a)
	var rest: Variant = by
	var p := _whole(1)
	var q := _whole(0)
	while x != null and rest != null and not rest.m.is_empty() and rt.spend():
		var k: Variant = Bigs._calculated(rt, "/", x, rest)
		var next: Variant = Bigs._calculated(rt, "%", x, rest)
		var step: Variant = Bigs._calculated(rt, "-", p, Bigs._calculated(rt, "*", k, q))
		x = rest
		rest = next
		p = q
		q = step
	if x == null or rt._failed:
		return null
	if Decimal.compare_big(x, _whole(1)) != 0:
		return Bigs._math_error(rt, "BigInteger not invertible.", "Převrácená hodnota neexistuje.", "The inverse does not exist.")
	return Bigs.big_mod(rt, p, a)


static func big_nextProbablePrime(rt, o, _a: Array) -> Variant:
	if o.neg:
		return Bigs._math_error(rt, "start < 0: " + Decimal.big_text(o), "Začátek nesmí být záporný.", "The start cannot be negative.")
	var x: Variant = o
	while x != null and not rt._failed:
		x = Bigs._calculated(rt, "+", x, _whole(1))
		if x != null and Bigs.big_isProbablePrime(rt, x, [20]):
			break
	return x


static func big_toBase(rt, o, a: Array) -> Variant:
	var base: int = a[0] if a[0] >= 2 and a[0] <= 36 else 10
	var x: Variant = Bigs.big_abs(rt, o, [])
	var by := _whole(base)
	var out := ""
	while x != null and not x.m.is_empty() and rt.spend():
		out = DIGITS[Decimal.to_whole(Bigs._calculated(rt, "%", x, by))] + out
		x = Bigs._calculated(rt, "/", x, by)
	return ("-" if o.neg else "") + (out if out != "" else "0")


static func big_newBase(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		rt.null_error()
		return null
	var s: String = a[0].to_lower()
	var neg := s.begins_with("-")
	s = s.trim_prefix("-") if neg else s.trim_prefix("+")
	var out: Variant = _whole(0)
	for c in s:
		var v := DIGITS.find(c)
		if v < 0 or v >= a[1]:
			rt.fail("NumberFormatException", "For input string: \"%s\"" % a[0] + (" under radix %d" % a[1] if a[1] != 10 else ""), "Text %s není číslo." % a[0], "The text %s is not a number." % a[0])
			return null
		out = Bigs._calculated(rt, "+", Bigs._calculated(rt, "*", out, _whole(a[1])), _whole(v))
	return Decimal.negated(out) if neg and out != null else out


# ---------------------------------------------------------------- BigDecimal

static func big_stripTrailingZeros(_rt, o, _a: Array) -> Variant:
	return Decimal.stripped(o, -Decimal.MAX_DIGITS) if not o.m.is_empty() else Decimal.of_int(0, 2)


static func big_toPlainString(_rt, o, _a: Array) -> Variant:
	return Decimal.big_text(Decimal.big(o.m, o.scale, o.neg, 0))


static func big_precision(_rt, o, _a: Array) -> Variant:
	return Decimal._digits(o.m).length()


static func big_unscaledValue(_rt, o, _a: Array) -> Variant:
	return Decimal.big(o.m, 0, o.neg, 1)


static func big_toBigInteger(_rt, o, _a: Array) -> Variant:
	return Decimal.big(Decimal.rounded(o, 0, 2).m if o.scale > 0 else Decimal.rescaled(o, 0), 0, o.neg, 1)


static func big_newWhole(_rt, _o, a: Array) -> Variant:
	return Decimal.big(a[0].m, a[1] if a.size() > 1 else 0, a[0].neg, 2)


static func big_ofScaled(_rt, _o, a: Array) -> Variant:
	var v := Decimal.of_int(a[0], 2)
	return Decimal.big(v.m, a[1], v.neg, 2)


static func big_movePointLeft(rt, o, a: Array) -> Variant:
	return _moved(rt, o, o.scale + a[0])


static func big_movePointRight(rt, o, a: Array) -> Variant:
	return _moved(rt, o, o.scale - a[0])


static func _moved(rt, o: Big, scale: int) -> Variant:
	if absi(scale) > Decimal.MAX_DIGITS:
		return Bigs.too_long(rt)
	return Decimal.big(o.m if scale >= 0 else Decimal.rescaled(Decimal.big(o.m, scale, o.neg, 2), 0), maxi(scale, 0), o.neg, 2)


static func big_remainderDecimal(rt, o, a: Array) -> Variant:
	if a[0] != null and a[0].m.is_empty():
		return Bigs._math_error(rt, "Division by zero" if not o.m.is_empty() else "Division undefined", "Dělení nulou.", "Division by zero.")
	var rest: Variant = Bigs._calculated(rt, "%", o, a[0])
	if rest == null or o.scale >= a[0].scale:
		return rest
	# Java odečítá celočíselný podíl bez nul na konci, kvůli nim může mít zbytek méně desetinných míst.
	var scale: int = maxi(o.scale, a[0].scale)
	var whole := Decimal._digits(Decimal._divide(Decimal.rescaled(o, scale), Decimal.rescaled(a[0], scale))[0])
	var zeros := whole.length() - whole.rstrip("0").length() if whole != "0" else scale
	return Decimal.stripped(rest, maxi(scale - zeros, o.scale)) if not rest.m.is_empty() else Decimal.big(rest.m, maxi(scale - zeros, o.scale), false, 2)


static func big_powDecimal(rt, o, a: Array) -> Variant:
	if a[0] < 0 or a[0] > 999999999:
		return Bigs._math_error(rt, "Invalid operation", "Exponent musí být od nuly výš.", "The exponent must be zero or more.")
	var out: Variant = Bigs.big_pow(rt, o, a)
	return Decimal.big(out.m, out.scale, out.neg, 2) if out != null else null


# MathContext drží v d počet platných číslic a v e zaokrouhlení (pořadí v RoundingMode).

static func context_new(rt, _o, a: Array) -> Variant:
	if a[0] < 0:
		rt.fail("IllegalArgumentException", "Digits < 0", "Počet číslic nesmí být záporný.", "The number of digits cannot be negative.")
		return null
	var out: Holder = rt.new_holder("MathContext", a[0])
	out.e = a[1].v if a.size() > 1 else 4
	return out


static func _context(rt, digits: int) -> Variant:
	var out: Holder = rt.new_holder("MathContext", digits)
	out.e = 6 if digits > 0 else 4
	return out


static func context_dECIMAL32(rt, _o, _a: Array) -> Variant:
	return _context(rt, 7)


static func context_dECIMAL64(rt, _o, _a: Array) -> Variant:
	return _context(rt, 16)


static func context_dECIMAL128(rt, _o, _a: Array) -> Variant:
	return _context(rt, 34)


static func context_uNLIMITED(rt, _o, _a: Array) -> Variant:
	return _context(rt, 0)


static func context_getPrecision(_rt, o, _a: Array) -> Variant:
	return o.d


## Zaokrouhlí na počet platných číslic. Zaokrouhlení nahoru může přidat číslici, proto dvakrát.
static func big_round(rt, o, a: Array) -> Variant:
	if a[-1] == null:
		rt.null_error()
		return null
	var out: Variant = o
	for i in 2:
		var over: int = Decimal._digits(out.m).length() - a[-1].d if a[-1].d > 0 else 0
		if over <= 0:
			break
		var plain := Decimal.big(out.m, over, out.neg, 2)
		var short: Variant = Bigs._to_scale(rt, plain, 0, a[-1].e)
		if short == null:
			return null
		out = Decimal.big(short.m, out.scale - over, out.neg, 2)
	return out


static func big_addRounded(rt, o, a: Array) -> Variant:
	var out: Variant = Bigs.big_add(rt, o, [a[0]])
	return big_round(rt, out, a) if out != null else null


static func big_subtractRounded(rt, o, a: Array) -> Variant:
	var out: Variant = Bigs.big_subtract(rt, o, [a[0]])
	return big_round(rt, out, a) if out != null else null


static func big_multiplyRounded(rt, o, a: Array) -> Variant:
	var out: Variant = Bigs.big_multiply(rt, o, [a[0]])
	return big_round(rt, out, a) if out != null else null


static func big_divideRounded(rt, o, a: Array) -> Variant:
	if a[1] != null and a[1].d == 0:
		return Bigs.big_divideExact(rt, o, [a[0]])
	if a[0] == null or a[1] == null:
		rt.null_error()
		return null
	var digits: int = a[1].d + 3 + Decimal._digits(a[0].m).length() - Decimal._digits(o.m).length()
	var scale: int = o.scale - a[0].scale + maxi(digits, 0)
	var out: Variant = Bigs.big_divideBy(rt, o, [a[0], scale, {"v": 1}])
	if out == null:
		return null
	if Decimal.compare_big(Bigs._calculated(rt, "*", out, a[0]), o) == 0:      # podíl vyšel přesně: bez zbytečných nul
		return big_round(rt, Decimal.stripped(out, o.scale - a[0].scale), a)
	# Číslice navíc řekne zaokrouhlení, že zbytek není nula.
	return big_round(rt, Decimal.big(Decimal._plus(Decimal._times(out.m, Decimal._small(10)), Decimal._small(1)), out.scale + 1, out.neg, 2), a)


static func big_sqrtRounded(rt, o, a: Array) -> Variant:
	if o.neg:
		return Bigs._math_error(rt, "Attempted square root of negative BigDecimal", "Odmocnina ze záporného čísla neexistuje.", "A negative number has no square root.")
	if a[0].d == 0 or a[0].d > 200:
		return Bigs.too_long(rt)
	if o.m.is_empty():
		return Decimal.big(o.m, o.scale / 2, false, 2)
	var scale: int = maxi(a[0].d + 2 - (Decimal._digits(o.m).length() - o.scale) / 2, 0)
	var top := Decimal.big(Decimal.rescaled(o, maxi(2 * scale, o.scale + (o.scale & 1))), 0, false, 1)
	scale = maxi(2 * scale, o.scale + (o.scale & 1)) / 2
	var root: Variant = Bigs.big_sqrt(rt, top, [])
	if root == null:
		return null
	if Decimal.compare_big(Bigs._calculated(rt, "*", root, root), top) == 0:
		return big_round(rt, Decimal.stripped(Decimal.big(root.m, scale, false, 2), (o.scale + 1) / 2), a)
	return big_round(rt, Decimal.big(Decimal._plus(Decimal._times(root.m, Decimal._small(10)), Decimal._small(1)), scale + 1, false, 2), a)

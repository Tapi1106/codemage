extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: velká čísla BigInteger a BigDecimal.

const Format = preload("res://scripts/systems/lang/typed_format.gd")
const Numbers = preload("res://scripts/systems/lang/typed_lib_numbers.gd")
const Decimal = preload("res://scripts/systems/lang/typed_decimal.gd")
const Big = Decimal.Big


# ---------------------------------------------------------------- společné

static func too_long(rt) -> Variant:
	rt.abort("Číslo je příliš dlouhé.", "The number is too long.")
	return null


static func _math_error(rt, message: String, cs: String, en: String) -> Variant:
	rt.fail("ArithmeticException", message, cs, en)
	return null


static func big_new(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		rt.null_error()
		return null
	var s: String = a[0]
	if not Numbers._digits(s.trim_prefix("-") if s.begins_with("-") else s.trim_prefix("+")):
		if s == "":
			rt.fail("NumberFormatException", "Zero length BigInteger", "Prázdný text není číslo.", "An empty text is not a number.")
		else:
			Numbers.bad_number(rt, s)
		return null
	return _read(rt, s, 1)


static func _constant(rt, n: int) -> Big:
	return Decimal.of_int(n, 1 if rt._want.info.name == "BigInteger" else 2)


static func big_valueOf(rt, _o, a: Array) -> Variant:
	return _constant(rt, a[0])


static func big_zERO(rt, _o, _a: Array) -> Variant:
	return _constant(rt, 0)


static func big_oNE(rt, _o, _a: Array) -> Variant:
	return _constant(rt, 1)


static func big_tWO(rt, _o, _a: Array) -> Variant:
	return _constant(rt, 2)


static func big_tEN(rt, _o, _a: Array) -> Variant:
	return _constant(rt, 10)


static func _calculated(rt, op: String, x: Variant, y: Variant) -> Variant:
	if x == null or rt._failed:
		return null
	if y == null:
		rt.null_error()
		return null
	if not rt.spend(1 + (x.m.size() + y.m.size() >> 5) + (x.m.size() * y.m.size() >> 5)):
		return null
	var out: Big = Decimal.calculate(op, x, y)
	if out == null:
		return too_long(rt)
	return out


## Zapsané číslo. Příliš dlouhé běh ukončí.
static func _read(rt, s: String, kind: int) -> Variant:
	if not rt.spend(s.length() >> 4):
		return null
	var out: Big = Decimal.parse(s, kind)
	return out if out != null else too_long(rt)


static func big_add(rt, o, a: Array) -> Variant:
	return _calculated(rt, "+", o, a[0])


static func big_subtract(rt, o, a: Array) -> Variant:
	return _calculated(rt, "-", o, a[0])


static func big_multiply(rt, o, a: Array) -> Variant:
	return _calculated(rt, "*", o, a[0])


static func big_divide(rt, o, a: Array) -> Variant:
	if a[0] != null and a[0].m.is_empty():
		return _math_error(rt, "BigInteger divide by zero", "Dělení nulou.", "Division by zero.")
	return _calculated(rt, "/", o, a[0])


static func big_remainder(rt, o, a: Array) -> Variant:
	if a[0] != null and a[0].m.is_empty():
		return _math_error(rt, "BigInteger divide by zero", "Dělení nulou.", "Division by zero.")
	return _calculated(rt, "%", o, a[0])


static func big_mod(rt, o, a: Array) -> Variant:
	if a[0] != null and (a[0].neg or a[0].m.is_empty()):
		return _math_error(rt, "BigInteger: modulus not positive", "Dělitel musí být kladný.", "The divisor must be positive.")
	var out: Variant = _calculated(rt, "%", o, a[0])
	return _calculated(rt, "+", out, a[0]) if out != null and out.neg else out


static func big_pow(rt, o, a: Array) -> Variant:
	if a[0] < 0:
		return _math_error(rt, "Negative exponent", "Záporný exponent.", "A negative exponent.")
	var out: Big = Decimal.of_int(1, 1)
	var base: Variant = o
	var n: int = a[0]
	while n > 0 and out != null and base != null:
		if n & 1:
			out = _calculated(rt, "*", out, base)
		n >>= 1
		if n > 0:
			base = _calculated(rt, "*", base, base)
	return out


static func big_negate(_rt, o, _a: Array) -> Variant:
	return Decimal.negated(o)


static func big_abs(_rt, o, _a: Array) -> Variant:
	return Decimal.negated(o) if o.neg else o


static func big_signum(_rt, o, _a: Array) -> Variant:
	return 0 if o.m.is_empty() else (-1 if o.neg else 1)


static func big_max(_rt, o, a: Array) -> Variant:
	return o if Decimal.compare_big(o, a[0]) >= 0 else a[0]


static func big_min(_rt, o, a: Array) -> Variant:
	return o if Decimal.compare_big(o, a[0]) <= 0 else a[0]


static func big_gcd(rt, o, a: Array) -> Variant:
	var x: Variant = big_abs(rt, o, [])
	var y: Variant = big_abs(rt, a[0], [])
	while y != null and not y.m.is_empty() and rt.spend():
		var rest: Variant = _calculated(rt, "%", x, y)
		x = y
		y = rest
	return x


static func _exactly(rt, o: Big, kind: String) -> Variant:
	var v: Variant = Decimal.to_whole(o)
	if v == null or not Decimal.in_range(v, kind):
		return _math_error(rt, "BigInteger out of %s range" % kind, "Číslo se do typu %s nevejde." % kind, "The number does not fit in %s." % kind)
	return v


static func big_longValue(rt, o, _a: Array) -> Variant:
	return _exactly(rt, o, "long")


static func big_intValue(rt, o, _a: Array) -> Variant:
	return _exactly(rt, o, "int")


static func big_isProbablePrime(rt, o, _a: Array) -> Variant:
	var n: Variant = Decimal.to_whole(o)
	if n == null:
		rt.abort("Tak velké číslo hra na prvočíslo nezkouší.", "The game does not test such a big number for being prime.")
		return null
	n = absi(n)
	var d := 2
	while d * d <= n:
		if n % d == 0 or not rt.spend():
			return false
		d += 1
	return n > 1


static func big_newDecimal(rt, _o, a: Array) -> Variant:
	if a[0] is int:
		return Decimal.of_int(a[0], 2)
	if a[0] == null:
		rt.null_error()
		return null
	if a[0] is float:
		return _exact_decimal(rt, a[0])
	if a[0].length() > Decimal.MAX_DIGITS:
		return too_long(rt)
	var out: Big = Decimal.parse(a[0], 2)
	if out == null and a[0].to_lower().get_slice("e", 1).is_valid_int():
		return too_long(rt)
	if out == null:
		rt.fail("NumberFormatException", "Character array is missing \"exponent\" mark 'e' or 'E'." if a[0] != "" else "Index 0 out of bounds for length 0", "„%s“ není číslo." % a[0].left(60), "\"%s\" is not a number." % a[0].left(60))
	return out


## new BigDecimal(0.1) je přesná hodnota čísla v paměti, tedy 0.1000000000000000055…
static func _exact_decimal(rt, x: float) -> Variant:
	if not is_finite(x):
		rt.fail("NumberFormatException", "Infinite or NaN", "Tohle číslo do BigDecimal převést nejde.", "This number cannot be converted to BigDecimal.")
		return null
	rt.spend_exponent(x)
	var parts: Array = Format.exact(x)
	var digits: String = parts[0]
	var point: int = parts[1]
	if point <= 0:
		digits = "0." + "0".repeat(-point) + digits
	elif point < digits.length():
		digits = digits.left(point) + "." + digits.substr(point)
	else:
		digits = digits.rpad(point, "0")
	return Decimal.parse(("-" if x < 0 else "") + digits, 2)


static func big_ofDouble(rt, _o, a: Array) -> Variant:
	if not is_finite(a[0]):
		rt.fail("NumberFormatException", "Character %s is neither a decimal digit number, decimal point, nor \"e\" notation exponential mark." % ("N" if is_nan(a[0]) else "I"), "Tohle číslo do BigDecimal převést nejde.", "This number cannot be converted to BigDecimal.")
		return null
	return Decimal.parse(Format.java_text(a[0]), 2)


static func big_ofLong(_rt, _o, a: Array) -> Variant:
	return Decimal.of_int(a[0], 2)


## Pořadí konstant RoundingMode -> způsob zaokrouhlení v typed_decimal.gd.
const MODES := [5, 2, 4, 3, 1, 6, 0]


static func _to_scale(rt, v: Big, scale: int, mode: int) -> Variant:
	if absi(scale) > Decimal.MAX_DIGITS:
		return too_long(rt)
	rt.spend(maxi(v.m.size(), scale >> 3) >> 1)
	if mode == 7:
		var out: Big = Decimal.rounded(v, scale, 2)
		if Decimal.compare_big(out, v) != 0:
			return _math_error(rt, "Rounding necessary", "Bez zaokrouhlení to nejde, řekni jak: RoundingMode.HALF_UP.", "Rounding is needed, say how: RoundingMode.HALF_UP.")
		return out
	return Decimal.rounded(v, scale, MODES[mode])


static func big_setScale(rt, o, a: Array) -> Variant:
	return _to_scale(rt, o, a[0], a[1].v if a.size() > 1 else 7)


static func big_divideBy(rt, o, a: Array) -> Variant:
	var scale: int = a[1] if a.size() > 2 else o.scale
	if a[0].m.is_empty():
		return _math_error(rt, "/ by zero" if not o.m.is_empty() else "Division undefined", "Dělení nulou.", "Division by zero.")
	if absi(scale) > Decimal.MAX_DIGITS:
		return too_long(rt)
	if not rt.spend((scale >> 3) * a[0].m.size() >> 6):
		return null
	var shift: int = scale + 1 + a[0].scale - o.scale
	var top: PackedInt64Array = Decimal._times(o.m, Decimal._power10(maxi(shift, 0)))
	var bottom: PackedInt64Array = Decimal._times(a[0].m, Decimal._power10(maxi(-shift, 0)))
	var parts: Array = Decimal._divide(top, bottom)
	# Jedna číslice navíc rozhodne o zaokrouhlení, další nenulová za ní říká, že zbytek není nula.
	var m: PackedInt64Array = Decimal._times(parts[0], Decimal._small(10))
	if not parts[1].is_empty():
		m = Decimal._plus(m, Decimal._small(1))
	return _to_scale(rt, Decimal.big(m, scale + 2, o.neg != a[0].neg, 2), scale, a[-1].v)


static func big_divideExact(rt, o, a: Array) -> Variant:
	if a[0].m.is_empty():
		return _math_error(rt, "Division by zero" if not o.m.is_empty() else "Division undefined", "Dělení nulou.", "Division by zero.")
	var least: int = o.scale - a[0].scale
	var out: Big = Decimal.calculate("/", o, a[0])
	if out == null:
		return _math_error(rt, "Non-terminating decimal expansion; no exact representable decimal result.", "Podíl má nekonečně mnoho číslic, řekni, jak zaokrouhlit.", "The quotient has endless digits, say how to round.")
	return Decimal.stripped(out, maxi(least, 0))


static func big_equalsScale(_rt, o, a: Array) -> Variant:
	return a[0] is Big and a[0].kind == o.kind and a[0].scale == o.scale and Decimal.compare_big(o, a[0]) == 0


static func big_scale(_rt, o, _a: Array) -> Variant:
	return o.scale


## Celá část druhé odmocniny (Newtonova metoda).
static func big_sqrt(rt, o, _a: Array) -> Variant:
	if o.neg:
		return _math_error(rt, "Negative BigInteger", "Odmocnina ze záporného čísla neexistuje.", "A negative number has no square root.")
	if o.m.is_empty():
		return o
	var x: Variant = Decimal.big(Decimal._power10((Decimal.big_text(o).length() + 1) >> 1), 0, false, 1)
	while x != null and rt.spend():
		var next: Variant = _calculated(rt, "/", _calculated(rt, "+", x, _calculated(rt, "/", o, x)), Decimal.of_int(2, 1))
		if next == null or Decimal.compare_big(next, x) >= 0:
			break
		x = next
	return x


## Počet bitů bez znaménka.
static func big_bitLength(rt, o, _a: Array) -> Variant:
	var rest: Variant = _calculated(rt, "-", Decimal.negated(o), Decimal.of_int(1, 1)) if o.neg else o
	var unit := Decimal.of_int(1 << 30, 1)
	var bits := 0
	while rest != null and Decimal.compare_big(rest, unit) >= 0:
		rest = _calculated(rt, "/", rest, unit)
		bits += 30
	var top: int = Decimal.to_whole(rest) if rest != null else 0
	while top > 0:
		top >>= 1
		bits += 1
	return bits


static func big_modPow(rt, o, a: Array) -> Variant:
	if a[1].neg or a[1].m.is_empty():
		return _math_error(rt, "BigInteger: modulus not positive", "Dělitel musí být kladný.", "The divisor must be positive.")
	return big_mod(rt, _power(rt, o, a[0], a[1]), [a[1]])


static func _power(rt, base: Variant, exponent: Variant, by: Variant) -> Variant:
	var out: Variant = Decimal.of_int(1, 1)
	var two := Decimal.of_int(2, 1)
	base = _calculated(rt, "%", base, by)
	while exponent != null and not exponent.m.is_empty() and not rt._failed:
		if exponent.m[0] & 1:
			out = _calculated(rt, "%", _calculated(rt, "*", out, base), by)
		exponent = _calculated(rt, "/", exponent, two)
		base = _calculated(rt, "%", _calculated(rt, "*", base, base), by)
	return out if not rt._failed else null


# ---------------------------------------------------------------- BigInteger C#

static func bigint_of(_rt, _o, a: Array) -> Variant:
	return Decimal.of_int(a[0], 1)


static func bigint_ofUlong(_rt, _o, a: Array) -> Variant:
	return Decimal.parse(unsigned_text(a[0]), 1)


static func bigint_ofFraction(rt, _o, a: Array) -> Variant:
	if a[0] is float and not is_finite(a[0]):
		rt.fail("OverflowException", "BigInteger cannot represent %s." % ("NaN" if is_nan(a[0]) else "infinity"), "Tohle číslo do BigInteger převést nejde.", "This number cannot be converted to BigInteger.")
		return null
	var given: Big = a[0] if a[0] is Big else _exactly_of(a[0])
	var out: Big = Decimal.rounded(given, 0, 2) if given.scale > 0 else given
	return Decimal.big(out.m, 0, out.neg, 1)


static func _narrowed(rt, v: Big, kind: String, name: String) -> Variant:
	var out: Variant = Decimal.to_whole(v)
	if out == null or not Decimal.in_range(out, kind):
		rt.fail("OverflowException", "Value was either too large or too small for %s." % name, "Číslo se do typu %s nevejde." % kind, "The number does not fit in %s." % kind)
		return null
	return out


static func bigint_toInt(rt, _o, a: Array) -> Variant:
	return _narrowed(rt, a[0], "int", "an Int32")


static func bigint_toLong(rt, _o, a: Array) -> Variant:
	return _narrowed(rt, a[0], "long", "an Int64")


## Přesná celá část desetinného čísla.
static func _exactly_of(x: float) -> Big:
	var raw := PackedByteArray()
	raw.resize(8)
	raw.encode_double(0, absf(x))
	var bits := raw.decode_s64(0)
	var power := (bits >> 52) - 1075
	var out := Decimal.of_int((bits & (1 << 52) - 1 | 1 << 52) >> clampi(-power, 0, 62), 1)
	while power > 0:
		out = Decimal.calculate("*", out, Decimal.of_int(1 << mini(power, 60), 1))
		power -= 60
	return Decimal.big(out.m, 0, x < 0, 1)


## .NET přebytečné bity zahodí, nezaokrouhluje.
static func bigint_toDouble(_rt, _o, a: Array) -> Variant:
	var size: float = absf(Decimal.to_float(a[0]))
	if is_finite(size) and size > 9007199254740992.0 and Decimal.compare_big(_exactly_of(size), big_abs(null, a[0], [])) > 0:
		var raw := PackedByteArray()
		raw.resize(8)
		raw.encode_double(0, size)
		raw.encode_s64(0, raw.decode_s64(0) - 1)
		size = raw.decode_double(0)
	return -size if a[0].neg else size


static func bigint_toFloat(rt, o, a: Array) -> Variant:
	return Decimal.number(bigint_toDouble(rt, o, a), "double", "float", false)


static func bigint_toDecimal(rt, _o, a: Array) -> Variant:
	var out: Big = Decimal.fitted(Decimal.big(a[0].m, 0, a[0].neg, 0))
	if out == null:
		rt.fail("OverflowException", "Value was either too large or too small for a Decimal.", "Číslo se do typu decimal nevejde.", "The number does not fit in a decimal.")
	return out


static func bigint_plus(rt, _o, a: Array) -> Variant:
	return _calculated(rt, "+", a[0], a[1])


static func bigint_minus(rt, _o, a: Array) -> Variant:
	return _calculated(rt, "-", a[0], a[1])


static func bigint_times(rt, _o, a: Array) -> Variant:
	return _calculated(rt, "*", a[0], a[1])


static func bigint_over(rt, _o, a: Array) -> Variant:
	if a[1].m.is_empty():
		rt.divided_by_zero()
		return null
	return _calculated(rt, "/", a[0], a[1])


static func bigint_rest(rt, _o, a: Array) -> Variant:
	if a[1].m.is_empty():
		rt.divided_by_zero()
		return null
	return _calculated(rt, "%", a[0], a[1])


static func bigint_negated(_rt, _o, a: Array) -> Variant:
	return Decimal.negated(a[0])


static func bigint_same(_rt, _o, a: Array) -> Variant:
	return a[0]


static func bigint_next(rt, _o, a: Array) -> Variant:
	return _calculated(rt, "+", a[0], Decimal.of_int(1, 1))


static func bigint_previous(rt, _o, a: Array) -> Variant:
	return _calculated(rt, "-", a[0], Decimal.of_int(1, 1))


static func bigint_less(_rt, _o, a: Array) -> Variant:
	return Decimal.compare_big(a[0], a[1]) < 0


static func bigint_more(_rt, _o, a: Array) -> Variant:
	return Decimal.compare_big(a[0], a[1]) > 0


static func bigint_atMost(_rt, _o, a: Array) -> Variant:
	return Decimal.compare_big(a[0], a[1]) <= 0


static func bigint_atLeast(_rt, _o, a: Array) -> Variant:
	return Decimal.compare_big(a[0], a[1]) >= 0


static func bigint_equal(_rt, _o, a: Array) -> Variant:
	return Decimal.compare_big(a[0], a[1]) == 0


static func bigint_different(_rt, _o, a: Array) -> Variant:
	return Decimal.compare_big(a[0], a[1]) != 0


static func bigint_abs(rt, _o, a: Array) -> Variant:
	return big_abs(rt, a[0], [])


static func bigint_max(rt, _o, a: Array) -> Variant:
	return big_max(rt, a[0], [a[1]])


static func bigint_min(rt, _o, a: Array) -> Variant:
	return big_min(rt, a[0], [a[1]])


static func bigint_pow(rt, _o, a: Array) -> Variant:
	if a[1] < 0:
		rt.fail("ArgumentOutOfRangeException", "The number must be greater than or equal to zero. (Parameter 'exponent')\nActual value was %d." % a[1], "Záporný exponent.", "A negative exponent.")
		return null
	return big_pow(rt, a[0], [a[1]])


static func bigint_modPow(rt, _o, a: Array) -> Variant:
	if a[2].m.is_empty():
		rt.divided_by_zero()
		return null
	return _power(rt, a[0], a[1], a[2])


static func bigint_gcd(rt, _o, a: Array) -> Variant:
	return big_gcd(rt, a[0], [a[1]])


static func bigint_minusOne(_rt, _o, _a: Array) -> Variant:
	return Decimal.of_int(-1, 1)


static func bigint_isEven(_rt, o, _a: Array) -> Variant:
	return o.m.is_empty() or o.m[0] & 1 == 0


static func bigint_isZero(_rt, o, _a: Array) -> Variant:
	return o.m.is_empty()


static func bigint_isOne(_rt, o, _a: Array) -> Variant:
	return Decimal.compare_big(o, Decimal.of_int(1, 1)) == 0


static func bigint_parse(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		rt.fail("ArgumentNullException", "Value cannot be null. (Parameter 'value')", "Text je null, číslo z něj přečíst nejde.", "The text is null, no number can be read from it.")
		return null
	var s: String = a[0].strip_edges()
	if not Numbers._digits(s.trim_prefix("-") if s.begins_with("-") else s.trim_prefix("+")):
		rt.fail("FormatException", "The value could not be parsed.", "„%s“ není číslo." % s.left(60), "\"%s\" is not a number." % s.left(60))
		return null
	return _read(rt, s, 1)


static func bigint_tryParse(rt, _o, a: Array) -> Variant:
	var s: String = a[0].strip_edges() if a[0] != null else ""
	var fine: bool = Numbers._digits(s.trim_prefix("-") if s.begins_with("-") else s.trim_prefix("+"))
	a[1][0] = _read(rt, s, 1) if fine else Decimal.of_int(0, 1)
	return fine

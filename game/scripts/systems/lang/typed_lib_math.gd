extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: Math.

const Precise = preload("res://scripts/systems/lang/js_precise.gd")
const JsMath = preload("res://scripts/systems/lang/js_math.gd")
const Decimal = preload("res://scripts/systems/lang/typed_decimal.gd")
const Format = preload("res://scripts/systems/lang/typed_format.gd")
const Numbers = preload("res://scripts/systems/lang/typed_lib_numbers.gd")
const Big = Decimal.Big
## MidpointRounding -> způsob zaokrouhlení v typed_decimal.gd.
const MODES := [0, 1, 2, 3, 4]


static func _is_nan(v: Variant) -> bool:
	return v is float and is_nan(v) or v is Vector3 and is_nan(v.x)


# ---------------------------------------------------------------- společné

static func math_max(rt, _o, a: Array) -> Variant:
	return _picked(rt, a, 1)


static func math_min(rt, _o, a: Array) -> Variant:
	return _picked(rt, a, -1)


static func _picked(rt, a: Array, sign_of: int) -> Variant:
	if _is_nan(a[0]) or _is_nan(a[1]):
		return a[0] if _is_nan(a[0]) else a[1]
	if rt._want != null and rt._want.name == "ulong" and (a[0] < 0) != (a[1] < 0):
		return a[0] if (a[0] < 0) == (sign_of > 0) else a[1]
	var c := Decimal.order(a[0], a[1])
	if c == 0 and not a[0] is int:
		return a[1] if Format.is_negative(a[0]) == (sign_of > 0) else a[0]
	return a[0] if c == sign_of else a[1]


static func math_clamp(rt, _o, a: Array) -> Variant:
	if Decimal.order(a[1], a[2]) == 1:
		if rt.java:
			rt.fail("IllegalArgumentException", "%s > %s" % [rt.text(a[1]), rt.text(a[2])], "Dolní mez je větší než horní.", "The lower limit is greater than the upper one.")
		else:
			rt.fail("ArgumentException", "'%s' cannot be greater than %s." % [rt.text(a[1]), rt.text(a[2])], "Dolní mez je větší než horní.", "The lower limit is greater than the upper one.")
		return null
	return a[1] if Decimal.order(a[0], a[1]) == -1 else (a[2] if Decimal.order(a[0], a[2]) == 1 else a[0])


static func _positive(rt, n: int, kind: String) -> Variant:
	if n == Decimal.LIMITS[kind][0]:
		rt.fail("OverflowException", "Negating the minimum value of a twos complement number is invalid.", "Opačné číslo se do typu nevejde.", "The opposite number does not fit in the type.")
		return null
	return absi(n)


static func math_absInt(rt, _o, a: Array) -> Variant:
	return _positive(rt, a[0], "int")


static func math_absLong(rt, _o, a: Array) -> Variant:
	return _positive(rt, a[0], "long")


static func math_abs(_rt, _o, a: Array) -> Variant:
	if a[0] is Big:
		return Decimal.negated(a[0]) if a[0].neg else a[0]
	return a[0].abs() if a[0] is Vector3 else absf(a[0])


static func math_sign(rt, _o, a: Array) -> Variant:
	if _is_nan(a[0]):
		rt.fail("ArithmeticException", "Function does not accept floating point Not-a-Number values.", "NaN nemá znaménko.", "NaN has no sign.")
		return null
	if a[0] is Big:
		return 0 if a[0].m.is_empty() else (-1 if a[0].neg else 1)
	return int(signf(a[0])) if a[0] is float else signi(a[0])


static func math_pow(_rt, _o, a: Array) -> Variant:
	return 1.0 if a[0] == 1.0 or a[1] == 0.0 else Precise.power(a[0], a[1])


static func math_sqrt(_rt, _o, a: Array) -> Variant:
	return sqrt(a[0]) if a[0] >= 0.0 else NAN


static func math_cbrt(_rt, _o, a: Array) -> Variant:
	return JsMath.of_cbrt(a[0])


static func math_floor(_rt, _o, a: Array) -> Variant:
	return floorf(a[0])


static func math_ceiling(_rt, _o, a: Array) -> Variant:
	return ceilf(a[0])


static func math_truncate(_rt, _o, a: Array) -> Variant:
	return floorf(a[0]) if a[0] >= 0.0 else ceilf(a[0])


static func math_floorDec(_rt, _o, a: Array) -> Variant:
	return Decimal.rounded(a[0], 0, 3)


static func math_ceilingDec(_rt, _o, a: Array) -> Variant:
	return Decimal.rounded(a[0], 0, 4)


static func math_truncateDec(_rt, _o, a: Array) -> Variant:
	return Decimal.rounded(a[0], 0, 2)


static func _rounded(x: float, mode: int) -> float:
	match mode:
		0:
			return Numbers.half_even(x)
		1:
			var r := floorf(absf(x))
			if absf(x) - r >= 0.5:
				r += 1.0
			return -r if x < 0.0 else r
		2:
			return floorf(x) if x >= 0.0 else ceilf(x)
		3:
			return floorf(x)
	return ceilf(x)


static func _to_places(rt, x: float, places: int, mode: int) -> Variant:
	if places < 0 or places > 15:
		rt.fail("ArgumentOutOfRangeException", "Rounding digits must be between 0 and 15, inclusive. (Parameter 'digits')", "Počet míst musí být 0 až 15.", "The number of digits must be 0 to 15.")
		return null
	if absf(x) >= 1e16 or not is_finite(x):
		return x
	var power := float("1" + "0".repeat(places))
	return _rounded(x * power, mode) / power


static func math_round(rt, _o, a: Array) -> Variant:
	return Numbers.half_even(a[0]) if a.size() == 1 else _to_places(rt, a[0], a[1], 0)


static func math_roundMode(rt, _o, a: Array) -> Variant:
	return _to_places(rt, a[0], a[1] if a.size() > 2 else 0, a[-1].v)


static func math_roundDec(_rt, _o, a: Array) -> Variant:
	return Decimal.rounded(a[0], a[1] if a.size() > 1 else 0, 0)


static func math_roundDecMode(_rt, _o, a: Array) -> Variant:
	return Decimal.rounded(a[0], a[1] if a.size() > 2 else 0, MODES[a[-1].v])


static func math_sin(_rt, _o, a: Array) -> Variant:
	return Precise.wave(a[0], 0)


static func math_cos(_rt, _o, a: Array) -> Variant:
	return Precise.wave(a[0], 1)


static func math_tan(_rt, _o, a: Array) -> Variant:
	return Precise.tangent(a[0])


static func math_asin(_rt, _o, a: Array) -> Variant:
	return Precise.arc_sine(a[0]) if absf(a[0]) <= 1.0 else NAN


static func math_acos(_rt, _o, a: Array) -> Variant:
	return Precise.arc_cosine(a[0]) if absf(a[0]) <= 1.0 else NAN


static func math_atan(_rt, _o, a: Array) -> Variant:
	return Precise.arc_tangent(a[0])


static func math_atan2(_rt, _o, a: Array) -> Variant:
	return Precise.angle(a[0], a[1])


static func math_sinh(_rt, _o, a: Array) -> Variant:
	return sinh(a[0])


static func math_cosh(_rt, _o, a: Array) -> Variant:
	return cosh(a[0])


static func math_tanh(_rt, _o, a: Array) -> Variant:
	return tanh(a[0])


static func math_exp(_rt, _o, a: Array) -> Variant:
	return Precise.exponential(a[0])


static func math_log(_rt, _o, a: Array) -> Variant:
	if a.size() == 1:
		return Precise.logarithm(a[0])
	if a[1] == 1.0 or a[0] != 1.0 and (a[1] == 0.0 or a[1] == INF):
		return NAN
	return Precise.logarithm(a[0]) / Precise.logarithm(a[1])


static func math_log10(_rt, _o, a: Array) -> Variant:
	return JsMath.of_log10(a[0])


static func math_log2(_rt, _o, a: Array) -> Variant:
	return JsMath.of_log2(a[0])


static func _divided(x: int, y: int) -> Array:
	return [wrap32(-x), 0] if y == -1 else [wrap32(x / y), x % y]


static func math_divRem(rt, _o, a: Array) -> Variant:
	if a[1] == 0:
		rt.divided_by_zero()
		return null
	var out := Tup.new()
	out.t = rt._want
	out.a = _divided(a[0], a[1])
	return out


static func math_divRemOut(rt, _o, a: Array) -> Variant:
	if a[1] == 0:
		rt.divided_by_zero()
		return null
	var out := _divided(a[0], a[1])
	a[2][0] = out[1]
	return out[0]


static func math_bigMul(_rt, _o, a: Array) -> Variant:
	return a[0] * a[1]


static func math_sqrtFloat(_rt, _o, a: Array) -> Variant:
	return Vector3(sqrt(a[0].x), 0, 0) if a[0].x >= 0.0 else Vector3(NAN, 0, 0)


static func math_powFloat(_rt, _o, a: Array) -> Variant:
	return Vector3(Precise.power(a[0].x, a[1].x), 0, 0)


static func math_roundFloat(_rt, _o, a: Array) -> Variant:
	return Vector3(Numbers.half_even(a[0].x), 0, 0)


static func math_floorFloat(_rt, _o, a: Array) -> Variant:
	return Vector3(floorf(a[0].x), 0, 0)


static func math_ceilingFloat(_rt, _o, a: Array) -> Variant:
	return Vector3(ceilf(a[0].x), 0, 0)


# ---------------------------------------------------------------- jen Java

static func jmath_absInt(_rt, _o, a: Array) -> Variant:
	return wrap32(absi(a[0]))


static func jmath_absLong(_rt, _o, a: Array) -> Variant:
	return absi(a[0])


## Math.round: přičte polovinu a jde dolů.
static func _round_up(x: float, kind: String) -> int:
	if absf(x) < 4503599627370496.0:
		var r := floorf(x)
		x = r + 1.0 if x - r >= 0.5 else r
	return Decimal.number(x, "double", kind, true)


static func jmath_round(_rt, _o, a: Array) -> Variant:
	return _round_up(a[0], "long")


static func jmath_roundFloat(_rt, _o, a: Array) -> Variant:
	return _round_up(a[0].x, "int")


static func jmath_rint(_rt, _o, a: Array) -> Variant:
	return Numbers.half_even(a[0])


static func jmath_hypot(_rt, _o, a: Array) -> Variant:
	return sqrt(a[0] * a[0] + a[1] * a[1])


static func jmath_random(rt, _o, _a: Array) -> Variant:
	return ((rt._rng.randi() & 67108863) * 134217728 + (rt._rng.randi() & 134217727)) / 9007199254740992.0


static func jmath_signum(_rt, _o, a: Array) -> Variant:
	return signf(a[0]) if a[0] != 0.0 and not is_nan(a[0]) else a[0]


static func jmath_toRadians(_rt, _o, a: Array) -> Variant:
	return a[0] * 0.017453292519943295


static func jmath_toDegrees(_rt, _o, a: Array) -> Variant:
	return a[0] * 57.29577951308232


static func _floor_quotient(rt, x: int, y: int) -> Variant:
	if y == 0:
		rt.divided_by_zero()
		return null
	if y == -1:
		return -x
	var q := x / y
	return q - 1 if (x ^ y) < 0 and q * y != x else q


static func jmath_floorDiv(rt, _o, a: Array) -> Variant:
	var q: Variant = _floor_quotient(rt, a[0], a[1])
	return wrap32(q) if q != null else null


static func jmath_floorDivLong(rt, _o, a: Array) -> Variant:
	return _floor_quotient(rt, a[0], a[1])


static func jmath_ceilDiv(rt, _o, a: Array) -> Variant:
	var q: Variant = _floor_quotient(rt, a[0], a[1])
	return null if q == null else wrap32(q if q * a[1] == a[0] else q + 1)


static func jmath_ceilDivLong(rt, _o, a: Array) -> Variant:
	var q: Variant = _floor_quotient(rt, a[0], a[1])
	return null if q == null else (q if a[1] == -1 or q * a[1] == a[0] else q + 1)


static func jmath_divideExact(rt, _o, a: Array) -> Variant:
	if a[1] == 0:
		rt.divided_by_zero()
		return null
	return _exactly(rt, -a[0], a[0] != -2147483648) if a[1] == -1 else a[0] / a[1]


static func jmath_divideExactLong(rt, _o, a: Array) -> Variant:
	if a[1] == 0:
		rt.divided_by_zero()
		return null
	return _exactly(rt, -a[0], a[0] != Decimal.LIMITS.long[0], "long") if a[1] == -1 else a[0] / a[1]


static func jmath_floorMod(rt, _o, a: Array) -> Variant:
	var q: Variant = _floor_quotient(rt, a[0], a[1])
	return a[0] - q * a[1] if q != null else null


static func _exactly(rt, v: int, fits: bool, kind := "integer") -> Variant:
	if fits:
		return v
	rt.fail("ArithmeticException", kind + " overflow", "Výsledek se do typu nevejde.", "The result does not fit in the type.", "Použij větší typ, například long.", "Use a larger type, for example long.")
	return null


static func _int(rt, v: int) -> Variant:
	return _exactly(rt, v, Decimal.in_range(v, "int"))


static func _long(rt, op: String, a: Array, v: int) -> Variant:
	return _exactly(rt, v, not Decimal.long_overflow(op, a[0], a[1], v), "long")


static func jmath_addExact(rt, _o, a: Array) -> Variant:
	return _int(rt, a[0] + a[1])


static func jmath_subtractExact(rt, _o, a: Array) -> Variant:
	return _int(rt, a[0] - a[1])


static func jmath_multiplyExact(rt, _o, a: Array) -> Variant:
	return _int(rt, a[0] * a[1])


static func jmath_addExactLong(rt, _o, a: Array) -> Variant:
	return _long(rt, "+", a, a[0] + a[1])


static func jmath_subtractExactLong(rt, _o, a: Array) -> Variant:
	return _long(rt, "-", a, a[0] - a[1])


static func jmath_multiplyExactLong(rt, _o, a: Array) -> Variant:
	return _long(rt, "*", a, a[0] * a[1])


static func jmath_negateExact(rt, _o, a: Array) -> Variant:
	return _int(rt, -a[0])


static func jmath_incrementExact(rt, _o, a: Array) -> Variant:
	return _int(rt, a[0] + 1)


static func jmath_decrementExact(rt, _o, a: Array) -> Variant:
	return _int(rt, a[0] - 1)


static func jmath_toIntExact(rt, _o, a: Array) -> Variant:
	return _int(rt, a[0])


static func jmath_absExact(rt, _o, a: Array) -> Variant:
	if a[0] == Decimal.LIMITS.int[0]:
		rt.fail("ArithmeticException", "Overflow to represent absolute value of Integer.MIN_VALUE", "Výsledek se do typu nevejde.", "The result does not fit in the type.")
		return null
	return absi(a[0])

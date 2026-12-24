extends RefCounted
## Funkce objektu Math. Jméno je of_ a jméno z JavaScriptu. Skupina ONE dostává jedno číslo, MANY všechny argumenty v poli.

const Precise := preload("res://scripts/systems/lang/js_precise.gd")

## Text místo čísla: GDScript zápisy konstant zaokrouhluje nepřesně.
const CONSTANTS := {"E": "2.718281828459045", "LN10": "2.302585092994046", "LN2": "0.6931471805599453", "LOG10E": "0.4342944819032518",
	"LOG2E": "1.4426950408889634", "PI": "3.141592653589793", "SQRT1_2": "0.7071067811865476", "SQRT2": "1.4142135623730951"}
const ONE := ["abs", "acos", "acosh", "asin", "asinh", "atan", "atanh", "cbrt", "ceil", "clz32", "cos", "cosh", "exp", "expm1", "floor", "fround",
	"log", "log10", "log1p", "log2", "round", "sign", "sin", "sinh", "sqrt", "tan", "tanh", "trunc"]
const MANY := ["atan2", "hypot", "imul", "max", "min", "pow"]


static func _item(values: Array, at: int) -> float:
	return values[at] if at < values.size() else NAN


static func _is_minus_zero(x: float) -> bool:
	return x == 0.0 and 1.0 / x < 0.0


static func of_abs(x: float) -> float:
	return absf(x)


static func of_acos(x: float) -> float:
	return Precise.arc_cosine(x)


static func of_acosh(x: float) -> float:
	return acosh(x) if x >= 1.0 else NAN


static func of_asin(x: float) -> float:
	return Precise.arc_sine(x)


static func of_asinh(x: float) -> float:
	return x if x == 0.0 else asinh(x)


static func of_atan(x: float) -> float:
	return Precise.arc_tangent(x)


static func of_atanh(x: float) -> float:
	if absf(x) == 1.0:
		return x * INF
	return atanh(x) if absf(x) < 1.0 else NAN


static func of_cbrt(x: float) -> float:
	if x == 0.0 or not is_finite(x):
		return x
	var out := signf(x) * pow(absf(x), 1.0 / 3.0)
	return out - (out * out * out - x) / (3.0 * out * out)  # jeden krok Newtonovy metody, aby 27 dalo přesně 3


static func of_ceil(x: float) -> float:
	return ceilf(x)


static func of_clz32(x: float) -> float:
	var bits := int(fmod(x, 4294967296.0)) & 0xFFFFFFFF if is_finite(x) else 0
	var out := 32
	while bits > 0:
		bits >>= 1
		out -= 1
	return float(out)


static func of_cos(x: float) -> float:
	return Precise.wave(x, 1)


static func of_cosh(x: float) -> float:
	return cosh(x)


static func of_exp(x: float) -> float:
	return Precise.exponential(x)


static func of_expm1(x: float) -> float:
	# Pro malá x by exp(x) - 1 ztratilo číslice.
	return x + x * x / 2.0 + x * x * x / 6.0 if absf(x) < 1e-5 else exp(x) - 1.0


static func of_floor(x: float) -> float:
	return floorf(x)


static func of_log(x: float) -> float:
	return Precise.logarithm(x)


## Mocniny základu musí vyjít celé, prosté dělení logaritmů dá pro 1000 číslo 2.9999999999999996.
static func _log_base(x: float, base: float) -> float:
	if x == 0.0 or not is_finite(x) or x < 0.0:
		return of_log(x)
	var out := of_log(x) / of_log(base)
	return roundf(out) if pow(base, roundf(out)) == x else out


static func of_log10(x: float) -> float:
	return _log_base(x, 10.0)


static func of_log1p(x: float) -> float:
	return x - x * x / 2.0 + x * x * x / 3.0 if absf(x) < 1e-5 else of_log(1.0 + x)


static func of_log2(x: float) -> float:
	return _log_base(x, 2.0)


## Půlky jdou nahoru i u záporných čísel: round(-2.5) je -2.
static func of_round(x: float) -> float:
	var down := floorf(x)
	var out := down + 1.0 if x - down >= 0.5 else down
	return -absf(out) if x < 0.0 or _is_minus_zero(x) else out


static func of_sign(x: float) -> float:
	return x if x == 0.0 or is_nan(x) else (1.0 if x > 0.0 else -1.0)


static func of_sin(x: float) -> float:
	return Precise.wave(x, 0)


static func of_sinh(x: float) -> float:
	return sinh(x)


static func of_sqrt(x: float) -> float:
	return sqrt(x) if x >= 0.0 else NAN


static func of_tan(x: float) -> float:
	return Precise.tangent(x)


static func of_tanh(x: float) -> float:
	return tanh(x)


static func of_trunc(x: float) -> float:
	return ceilf(x) if x < 0.0 else floorf(x)


static func of_atan2(values: Array) -> float:
	return Precise.angle(_item(values, 0), _item(values, 1))


static func of_hypot(values: Array) -> float:
	var largest := 0.0
	for x: float in values:
		if is_inf(x):
			return INF
		largest = x if is_nan(x) or is_nan(largest) else maxf(largest, absf(x))
	if largest == 0.0 or is_nan(largest):
		return largest if values.all(func(x): return not is_nan(x)) else NAN
	var sum := 0.0
	var lost := 0.0
	for x: float in values:
		var part := (x / largest) * (x / largest) - lost
		var next := sum + part
		lost = (next - sum) - part
		sum = next
	return sqrt(sum) * largest


static func of_imul(values: Array) -> float:
	var parts := [0, 0]
	for i in 2:
		var x := _item(values, i)
		parts[i] = int(fmod(x, 4294967296.0)) & 0xFFFFFFFF if is_finite(x) else 0
	var low: int = (parts[0] * (parts[1] & 0xFFFF) + (((parts[0] * (parts[1] >> 16)) & 0xFFFF) << 16)) & 0xFFFFFFFF
	return float(low - 0x100000000 if low >= 0x80000000 else low)


static func of_max(values: Array) -> float:
	var out := -INF
	for x: float in values:
		if is_nan(x):
			return NAN
		if x > out or (x == out and _is_minus_zero(out)):
			out = x
	return out


static func of_min(values: Array) -> float:
	var out := INF
	for x: float in values:
		if is_nan(x):
			return NAN
		if x < out or (x == out and _is_minus_zero(x)):
			out = x
	return out


static func of_pow(values: Array) -> float:
	return Precise.power(_item(values, 0), _item(values, 1))


## Nejbližší číslo s poloviční přesností (32 bitů).
static func of_fround(x: float) -> float:
	return PackedFloat32Array([x])[0]

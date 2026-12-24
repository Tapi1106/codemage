extends RefCounted
## Sinus, logaritmus a další funkce, které mají v Godotu jiné poslední číslice než ve V8 (sin(PI), 1.1 ** 10). Počítají
## stejným postupem jako V8, tedy podle knihovny fdlibm, takže Math.sin(Math.PI) vyjde na poslední číslici jako v Node.

const Num := preload("res://scripts/systems/lang/js_number.gd")

## Koeficienty fdlibm (e_exp.c, e_log.c, k_sin.c, k_cos.c, k_tan.c, s_atan.c, e_asin.c, e_rem_pio2.c).
const COEFFICIENTS := {
	"e": ["2.718281828459045", "1.44269504088896338700"],
	"ln2": ["6.93147180369123816490e-01", "1.90821492927058770002e-10"],
	"exp": ["1.66666666666666019037e-01", "-2.77777777770155933842e-03", "6.61375632143793436117e-05", "-1.65339022054652515390e-06",
		"4.13813679705723846039e-08"],
	"log": ["6.666666666666735130e-01", "3.999999999940941908e-01", "2.857142874366239149e-01", "2.222219843214978396e-01",
		"1.818357216161805012e-01", "1.531383769920937332e-01", "1.479819860511658591e-01"],
	"sin": ["-1.66666666666666324348e-01", "8.33333333332248946124e-03", "-1.98412698298579493134e-04", "2.75573137070700676789e-06",
		"-2.50507602534068634195e-08", "1.58969099521155010221e-10"],
	"cos": ["4.16666666666666019037e-02", "-1.38888888888741095749e-03", "2.48015872894767294178e-05", "-2.75573143513906633035e-07",
		"2.08757232129817482790e-09", "-1.13596475577881948265e-11"],
	"tan": ["3.33333333333334091986e-01", "1.33333333333201242699e-01", "5.39682539762260521377e-02", "2.18694882948595424599e-02",
		"8.86323982359930005737e-03", "3.59207910759131235356e-03", "1.45620945432529025516e-03", "5.88041240820264096874e-04",
		"2.46463134818469906812e-04", "7.81794442939557092300e-05", "7.14072491382608190305e-05", "-1.85586374855275456654e-05",
		"2.590730518636337e-05"],
	"atan": ["3.33333333333329318027e-01", "-1.99999999998764832476e-01", "1.42857142725034663711e-01", "-1.11111104054623557880e-01",
		"9.09088713343650656196e-02", "-7.69187620504482999495e-02", "6.66107313738753120669e-02", "-5.83357013379057348645e-02",
		"4.97687799461593236017e-02", "-3.65315727442169155270e-02", "1.62858201153657823623e-02"],
	"angles": ["4.63647609000806093515e-01", "7.85398163397448278999e-01", "9.82793723247329054082e-01", "1.57079632679489655800e+00"],
	"angles_rest": ["2.26987774529616870924e-17", "3.06161699786838301793e-17", "1.39033110312309984516e-17", "6.12323399573676603587e-17"],
	"asin_top": ["1.66666666666666657415e-01", "-3.25565818622400915405e-01", "2.01212532134862925881e-01", "-4.00555345006794114027e-02",
		"7.91534994289814532176e-04", "3.47933107596021167570e-05"],
	"asin_bottom": ["-2.40339491173441421878e+00", "2.02094576023350569471e+00", "-6.88283971605453293030e-01", "7.70381505559019352791e-02"],
	"pi": ["3.141592653589793", "1.2246467991473531772e-16"],
	"pio2": ["6.36619772367581382433e-01", "1.57079632673412561417", "6.07710050650619224932e-11", "6.07710050630396597660e-11",
		"2.02226624879595063154e-21", "2.02226624871116645580e-21", "8.47842766036889956997e-32"],
}

static var _table := _read_table()
static var _bytes := _eight_bytes()


static func _read_table() -> Dictionary:
	var out := {}
	for name: String in COEFFICIENTS:
		out[name] = COEFFICIENTS[name].map(func(text): return -Num.parse(text.substr(1)) if text[0] == "-" else Num.parse(text))
	return out


static func _eight_bytes() -> PackedByteArray:
	var out := PackedByteArray()
	out.resize(8)
	return out


## Horních 32 bitů čísla: znaménko, exponent a začátek mantisy.
static func _high(x: float) -> int:
	_bytes.encode_double(0, x)
	return _bytes.decode_s32(4)


static func _with_high(x: float, high: int) -> float:
	_bytes.encode_double(0, x)
	_bytes.encode_s32(4, high)
	return _bytes.decode_double(0)


static func exponential(x: float) -> float:
	if is_nan(x):
		return NAN
	if x > 709.79 or x < -745.14:
		return INF if x > 0.0 else 0.0
	var size := _high(x) & 0x7FFFFFFF
	var over := 0.0
	var under := 0.0
	var k := 0
	if size > 0x3FD62E42:
		if x == 1.0:
			return _table.e[0]
		var to_nearest := -0.5 if x < 0.0 else 0.5
		k = int(_table.e[1] * x + to_nearest) if size >= 0x3FF0A2B2 else (-1 if x < 0.0 else 1)
		over = x - k * _table.ln2[0]
		under = k * _table.ln2[1]
		x = over - under
	elif size < 0x3E300000:
		return 1.0 + x
	var p: Array = _table.exp
	var t := x * x
	var c: float = x - t * (p[0] + t * (p[1] + t * (p[2] + t * (p[3] + t * p[4]))))
	if k == 0:
		return 1.0 - ((x * c) / (c - 2.0) - x)
	return _scale(1.0 - ((under - (x * c) / (2.0 - c)) - over), k)


static func logarithm(x: float) -> float:
	if x <= 0.0 or not is_finite(x):
		return -INF if x == 0.0 else (INF if x > 0.0 else NAN)
	var k := 0
	if _high(x) < 0x00100000:
		k = -54
		x *= pow(2.0, 54.0)
	var high := _high(x)
	k += (high >> 20) - 1023
	high &= 0xFFFFF
	var up := (high + 0x95F64) & 0x100000
	x = _with_high(x, high | (up ^ 0x3FF00000))
	k += up >> 20
	var f := x - 1.0
	var big: float = k * _table.ln2[0]
	var small: float = k * _table.ln2[1]
	if ((2 + high) & 0xFFFFF) < 3:
		var rest := f * f * (0.5 - f / 3.0)
		return f - rest if k == 0 else big - ((rest - small) - f)
	var g: Array = _table.log
	var s := f / (2.0 + f)
	var z := s * s
	var w := z * z
	var r: float = z * (g[0] + w * (g[2] + w * (g[4] + w * g[6]))) + w * (g[1] + w * (g[3] + w * g[5]))
	if ((high - 0x6147A) | (0x6B851 - high)) > 0:
		var half := 0.5 * f * f
		return f - (half - s * (half + r)) if k == 0 else big - ((half - (s * (half + r) + small)) - f)
	return f - s * (f - r) if k == 0 else big - ((s * (f - r) - small) - f)


## Na rozdíl od C tu 1 ** Infinity není 1.
static func power(x: float, y: float) -> float:
	if is_nan(y) or (is_inf(y) and absf(x) == 1.0):
		return NAN
	if y == floorf(y) and absf(y) <= 1024.0 and is_finite(x) and x != 0.0:
		# Mocní se jen mantisa blízko jedničky, aby mezivýsledek nepřetekl.
		var shift := ((_high(x) & 0x7FFFFFFF) + 0x80000 >> 20) - 1023
		if shift > -1000:
			return _scale(_whole_power(_scale(x, -shift), int(y)), shift * int(y))
	return sqrt(x) if y == 0.5 and x >= 0.0 else pow(x, y)


## Celá mocnina se zbytkem po zaokrouhlení navíc, takže vyjde nejbližší číslo.
static func _whole_power(x: float, y: int) -> float:
	var out := 1.0
	var out_rest := 0.0
	var base := x
	var base_rest := 0.0
	var left := absi(y)
	while true:
		if left & 1:
			var product := out * base
			var rest := _lost(out, base, product) + (out * base_rest + out_rest * base)
			out = product + rest
			out_rest = rest - (out - product)
		left >>= 1
		if left == 0:
			break
		var square := base * base
		var lost := _lost(base, base, square) + 2.0 * base * base_rest
		base = square + lost
		base_rest = lost - (base - square)
	if y >= 0:
		return out
	var inverse := 1.0 / out
	var back := inverse * out
	return inverse + ((1.0 - back) - _lost(inverse, out, back) - inverse * out_rest) / out


## O kolik se zaokrouhlil součin a * b.
static func _lost(a: float, b: float, product: float) -> float:
	var t := 134217729.0 * a
	var a_high := t - (t - a)
	var a_low := a - a_high
	t = 134217729.0 * b
	var b_high := t - (t - b)
	var b_low := b - b_high
	return ((a_high * b_high - product) + a_high * b_low + a_low * b_high) + a_low * b_low


## x * 2^k tak, aby se zaokrouhlilo nejvýš jednou i u čísel blízkých nule.
static func _scale(x: float, k: int) -> float:
	var shift := ((_high(x) & 0x7FFFFFFF) >> 20) - 1023
	var total := shift + k
	x *= pow(2.0, -shift)
	if total >= -1022:
		return x * pow(2.0, total) if total <= 1023 else x * INF
	return x * pow(2.0, total + 100) * pow(2.0, -100.0) if total > -1080 else x * 0.0


## Sinus (shift 0) nebo kosinus (shift 1).
static func wave(x: float, shift: int) -> float:
	if not is_finite(x):
		return NAN
	var part := _reduce(x)
	if part.is_empty():
		return sin(x) if shift == 0 else cos(x)
	var quarter: int = (part[0] + shift) & 3
	var out := _sine(part[1], part[2]) if quarter & 1 == 0 else _cosine(part[1], part[2])
	return -out if quarter & 2 else out


## Úhel jako [počet čtvrtotáček, zbytek do PI/4, zbytek po zaokrouhlení]; prázdné pole u obrovských úhlů.
static func _reduce(x: float) -> Array:
	var size := _high(x) & 0x7FFFFFFF
	if size <= 0x3FE921FB:
		return [0, x, 0.0]
	if size > 0x413921FB:
		return []
	var p: Array = _table.pio2
	var far := absf(x)
	var quarter := int(far * p[0] + 0.5) if size >= 0x4002D97C else 1
	var r: float = far - quarter * p[1]
	var w: float = quarter * p[2]
	var near := r - w
	for step in [[3, 16], [5, 49]]:  # u násobků PI/2 se číslice odečtou, dopočítají se další
		if (size >> 20) - ((_high(near) >> 20) & 0x7FF) <= step[1]:
			break
		var before := r
		w = quarter * p[step[0]]
		r = before - w
		w = quarter * p[step[0] + 1] - ((before - r) - w)
		near = r - w
	var rest := (r - near) - w
	return [quarter, near, rest] if x > 0.0 else [-quarter, -near, -rest]


static func _sine(x: float, rest: float) -> float:
	if absf(x) < 7.450580596923828e-9:
		return x
	var p: Array = _table.sin
	var z := x * x
	var v := z * x
	var r: float = p[1] + z * (p[2] + z * (p[3] + z * (p[4] + z * p[5])))
	return x + v * (p[0] + z * r) if rest == 0.0 else x - ((z * (0.5 * rest - v * r) - rest) - v * p[0])


static func _cosine(x: float, rest: float) -> float:
	var size := _high(x) & 0x7FFFFFFF
	if size < 0x3E400000:
		return 1.0
	var p: Array = _table.cos
	var z := x * x
	var r: float = z * (p[0] + z * (p[1] + z * (p[2] + z * (p[3] + z * (p[4] + z * p[5])))))
	if size < 0x3FD33333:
		return 1.0 - (0.5 * z - (z * r - x * rest))
	var shift := 0.28125 if size > 0x3FE90000 else _with_high(0.0, size - 0x00200000)
	return (1.0 - shift) - ((0.5 * z - shift) - (z * r - x * rest))


static func tangent(x: float) -> float:
	if not is_finite(x):
		return NAN
	var part := _reduce(x)
	if part.is_empty():
		return tan(x)
	x = part[1]
	var rest: float = part[2]
	var odd: bool = part[0] & 1 == 1
	var size := _high(x) & 0x7FFFFFFF
	if size < 0x3E300000 and not odd:
		return x
	var near_eighth := size >= 0x3FE59428
	var side := -1.0 if x < 0.0 else 1.0
	if near_eighth:
		x = (_table.angles[1] - x * side) + (_table.angles_rest[1] - rest * side)
		rest = 0.0
	var t: Array = _table.tan
	var z := x * x
	var w := z * z
	var r: float = t[1] + w * (t[3] + w * (t[5] + w * (t[7] + w * (t[9] + w * t[11]))))
	var v: float = z * (t[2] + w * (t[4] + w * (t[6] + w * (t[8] + w * (t[10] + w * t[12])))))
	var s := z * x
	r = rest + z * (s * (r + v) + rest)
	r += t[0] * s
	w = x + r
	if near_eighth:
		var whole := -1.0 if odd else 1.0
		return side * (whole - 2.0 * (x - (w * w / (w + whole) - r)))
	if not odd:
		return w
	var head := _short(w)
	var a := -1.0 / w
	var a_head := _short(a)
	return a_head + a * (1.0 + a_head * head + a_head * (r - (head - x)))


## Číslo bez dolních 32 bitů mantisy, aby součin dvou takových vyšel přesně.
static func _short(x: float) -> float:
	_bytes.encode_double(0, x)
	_bytes.encode_u32(0, 0)
	return _bytes.decode_double(0)


static func arc_tangent(x: float) -> float:
	var size := absf(x)
	if is_nan(x) or size < 7.450580596923828e-9:
		return x
	if size >= 7.378697629483821e19:
		return signf(x) * _table.angles[3]
	var y := size
	var which := -1
	if size >= 2.4375:
		which = 3
		y = -1.0 / size
	elif size >= 1.1875:
		which = 2
		y = (size - 1.5) / (1.0 + 1.5 * size)
	elif size >= 0.6875:
		which = 1
		y = (size - 1.0) / (size + 1.0)
	elif size >= 0.4375:
		which = 0
		y = (2.0 * size - 1.0) / (2.0 + size)
	var a: Array = _table.atan
	var z := y * y
	var w := z * z
	var sum: float = z * (a[0] + w * (a[2] + w * (a[4] + w * (a[6] + w * (a[8] + w * a[10]))))) \
		+ w * (a[1] + w * (a[3] + w * (a[5] + w * (a[7] + w * a[9]))))
	var out: float = y - y * sum if which < 0 else _table.angles[which] - ((y * sum - _table.angles_rest[which]) - y)
	return -out if x < 0.0 else out


## Math.atan2
static func angle(y: float, x: float) -> float:
	if is_nan(x) or is_nan(y):
		return NAN
	if y == 0.0 or x == 0.0 or not is_finite(x) or not is_finite(y):
		return atan2(y, x)
	var out := arc_tangent(absf(y / x)) if absf(y / x) < 1e18 else _table.angles[3] as float
	if x < 0.0:
		out = _table.pi[0] - (out - _table.pi[1]) if y > 0.0 else (out - _table.pi[1]) - _table.pi[0]
		return out
	return out if y > 0.0 else -out


static func _asin_ratio(t: float) -> float:
	var p: Array = _table.asin_top
	var q: Array = _table.asin_bottom
	return t * (p[0] + t * (p[1] + t * (p[2] + t * (p[3] + t * (p[4] + t * p[5]))))) / (1.0 + t * (q[0] + t * (q[1] + t * (q[2] + t * q[3]))))


static func arc_sine(x: float) -> float:
	var size := absf(x)
	if not size <= 1.0:
		return NAN
	var right: float = _table.angles[3]
	var right_rest: float = _table.angles_rest[3]
	if size == 1.0:
		return x * right + x * right_rest
	if size < 0.5:
		return x if size < 1.4901161193847656e-8 else x + x * _asin_ratio(x * x)
	var t := (1.0 - size) * 0.5
	var s := sqrt(t)
	var r := _asin_ratio(t)
	var out := 0.0
	if size >= 0.975:
		out = right - (2.0 * (s + s * r) - right_rest)
	else:
		var w := _short(s)
		var c := (t - w * w) / (s + w)
		out = _table.angles[1] - ((2.0 * s * r - (right_rest - 2.0 * c)) - (_table.angles[1] - 2.0 * w))
	return out if x > 0.0 else -out


static func arc_cosine(x: float) -> float:
	if not absf(x) <= 1.0:
		return NAN
	var right: float = _table.angles[3]
	var right_rest: float = _table.angles_rest[3]
	if absf(x) < 0.5:
		return right - (x - (right_rest - x * _asin_ratio(x * x)))
	if x == 1.0:
		return 0.0
	if x < 0.0:
		var half := (1.0 + x) * 0.5
		var root := sqrt(half)
		return _table.pi[0] - 2.0 * (root + (_asin_ratio(half) * root - right_rest))
	var z := (1.0 - x) * 0.5
	var s := sqrt(z)
	var head := _short(s)
	return 2.0 * (head + (_asin_ratio(z) * s + (z - head * head) / (s + head)))

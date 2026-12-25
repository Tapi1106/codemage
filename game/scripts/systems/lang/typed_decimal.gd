extends RefCounted
## Čísla C# a Javy mimo int a double: decimal, BigInteger a BigDecimal, číselné převody a počítání konstant při překladu.
## Hodnota Big je celé číslo po devíti číslicích (nejnižší první) a počet desetinných míst.

const V = preload("res://scripts/systems/lang/typed_values.gd")
const Num = preload("res://scripts/systems/lang/js_number.gd")
const LIMB := 1000000000
const MAX_DECIMAL := [543950335, 264337593, 228162514, 79]     ## 2^96 - 1 = 79228162514264337593543950335
const MAX_LIMBS := 400                                          ## asi 3600 číslic, víc hra nepočítá
const MAX_DIGITS := MAX_LIMBS * 9
const LIMITS := {"sbyte": [-128, 127], "byte": [0, 255], "byte_java": [-128, 127], "short": [-32768, 32767], "ushort": [0, 65535],
	"char": [0, 65535], "int": [-2147483648, 2147483647], "uint": [0, 4294967295], "long": [-9223372036854775807 - 1, 9223372036854775807],
	"ulong": [0, 9223372036854775807]}


class Big extends RefCounted:
	var neg := false
	var m: PackedInt64Array = []
	var scale := 0
	var kind := 0                   ## 0 decimal, 1 BigInteger, 2 BigDecimal


# ---------------------------------------------------------------- celá čísla po devíti číslicích

static func _trim(m: PackedInt64Array) -> PackedInt64Array:
	var n := m.size()
	while n > 0 and m[n - 1] == 0:
		n -= 1
	m.resize(n)
	return m


static func _compare(a: PackedInt64Array, b: PackedInt64Array) -> int:
	if a.size() != b.size():
		return -1 if a.size() < b.size() else 1
	for i in range(a.size() - 1, -1, -1):
		if a[i] != b[i]:
			return -1 if a[i] < b[i] else 1
	return 0


static func _plus(a: PackedInt64Array, b: PackedInt64Array) -> PackedInt64Array:
	var out: PackedInt64Array = []
	var carry := 0
	for i in maxi(a.size(), b.size()):
		var x: int = carry + (a[i] if i < a.size() else 0) + (b[i] if i < b.size() else 0)
		out.append(x % LIMB)
		carry = x / LIMB
	if carry > 0:
		out.append(carry)
	return out


## a - b, když a >= b.
static func _minus(a: PackedInt64Array, b: PackedInt64Array) -> PackedInt64Array:
	var out: PackedInt64Array = []
	var borrow := 0
	for i in a.size():
		var x: int = a[i] - borrow - (b[i] if i < b.size() else 0)
		borrow = int(x < 0)
		out.append(x + LIMB * borrow)
	return _trim(out)


static func _times(a: PackedInt64Array, b: PackedInt64Array) -> PackedInt64Array:
	var out: PackedInt64Array = []
	out.resize(a.size() + b.size())
	out.fill(0)
	for i in a.size():
		var carry := 0
		for j in b.size():
			var x: int = out[i + j] + a[i] * b[j] + carry
			out[i + j] = x % LIMB
			carry = x / LIMB
		out[i + b.size()] += carry
	return _trim(out)


static func _small(n: int) -> PackedInt64Array:
	var out: PackedInt64Array = []
	while n > 0:
		out.append(n % LIMB)
		n /= LIMB
	return out


static func _power10(n: int) -> PackedInt64Array:
	var out: PackedInt64Array = []
	for i in n / 9:
		out.append(0)
	var top := 1
	for i in n % 9:
		top *= 10
	out.append(top)
	return out


## [podíl, zbytek]
static func _divide(a: PackedInt64Array, b: PackedInt64Array) -> Array:
	if _compare(a, b) < 0:
		return [PackedInt64Array(), a.duplicate()]
	var out: PackedInt64Array = []
	out.resize(a.size())
	out.fill(0)
	if b.size() == 1:
		var rest := 0
		for i in range(a.size() - 1, -1, -1):
			var x: int = rest * LIMB + a[i]
			out[i] = x / b[0]
			rest = x % b[0]
		return [_trim(out), _small(rest)]
	var shift := LIMB / (b[-1] + 1)
	var x := _times(a, _small(shift))
	var y := _times(b, _small(shift))
	while x.size() <= a.size():
		x.append(0)
	var n := y.size()
	for j in range(x.size() - n - 1, -1, -1):
		var top: int = x[j + n] * LIMB + x[j + n - 1]
		var q: int = top / y[n - 1]
		var r: int = top % y[n - 1]
		while q >= LIMB or q * y[n - 2] > r * LIMB + x[j + n - 2]:
			q -= 1
			r += y[n - 1]
			if r >= LIMB:
				break
		var borrow := 0
		var carry := 0
		for i in n:
			var p: int = q * y[i] + carry
			carry = p / LIMB
			var d: int = x[i + j] - borrow - p % LIMB
			borrow = int(d < 0)
			x[i + j] = d + LIMB * borrow
		var last: int = x[j + n] - borrow - carry
		if last < 0:
			q -= 1
			carry = 0
			for i in n:
				var s: int = x[i + j] + y[i] + carry
				x[i + j] = s % LIMB
				carry = s / LIMB
			last += carry
		x[j + n] = maxi(last, 0)
		out[j] = q
	x.resize(n)
	return [_trim(out), _divide(_trim(x), _small(shift))[0]]


static func _digits(m: PackedInt64Array) -> String:
	if m.is_empty():
		return "0"
	var out := str(m[-1])
	for i in range(m.size() - 2, -1, -1):
		out += str(m[i]).lpad(9, "0")
	return out


static func _from_digits(s: String) -> PackedInt64Array:
	var out: PackedInt64Array = []
	var end := s.length()
	while end > 0:
		var start := maxi(end - 9, 0)
		out.append(s.substr(start, end - start).to_int())
		end = start
	return _trim(out)


# ---------------------------------------------------------------- hodnoty

static func big(m: PackedInt64Array, scale: int, neg: bool, kind: int) -> Big:
	var out := Big.new()
	out.m = m
	out.scale = scale
	out.neg = neg and not m.is_empty()
	out.kind = kind
	return out


static func of_int(n: int, kind := 0) -> Big:
	if n == -9223372036854775807 - 1:
		return big(PackedInt64Array([854775808, 223372036, 9]), 0, true, kind)
	return big(_small(absi(n)), 0, n < 0, kind)


## double se do decimal převádí na 15 platných číslic.
static func of_float(x: float, kind := 0) -> Big:
	return parse(Num.precision(x, 15) if kind == 0 else Num.to_text(x), kind, true)


## Text jako číslo, nebo null.
static func parse(s: String, kind := 0, strip := false) -> Big:
	var neg := s.begins_with("-")
	s = s.trim_prefix("-") if neg else s.trim_prefix("+")
	var exponent := 0
	var e := s.to_lower().find("e")
	if e >= 0:
		if not s.substr(e + 1).is_valid_int():
			return null
		exponent = s.substr(e + 1).to_int()
		s = s.left(e)
	var dot := s.find(".")
	var scale := 0
	if dot >= 0:
		scale = s.length() - dot - 1
		s = s.left(dot) + s.substr(dot + 1)
	if s == "" or absi(exponent) > 1000 or s.length() > 3000:
		return null
	for ch in s:
		if ch < "0" or ch > "9":
			return null
	scale -= exponent
	if scale < 0 and kind != 2:
		s += "0".repeat(-scale)
		scale = 0
	while strip and scale > 0 and s.ends_with("0"):
		s = s.left(-1)
		scale -= 1
	var out := big(_from_digits(s), scale, neg, kind)
	return fitted(out) if kind == 0 else out


static func rescaled(b: Big, scale: int) -> PackedInt64Array:
	return b.m if scale == b.scale else _times(b.m, _power10(scale - b.scale))


## Zmenší počet desetinných míst. mode: 0 k sudé, 1 polovina od nuly, 2 k nule, 3 dolů, 4 nahoru, 5 od nuly, 6 polovina k nule.
static func rounded(b: Big, scale: int, mode := 0) -> Big:
	if scale >= b.scale:
		return big(rescaled(b, scale), scale, b.neg, b.kind) if b.kind != 0 else b
	var unit := _power10(b.scale - scale)
	var parts := _divide(b.m, unit)
	var half := _compare(_times(parts[1], _small(2)), unit)
	var up := false
	match mode:
		0:
			up = half > 0 or half == 0 and not parts[0].is_empty() and parts[0][0] % 2 == 1
		1:
			up = half >= 0
		3:
			up = b.neg and not parts[1].is_empty()
		4:
			up = not b.neg and not parts[1].is_empty()
		5:
			up = not parts[1].is_empty()
		6:
			up = half > 0
	return big(_plus(parts[0], _small(1)) if up else parts[0], scale, b.neg, b.kind)


## decimal má nejvýš 96 bitů a 28 desetinných míst. null = přetečení.
static func fitted(b: Big) -> Big:
	var limit := PackedInt64Array(MAX_DECIMAL)
	if b.scale > 28:
		b = rounded(b, 28)
	while _compare(b.m, limit) > 0:
		if b.scale == 0:
			return null
		b = rounded(b, maxi(b.scale - maxi(_digits(b.m).length() - 29, 1), 0))
	return b


static func signed(a: PackedInt64Array, a_neg: bool, b: PackedInt64Array, b_neg: bool) -> Array:
	if a_neg == b_neg:
		return [_plus(a, b), a_neg]
	var c := _compare(a, b)
	if c == 0:
		return [PackedInt64Array(), false]
	return [_minus(a, b), a_neg] if c > 0 else [_minus(b, a), b_neg]


## Výsledek operace, nebo null při přetečení a dělení nulou (to volající zkontroluje předem).
static func calculate(op: String, a: Big, b: Big) -> Big:
	var out: Big
	var scale := maxi(a.scale, b.scale)
	match op:
		"+", "-":
			var s := signed(rescaled(a, scale), a.neg, rescaled(b, scale), b.neg != (op == "-"))
			out = big(s[0], scale, s[1], a.kind)
		"*":
			out = big(_times(a.m, b.m), a.scale + b.scale, a.neg != b.neg, a.kind)
		"%":
			out = big(_divide(rescaled(a, scale), rescaled(b, scale))[1], scale, a.neg, a.kind)
		"/":
			out = _quotient(a, b)
	if out == null or a.kind != 0:
		return out if out == null or out.m.size() <= MAX_LIMBS and out.scale <= MAX_DIGITS else null
	return fitted(out)


static func _quotient(a: Big, b: Big) -> Big:
	if a.kind == 1:
		return big(_divide(a.m, b.m)[0], 0, a.neg != b.neg, 1)
	var scale := a.scale - b.scale
	var top := a.m
	if scale < 0:
		top = _times(top, _power10(-scale))
		scale = 0
	var parts := _divide(top, b.m)
	if parts[1].is_empty():
		return big(parts[0], scale, a.neg != b.neg, a.kind)
	# Zbytek rozšíří podíl o tolik míst, kolik jich decimal unese, a nuly na konci zase zmizí.
	var extra := 30 if a.kind == 0 else 60
	parts = _divide(_times(top, _power10(extra)), b.m)
	var sticky: bool = not parts[1].is_empty()
	if a.kind == 2 and sticky:
		return null
	var out := big(parts[0], scale + extra, a.neg != b.neg, a.kind)
	if a.kind == 0:
		out = fitted(out)
	return stripped(out, scale) if out != null and not (sticky and a.kind == 0 and out.scale == 28 and false) else out


## Bez nul na konci desetinné části, nejméně least míst.
static func stripped(b: Big, least := 0) -> Big:
	var s := _digits(b.m)
	var scale := b.scale
	while scale > least and s.ends_with("0") and s != "0":
		s = s.left(-1)
		scale -= 1
	return big(_from_digits(s), scale if s != "0" else least, b.neg, b.kind)


static func compare_big(a: Big, b: Big) -> int:
	if a.neg != b.neg:
		return -1 if a.neg else 1
	var scale := maxi(a.scale, b.scale)
	var c := _compare(rescaled(a, scale), rescaled(b, scale))
	return -c if a.neg else c


static func big_text(b: Big) -> String:
	var s := _digits(b.m)
	if b.scale < 0 and b.kind != 2:
		s += "0".repeat(-b.scale) if s != "0" else ""
	elif b.scale < 0:                                                # new BigDecimal("100").stripTrailingZeros() je 1E+2
		return ("-" if b.neg else "") + (s if s.length() == 1 else s[0] + "." + s.substr(1)) + "E+" + str(s.length() - b.scale - 1)
	if b.scale > 0:
		if b.kind == 2 and s.length() - b.scale < -5:                 # BigDecimal píše malá čísla s exponentem
			var shown := s if s.length() == 1 else s[0] + "." + s.substr(1)
			return ("-" if b.neg else "") + shown + "E" + str(s.length() - b.scale - 1)
		s = s.lpad(b.scale + 1, "0")
		s = s.left(-b.scale) + "." + s.right(b.scale)
	return ("-" if b.neg else "") + s


static func to_float(b: Big) -> float:
	var out: float = Num.parse(big_text(big(b.m, b.scale, false, 0)))
	return -out if b.neg else out


## Celá část jako int, nebo null mimo rozsah long.
static func to_whole(b: Big) -> Variant:
	var whole := rounded(b, 0, 2) if b.scale > 0 else big(rescaled(b, 0), 0, b.neg, b.kind)
	var s := _digits(whole.m)
	if s.length() > 19 or s.length() == 19 and s > ("9223372036854775808" if b.neg else "9223372036854775807"):
		return null
	return ("-" + s).to_int() if b.neg else s.to_int()


# ---------------------------------------------------------------- převody čísel a konstanty

static func is_small(name: String) -> bool:
	return LIMITS.has(name) and name != "char"


## Převod čísla mezi zápisy. Mimo rozsah se celá čísla oříznou, desetinná se zastaví na kraji jako v Javě a .NET 9.
static func number(v: Variant, from: String, to: String, java: bool) -> Variant:
	if v is Vector2i:
		v = v.x
	elif v is Vector3:
		v = float(v.x)
	if from == "ulong" and v is int and v < 0 and to in ["double", "float", "decimal"]:
		v = parse(V.unsigned_text(v))
	match to:
		"double":
			return float(v) if not v is Big else to_float(v)
		"float":
			return Vector3(float(v) if not v is Big else to_float(v), 0, 0)
		"decimal":
			if v is Big:
				return v
			return of_int(v) if v is int else (of_float(v) if is_finite(v) and absf(v) < 7.9228162514264e28 else null)
	if v is Big:
		v = to_whole(v)
		if v == null:
			return null
	elif v is float:
		v = _whole(v, "long" if to in ["long", "ulong", "uint"] else "int")
	if to == "char":
		return Vector2i(v & 65535, 1)
	return V.narrow(v, to) if from != to or not java else v


static func _whole(x: float, name: String) -> int:
	if is_nan(x):
		return 0
	if x >= float(LIMITS[name][1]):
		return LIMITS[name][1]
	if x <= float(LIMITS[name][0]):
		return LIMITS[name][0]
	return int(x)


## Vejde se číslo po uříznutí desetinné části do celého typu?
static func in_range(v: Variant, name: String) -> bool:
	if v is Vector2i:
		v = v.x
	if v is Vector3:
		v = float(v.x)
	if v is Big:
		v = to_whole(v)
		if v == null:
			return false
	if v is float:
		return not is_nan(v) and (v > float(LIMITS[name][0]) - 1.0 or v == float(LIMITS[name][0])) and (v < float(LIMITS[name][1]) + 1.0)
	return v >= LIMITS[name][0] and v <= LIMITS[name][1]


static func long_overflow(op: String, x: int, y: int, v: int) -> bool:
	match op:
		"+":
			return (x ^ v) & (y ^ v) < 0
		"-":
			return (x ^ y) & (x ^ v) < 0
		"/":
			return y == -1 and x == LIMITS.long[0]
	return x != 0 and (y == LIMITS.long[0] if x == -1 else v / x != y)


static func negated(v: Variant) -> Variant:
	return big(v.m, v.scale, not v.neg, v.kind) if v is Big else -v


## -1, 0, 1, nebo 2, když porovnat nejde (NaN).
static func order(x: Variant, y: Variant) -> int:
	if x is Vector2i:
		x = x.x
	if y is Vector2i:
		y = y.x
	if x is Vector3:
		x = float(x.x)
	if y is Vector3:
		y = float(y.x)
	if x is Big:
		return compare_big(x, y)
	if x is bool or y is bool:
		return int(x != y)
	if x is float and is_nan(x) or y is float and is_nan(y):
		return 2
	return 0 if x == y else (-1 if x < y else 1)


## Výsledek operace nad konstantami, null = nechá se na běh.
static func fold(op: String, x: Variant, y: Variant, name: String) -> Variant:
	if x is Big:
		return calculate(op, x, y) if not (op in ["/", "%"] and y.m.is_empty()) else null
	if name == "float":
		x = float(x.x)
		y = float(y.x)
	var v: Variant
	match op:
		"+":
			v = x + y
		"-":
			v = x - y
		"*":
			v = x * y
		"/":
			v = -x if x is int and y == -1 else x / y       # nejmenší long děleno -1 by shodilo hru
		"%":
			v = (0 if y == -1 else x % y) if x is int else (fmod(x, y) if y != 0.0 else NAN)
		"&":
			v = x & y
		"|":
			v = x | y
		"^":
			v = x ^ y
	return Vector3(v, 0, 0) if name == "float" else v


static func plain_text(v: Variant, java: bool) -> String:
	if v is bool:
		return ("true" if v else "false") if java else ("True" if v else "False")
	if v is Vector2i:
		return String.chr(v.x)
	return str(v) if v != null else ("null" if java else "")

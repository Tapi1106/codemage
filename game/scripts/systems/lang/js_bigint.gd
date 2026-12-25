extends RefCounted
## Libovolně velká celá čísla (10n). Hodnota je PackedInt32Array: znaménko a pak skupiny po sedmi číslicích od nejnižší.
## Pole se v GDScriptu porovnává i hledá ve slovníku podle obsahu, takže 1n === 1n platí samo.

const Num := preload("res://scripts/systems/lang/js_number.gd")

const BASE := 10000000
const DIGITS := 7
const MAX_LIMBS := 1000
const ZERO: PackedInt32Array = [0]


static func from_int(value: int) -> PackedInt32Array:
	return from_digits(str(value))


## Zápis v desítkové soustavě, i se znaménkem. Jiné znaky už vyloučil volající.
static func from_digits(text: String) -> PackedInt32Array:
	var minus := text.begins_with("-")
	text = text.trim_prefix("-").lstrip("0")
	var out := PackedInt32Array([-1 if minus else 1])
	var end := text.length()
	while end > 0:
		var from := maxi(end - DIGITS, 0)
		out.append(int(text.substr(from, end - from)))
		end = from
	return out if out.size() > 1 else ZERO


## Text jako v BigInt("…"): mezery okolo nevadí, prázdný je 0n. Null, když to číslo není.
static func from_text(text: String) -> Variant:
	text = text.strip_edges()
	if text.is_empty():
		return ZERO
	var base: int = {"0x": 16, "0b": 2, "0o": 8}.get(text.left(2).to_lower(), 0)
	if base > 0:
		return _from_base(text.substr(2).to_lower(), base)
	var digits := text.substr(1) if text[0] in ["-", "+"] else text
	for i in digits.length():
		if digits.unicode_at(i) < 48 or digits.unicode_at(i) > 57:
			return null
	return null if digits.is_empty() else from_digits(text.trim_prefix("+"))


static func _from_base(digits: String, base: int) -> Variant:
	var out := ZERO
	var part := 0
	var step := 1
	for i in digits.length():
		var digit := Num.DIGITS.find(digits[i])
		if digit < 0 or digit >= base:
			return null
		part = part * base + digit
		step *= base
		if step * base > BASE or i == digits.length() - 1:
			out = add(mul(out, from_int(step)), from_int(part))
			part = 0
			step = 1
	return null if digits.is_empty() else out


## Celé číslo typu float beze ztráty.
static func from_float(value: float) -> PackedInt32Array:
	if absf(value) < 1e15:
		return from_int(int(value))
	var bits := Num._bits(absf(value))
	var exact := Num.exact_digits(bits[0], bits[1])
	return from_digits(("-" if value < 0.0 else "") + exact[0] + "0".repeat(exact[1] - exact[0].length()))


static func to_text(value: PackedInt32Array) -> String:
	if value.size() == 1:
		return "0"
	var parts := PackedStringArray(["-" if value[0] < 0 else "", str(value[-1])])
	for i in range(value.size() - 2, 0, -1):
		parts.append(str(value[i]).lpad(DIGITS, "0"))
	return "".join(parts)


static func to_base(value: PackedInt32Array, base: int) -> String:
	var parts := PackedStringArray()
	var rest := value
	var step := base
	var count := 1
	while step * base <= BASE:
		step *= base
		count += 1
	while rest.size() > 1:
		var made := _divide_small(rest, step)
		var number: int = made[1]
		var part := ""
		for i in count:
			part = Num.DIGITS[number % base] + part
			number /= base
		parts.append(part)
		rest = made[0]
	parts.reverse()
	var out := "".join(parts).lstrip("0")
	return ("-" if value[0] < 0 else "") + ("0" if out.is_empty() else out)


static func to_float(value: PackedInt32Array) -> float:
	var size := Num.parse(to_text(value).trim_prefix("-"))
	return -size if value[0] < 0 else size


## Hodnota jako int, nebo null, když se do 62 bitů nevejde.
static func to_int(value: PackedInt32Array) -> Variant:
	if value.size() > 3:
		return null
	var out := 0
	for i in range(value.size() - 1, 0, -1):
		out = out * BASE + value[i]
	return out * value[0]


static func negate(value: PackedInt32Array) -> PackedInt32Array:
	var out := value.duplicate()
	out[0] = -out[0]
	return out


static func _compare_size(a: PackedInt32Array, b: PackedInt32Array) -> int:
	if a.size() != b.size():
		return signi(a.size() - b.size())
	for i in range(a.size() - 1, 0, -1):
		if a[i] != b[i]:
			return signi(a[i] - b[i])
	return 0


static func compare(a: PackedInt32Array, b: PackedInt32Array) -> int:
	if a[0] != b[0]:
		return signi(a[0] - b[0])
	return _compare_size(a, b) * (a[0] if a[0] != 0 else 1)


static func _trim(value: PackedInt32Array) -> PackedInt32Array:
	while value.size() > 1 and value[-1] == 0:
		value.resize(value.size() - 1)
	return value if value.size() > 1 else ZERO


static func add(a: PackedInt32Array, b: PackedInt32Array) -> PackedInt32Array:
	if a.size() == 1:
		return b
	if b.size() == 1:
		return a
	var swap := _compare_size(a, b) < 0
	var big := b if swap else a
	var small := a if swap else b
	var side := 1 if a[0] == b[0] else -1
	var out := big.duplicate()
	var carry := 0
	for i in range(1, out.size()):
		if i >= small.size() and carry == 0:
			break
		var sum: int = out[i] + side * (small[i] if i < small.size() else 0) + carry
		carry = 1 if sum >= BASE else (-1 if sum < 0 else 0)
		out[i] = sum - carry * BASE
	if carry > 0:
		out.append(carry)
	return _trim(out)


static func sub(a: PackedInt32Array, b: PackedInt32Array) -> PackedInt32Array:
	return add(a, negate(b))


static func mul(a: PackedInt32Array, b: PackedInt32Array) -> PackedInt32Array:
	if a.size() == 1 or b.size() == 1:
		return ZERO
	var out := PackedInt32Array()
	out.resize(a.size() + b.size() - 1)
	out[0] = a[0] * b[0]
	for i in range(1, a.size()):
		var carry := 0
		var factor := a[i]
		for j in range(1, b.size()):
			var sum := factor * b[j] + out[i + j - 1] + carry
			carry = sum / BASE
			out[i + j - 1] = sum - carry * BASE
		if carry > 0:
			out[i + b.size() - 1] += carry
	return _trim(out)


## [podíl, zbytek jako int] při dělení malým kladným číslem.
static func _divide_small(a: PackedInt32Array, by: int) -> Array:
	var out := a.duplicate()
	var rest := 0
	for i in range(a.size() - 1, 0, -1):
		var part := rest * BASE + a[i]
		out[i] = part / by
		rest = part % by
	return [_trim(out), rest]


## [podíl, zbytek]; podíl se krátí k nule a zbytek má znaménko dělence, jako v JavaScriptu. Dělitel není nula.
static func divide(a: PackedInt32Array, b: PackedInt32Array) -> Array:
	if _compare_size(a, b) < 0:
		return [ZERO, a]
	if b.size() == 2:
		var parts := _divide_small(a, b[1])
		var small: PackedInt32Array = parts[0]
		if small.size() > 1:
			small[0] = a[0] * b[0]
		return [small, from_int(int(parts[1]) * a[0])]
	# Školní dělení po skupinách číslic (Knuth, algoritmus D).
	var scale := BASE / (b[-1] + 1)
	var rest := mul(a, from_int(scale)) if scale > 1 else a.duplicate()
	var by := mul(b, from_int(scale)) if scale > 1 else b
	var count := by.size() - 1
	rest.resize(a.size() + 1)
	var out := PackedInt32Array()
	out.resize(a.size() - count + 1)
	out[0] = a[0] * b[0]
	for at in range(out.size() - 1, 0, -1):
		var top := at + count
		var high: int = (rest[top] if top < rest.size() else 0) * BASE + rest[top - 1]
		var guess := mini(high / by[count], BASE - 1)
		while guess > 0 and guess * by[count - 1] > (high - guess * by[count]) * BASE + rest[top - 2]:
			guess -= 1
		var borrow := 0
		for i in range(1, count + 1):
			var left := rest[at + i - 1] - guess * by[i] + borrow
			borrow = floori(left / float(BASE)) if left < 0 else 0
			rest[at + i - 1] = left - borrow * BASE
		if top < rest.size():
			rest[top] += borrow
			borrow = -1 if rest[top] < 0 else 0
		while borrow < 0:
			guess -= 1
			var carry := 0
			for i in range(1, count + 1):
				var sum := rest[at + i - 1] + by[i] + carry
				carry = 1 if sum >= BASE else 0
				rest[at + i - 1] = sum - carry * BASE
			rest[top] += carry
			borrow = -1 if rest[top] < 0 else 0
		out[at] = guess
	rest[0] = a[0]
	rest = _trim(rest)
	return [_trim(out), _divide_small(rest, scale)[0] if scale > 1 else rest]


## Podíl zaokrouhlený dolů, potřebuje ho posun >>.
static func floor_divide(a: PackedInt32Array, b: PackedInt32Array) -> PackedInt32Array:
	var parts := divide(a, b)
	return add(parts[0], from_int(-1)) if parts[1][0] * b[0] < 0 else parts[0]


## Kolik skupin číslic bude mít mocnina; přibližně, u velkých čísel s chybou nejvýš o jednu.
static func power_size(a: PackedInt32Array, exponent: int) -> int:
	if a.size() == 1:
		return 1
	var digits := log(float(a[-1]) + (a[-2] / float(BASE) if a.size() > 2 else 0.0)) / log(10.0) + (a.size() - 2) * DIGITS
	return int(minf(digits * exponent / DIGITS, 1e9)) + 2


## Mocnina s nezáporným exponentem; prázdné pole, když by výsledek přerostl mez.
static func power(a: PackedInt32Array, exponent: int) -> PackedInt32Array:
	var out := from_int(1)
	while exponent > 0:
		if exponent & 1:
			out = mul(out, a)
		exponent >>= 1
		if out.size() > MAX_LIMBS or (exponent > 0 and a.size() > MAX_LIMBS):
			return PackedInt32Array()
		if exponent > 0:
			a = mul(a, a)
	return out

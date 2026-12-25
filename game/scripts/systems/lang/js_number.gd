extends RefCounted
## Přesný převod desetinných čísel na text a zpět podle pravidel JavaScriptu. Godot čte čísla s chybou v posledním
## bitu a vypisuje je zaokrouhlená, takže 0.1 + 0.2 by vyšlo jinak než v Node.

const LIMB := 1000000000
const FAST_MANTISSA := 9007199254740992   ## 2^53, do té meze je celé číslo přesné
const DIGITS := "0123456789abcdefghijklmnopqrstuvwxyz"

static var _powers := _small_powers()
static var _buffer := PackedByteArray([0, 0, 0, 0, 0, 0, 0, 0])


## Mocniny deseti, které jsou v dvojité přesnosti přesné.
static func _small_powers() -> PackedFloat64Array:
	var out := PackedFloat64Array([1.0])
	for i in 22:
		out.append(out[i] * 10.0)
	return out


## Text čísla tak, jak ho vypíše JavaScript.
static func to_text(value: float) -> String:
	if is_nan(value):
		return "NaN"
	if is_inf(value):
		return "Infinity" if value > 0 else "-Infinity"
	if absf(value) < 1e15 and value == floorf(value):
		return str(int(value))
	var decimal := shortest(absf(value))
	return ("-" if value < 0 else "") + _layout(decimal[0], decimal[1])


## Práce s převodem čísla na text a zpět v jednotkách charge(). Drahá jsou desetinná čísla, hlavně velmi malá a velmi velká.
static func effort(value: float) -> int:
	if not is_finite(value) or (absf(value) < 1e15 and value == floorf(value)):
		return 0
	return 24 + absi(_bits(value)[1] + 52) * 2


static func _layout(digits: String, point: int) -> String:
	var count := digits.length()
	if count <= point and point <= 21:
		return digits + "0".repeat(point - count)
	if point > 0 and point <= 21:
		return digits.left(point) + "." + digits.substr(point)
	if point > -6 and point <= 0:
		return "0." + "0".repeat(-point) + digits
	var exponent := point - 1
	var tail := "e" + ("+" if exponent >= 0 else "-") + str(absi(exponent))
	return digits[0] + ("." + digits.substr(1) if count > 1 else "") + tail


## Nejkratší zápis, který se přečte jako stejné číslo: [číslice, pozice desetinné tečky].
static func shortest(value: float) -> Array:
	var quick := _split(String.num_scientific(value))
	if quick[0].length() <= 15:
		return quick
	var bits := _bits(value)
	var mantissa: int = bits[0]
	var exponent: int = bits[1]
	var exact := exact_digits(mantissa, exponent)
	var low := _lower_middle(mantissa, exponent)
	var high := exact_digits(mantissa * 2 + 1, exponent - 1)
	var even := mantissa % 2 == 0
	for count in [15, 16]:
		var candidates := [round_digits(exact, count, true)]
		if mantissa == FAST_MANTISSA / 2:
			# Pod mocninou dvou je místa méně: nejbližší zápis nemusí vyhovět, ten o číslici výš ano.
			candidates.append(round_digits([exact[0].left(count) + "9", exact[1]], count))
		for candidate in candidates:
			var below := _compare(candidate, low)
			var above := _compare(candidate, high)
			if (below > 0 or (below == 0 and even)) and (above < 0 or (above == 0 and even)):
				return candidate
	return round_digits(exact, 17, true)


## Přečte desetinný zápis (číslice, nepovinná tečka a exponent) jako nejbližší číslo.
static func parse(text: String) -> float:
	var decimal := _split(text)
	var digits: String = decimal[0]
	var point: int = decimal[1]
	if digits == "0" or point < -330:
		return 0.0
	if point > 310:
		return INF
	if digits.length() <= 18:
		var number := int(digits)
		var shift := point - digits.length()
		if number <= FAST_MANTISSA and absi(shift) <= 22:
			return float(number) * _powers[shift] if shift >= 0 else float(number) / _powers[-shift]
	# Odhad je vedle nejvýš o pár posledních bitů, přesné porovnání ho dorovná.
	var guess := float(int(digits.left(18)))
	var rest := point - mini(digits.length(), 18)
	while rest != 0:
		var part := clampi(rest, -22, 22)
		guess = guess * _powers[part] if part > 0 else guess / _powers[-part]
		rest -= part
	if is_inf(guess):
		guess = _from_bits(FAST_MANTISSA - 1, 971)
	for attempt in 200:
		var bits := _bits(guess)
		var mantissa: int = bits[0]
		var exponent: int = bits[1]
		var above := _compare(decimal, exact_digits(mantissa * 2 + 1, exponent - 1))
		if above > 0 or (above == 0 and mantissa % 2 == 1):
			guess = _step(guess, 1)
			if is_inf(guess):
				return INF
			continue
		if mantissa == 0:
			break
		var below := _compare(decimal, _lower_middle(mantissa, exponent))
		if below < 0 or (below == 0 and mantissa % 2 == 1):
			guess = _step(guess, -1)
			continue
		break
	return guess


## Číslo zaokrouhlené na daný počet desetinných míst (toFixed). Polovina jde od nuly.
static func fixed(value: float, places: int) -> String:
	if not is_finite(value) or absf(value) >= 1e21:
		return to_text(value)
	var digits := "0"
	if value != 0.0:
		var bits := _bits(absf(value))
		var exact := exact_digits(bits[0], bits[1])
		var count: int = exact[1] + places
		if count >= 0:
			var rounded := round_digits(exact, count)
			digits = str(rounded[0]) + "0".repeat(maxi(int(rounded[1]) + places - str(rounded[0]).length(), 0)) \
				if rounded[0] != "0" else "0"
	if digits.length() <= places:
		digits = "0".repeat(places + 1 - digits.length()) + digits
	var whole := digits.left(digits.length() - places)
	# Záporné číslo si znaménko nechá i jako -0.00, stejně jako v JavaScriptu.
	return ("-" if value < 0 else "") + whole + ("." + digits.right(places) if places > 0 else "")


## Číslo na daný počet platných číslic (toPrecision).
static func precision(value: float, count: int) -> String:
	if not is_finite(value):
		return to_text(value)
	var sign_text := "-" if value < 0 else ""
	if value == 0.0:
		return "0" + ("." + "0".repeat(count - 1) if count > 1 else "")
	var bits := _bits(absf(value))
	var rounded := round_digits(exact_digits(bits[0], bits[1]), count)
	var digits: String = rounded[0]
	digits += "0".repeat(count - digits.length())
	var exponent: int = rounded[1] - 1
	if exponent < -6 or exponent >= count:
		return "%s%s%se%s%d" % [sign_text, digits[0], "." + digits.substr(1) if count > 1 else "",
			"+" if exponent >= 0 else "-", absi(exponent)]
	if exponent == count - 1:
		return sign_text + digits
	if exponent >= 0:
		return sign_text + digits.left(exponent + 1) + "." + digits.substr(exponent + 1)
	return sign_text + "0." + "0".repeat(-exponent - 1) + digits


## Číslo v jiné soustavě. Za tečkou je tolik číslic, kolik jich rozliší od sousedních čísel (postup podle V8).
static func in_base(value: float, base: int) -> String:
	var rest := absf(value)
	var whole := floorf(rest)
	var fraction := rest - whole
	var small := maxf(0.5 * (_step(rest, 1) - rest), _step(0.0, 1))
	var digits := []
	if fraction >= small:
		while true:
			fraction *= base
			small *= base
			var digit := int(fraction)
			digits.append(digit)
			fraction -= digit
			if (fraction > 0.5 or (fraction == 0.5 and digit & 1)) and fraction + small > 1.0:
				while not digits.is_empty() and digits[-1] + 1 >= base:
					digits.pop_back()
				if digits.is_empty():
					whole += 1.0
				else:
					digits[-1] += 1
				break
			if fraction < small:
				break
	var out := ""
	while whole >= 9007199254740992.0:
		whole /= base
		out = "0" + out
	whole = floorf(whole)
	while whole >= 1.0:
		out = DIGITS[int(fmod(whole, base))] + out
		whole = floorf(whole / base)
	var tail := "".join(digits.map(func(digit): return DIGITS[digit]))
	return ("-" if value < 0 else "") + ("0" if out.is_empty() else out) + ("." + tail if not tail.is_empty() else "")


## Zápis s exponentem (toExponential). places < 0 znamená tolik číslic, kolik je potřeba.
static func exponential(value: float, places: int) -> String:
	var decimal := ["0", 1]
	if value != 0.0:
		var bits := _bits(absf(value))
		decimal = shortest(absf(value)) if places < 0 else round_digits(exact_digits(bits[0], bits[1]), places + 1)
	var digits: String = decimal[0].rpad(places + 1, "0")
	var exponent: int = decimal[1] - 1
	return "%s%s%se%s%d" % ["-" if value < 0 else "", digits[0], "." + digits.substr(1) if digits.length() > 1 else "", "+" if exponent >= 0 else "-", absi(exponent)]


# ---------------------------------------------------------------- desítkový rozvoj

## Přesný desítkový rozvoj čísla mantissa * 2^exponent: [číslice, pozice desetinné tečky].
static func exact_digits(mantissa: int, exponent: int) -> Array:
	if mantissa == 0:
		return ["0", 1]
	var limbs := PackedInt64Array([mantissa % LIMB, mantissa / LIMB % LIMB, mantissa / LIMB / LIMB])
	# m * 2^-k je totéž co m * 5^k / 10^k, takže stačí násobit celým číslem a posunout tečku.
	var left := absi(exponent)
	var step := 29 if exponent > 0 else 12
	var factor := 536870912 if exponent > 0 else 244140625
	while left > 0:
		if left < step:
			factor = 1 << left if exponent > 0 else int(pow(5, left))
		var carry := 0
		for i in limbs.size():
			var product := limbs[i] * factor + carry
			limbs[i] = product % LIMB
			carry = product / LIMB
		if carry > 0:
			limbs.append(carry)
		left -= step
	var parts := PackedStringArray()
	for i in range(limbs.size() - 1, -1, -1):
		parts.append(str(limbs[i]).lpad(9, "0"))
	var digits := "".join(parts).lstrip("0")
	var point := digits.length() + mini(exponent, 0)
	return [digits.rstrip("0"), point]


## Přesná polovina jde nahoru, s half_even k sudé číslici (tak vypisuje čísla JavaScript).
static func round_digits(decimal: Array, count: int, half_even := false) -> Array:
	var digits: String = decimal[0]
	var point: int = decimal[1]
	if digits.length() <= count:
		return [digits, point]
	var up := digits.unicode_at(count) >= 53
	if half_even and count > 0 and digits.length() == count + 1 and digits[count] == "5":
		up = int(digits[count - 1]) % 2 == 1
	digits = digits.left(count)
	if up:
		var i := count - 1
		while i >= 0 and digits[i] == "9":
			i -= 1
		if i < 0:
			return ["1", point + 1]
		digits = digits.left(i) + str(int(digits[i]) + 1)
	digits = digits.rstrip("0")
	return ["0", 1] if digits.is_empty() else [digits, point]


static func _split(text: String) -> Array:
	var parts := text.to_lower().split("e")
	var number := parts[0].trim_prefix("-")
	var dot := number.find(".")
	var digits := number.replace(".", "")
	var point := dot if dot >= 0 else digits.length()
	if parts.size() > 1:
		point += clampi(int(parts[1].left(8)), -100000, 100000)
	var trimmed := digits.lstrip("0")
	point -= digits.length() - trimmed.length()
	trimmed = trimmed.rstrip("0")
	return ["0", 1] if trimmed.is_empty() else [trimmed, point]


static func _compare(a: Array, b: Array) -> int:
	if a[0] == "0" or b[0] == "0":
		return int(a[0] != "0") - int(b[0] != "0")
	if a[1] != b[1]:
		return signi(a[1] - b[1])
	return 0 if a[0] == b[0] else (-1 if a[0] < b[0] else 1)


static func _lower_middle(mantissa: int, exponent: int) -> Array:
	# U mocniny dvou je číslo pod ní dvakrát blíž než číslo nad ní.
	if mantissa == FAST_MANTISSA / 2 and exponent > -1074:
		return exact_digits(mantissa * 4 - 1, exponent - 2)
	return exact_digits(mantissa * 2 - 1, exponent - 1)


static func _bits(value: float) -> Array:
	_buffer.encode_double(0, value)
	var raw := _buffer.decode_s64(0)
	var exponent := (raw >> 52) & 0x7FF
	var mantissa := raw & 0xFFFFFFFFFFFFF
	return [mantissa, -1074] if exponent == 0 else [mantissa | (1 << 52), exponent - 1075]


static func _from_bits(mantissa: int, exponent: int) -> float:
	_buffer.encode_s64(0, (mantissa & 0xFFFFFFFFFFFFF) | ((exponent + 1075) << 52))
	return _buffer.decode_double(0)


static func _step(value: float, by: int) -> float:
	_buffer.encode_double(0, value)
	_buffer.encode_s64(0, _buffer.decode_s64(0) + by)
	return _buffer.decode_double(0)

extends RefCounted
## Převod čísel na text a zpět přesně jako SQLite 3.52 (util.c, printf.c). Godot vypisuje i čte desetinná čísla jinak,
## takže by součet 0.1 + 0.2 ve hře vypadal jinak než ve skutečném sqlite3.

const INT_MAX := 9223372036854775807
const INT_MIN := -9223372036854775807 - 1
const LOW := 0xFFFFFFFF
const DIGITS := "0123456789"
const SPACES := " \t\n\u000b\u000c\r"
const DIGIT_LIMIT := 922337203685477579      ## (INT_MAX - 9) / 10: víc číslic se do mantisy nevejde

## Nejvyšších 64 bitů mocnin deseti, vždy po dvou 32bitových polovinách: 10^0 až 10^26 a 10^-351 až 10^324 po 27.
const POWER_BASE := [
	0x80000000, 0x00000000, 0xa0000000, 0x00000000, 0xc8000000, 0x00000000, 0xfa000000, 0x00000000, 0x9c400000, 0x00000000,
	0xc3500000, 0x00000000, 0xf4240000, 0x00000000, 0x98968000, 0x00000000, 0xbebc2000, 0x00000000, 0xee6b2800, 0x00000000,
	0x9502f900, 0x00000000, 0xba43b740, 0x00000000, 0xe8d4a510, 0x00000000, 0x9184e72a, 0x00000000, 0xb5e620f4, 0x80000000,
	0xe35fa931, 0xa0000000, 0x8e1bc9bf, 0x04000000, 0xb1a2bc2e, 0xc5000000, 0xde0b6b3a, 0x76400000, 0x8ac72304, 0x89e80000,
	0xad78ebc5, 0xac620000, 0xd8d726b7, 0x177a8000, 0x87867832, 0x6eac9000, 0xa968163f, 0x0a57b400, 0xd3c21bce, 0xcceda100,
	0x84595161, 0x401484a0, 0xa56fa5b9, 0x9019a5c8]
const POWER_SCALE := [
	0x8049a4ac, 0x0c5811ae, 0xcf42894a, 0x5dce35ea, 0xa76c5823, 0x38ed2622, 0x873e4f75, 0xe2224e68, 0xda7f5bf5, 0x90966849,
	0xb080392c, 0xc4349ded, 0x8e938662, 0x882af53e, 0xe65829b3, 0x046b0afa, 0xba121a46, 0x50e4ddec, 0x964e858c, 0x91ba2655,
	0xf2d56790, 0xab41c2a3, 0xc428d05a, 0xa4751e4d, 0x9e74d1b7, 0x91e07e48, 0x80000000, 0x00000000, 0xcecb8f27, 0xf4200f3a,
	0xa70c3c40, 0xa64e6c52, 0x86f0ac99, 0xb4e8dafd, 0xda01ee64, 0x1a708dea, 0xb01ae745, 0xb101e9e4, 0x8e41ade9, 0xfbebc27d,
	0xe5d3ef28, 0x2a242e82, 0xb9a74a06, 0x37ce2ee1, 0x95f83d0a, 0x1fb69cd9, 0xf24a01a7, 0x3cf2dcd0, 0xc3b83581, 0x09e84f07,
	0x9e19db92, 0xb4e31ba9]

static var _bits := PackedByteArray([0, 0, 0, 0, 0, 0, 0, 0])


# ---------------------------------------------------------------- 64bitová čísla bez znaménka

static func _shift_right(value: int, bits: int) -> int:
	if bits <= 0:
		return value
	if value >= 0:
		return value >> bits
	return ((value & INT_MAX) >> bits) | (1 << (63 - bits))


## Horních 64 bitů součinu.
static func _multiply_high(a: int, b: int) -> int:
	var a1 := a & LOW
	var a2 := _shift_right(a, 32)
	var b1 := b & LOW
	var b2 := _shift_right(b, 32)
	var p1 := a1 * b2
	var p2 := a2 * b1
	var carry := (_shift_right(a1 * b1, 32) + (p1 & LOW) + (p2 & LOW)) >> 32
	return a2 * b2 + _shift_right(p1, 32) + _shift_right(p2, 32) + carry


static func _leading_zeros(value: int) -> int:
	if value < 0:
		return 0
	var count := 0
	while count < 64 and (value & (1 << (63 - count))) == 0:
		count += 1
	return count


static func _power_of_ten(p: int) -> int:
	if p >= 0 and p < 27:
		return (POWER_BASE[p * 2] << 32) | POWER_BASE[p * 2 + 1]
	var n := posmod(p, 27)
	@warning_ignore("integer_division")
	var g := (p - n) / 27 + 13
	var scale: int = (POWER_SCALE[g * 2] << 32) | POWER_SCALE[g * 2 + 1]
	if n == 0:
		return scale
	var x := _multiply_high((POWER_BASE[n * 2] << 32) | POWER_BASE[n * 2 + 1], scale)
	return x if x < 0 else (x << 1) | 1


static func _log2_of_ten(p: int) -> int:
	return floori(p * 108853 / 32768.0)


static func _log10_of_two(p: int) -> int:
	return floori(p * 78913 / 262144.0)


## d * 10^p jako desetinné číslo.
static func _scale(d: int, p: int) -> float:
	if p < -348:
		return 0.0
	if p > 347:
		return INF
	var zeros := _leading_zeros(d)
	var log := _log2_of_ten(p)
	var e := zeros - (log + 11)
	if e > 1074:
		if e >= 1130:
			return 0.0
		e = 1074
	var out := _shift_right(_multiply_high(d << zeros, _power_of_ten(p)), zeros - (e + log + 3))
	if out >= (1 << 55) - 2:
		out >>= 1
		e -= 1
	if e <= -972:
		return INF
	out = (out + 2) >> 2
	if (out & (1 << 52)) != 0:
		out = (out & ~(1 << 52)) | ((1075 - e) << 52)
	_bits.encode_s64(0, out)
	return _bits.decode_double(0)


# ---------------------------------------------------------------- desetinné číslo na text

## Číslice kladného i záporného čísla: {"digits", "point"} (kolik číslic je před desetinnou tečkou).
## digits_wanted > 0 je počet platných číslic, jinak -digits_wanted míst za tečkou; limit je nejvyšší počet číslic.
static func _decode(value: float, digits_wanted: int, limit: int) -> Dictionary:
	if value == 0.0:
		return {"digits": "0", "point": 1}
	value = absf(value)
	_bits.encode_double(0, value)
	var mantissa := _bits.decode_s64(0)
	var e := (mantissa >> 52) & 0x7ff
	mantissa &= 0xfffffffffffff
	if e == 0:
		var zeros := _leading_zeros(mantissa)
		mantissa <<= zeros
		e = -1074 - zeros
	else:
		mantissa = (mantissa << 11) | INT_MIN
		e -= 1086
	var n := 18 if digits_wanted <= 0 or digits_wanted >= 18 else digits_wanted + 1
	var p := n - 1 - _log10_of_two(e + 63)
	var h := _multiply_high(mantissa, _power_of_ten(p))
	if n == 18:
		h = _shift_right(h, -(e + _log2_of_ten(p) + 2))
		h = (h + ((h << 1) & 2)) >> 1
	else:
		h = _shift_right(h, -(e + _log2_of_ten(p) + 1))
	var digits := str(h)
	var count := digits.length()
	var point := count - p
	var round_at := digits_wanted
	if round_at <= 0:
		round_at = point - round_at
		if round_at == 0 and digits[0] >= "5":
			round_at = 1
			digits = "0" + digits
			count += 1
			point += 1
	if round_at > 0 and (round_at < count or count > limit):
		round_at = mini(round_at, limit)
		if round_at == 17:
			round_at = _shorten(digits, count, point, -p, value)
		var keep := digits.left(round_at)
		if round_at < count and digits[round_at] >= "5":
			keep = str(int(keep) + 1).lpad(round_at, "0")
			if keep.length() > round_at:
				point += 1
		digits = keep
	digits = digits.rstrip("0")
	return {"digits": digits if not digits.is_empty() else "0", "point": point}


## Vyjde-li stejné číslo i z méně číslic, vypíše se krátce: 49.47 místo 49.469999999999999.
static func _shorten(digits: String, count: int, point: int, exponent: int, value: float) -> int:
	if digits.substr(14, 2) == "99":
		var kept := digits.left(14).rstrip("9")
		if _scale(int(kept) + 1 if not kept.is_empty() else 1, exponent + count - kept.length()) == value:
			return kept.length() + 1
	elif point >= count or digits.substr(13, 3) == "000":
		var kept := digits.left(14).rstrip("0")
		if _scale(int(kept), exponent + count - kept.length()) == value:
			return kept.length() + 1
	return 17


## Desetinné číslo tak, jak ho vypíše sqlite3: vždy s tečkou, nejvýš 17 platných číslic.
static func float_text(value: float) -> String:
	if value == 0.0:
		return "0.0"
	if absf(value) < 1e15 and value == floorf(value):
		return str(int(value)) + ".0"
	return format(value, "g", 17, true, true)


## Formáty f, e a g z printf. exact je příznak "!" (víc číslic a vždy ".0"), strip odstraní nuly na konci.
static func format(value: float, kind: String, precision: int, exact := false, strip := false) -> String:
	if is_nan(value):
		return "NaN"
	if is_inf(value):
		return "Inf" if value > 0 else "-Inf"
	if kind == "g":
		precision = maxi(precision, 1)
	var wanted := -precision if kind == "f" else (precision if kind == "g" else precision + 1)
	var decoded := _decode(value, wanted, 20 if exact else 16)
	var digits: String = decoded.digits
	var point: int = decoded.point
	var exponent := point - 1
	var scientific := kind == "e"
	if kind == "g":
		precision -= 1
		strip = true
		if exponent < -4 or exponent > precision:
			scientific = true
		else:
			precision -= exponent
	if scientific:
		point = 1
	var whole := "0" if point <= 0 else digits.left(point).rpad(point, "0")
	var fraction := "0".repeat(maxi(-point, 0)) + digits.substr(maxi(point, 0))
	fraction = fraction.left(precision).rpad(precision, "0")
	if strip:
		fraction = fraction.rstrip("0")
	var out := whole
	if not fraction.is_empty():
		out += "." + fraction
	elif exact:
		out += ".0"
	if scientific:
		out += "e%s%02d" % ["-" if exponent < 0 else "+", absi(exponent)]
	return ("-" if value < 0.0 else "") + out


# ---------------------------------------------------------------- text na číslo

## Přeskočí číslice nebo mezery od místa at. Dlouhý text projde Godot, znak po znaku by to trvalo milisekundy.
static func _skip(text: String, at: int, chars: String) -> int:
	if text.length() - at > 40:
		return text.length() - text.substr(at).lstrip(chars).length()
	while at < text.length() and text[at] in chars:
		at += 1
	return at


## Začátek textu jako číslo. "form": 1 celé číslo, 2 a víc desetinné, -1 a 0 za číslem je něco navíc nebo číslo chybí
## (stejné návratové hodnoty jako sqlite3AtoF).
static func parse_float(text: String) -> Dictionary:
	var end := text.length()
	var at := _skip(text, 0, SPACES)
	var negative := false
	if at < end and text[at] in ["-", "+"]:
		negative = text[at] == "-"
		at += 1
	var mantissa := 0
	var exponent := 0
	var digits := 0
	var form := 1
	if at < end and text[at] == "0":
		at = _skip(text, at, "0")
		digits = 1
	while at < end and _digit(text, at) >= 0:
		if mantissa >= DIGIT_LIMIT:
			var from := at
			at = _skip(text, at, DIGITS)
			exponent += at - from
			break
		mantissa = mantissa * 10 + _digit(text, at)
		digits += 1
		at += 1
	if at < end and text[at] == ".":
		at += 1
		form += 1
		if mantissa == 0 and at < end and text[at] == "0":
			var from := at
			at = _skip(text, at, "0")
			exponent -= at - from
			digits += 1
		while at < end and _digit(text, at) >= 0:
			if mantissa >= DIGIT_LIMIT:
				at = _skip(text, at, DIGITS)
				break
			mantissa = mantissa * 10 + _digit(text, at)
			exponent -= 1
			digits += 1
			at += 1
	if at < end and text[at] in ["e", "E"]:
		at += 1
		form += 1
		var sign_of_exponent := 1
		if at < end and text[at] in ["-", "+"]:
			sign_of_exponent = -1 if text[at] == "-" else 1
			at += 1
		if at < end and _digit(text, at) >= 0:
			var from := at
			at = _skip(text, at, DIGITS)
			var power := text.substr(from, at - from).lstrip("0")
			var e := int(power) if power.length() < 6 else 10000
			exponent += sign_of_exponent * e
		else:
			form = -1
	at = _skip(text, at, SPACES)
	var value := 0.0 if mantissa == 0 else _scale(mantissa, exponent)
	if at < end or digits == 0:
		form = -1 if form >= 2 and digits > 0 else 0
	return {"value": -value if negative else value, "form": form}


static func _digit(text: String, at: int) -> int:
	var c := text.unicode_at(at)
	return c - 48 if c >= 48 and c <= 57 else -1


## Začátek textu jako celé číslo. "state": 0 celý text je číslo, 1 za ním něco je, 2 nevejde se do 64 bitů, -1 žádné číslo.
static func parse_int(text: String) -> Dictionary:
	var end := text.length()
	var at := _skip(text, 0, SPACES)
	var negative := false
	if at < end and text[at] in ["-", "+"]:
		negative = text[at] == "-"
		at += 1
	var first := at
	at = _skip(text, at, DIGITS)
	if at == first:
		return {"value": 0, "state": -1}
	var digits := text.substr(first, at - first).lstrip("0")
	var state := int(_skip(text, at, SPACES) < end)
	if digits.length() > 19 or (digits.length() == 19 and digits > ("9223372036854775808" if negative else "9223372036854775807")):
		return {"value": INT_MIN if negative else INT_MAX, "state": 2}
	if digits == "9223372036854775808":
		return {"value": INT_MIN, "state": state}
	var value := int(digits) if not digits.is_empty() else 0
	return {"value": -value if negative else value, "state": state}

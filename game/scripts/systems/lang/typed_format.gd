extends RefCounted
## Výpis čísel podle pravidel C# (kultura Invariant) a Javy (Locale.ROOT). Číslo se rozloží na číslice a pozici
## desetinné tečky: 12.5 je ["125", 2].

const Num = preload("res://scripts/systems/lang/js_number.gd")
const Decimal = preload("res://scripts/systems/lang/typed_decimal.gd")
const BITS := {"int": 32, "uint": 32, "short": 16, "ushort": 16, "byte": 8, "sbyte": 8, "char": 16}


static func is_negative(v: Variant) -> bool:
	if v is int:
		return v < 0
	if v is Decimal.Big:
		return v.neg
	v = _as_float(v)
	return v < 0.0 or v == 0.0 and 1.0 / v < 0.0


## Nejkratší číslice, ze kterých se přečte stejné číslo.
static func shortest(v: Variant) -> Array:
	if v is Vector3:
		return _shortest_float(absf(v.x))
	return Num.shortest(absf(v)) if v != 0.0 else ["0", 1]


static func _shortest_float(x: float) -> Array:
	if x == 0.0:
		return ["0", 1]
	for count in range(6 if x > 1e-37 else 1, 10):
		var text := Num.precision(x, count)
		if Vector3(Num.parse(text), 0, 0).x == x:
			return Num._split(text)
	return Num._split(Num.precision(x, 9))


## Přesný desítkový rozvoj hodnoty.
static func exact(v: Variant) -> Array:
	if v is Vector3:
		v = float(v.x)
	if v is int:
		return ["0", 1] if v == 0 else Num._split(str(v) if v != -9223372036854775807 - 1 else "9223372036854775808")
	if v is Decimal.Big:
		return Num._split(Decimal.big_text(Decimal.big(v.m, v.scale, false, 0)))
	if v == 0.0:
		return ["0", 1]
	var bits := Num._bits(absf(v))
	return Num.exact_digits(bits[0], bits[1])


## Zaokrouhlí na places desetinných míst (polovina od nuly) a vrátí celou a desetinnou část.
static func split_at(number: Array, places: int) -> Array:
	var digits: String = number[0]
	var point: int = number[1]
	if digits == "0":
		return ["0", "0".repeat(places)]
	var count := point + places
	if count < 0:
		return ["0", "0".repeat(places)]
	if digits.length() > count:
		var rounded := Num.round_digits([digits, point], count) if count > 0 else (["1", point + 1] if digits[0] >= "5" else ["0", 1])
		digits = rounded[0]
		point = rounded[1]
		if digits == "0":
			return ["0", "0".repeat(places)]
	if point <= 0:
		digits = "0".repeat(1 - point) + digits
		point = 1
	digits = digits.rpad(point + places, "0")
	return [digits.left(point), digits.substr(point, places)]


static func grouped(whole: String, separator := ",") -> String:
	var out := ""
	while whole.length() > 3:
		out = separator + whole.right(3) + out
		whole = whole.left(-3)
	return whole + out


static func _strange(v: float) -> String:
	return "NaN" if is_nan(v) else ("Infinity" if v > 0 else "-Infinity")


static func _as_float(v: Variant) -> float:
	return float(v.x) if v is Vector3 else float(v)


# ---------------------------------------------------------------- výpis beze změny

static func java_text(v: Variant) -> String:
	var x := _as_float(v)
	if not is_finite(x):
		return _strange(x)
	var start := "-" if is_negative(x) else ""
	x = absf(x)
	if x == 0.0:
		return start + "0.0"
	if x >= 1e-3 and x < 1e7:
		if x == floorf(x):
			return start + str(int(x)) + ".0"
		var parts := shortest(v)
		var digits: String = parts[0]
		var point: int = parts[1]
		if point <= 0:
			return start + "0." + "0".repeat(-point) + digits
		return start + digits.left(point) + "." + digits.substr(point)
	var parts := shortest(v)
	if parts[0].length() == 1 and x < 1e-37:            # Java píše aspoň dvě číslice: 4.9E-324
		parts = Num.round_digits(exact(v), 2, true)
	return start + parts[0][0] + "." + (parts[0].substr(1) if parts[0].length() > 1 else "0") + "E" + str(parts[1] - 1)


static func sharp_text(v: Variant) -> String:
	var x := _as_float(v)
	if not is_finite(x):
		return _strange(x)
	var start := "-" if is_negative(x) else ""
	if x == 0.0:
		return start + "0"
	if absf(x) < 1e7 and x == floorf(x):
		return str(int(x))
	var parts := shortest(v)
	return start + general(parts, 9 if v is Vector3 else 17)


## Zápis G: obyčejný, a mimo rozsah s exponentem.
static func general(parts: Array, most: int, letter := "E") -> String:
	var digits: String = parts[0]
	var point: int = parts[1]
	if digits == "0":
		return "0"
	if point > most or point < -3:
		var exponent := point - 1
		return digits[0] + ("." + digits.substr(1) if digits.length() > 1 else "") + letter + ("-" if exponent < 0 else "+") + str(absi(exponent)).lpad(2, "0")
	if point <= 0:
		return "0." + "0".repeat(-point) + digits
	if digits.length() <= point:
		return digits + "0".repeat(point - digits.length())
	return digits.left(point) + "." + digits.substr(point)


# ---------------------------------------------------------------- formáty C#

## Číslo podle formátu C# ("F2", "N0", "0.00"). type je jméno číselného typu. null = neplatný formát.
static func sharp_number(v: Variant, spec: String, type: String) -> Variant:
	if spec == "":
		spec = "G"
	if v is Vector2i:
		return String.chr(v.x)
	if (v is float or v is Vector3) and not is_finite(_as_float(v)):
		return _strange(_as_float(v))
	var letter := spec[0].to_upper()
	var rest := spec.substr(1)
	if not (letter >= "A" and letter <= "Z" and rest.length() <= 3 and (rest == "" or rest.is_valid_int() and not rest[0] in "+-")):
		return sharp_custom(v, spec)
	var places := rest.to_int() if rest != "" else -1
	var negative := is_negative(v)
	var start := "-" if negative else ""
	match letter:
		"D":
			if not v is int:
				return null
			return start + exact(v)[0].rpad(exact(v)[1], "0").lpad(places, "0")
		"X", "B":
			if not v is int:
				return null
			var n: int = v
			if n < 0 and BITS.has(type):
				n &= (1 << BITS[type]) - 1
			var out := based(n, 16 if letter == "X" else 2)
			return (out.to_upper() if spec[0] == "X" else out).lpad(places, "0")
		"F":
			return start + _joined(_places(v, 0, places))
		"N":
			var parts := _places(v, 0, places)
			return _signed(start, _joined([grouped(parts[0]), parts[1]]))
		"C":
			var parts := _places(v, 0, places)
			var out := "¤" + _joined([grouped(parts[0]), parts[1]])
			return "(" + out + ")" if negative else out
		"P":
			var parts := _places(v, 2, places)
			return _signed(start, _joined([grouped(parts[0]), parts[1]])) + " %"
		"E":
			places = 6 if places < 0 else places
			return start + _scientific(_half_even(exact(v), places + 1, v), places, spec[0], 3)
		"G", "R":
			if places <= 0 or letter == "R":
				if v is int:
					return str(v)
				return Decimal.big_text(v) if v is Decimal.Big else sharp_text(v)
			var number := Num.round_digits(_half_even(exact(v), places, v), places)
			return start + general(number, places, "E" if spec[0] == "G" else "e")
	return null


static func _places(v: Variant, shift: int, places: int) -> Array:
	var number := exact(v)
	places = 2 if places < 0 else places
	if number[0] != "0":
		number[1] += shift
	return split_at(_half_even(number, number[1] + places, v), places)


## .NET zaokrouhlí double a float, které leží přesně v půlce, k sudé číslici: 2.5 na 2, 23.25 na 23.2.
static func _half_even(number: Array, count: int, v: Variant) -> Array:
	var digits: String = number[0]
	if not (v is float or v is Vector3) or count < 0 or digits.length() != count + 1 or digits[-1] != "5" or count > 0 and digits[-2] in "13579":
		return number
	digits = digits.left(-1).rstrip("0")
	return [digits, number[1]] if digits != "" else ["0", 1]


static func _signed(start: String, text: String) -> String:
	return start + text


static func _joined(parts: Array) -> String:
	return parts[0] + ("." + parts[1] if parts[1] != "" else "")


static func _scientific(number: Array, places: int, letter: String, least: int) -> String:
	if number[0] == "0":
		return "0" + ("." + "0".repeat(places) if places > 0 else "") + letter + "+" + "0".repeat(least)
	var rounded := Num.round_digits(number, places + 1)
	var digits: String = rounded[0].rpad(places + 1, "0")
	var exponent: int = rounded[1] - 1
	return digits[0] + ("." + digits.substr(1) if places > 0 else "") + letter + ("-" if exponent < 0 else "+") + str(absi(exponent)).lpad(least, "0")


## Celé číslo v jiné soustavě, záporné jako 64 bitů.
static func based(n: int, base: int) -> String:
	if n == 0:
		return "0"
	var bits: int = {2: 1, 8: 3, 16: 4}.get(base, 0)
	var out := ""
	if bits > 0:
		var left := 64
		while n != 0 and left > 0:
			out = Num.DIGITS[n & (base - 1)] + out
			n = (n >> bits) & (9223372036854775807 >> (bits - 1))
			left -= bits
		return out
	var minus := n < 0
	while n != 0:
		out = Num.DIGITS[absi(n % base)] + out
		n = n / base
	return "-" + out if minus else out


## Vlastní formát C#: 0 a # jsou číslice, čárka tisíce, % sto krát víc, text v apostrofech.
static func sharp_custom(v: Variant, spec: String) -> String:
	var sections := _sections(spec)
	var negative := is_negative(v)
	var number := exact(v)
	if v is float or v is Vector3:
		number = Num.round_digits(number, 7 if v is Vector3 else 15)
	var use := sections[0]
	if number[0] == "0" and sections.size() > 2:
		use = sections[2]
	elif negative and sections.size() > 1 and sections[1] != "":
		use = sections[1]
		negative = false
	var least := 0                  # povinné číslice před tečkou
	var most := 0                   # místa za tečkou
	var fixed := 0
	var before := 0                 # všechny číslice před tečkou
	var dot := false
	var thousands := false
	var commas := 0
	var shift := 0
	var i := 0
	while i < use.length():
		var c := use[i]
		if c == "\\":
			i += 1
		elif c in "'\"":
			i = use.find(c, i + 1)
			if i < 0:
				break
		elif c in "0#":
			if dot:
				most += 1
				if c == "0":
					fixed = most
			else:
				thousands = thousands or commas > 0
				commas = 0
				before += 1
				if c == "0" or least > 0:
					least += 1
		elif c == ".":
			dot = true
			shift -= 3 * commas
			commas = 0
		elif c == "," and before > 0 and not dot:
			commas += 1
		elif c == "%":
			shift += 2
		elif c == "‰":
			shift += 3
		i += 1
	shift -= 3 * commas
	if number[0] != "0":
		number = [number[0], number[1] + shift]
	var parts := split_at(number, most)
	var whole: String = parts[0].lstrip("0").lpad(least, "0")
	var tail: String = parts[1]
	while tail.length() > fixed and tail.ends_with("0"):
		tail = tail.left(-1)
	if whole.lstrip("0") == "" and tail.lstrip("0") == "":
		negative = false
	if thousands:
		whole = grouped(whole)
	return _fill(use, whole, tail, before, thousands, negative)


static func _sections(spec: String) -> PackedStringArray:
	var out := PackedStringArray([""])
	var quote := ""
	for c in spec:
		if quote == "" and c == ";":
			out.append("")
			continue
		if c in "'\"":
			quote = "" if quote == c else (c if quote == "" else quote)
		out[-1] += c
	return out


## Rozdělí číslice na místa ve formátu, text mezi nimi zůstane.
static func _fill(use: String, whole: String, tail: String, before: int, thousands: bool, negative: bool) -> String:
	var out := "-" if negative else ""
	var seen := 0
	var placed := 0
	var digits := whole
	var dot := false
	var at := 0
	var i := 0
	var plain := whole.replace(",", "").length() if thousands else whole.length()
	while i < use.length():
		var c := use[i]
		if c == "\\":
			i += 1
			out += use[i] if i < use.length() else ""
		elif c in "'\"":
			var end := use.find(c, i + 1)
			if end < 0:
				end = use.length()
			out += use.substr(i + 1, end - i - 1)
			i = end
		elif c in "0#" and not dot:
			seen += 1
			var want := plain - (before - seen)      # kolik číslic má být po tomhle místě vypsaných
			while placed < want and digits != "":
				if digits[0] == ",":
					out += ","
				else:
					out += digits[0]
					placed += 1
				digits = digits.substr(1)
		elif c in "0#":
			if at < tail.length():
				out += tail[at]
			at += 1
		elif c == ".":
			dot = true
			if tail != "":
				out += "."
		elif c != "," or dot:
			out += c
		i += 1
	return out


# ---------------------------------------------------------------- formáty Javy

## %f, %e a %g pro double (podle nejkratšího zápisu) a BigDecimal.
static func java_fixed(v: Variant, places: int) -> Array:
	return split_at(exact(v) if v is Decimal.Big or v is int else shortest(v), places)


static func java_scientific(v: Variant, places: int) -> String:
	return _scientific(exact(v) if v is Decimal.Big else shortest(v), places, "e", 2)


static func java_general(v: Variant, places: int) -> String:
	places = maxi(places, 1)
	var number := exact(v) if v is Decimal.Big else shortest(v)
	if number[0] == "0":
		return _joined(["0", "0".repeat(places - 1)])
	var rounded := Num.round_digits(number, places)
	if rounded[1] < -3 or rounded[1] > places:
		return _scientific(number, places - 1, "e", 2)
	return _joined(split_at(rounded, places - rounded[1]))

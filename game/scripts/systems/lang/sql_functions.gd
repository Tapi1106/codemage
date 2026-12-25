extends RefCounted
## Funkce SQL: seznam se jmény a počty argumentů, výpočet a průběžné agregace.

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Numbers = preload("res://scripts/systems/lang/sql_numbers.gd")
const Errors = preload("res://scripts/systems/lang/sql_errors.gd")

const ANY := 100
## Jméno: [nejméně, nejvýš argumentů].
const SCALAR := {
	"ABS": [1, 1], "ROUND": [1, 2], "LENGTH": [1, 1], "UPPER": [1, 1], "LOWER": [1, 1], "SUBSTR": [2, 3], "SUBSTRING": [2, 3],
	"TRIM": [1, 2], "LTRIM": [1, 2], "RTRIM": [1, 2], "REPLACE": [3, 3], "INSTR": [2, 2], "COALESCE": [2, ANY], "IFNULL": [2, 2],
	"NULLIF": [2, 2], "IIF": [2, ANY], "IF": [2, ANY], "TYPEOF": [1, 1], "SIGN": [1, 1], "PRINTF": [1, ANY], "FORMAT": [1, ANY],
	"CHAR": [1, ANY], "UNICODE": [1, 1], "HEX": [1, 1], "QUOTE": [1, 1], "CONCAT": [1, ANY], "CONCAT_WS": [2, ANY],
	"MOD": [2, 2], "POWER": [2, 2], "POW": [2, 2], "SQRT": [1, 1], "CEIL": [1, 1], "CEILING": [1, 1], "FLOOR": [1, 1],
	"TRUNC": [1, 1], "EXP": [1, 1], "LN": [1, 1], "LOG": [1, 2], "LOG10": [1, 1], "LOG2": [1, 1], "PI": [0, 0], "RANDOM_BETWEEN": [2, 2],
	"SIN": [1, 1], "COS": [1, 1], "TAN": [1, 1], "ASIN": [1, 1], "ACOS": [1, 1], "ATAN": [1, 1], "ATAN2": [2, 2],
	"DEGREES": [1, 1], "RADIANS": [1, 1], "CHANGES": [0, 0], "LAST_INSERT_ROWID": [0, 0],
}
## MIN a MAX s jedním argumentem jsou agregace, s více argumenty obyčejné funkce.
const AGGREGATE := {"COUNT": [0, 1], "SUM": [1, 1], "TOTAL": [1, 1], "AVG": [1, 1], "MIN": [1, ANY], "MAX": [1, ANY],
	"GROUP_CONCAT": [1, 2], "STRING_AGG": [2, 2]}
const WINDOW := {"ROW_NUMBER": [0, 0], "RANK": [0, 0], "DENSE_RANK": [0, 0], "PERCENT_RANK": [0, 0], "CUME_DIST": [0, 0],
	"NTILE": [1, 1], "LAG": [1, 3], "LEAD": [1, 3], "FIRST_VALUE": [1, 1], "LAST_VALUE": [1, 1], "NTH_VALUE": [2, 2]}
const DATES := ["DATE", "TIME", "DATETIME", "JULIANDAY", "UNIXEPOCH", "STRFTIME", "TIMEDIFF", "NOW", "CURDATE", "GETDATE",
	"CURRENT_DATE", "CURRENT_TIME", "CURRENT_TIMESTAMP"]
## Funkce jiných databází: čím je v SQLite nahradit.
const FOREIGN := {"LEN": "LENGTH", "CHARINDEX": "INSTR", "ISNULL": "IFNULL", "NVL": "IFNULL", "MID": "SUBSTR", "LEFT": "SUBSTR",
	"RIGHT": "SUBSTR", "GREATEST": "MAX", "LEAST": "MIN", "UCASE": "UPPER", "LCASE": "LOWER", "TO_CHAR": "CAST", "CONVERT": "CAST",
	"RAND": "RANDOM_BETWEEN", "RANDOM": "RANDOM_BETWEEN", "AVERAGE": "AVG", "STDEV": "AVG", "MEAN": "AVG"}

## Hodnoty z databáze: funkce -> vlastnost sql_database.gd.
const STATE := {"CHANGES": "changes", "LAST_INSERT_ROWID": "last_rowid"}

static var _table := {}


## Funkce (rt, argumenty, porovnávání textu) -> hodnota.
static func find(name: String) -> Callable:
	if _table.is_empty():
		_table = {"ABS": _abs, "ROUND": _round, "LENGTH": _length, "UPPER": _upper, "LOWER": _lower, "SUBSTR": _substr,
			"SUBSTRING": _substr, "TRIM": _trim.bind(true, true), "LTRIM": _trim.bind(true, false), "RTRIM": _trim.bind(false, true),
			"REPLACE": _replace, "INSTR": _instr, "NULLIF": _nullif, "TYPEOF": _typeof, "SIGN": _sign, "PRINTF": _printf,
			"FORMAT": _printf, "CHAR": _char, "UNICODE": _unicode, "HEX": _hex, "QUOTE": _quote, "CONCAT": _concat,
			"CONCAT_WS": _concat_ws, "MOD": _math2.bind("mod"), "POWER": _math2.bind("pow"), "POW": _math2.bind("pow"),
			"SQRT": _math.bind("sqrt"), "CEIL": _whole.bind("ceil"), "CEILING": _whole.bind("ceil"), "FLOOR": _whole.bind("floor"),
			"TRUNC": _whole.bind("trunc"), "EXP": _math.bind("exp"), "LN": _math.bind("ln"), "LOG10": _math.bind("log10"),
			"LOG2": _math.bind("log2"), "LOG": _log_any, "SIN": _angle.bind("sin"), "COS": _angle.bind("cos"), "TAN": _angle.bind("tan"),
			"ASIN": _angle.bind("asin"), "ACOS": _angle.bind("acos"), "ATAN": _angle.bind("atan"), "DEGREES": _angle.bind("degrees"),
			"RADIANS": _angle.bind("radians"), "ATAN2": _math2.bind("atan2"), "PI": _pi, "RANDOM_BETWEEN": _random, "MIN": _extreme.bind(-1), "MAX": _extreme.bind(1)}
	return _table.get(name, Callable())


## [nejméně, nejvýš argumentů] funkce, kterou parser zná.
static func limits(name: String) -> Array:
	return AGGREGATE.get(name, WINDOW.get(name, SCALAR.get(name, [0, ANY])))


static func all_names() -> Array:
	return SCALAR.keys() + AGGREGATE.keys() + WINDOW.keys()


# ---------------------------------------------------------------- čísla

## Číslo z hodnoty, null když text číslem není.
static func _numeric(value: Variant) -> Variant:
	value = Values.numeric_if_possible(value)
	return null if value is String else value


static func _abs(rt: Runtime, a: Array, _coll: String) -> Variant:
	if a[0] is int:
		if a[0] == Numbers.INT_MIN:
			rt.throw_error("integer overflow", "Výsledek ABS se nevejde do celého čísla.", "The result of ABS does not fit an integer.")
			return null
		return absi(a[0])
	return null if a[0] == null else absf(Values.to_real(a[0]))


static func _round(_rt: Runtime, a: Array, _coll: String) -> Variant:
	if a[0] == null or (a.size() == 2 and a[1] == null):
		return null
	var places := clampi(Values.to_int(a[1]), 0, 30) if a.size() == 2 else 0
	var value := Values.to_real(a[0])
	if absf(value) > 4503599627370496.0:
		return value
	if places == 0:
		return float(int(value + (-0.5 if value < 0 else 0.5)))
	return Numbers.parse_float(Numbers.format(value, "f", places, true, true)).value


static func _sign(_rt: Runtime, a: Array, _coll: String) -> Variant:
	var value: Variant = _numeric(a[0])
	return null if value == null else (-1 if value < 0 else int(value > 0))


static func _finite(value: float) -> Variant:
	return null if is_nan(value) else value


static func _math(_rt: Runtime, a: Array, _coll: String, kind: String) -> Variant:
	var x: Variant = _numeric(a[0])
	if x == null:
		return null
	match kind:
		"sqrt": return _finite(sqrt(x)) if x >= 0 else null
		"exp": return exp(x)
	if x <= 0:
		return null
	match kind:
		"ln": return log(x)
		"log10": return _log(x, 10.0)
	return _log(x, 2.0)


## Podíl logaritmů není u mocnin základu přesný, log10(1000) by vyšel 2.9999999999999996.
static func _log(x: float, base: float) -> float:
	var out := log(x) / log(base)
	return roundf(out) if pow(base, roundf(out)) == x else out


static func _math2(_rt: Runtime, a: Array, _coll: String, kind: String) -> Variant:
	var x: Variant = _numeric(a[0])
	var y: Variant = _numeric(a[1])
	if x == null or y == null:
		return null
	match kind:
		"mod": return _finite(fmod(x, y))
		"atan2": return atan2(x, y)
	return _finite(pow(x, y))


## LOG(x) je desítkový logaritmus, LOG(základ, x) s daným základem.
static func _log_any(rt: Runtime, a: Array, coll: String) -> Variant:
	if a.size() == 1:
		return _math(rt, a, coll, "log10")
	var base: Variant = _numeric(a[0])
	var x: Variant = _numeric(a[1])
	if base == null or x == null or base <= 1 or x <= 0:
		return null
	return log(x) / log(base)


static func _angle(_rt: Runtime, a: Array, _coll: String, kind: String) -> Variant:
	var x: Variant = _numeric(a[0])
	if x == null:
		return null
	match kind:
		"sin": return _finite(sin(x))
		"cos": return _finite(cos(x))
		"tan": return _finite(tan(x))
		"asin": return asin(x) if absf(x) <= 1.0 else null
		"acos": return acos(x) if absf(x) <= 1.0 else null
		"atan": return atan(x)
		"degrees": return x * (180.0 / PI)
	return x * (PI / 180.0)


static func _whole(_rt: Runtime, a: Array, _coll: String, kind: String) -> Variant:
	var x: Variant = _numeric(a[0])
	if not x is float:
		return x
	match kind:
		"ceil": return ceilf(x)
		"floor": return floorf(x)
	return ceilf(x) if x < 0 else floorf(x)


static func _pi(_rt: Runtime, _a: Array, _coll: String) -> Variant:
	return PI


static func _random(rt: Runtime, a: Array, _coll: String) -> Variant:
	if a[0] == null or a[1] == null:
		return null
	return rt.api_call("rand", null, [Values.to_int(a[0]), Values.to_int(a[1])])


static func _extreme(_rt: Runtime, a: Array, coll: String, side: int) -> Variant:
	var best: Variant = a[0]
	for value in a:
		if value == null:
			return null
		# Ze stejných čísel (3 a 3.0) nechá SQLite u MIN poslední, u MAX první.
		var order := Values.compare(value, best, coll)
		if order == side or (order == 0 and side < 0):
			best = value
	return best


# ---------------------------------------------------------------- text

static func _length(_rt: Runtime, a: Array, _coll: String) -> Variant:
	return null if a[0] == null else Values.to_text(a[0]).length()


static func _upper(_rt: Runtime, a: Array, _coll: String) -> Variant:
	return null if a[0] == null else Values.upper_ascii(Values.to_text(a[0]))


static func _lower(_rt: Runtime, a: Array, _coll: String) -> Variant:
	return null if a[0] == null else Values.lower_ascii(Values.to_text(a[0]))


## Počítá se od 1, záporný začátek od konce, záporná délka bere znaky před začátkem.
static func _substr(_rt: Runtime, a: Array, _coll: String) -> Variant:
	if a.has(null):
		return null
	var text := Values.to_text(a[0])
	var limit := Values.MAX_TEXT * 2
	var from := clampi(Values.to_int(a[1]), -limit, limit)
	var count := clampi(Values.to_int(a[2]), -limit, limit) if a.size() == 3 else limit
	var backwards := count < 0
	count = absi(count)
	if from < 0:
		from += text.length()
		if from < 0:
			count = maxi(count + from, 0)
			from = 0
	elif from > 0:
		from -= 1
	elif count > 0:
		count -= 1
	if backwards:
		from -= count
		if from < 0:
			count += from
			from = 0
	return text.substr(from, count) if count > 0 and from < text.length() else ""


static func _trim(rt: Runtime, a: Array, _coll: String, left: bool, right: bool) -> Variant:
	if a.has(null):
		return null
	var text := Values.to_text(a[0])
	var chars := Values.to_text(a[1]) if a.size() == 2 else " "
	if not Errors.charge_search(rt, text, chars):
		return null
	if left:
		text = text.lstrip(chars)
	return text.rstrip(chars) if right else text


static func _replace(rt: Runtime, a: Array, _coll: String) -> Variant:
	if a[0] == null or a[1] == null:
		return null
	var text := Values.to_text(a[0])
	var what := Values.to_text(a[1])
	if what.is_empty():
		return text
	if a[2] == null:
		return null
	var with := Values.to_text(a[2])
	if not Errors.charge_search(rt, text, what):
		return null
	if with.length() > what.length() and text.length() + text.count(what) * (with.length() - what.length()) > Values.MAX_TEXT:
		return Errors.too_long(rt)
	return text.replace(what, with)


static func _instr(rt: Runtime, a: Array, _coll: String) -> Variant:
	if a.has(null):
		return null
	var text := Values.to_text(a[0])
	var what := Values.to_text(a[1])
	if not Errors.charge_search(rt, text, what):
		return null
	return 1 if what.is_empty() else text.find(what) + 1


static func _nullif(_rt: Runtime, a: Array, coll: String) -> Variant:
	return null if Values.compare(a[0], a[1], coll) == 0 else a[0]


static func _typeof(_rt: Runtime, a: Array, _coll: String) -> Variant:
	return Values.type_name(a[0])


static func _char(rt: Runtime, a: Array, _coll: String) -> Variant:
	var out := ""
	for value in a:
		var code := Values.to_int(value)
		if code <= 0 or code > 0x10ffff or (code >= 0xd800 and code < 0xe000):
			rt.abort("CHAR dostalo číslo %d, které není znak." % code, "CHAR got %d, which is not a character." % code)
			return null
		out += String.chr(code)
	return out


static func _unicode(_rt: Runtime, a: Array, _coll: String) -> Variant:
	var text := Values.to_text(a[0]) if a[0] != null else ""
	return null if text.is_empty() else text.unicode_at(0)


static func _hex(rt: Runtime, a: Array, _coll: String) -> Variant:
	var text := Values.to_text(a[0]) if a[0] != null else ""
	return Errors.too_long(rt) if text.length() > 2000 else text.to_utf8_buffer().hex_encode().to_upper()


static func _quote(rt: Runtime, a: Array, _coll: String) -> Variant:
	if a[0] == null:
		return "NULL"
	if a[0] is String:
		var text: String = a[0].replace("'", "''")
		return "'%s'" % text if text.length() + 2 <= Values.MAX_TEXT else Errors.too_long(rt)
	if a[0] is int:
		return str(a[0])
	if is_inf(a[0]):
		return "9.0e+999" if a[0] > 0 else "-9.0e+999"
	# QUOTE píše číslo tak, aby se z textu přečetlo úplně stejné.
	var text := Numbers.format(a[0], "g", 15, true, true)
	return text if Numbers.parse_float(text).value == a[0] else Numbers.format(a[0], "e", 20, true, true)


static func _join(rt: Runtime, parts: Array, separator: String) -> Variant:
	var total := separator.length() * maxi(parts.size() - 1, 0)
	for part: String in parts:
		total += part.length()
	if total > Values.MAX_TEXT:
		return Errors.too_long(rt)
	return separator.join(parts)


static func _concat(rt: Runtime, a: Array, _coll: String) -> Variant:
	return _join(rt, a.map(func(value): return "" if value == null else Values.to_text(value)), "")


static func _concat_ws(rt: Runtime, a: Array, _coll: String) -> Variant:
	if a[0] == null:
		return null
	var parts := a.slice(1).filter(func(value): return value != null).map(func(value): return Values.to_text(value))
	return _join(rt, parts, Values.to_text(a[0]))


# ---------------------------------------------------------------- printf

static func _printf(rt: Runtime, a: Array, _coll: String) -> Variant:
	if a[0] == null:
		return null
	var pattern := Values.to_text(a[0])
	Errors.charge(rt, pattern.length() * 2)
	var out := ""
	var at := 0
	var used := 1
	while at < pattern.length():
		var mark := pattern.find("%", at)
		if mark < 0:
			out += pattern.substr(at)
			break
		out += pattern.substr(at, mark - at)
		at = mark + 1
		if at >= pattern.length():
			out += "%"
			break
		if not rt.tick():
			return null
		var flags := ""
		while at < pattern.length() and pattern[at] in "-+ 0#!,":
			if not pattern[at] in flags:
				flags += pattern[at]
			at += 1
		var sizes := [0, -1]
		for part in 2:
			if part == 1:
				if at >= pattern.length() or pattern[at] != ".":
					break
				at += 1
				sizes[1] = 0
			if at < pattern.length() and pattern[at] == "*":
				at += 1
				sizes[part] = Values.to_int(a[used]) if used < a.size() else 0
				used += 1
				if part == 0 and sizes[0] < 0:
					flags += "-"
					sizes[0] = absi(sizes[0])
			else:
				while at < pattern.length() and pattern[at] >= "0" and pattern[at] <= "9":
					sizes[part] = mini(sizes[part] * 10 + int(pattern[at]), 1000000)
					at += 1
		if sizes[0] > Values.MAX_TEXT or sizes[1] > 1000:
			return Errors.too_long(rt)
		Errors.charge(rt, sizes[0] * 2 + maxi(sizes[1], 0))
		var kind := pattern[at] if at < pattern.length() else ""
		at += 1
		if kind == "%":
			out += "%"
			continue
		var value: Variant = a[used] if used < a.size() else null
		used += 1
		if kind.is_empty() or not kind in "diufeEgGxXoscqQ":
			rt.abort("Formát %%%s neznám." % kind, "Unknown format %%%s." % kind, "Umím %d, %f, %e, %g, %s, %c, %x, %o, %q, %Q a %%.",
				"Use %d, %f, %e, %g, %s, %c, %x, %o, %q, %Q or %%.")
			return null
		var piece: Variant = _format_one(rt, kind, flags, sizes[0], sizes[1], value)
		if piece == null:
			return null
		out += piece
		if out.length() > Values.MAX_TEXT:
			return Errors.too_long(rt)
	return out


static func _format_one(rt: Runtime, kind: String, flags: String, width: int, precision: int, value: Variant) -> Variant:
	var sign_text := ""
	var body := ""
	if kind in "diu":
		var number := Values.to_int(value)
		sign_text = "-" if number < 0 else ("+" if "+" in flags else (" " if " " in flags else ""))
		body = str(number).lstrip("-")
		if kind == "u":
			sign_text = ""
			if number < 0:  # záporné číslo se vypíše, jako by nemělo znaménko
				@warning_ignore("integer_division")
				var tens := (number >> 1 & 0x7FFFFFFFFFFFFFFF) / 5
				body = "%d%d" % [tens, number - tens * 10]
	elif kind in "xXo":
		body = _digits(Values.to_int(value), 4 if kind != "o" else 3)
		if kind == "X":
			body = body.to_upper()
		if "#" in flags and body != "0":
			sign_text = "0" if kind == "o" else "0" + kind
	elif kind in "feEgG":
		var number := Values.to_real(value)
		body = Numbers.format(absf(number), kind.to_lower(), 6 if precision < 0 else precision, "!" in flags, "!" in flags)
		if "#" in flags:
			rt.abort("Příznak # u desetinných čísel neznám.", "The flag # is not supported for decimals.")
			return null
		if kind in "EG":
			body = body.to_upper()
		sign_text = "-" if number < 0 else ("+" if "+" in flags else (" " if " " in flags else ""))
		precision = -1
	else:
		var text := Values.to_text(value) if value != null else ("NULL" if kind == "Q" else ("(NULL)" if kind == "q" else ""))
		if kind == "c":
			text = text.left(1).repeat(maxi(precision, 1))
		elif precision >= 0:
			if text.length() != text.to_utf8_buffer().size() and not "!" in flags:
				rt.abort("%.Ns počítá bajty, ne písmena s diakritikou.", "%.Ns counts bytes, not accented letters.", "Použij SUBSTR.", "Use SUBSTR.")
				return null
			text = text.left(precision)
		if kind in "qQ" and value != null:
			text = text.replace("'", "''")
			if kind == "Q":
				text = "'%s'" % text
		var size := text.length() if "!" in flags else text.to_utf8_buffer().size()
		var space := " ".repeat(maxi(width - size, 0))
		return text + space if "-" in flags else space + text
	if kind in "diuxXo":
		var wanted := maxi(precision, width - sign_text.length() if "0" in flags else 0)
		body = body.lpad(wanted, "0")
	if "," in flags and kind in "diufgG":
		var whole := body.get_slice(".", 0)
		var rest := body.substr(whole.length())
		var parts: Array = [whole.left((whole.length() - 1) % 3 + 1)]
		for i in range((whole.length() - 1) % 3 + 1, whole.length(), 3):
			parts.append(whole.substr(i, 3))
		body = ",".join(parts) + rest
	if "0" in flags and not "-" in flags:
		body = body.lpad(width - sign_text.length(), "0")
	body = sign_text + body
	return body.rpad(width) if "-" in flags else body.lpad(width)


static func _digits(value: int, bits: int) -> String:
	if value == 0:
		return "0"
	var out := ""
	while value != 0:
		out = "0123456789abcdef"[value & ((1 << bits) - 1)] + out
		value = Numbers._shift_right(value, bits)
	return out


# ---------------------------------------------------------------- agregace

## Průběžný výpočet jedné agregace. Součty desetinných čísel drží opravu chyby (Kahan-Babuška) jako SQLite.
class Accumulator extends RefCounted:
	var kind: String
	var coll: String
	var count := 0
	var whole := 0
	var real := 0.0
	var correction := 0.0
	var latest := false            ## ze stejných hodnot vrátí MIN a MAX poslední místo první
	var inexact := false
	var overflow := false
	var best: Variant = null
	var parts: Array = []          ## kusy GROUP_CONCAT; spojí se až ve výsledku
	var size := 0

	func _init(aggregate: String, collation: String) -> void:
		kind = aggregate
		coll = collation

	## Přidá řádek. U MIN a MAX vrací, jestli řádek přinesl nové minimum nebo maximum.
	func step(rt: Runtime, args: Array) -> bool:
		if args.is_empty():
			count += 1
			return true
		var value: Variant = args[0]
		if value == null:
			return best == null
		count += 1
		match kind:
			"SUM", "TOTAL", "AVG":
				value = Values.numeric_if_possible(value)
				if value is int and not inexact:
					var sum: int = whole + value
					if (whole >= 0) != (value >= 0) or (sum >= 0) == (whole >= 0):
						whole = sum
						return true
					overflow = true
				elif not value is int:
					overflow = false
				if not inexact:
					inexact = true
					_add_whole(whole)
				if value is int:
					_add_whole(value)
				else:
					_add(Values.to_real(value))
			"MIN", "MAX":
				var order := 0 if best == null else Values.compare(value, best, coll) * (-1 if kind == "MIN" else 1)
				if best != null and (order < 0 or (order == 0 and not latest)):
					return false
				best = value
			"GROUP_CONCAT", "STRING_AGG":
				var part := Values.to_text(value)
				if count > 1:
					part = ("," if args.size() < 2 else ("" if args[1] == null else Values.to_text(args[1]))) + part
				size += part.length()
				if size > Values.MAX_TEXT:
					Errors.too_long(rt)
					return false
				parts.append(part)
		return true

	func _add(value: float) -> void:
		var sum := real + value
		if is_finite(sum):
			correction += (real - sum) + value if absf(real) > absf(value) else (value - sum) + real
		real = sum

	func _add_whole(value: int) -> void:
		if absf(float(value)) < 4503599627370496.0:
			_add(float(value))
		else:
			var small := value % 16384
			_add(float(value - small))
			_add(float(small))

	func result(rt: Runtime) -> Variant:
		match kind:
			"COUNT":
				return count
			"MIN", "MAX":
				return best
			"GROUP_CONCAT", "STRING_AGG":
				Errors.charge(rt, parts.size() * 8 + size)
				return "".join(parts) if count > 0 else null
			"TOTAL":
				return finite(real + correction) if inexact else float(whole)
		if count == 0:
			return null
		if kind == "SUM":
			if not inexact:
				return whole
			if overflow:
				rt.throw_error("integer overflow", "Součet se nevejde do celého čísla.", "The sum does not fit an integer.", "Použij TOTAL.", "Use TOTAL.")
				return null
			return finite(real + correction)
		return finite((real + correction if inexact else float(whole)) / count)

	static func finite(value: float) -> Variant:
		return null if is_nan(value) else value

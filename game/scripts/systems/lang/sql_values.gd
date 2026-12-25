extends RefCounted
## Hodnoty SQLite: null, celé a desetinné číslo a text. Porovnávání, převody podle typu sloupce (affinity) a aritmetika
## se řídí pravidly SQLite, ne Godotu.

const Numbers = preload("res://scripts/systems/lang/sql_numbers.gd")

## Od této velikosti nechá CAST AS NUMERIC číslo s exponentem nebo tečkou desetinné.
const MAX_CAST_WHOLE := 2251799813685248.0

## Druhy hodnot ve výrazu: 1 číslo, 2 text, 4 data.
const ANY := 7

enum { AFF_NONE, AFF_BLOB, AFF_TEXT, AFF_NUMERIC, AFF_INTEGER, AFF_REAL }

const MAX_TEXT := 10000
const EXACT := 9007199254740992      ## do 2^53 se celé číslo vejde do desetinného beze ztráty


# ---------------------------------------------------------------- typy

## Affinity z deklarovaného typu sloupce, například VARCHAR(20) je text.
static func affinity_of(declared: String) -> int:
	var type := declared.to_upper()
	if type.contains("INT"):
		return AFF_INTEGER
	if type.contains("CHAR") or type.contains("CLOB") or type.contains("TEXT"):
		return AFF_TEXT
	if type.is_empty() or type.contains("BLOB"):
		return AFF_BLOB
	if type.contains("REAL") or type.contains("FLOA") or type.contains("DOUB"):
		return AFF_REAL
	return AFF_NUMERIC


static func type_name(value: Variant) -> String:
	if value == null:
		return "null"
	if value is String:
		return "text"
	return "integer" if value is int else "real"


## Hodnota hry na hodnotu SQL.
static func from_game(value: Variant) -> Variant:
	if value is bool:
		return int(value)
	if value is float:
		return null if is_nan(value) else value
	if value == null or value is int or value is String:
		return value
	return str(value)


# ---------------------------------------------------------------- převody

static func to_text(value: Variant) -> String:
	if value is String:
		return value
	return Numbers.float_text(value) if value is float else str(value)


static func real_to_int(value: float) -> int:
	if value <= -9223372036854775808.0:
		return Numbers.INT_MIN
	if value >= 9223372036854775807.0:
		return Numbers.INT_MAX
	return int(value)


## Text použitý jako číslo: '12abc' je 12, 'abc' je 0, '1.5' je 1.5.
static func to_number(value: Variant) -> Variant:
	if not value is String:
		return value
	var parsed := Numbers.parse_float(value)
	if parsed.form in [0, 1]:
		var whole := Numbers.parse_int(value)
		if whole.state <= (1 if parsed.form == 0 else 0) and (parsed.form == 0 or whole.state == 0):
			return whole.value
	return parsed.value


static func to_int(value: Variant) -> int:
	if value is int:
		return value
	if value is float:
		return real_to_int(value)
	return Numbers.parse_int(value).value if value is String else 0


static func to_real(value: Variant) -> float:
	if value is String:
		return Numbers.parse_float(value).value
	return float(value) if value != null else 0.0


static func _whole(value: float) -> Variant:
	var i := real_to_int(value)
	return i if float(i) == value and i > Numbers.INT_MIN and i < Numbers.INT_MAX else value


## Text, který celý vypadá jako číslo, se změní na číslo. Jiný zůstane textem.
static func numeric_if_possible(value: Variant) -> Variant:
	if not value is String or value.is_empty() or value.unicode_at(value.length() - 1) > 57:
		return value
	var parsed := Numbers.parse_float(value)
	if parsed.form <= 0:
		return value
	if parsed.form == 1:
		var whole := Numbers.parse_int(value)
		if whole.state == 0:
			return whole.value
	return parsed.value


## Převod při ukládání do sloupce.
static func store(value: Variant, affinity: int) -> Variant:
	if value == null or affinity <= AFF_BLOB:
		return value
	if affinity == AFF_TEXT:
		return to_text(value)
	value = numeric_if_possible(value)
	if affinity == AFF_REAL:
		return float(value) if value is int else value
	return _whole(value) if value is float else value


static func cast(value: Variant, affinity: int) -> Variant:
	if value == null:
		return null
	match affinity:
		AFF_TEXT:
			return to_text(value)
		AFF_INTEGER:
			return to_int(value)
		AFF_REAL:
			return to_real(value)
	if not value is String:
		return value
	var parsed := Numbers.parse_float(value)
	if parsed.form in [0, 1]:
		var whole := Numbers.parse_int(value)
		if whole.state <= 1:
			return whole.value
	return _whole(parsed.value) if absf(parsed.value) < MAX_CAST_WHOLE else parsed.value


# ---------------------------------------------------------------- pravdivost a porovnání

## 1, 0 nebo null.
static func truth(value: Variant) -> Variant:
	if value == null:
		return null
	if value is String:
		return int(to_real(value) != 0.0)
	return int(value != 0)


## Affinity, na kterou se před porovnáním převedou obě strany.
static func compare_affinity(left: int, right: int) -> int:
	if left > AFF_NONE and right > AFF_NONE:
		return AFF_NUMERIC if left >= AFF_NUMERIC or right >= AFF_NUMERIC else AFF_BLOB
	return right if left <= AFF_NONE else left


static func lower_ascii(text: String) -> String:
	return _ascii_case(text, text.to_lower())


static func upper_ascii(text: String) -> String:
	return _ascii_case(text, text.to_upper())


## SQLite mění jen písmena bez háčků a čárek: UPPER('čaj') je 'čAJ'.
static func _ascii_case(text: String, changed: String) -> String:
	if text == changed or text.to_utf8_buffer().size() == text.length():
		return changed
	if changed.length() != text.length():
		changed = text
	for i in text.length():
		if text.unicode_at(i) > 127:
			changed[i] = text[i]
	return changed


static func collate(text: String, collation: String) -> String:
	if collation == "NOCASE":
		return lower_ascii(text)
	return text.rstrip(" ") if collation == "RTRIM" else text


static func _compare_mixed(whole: int, real: float) -> int:
	if whole <= EXACT and whole >= -EXACT:
		return -1 if float(whole) < real else int(float(whole) > real)
	if real < -9223372036854775808.0:
		return 1
	if real >= 9223372036854775808.0:
		return -1
	var cut := int(real)
	if whole != cut:
		return -1 if whole < cut else 1
	return -1 if float(cut) < real else int(float(cut) > real)


## Pořadí hodnot: null, čísla, text. Vrací -1, 0 nebo 1.
static func compare(a: Variant, b: Variant, collation := "") -> int:
	if a is String:
		if not b is String:
			return 1
		if collation == "NOCASE" or collation == "RTRIM":
			a = collate(a, collation)
			b = collate(b, collation)
		return -1 if a < b else int(a > b)
	if a == null:
		return 0 if b == null else -1
	if b == null:
		return 1
	if b is String:
		return -1
	if a is int:
		if b is int:
			return -1 if a < b else int(a > b)
		return _compare_mixed(a, b)
	if b is int:
		return -_compare_mixed(b, a)
	return -1 if a < b else int(a > b)


## Klíč do slovníku: stejné hodnoty podle SQLite mají stejný klíč (1 a 1.0, u NOCASE 'Ela' a 'ELA').
static func key(value: Variant, collation := "") -> Variant:
	if value is float:
		return _whole(value)
	return collate(value, collation) if value is String and not collation.is_empty() else value


# ---------------------------------------------------------------- aritmetika

## Operátory + - * / %. Přetečení celých čísel pokračuje v desetinných, dělení nulou je null.
static func arithmetic(op: String, a: Variant, b: Variant) -> Variant:
	if a == null or b == null:
		return null
	# Zbytek bere z textu jen celé číslo na začátku ('1e2' je 1), typ výsledku ale určí celý text.
	var raw_a: Variant = a
	var raw_b: Variant = b
	if a is String:
		a = to_number(a)
	if b is String:
		b = to_number(b)
	if a is int and b is int:
		match op:
			"+":
				var sum: int = a + b
				if (a >= 0) != (b >= 0) or (sum >= 0) == (a >= 0):
					return sum
			"-":
				var difference: int = a - b
				if (a >= 0) == (b >= 0) or (difference >= 0) == (a >= 0):
					return difference
			"*":
				var product: int = a * b
				var estimate := absf(float(a) * float(b))
				if estimate < 9.2e18 or (estimate < 9.3e18 and (b != Numbers.INT_MIN if a == -1 else _quotient(product, a) == b)):
					return product
			"/":
				if b == 0:
					return null
				if b != -1 or a != Numbers.INT_MIN:
					return _quotient(a, b)
			"%":
				if b == 0:
					return null
				return 0 if b == -1 else a % b
	var x := float(a)
	var y := float(b)
	var result := 0.0
	match op:
		"+": result = x + y
		"-": result = x - y
		"*": result = x * y
		"/":
			if y == 0.0:
				return null
			result = x / y
		"%":
			var divisor := to_int(raw_b)
			if divisor == 0:
				return null
			result = 0.0 if divisor == -1 else float(to_int(raw_a) % divisor)
	return null if is_nan(result) else result


@warning_ignore("integer_division")
static func _quotient(a: int, b: int) -> int:
	return a / b


## Bitové operátory & | << >>.
static func bits(op: String, a: Variant, b: Variant) -> Variant:
	if a == null or b == null:
		return null
	var x := to_int(a)
	var y := to_int(b)
	match op:
		"&": return x & y
		"|": return x | y
	if op == ">>":
		y = -y if y != Numbers.INT_MIN else Numbers.INT_MAX
	if y >= 0:
		return x << y if y < 64 else 0
	if y <= -64:
		return -1 if x < 0 else 0
	return x >> -y

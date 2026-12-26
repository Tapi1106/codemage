extends "res://scripts/systems/lang/lang_runtime.gd"
## Hodnoty hráče. Vlastní objekty mají uzavřenou tabulku atributů, nikdy
## nezpřístupňujeme členy objektů Godotu přes jméno z programu.

const Num = preload("res://scripts/systems/lang/js_number.gd")
const Fmt = preload("res://scripts/systems/lang/typed_format.gd")
const MIN_INT = -9223372036854775807 - 1
const MAX_INT = 9223372036854775807
const DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"
const SPECIAL = {
	"+": "add",
	"-": "sub",
	"*": "mul",
	"/": "truediv",
	"//": "floordiv",
	"%": "mod",
	"**": "pow",
	"&": "and",
	"|": "or",
	"^": "xor",
	"<<": "lshift",
	">>": "rshift",
	"<": "lt",
	">": "gt",
	"<=": "le",
	">=": "ge",
	"@": "matmul"
}


class Box:
	var k: String
	var v
	var d: Dictionary

	func _init(kind, value, data):
		k = kind
		v = value
		d = data


# Virtuální volání do vyšší vrstvy interpretu bez cyklické závislosti skriptů.
var vm:
	get:
		return self
var arena = []
var mutated = []
var file = "main.py"
var raised = null
var end_marker = Box.new("end", null, {})
var depth = 0


func box(kind, value = null, data = {}):
	var obj = Box.new(kind, value, data)
	arena.append(obj)
	return obj


func release():
	# Rozpoj i lokální uzávěry a cyklické seznamy po předání výsledku hře.
	for x in mutated:
		x.clear()
	mutated.clear()
	for x in arena:
		x.d = {}
		x.v = null
	arena.clear()
	raised = null


func charge(n = 1):
	if _failed:
		return false
	_steps += clampi(n, 1, _limit) - 1
	return tick()


func fail(kind, cs = "", en = "", hint_cs = "", hint_en = ""):
	if not _failed:
		if cs == "":
			cs = "Neplatná hodnota nebo počet argumentů."
			en = "Invalid value or argument count."
		if hint_cs == "":
			hint_cs = "Zkontroluj typy a počet hodnot na řádku %d." % _line
			hint_en = "Check the types and number of values on line %d." % _line
		throw_error(kind, cs, en, hint_cs, hint_en)
		_error.file = file
	return null


func too_deep():
	return fail(
		"RecursionError",
		"Příliš hluboké vnoření.",
		"Nesting is too deep.",
		"Přidej podmínku ukončení rekurze.",
		"Add a stopping condition."
	)


func overflow():
	return fail(
		"OverflowError",
		"Číslo je mimo rozsah 64 bitů.",
		"Number outside the 64-bit range.",
		"Použij menší celé číslo nebo float.",
		"Use a smaller integer or float."
	)


func tagged(x, k):
	return x is Box and x.k == k


func kind(x):
	if x is Box:
		if x.k == "object":
			return x.v.v
		if x.k == "class":
			return "type"
		return x.k
	if x is String:
		return "str"
	if x is bool:
		return "bool"
	if x is int:
		return "int"
	if x is float:
		return "float"
	if x is Array:
		return "list"
	if x is Dictionary:
		return "dict"
	if x is Handle:
		return x.kind
	return "NoneType" if x == null else "vec2"


func mapping(x):
	return x is Dictionary or (x is Box and x.k in ["Counter", "defaultdict", "OrderedDict"])


func is_set(x):
	return x is Box and x.k in ["set", "frozenset"]


func data(x):
	return x.v if x is Box else x


func number(x):
	return x is int or x is float or x is bool


func integer(s, base = 10):
	if s is bool or s is int:
		return int(s)
	if s is float:
		if not is_finite(s) or s >= 9223372036854775808.0 or s < float(MIN_INT):
			return overflow()
		return int(s)
	if not s is String or not base is int:
		return fail("TypeError")
	if not charge(s.length()):
		return null
	var original = s
	s = s.strip_edges().to_lower()
	var neg = s.begins_with("-")
	if neg or s.begins_with("+"):
		s = s.substr(1)
	var prefix = {"0x": 16, "0o": 8, "0b": 2}.get(s.left(2), 0)
	if prefix and base in [0, prefix]:
		base = prefix
		s = s.substr(2)
	if base == 0:
		base = 10
	var total = 0
	if base < 2 or base > 36 or s == "":
		return fail("ValueError")
	for c in s:
		var digit = DIGITS.find(c)
		if digit < 0 or digit >= base:
			return fail(
				"ValueError",
				"Text nelze převést na celé číslo.",
				"invalid literal for int() with base %d: %s" % [base, quote(original)]
			)
		@warning_ignore("integer_division")
		if total < (MIN_INT + digit) / base:
			return overflow()
		total = total * base - digit
	if not neg and total == MIN_INT:
		return overflow()
	return total if neg else -total


func literal(s):
	if s.left(2).to_lower() in ["0x", "0o", "0b"]:
		return integer(s, 0)
	if "." in s or "e" in s.to_lower():
		return parse_float(s)
	if s.length() < 19:
		return s.to_int()
	return integer(s)


func parse_float(s):
	var text = s.strip_edges()
	if not charge(Num.effort(float(text)) + text.length()):
		return null
	return (-1.0 if text.begins_with("-") else 1.0) * Num.parse(text.trim_prefix("+"))


func float_text(x):
	if not is_finite(x):
		return "nan" if is_nan(x) else ("inf" if x > 0 else "-inf")
	if not charge(Num.effort(x)):
		return ""
	var text = Fmt.general(Fmt.shortest(x), 16, "e")
	if "." not in text and "e" not in text:
		text += ".0"
	return ("-" if Fmt.is_negative(x) else "") + text


# Zaokrouhluj z přesných číslic, násobení 10**n by ztratilo rozdíl u 2.675.
func fixed(x, places):
	if x is float:
		if not is_finite(x):
			return float_text(x)
		if not charge(Num.effort(x)):
			return ""
	var digits = Fmt.exact(x)
	var count = digits[1] + places
	if count < 0:
		digits = ["0", 1]
	elif count == 0:
		digits = ["1", digits[1] + 1] if digits[0] > "5" else ["0", 1]
	else:
		digits = Num.round_digits(digits, count, true)
	var parts = Fmt.split_at(digits, max(places, 0))
	return ("-" if Fmt.is_negative(x) else "") + parts[0] + ("." + parts[1] if places > 0 else "")


func truth(x):
	if tagged(x, "object"):
		if vm.has_special(x, "__bool__"):
			return is_same(vm.special(x, "__bool__", []), true)
		if vm.has_special(x, "__len__"):
			var n = vm.special(x, "__len__", [])
			if n is int:
				return n != 0
			fail("TypeError")
			return false
	if mapping(x) or is_set(x) or tagged(x, "tuple") or tagged(x, "deque"):
		return not data(x).is_empty()
	if x is Array or x is String:
		return not x.is_empty()
	if tagged(x, "range"):
		return x.v < x.d.stop if x.d.step > 0 else x.v > x.d.stop
	return bool(x) if number(x) else x != null


func quote(s):
	var q = '"' if "'" in s and not '"' in s else "'"
	return q + s.replace("\\", "\\\\").replace(q, "\\" + q).replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t") + q


func show(x, rep = false, seen = []):
	if not charge():
		return ""
	if x == null:
		return "None"
	if x is String:
		if not charge(x.length()):
			return ""
		return quote(x) if rep else x
	if x is bool:
		return "True" if x else "False"
	if x is float:
		return float_text(x)
	if x is int and x == MIN_INT:
		return "-9223372036854775808"
	if x is Array or mapping(x) or is_set(x) or tagged(x, "tuple") or tagged(x, "deque") or tagged(x, "object"):
		if seen.size() >= 48:
			too_deep()
			return ""
		for other in seen:
			if is_same(x, other):
				return "[...]" if x is Array else "{...}"
		seen.append(x)
		var out = render_container(x, rep, seen)
		seen.pop_back()
		return out
	if tagged(x, "range"):
		return "range(%s, %s%s)" % [x.v, x.d.stop, ", " + str(x.d.step) if x.d.step != 1 else ""]
	if tagged(x, "class") or tagged(x, "type"):
		return "<class '%s'>" % x.v
	if tagged(x, "exception"):
		return x.d.message
	if tagged(x, "path") or tagged(x, "date"):
		return x.v
	if x is Box:
		return "<%s>" % x.k
	return str(x)


func render_container(x, rep, seen):
	var parts = []
	if tagged(x, "object"):
		for method in ["__repr__"] if rep else ["__str__", "__repr__"]:
			if vm.has_special(x, method):
				var s = vm.special(x, method, [])
				if s is String:
					return s if charge(s.length()) else ""
				fail("TypeError")
				return ""
		if x.v.d.has("enum"):
			return x.v.v + "." + x.d.name if not rep else "<%s.%s: %s>" % [x.v.v, x.d.name, show(x.d.value, true, seen)]
		if x.v.d.get("options", {}).get("repr", true) and x.v.d.has("fields"):
			for key in x.v.d.fields:
				parts.append(key + "=" + show(x.d.get(key), true, seen))
				if _failed:
					break
			return x.v.v + "(" + ", ".join(parts) + ")"
		return "<%s object>" % x.v.v
	for key in data(x):
		if _failed:
			return ""
		var s = show(key, true, seen)
		if mapping(x):
			s += ": " + show(data(x)[key], true, seen)
		parts.append(s)
	var body = ", ".join(parts)
	if x is Array:
		return "[" + body + "]"
	if tagged(x, "deque"):
		return "deque([" + body + "])"
	if tagged(x, "tuple"):
		return "(" + body + (",)" if parts.size() == 1 else ")")
	if is_set(x) and not parts:
		return x.k + "()"
	if tagged(x, "frozenset"):
		return "frozenset({" + body + "})"
	return "{" + body + "}"


func key_for(d, key):
	if key is Array or key is Dictionary or tagged(key, "set"):
		return fail("TypeError", "Proměnlivý klíč.", "Unhashable key.")
	if key is String:
		charge(key.length())
	if key is bool or (key is float and is_finite(key) and absf(key) < 9.22e18 and key == int(key)):
		key = int(key)
	if tagged(key, "object") or tagged(key, "tuple") or tagged(key, "frozenset"):
		if vm.has_special(key, "__hash__"):
			vm.special(key, "__hash__", [])
		for old in d:
			if equal(key, old):
				return old
			if _failed:
				break
	return key


func equal(a, b, level = 0):
	if not charge():
		return false
	if level > 40:
		too_deep()
		return false
	if number(a) and number(b):
		return (int(a) if a is bool else a) == (int(b) if b is bool else b)
	if a is String:
		return b is String and charge(min(a.length(), b.length())) and a == b
	if is_same(a, b):
		return true
	if tagged(a, "date") and tagged(b, "date"):
		return a.v == b.v
	if tagged(a, "path") and tagged(b, "path"):
		return a.v == b.v
	if vm.has_special(a, "__eq__"):
		return truth(vm.special(a, "__eq__", [b]))
	if tagged(a, "object") and tagged(b, "object") and a.v == b.v and a.v.d.has("fields") and a.v.d.options.get("eq", true):
		for k in a.v.d.fields:
			if not equal(a.d.get(k), b.d.get(k), level + 1):
				return false
		return true
	if mapping(a) and mapping(b) or is_set(a) and is_set(b):
		if data(a).size() != data(b).size():
			return false
		for k in data(a):
			var key = key_for(data(b), k)
			if _failed or not data(b).has(key) or not equal(data(a)[k], data(b)[key], level + 1):
				return false
		return true
	if (a is Array and b is Array) or (tagged(a, "tuple") and tagged(b, "tuple")):
		if data(a).size() != data(b).size():
			return false
		for i in data(a).size():
			if not equal(data(a)[i], data(b)[i], level + 1):
				return false
		return true
	return false


func contains(seq, item):
	if vm.has_special(seq, "__contains__"):
		return truth(vm.special(seq, "__contains__", [item]))
	if mapping(seq) or is_set(seq):
		return data(seq).has(key_for(data(seq), item))
	if seq is String:
		if not item is String:
			return fail("TypeError")
		return charge(seq.length() + item.length()) and item in seq
	var it = vm.iterator(seq)
	while charge():
		var x = vm.advance(it)
		if is_same(x, end_marker):
			break
		if equal(x, item):
			return true
	return false


func unary(op, x):
	if _failed:
		return null
	if op == "not":
		return not truth(x)
	var method = {"-": "__neg__", "+": "__pos__", "~": "__invert__"}.get(op, "")
	if vm.has_special(x, method):
		return vm.special(x, method, [])
	if x is bool:
		x = int(x)
	if op == "~" and x is int:
		return ~x
	if number(x):
		if op == "+":
			return x
		if op == "-":
			return overflow() if x is int and x == MIN_INT else -x
	return fail("TypeError")


func binary(op, a, b, level = 0):
	if not charge():
		return null
	if level > 40:
		return too_deep()
	match op:
		"==", "!=":
			return equal(a, b) == (op == "==")
		"is", "is not":
			return is_same(a, b) == (op == "is")
		"in", "not in":
			return truth(contains(b, a)) == (op == "in")
	var suffix = SPECIAL.get(op, "")
	if vm.has_special(a, "__" + suffix + "__"):
		return vm.special(a, "__" + suffix + "__", [b])
	if vm.has_special(b, "__r" + suffix + "__"):
		return vm.special(b, "__r" + suffix + "__", [a])
	if op == ">" and vm.has_special(b, "__lt__"):
		return vm.special(b, "__lt__", [a])
	if tagged(a, "object") and tagged(b, "object") and a.v == b.v and a.v.d.get("options", {}).get("order", false):
		var aa = []
		var bb = []
		for k in a.v.d.fields:
			aa.append(a.d.get(k))
			bb.append(b.d.get(k))
		return binary(op, aa, bb, level + 1)
	if op == "%" and a is String:
		return vm.percent(a, b)
	if op == "/" and tagged(a, "path"):
		return vm.native("pathlib.Path", [a, b], {})
	if a is Vector2 and b is Vector2:
		if op == "+":
			return a + b
		if op == "-":
			return a - b
	if is_set(a) and is_set(b) and op in ["<", "<=", ">", ">=", "&", "|", "-", "^"]:
		return vm.set_op(op, a, b)
	if op == "|" and mapping(a) and mapping(b):
		if not charge(data(a).size() + data(b).size()):
			return null
		return data(a).merged(data(b), true)
	if tagged(a, "date") and tagged(b, "date"):
		return binary(op, a.v, b.v)
	if a is String and b is String:
		if not charge(a.length() + b.length()):
			return null
		match op:
			"+":
				return a + b
			"<":
				return a < b
			">":
				return a > b
			"<=":
				return a <= b
			">=":
				return a >= b
	if (a is Array and b is Array) or (tagged(a, "tuple") and tagged(b, "tuple")):
		var x = data(a)
		var y = data(b)
		if op == "+":
			if not charge(x.size() + y.size()):
				return null
			return x + y if a is Array else box("tuple", x + y)
		if op in ["<", ">", "<=", ">="]:
			for i in min(x.size(), y.size()):
				if not equal(x[i], y[i]):
					return binary(op, x[i], y[i], level + 1)
			return binary(op, x.size(), y.size())
	if a is bool:
		a = int(a)
	if b is bool:
		b = int(b)
	if op == "*" and a is int and (b is String or b is Array or tagged(b, "tuple")):
		return binary("*", b, a)
	if op == "*" and b is int and (a is String or a is Array or tagged(a, "tuple")):
		var size = a.length() if a is String else data(a).size()
		b = max(0, b) if size else 0
		if not charge(min(b, _limit) * size):
			return null
		if a is String:
			return a.repeat(b)
		var out = []
		for i in b:
			out.append_array(data(a))
		return out if a is Array else box("tuple", out)
	if number(a) and number(b):
		return arithmetic(op, a, b)
	if op == "+" and (a is String or b is String):
		return fail(
			"TypeError",
			"Text nelze sčítat s číslem.",
			"Cannot add text and a number.",
			"Převeď číslo pomocí str() nebo text pomocí int().",
			"Use str() for the number or int() for the text."
		)
	return fail(
		"TypeError",
		"Operátor %s nelze použít." % op,
		"Unsupported operands for %s." % op,
		"Nechybí za funkcí závorky ()?",
		"Did you forget () after a function?"
	)


@warning_ignore("integer_division")
func arithmetic(op, a, b):
	var ints = a is int and b is int
	match op:
		"<":
			return a < b
		">":
			return a > b
		"<=":
			return a <= b
		">=":
			return a >= b
		"+":
			if ints and ((b > 0 and a > MAX_INT - b) or (b < 0 and a < MIN_INT - b)):
				return overflow()
			return a + b
		"-":
			if ints and ((b < 0 and a > MAX_INT + b) or (b > 0 and a < MIN_INT + b)):
				return overflow()
			return a - b
		"*":
			if ints and a and b:
				if (a == -1 and b == MIN_INT) or (b == -1 and a == MIN_INT):
					return overflow()
				if a > 0 and (b > MAX_INT / a or b < MIN_INT / a):
					return overflow()
				if a < 0 and (b < MAX_INT / a or (a < -1 and b > MIN_INT / a)):
					return overflow()
			return a * b
		"/", "//", "%":
			if b == 0:
				return fail(
					"ZeroDivisionError",
					"Dělení nulou.",
					"Division by zero.",
					"Ověř, že dělitel není nula.",
					"Check that the divisor is nonzero."
				)
			if op == "/":
				return float(a) / b
			if ints:
				if a == MIN_INT and b == -1:
					return 0 if op == "%" else overflow()
				var r = a % b
				var adjust = r != 0 and (a < 0) != (b < 0)
				if op == "%":
					return r + b if adjust else r
				return a / b - int(adjust)
			return floorf(a / b) if op == "//" else fposmod(a, b)
		"**":
			if a == 0 and b < 0:
				return fail("ZeroDivisionError")
			if not ints or b < 0:
				var val = pow(a, b)
				return val if is_finite(val) else overflow()
			var acc = 1
			while b and charge():
				if b & 1:
					acc = arithmetic("*", acc, a)
				b >>= 1
				if b and not _failed:
					a = arithmetic("*", a, a)
			return acc
	if ints:
		match op:
			"&":
				return a & b
			"|":
				return a | b
			"^":
				return a ^ b
			"<<", ">>":
				if b < 0:
					return fail("ValueError")
				if op == ">>":
					return a >> min(b, 63)
				if not a:
					return 0
				if b > 63 or a > (MAX_INT >> b) or a < (MIN_INT >> b):
					return overflow()
				return a << b
	return fail("TypeError")

extends "res://scripts/systems/lang/py_equal.gd"
## Převod hodnot na text: repr, str, formátovací minijazyk (f-string, format, str.format) a operátor % u textu.
## Text od hráče se nikdy nepředává operátoru % Godotu.

const Num := preload("res://scripts/systems/lang/js_number.gd")
const UNPRINTABLE := "[\\x00-\\x1f\\x7f-\\xa0\\xad\\\\\\x{2028}\\x{2029}\\x{200b}-\\x{200f}\\x{feff}\\x{e000}-\\x{f8ff}]"
const SPEC := "^(?:(.)?([<>=^]))?([+ -])?(z)?(#)?(0)?([0-9]+)?([,_])?(?:\\.([0-9]+))?([bcdeEfFgGnosxX%])?\\z"

static var _unprintable := RegEx.create_from_string(UNPRINTABLE)
static var _spec := RegEx.create_from_string("(?s)" + SPEC)
static var _percent := RegEx.create_from_string("%(?:\\(([^)]*)\\))?([-+ 0#]*)(\\*|[0-9]+)?(?:\\.(\\*|[0-9]+)?)?[hlL]?(.)?")

var _shown := {}                    ## kolekce, které se právě vypisují


# ---------------------------------------------------------------- str a repr

## str(x): text, nebo FAIL.
func text_of(value: Variant) -> Variant:
	if value is String:
		return value
	if value is int:
		return str(value)
	return settle(enter_text(value, false))


func repr_of(value: Variant) -> Variant:
	if value is int:
		return str(value)
	if value is String:
		return quote(value)
	return settle(enter_text(value, true))


## Jako text_of a repr_of, ale metodu hráče nechá na rámci (vrátí CALL), takže rekurze přes __str__ není omezená.
func enter_text(value: Variant, repr: bool) -> Variant:
	if value is O.Obj and value.cls.user:
		var fn: Variant = null if repr else hook(value, "__str__")
		var name := "__str__"
		if fn == null and (repr or not _own_text(value)):
			fn = hook(value, "__repr__")
			name = "__repr__"
		if fn != null:
			return defer(fn, [value], null, func(out: Variant) -> Variant:
				if out is String or out is Vector2i:
					return out
				if out is O.Value and out.v is String:
					return out.v
				return fail("TypeError", "%s returned non-string (type %s)" % [name, type_name(out)]))
	return builtin_repr(value) if repr else builtin_text(value)


## VIRTUAL (py_calls.gd): zavolá funkci a výsledek ještě upraví.
func defer(_fn: Variant, _args: Array, _kw: Variant, _then: Callable, _rescue := Callable()) -> Variant:
	return FAIL


## Má vestavěný předek jiný str než repr? Pak na něj __repr__ hráče nemá vliv.
func _own_text(value: Variant) -> bool:
	return value is O.Exc or value is O.Value and value.v is String


func builtin_text(value: Variant) -> Variant:
	if value is String:
		return value
	if value is O.Value and value.v is String:
		return value.v
	if value is O.Exc:
		return exception_text(value)
	return builtin_repr(value)


func exception_text(error: O.Exc) -> Variant:
	var type := error.cls
	if error.args.is_empty():
		return ""
	if error.d is Dictionary and error.d.has("strerror") and type.all.has(O.types.OSError):
		var name: Variant = error.d.get("filename")
		var shown: Variant = "" if name == null else repr_of(name)
		return "[Errno %s] %s%s" % [text_of(error.d.errno), text_of(error.d.strerror), "" if name == null else ": " + str(shown)]
	if error.args.size() == 1:
		return repr_of(error.args[0]) if type.all.has(O.types.KeyError) else text_of(error.args[0])
	return repr_of(O.tuple(error.args))


func builtin_repr(value: Variant) -> Variant:
	match typeof(value):
		TYPE_NIL:
			return "None"
		TYPE_BOOL:
			return "True" if value else "False"
		TYPE_INT:
			return str(value)
		TYPE_FLOAT:
			work(8)
			return N.float_text(value)
		TYPE_STRING:
			return quote(value)
		TYPE_PACKED_INT32_ARRAY:
			return N.int_text(self, value)
		TYPE_VECTOR2:
			return "Vector2(%s, %s)" % [N.float_text(value.x), N.float_text(value.y)]
	if value is Handle:
		return "<%s>" % value.kind
	if value is O.Value:
		return builtin_repr(value.v)
	if value is O.List or value is O.Tuple or value is O.Dict or value is O.SetObj or value is O.View:
		if _shown.has(value):
			return "[...]" if value is O.List else ("(...)" if value is O.Tuple else "{...}")
		_shown[value] = true
		var out: Variant = nested(_collection_repr.bind(value))
		_shown.erase(value)
		return out
	if value is O.Type:
		return "<class '%s'>" % type_path(value)
	if value is O.Exc:
		var items: Variant = _list_text(value.args)
		return items if items is Vector2i else "%s(%s)" % [value.cls.name, items]
	if value is O.RangeObj:
		var stop: int = value.start + value.step * value.count
		if value.d is Dictionary:
			stop = value.d.stop
		return "range(%d, %d%s)" % [value.start, stop, "" if value.step == 1 else ", %d" % value.step]
	if value is O.Func:
		return "<function %s at %s>" % [value.qualname, address(value)]
	if value is O.Native:
		if value.owner != null:
			return "<method '%s' of '%s' objects>" % [value.name, value.owner.name]
		return "<built-in function %s>" % value.name
	if value is O.Bound:
		if value.fn is O.Native:
			return "<built-in method %s of %s object at %s>" % [value.fn.name, type_name(value.me), address(value.me)]
		var me: Variant = repr_of(value.me)
		var name: String = value.fn.qualname if value.fn is O.Func else type_name(value.fn)
		return me if me is Vector2i else "<bound method %s of %s>" % [name, me]
	if value is O.Module:
		return "<module '%s'%s>" % [value.name, " (built-in)" if value.path == "" else " from '%s'" % value.path]
	if value is O.Slice:
		var parts: Variant = _list_text([value.start, value.stop, value.step])
		return parts if parts is Vector2i else "slice(%s)" % parts
	if value is O.Alias:
		return _alias_repr(value)
	if value is O.Generator:
		return "<generator object %s at %s>" % [value.qualname, address(value)]
	if value is O.Super:
		return "<super: %s, <%s object>>" % [builtin_repr(value.after), value.start.name]
	if value is O.Partial:
		var parts: Array = [repr_of(value.fn)]
		for item: Variant in value.args:
			parts.append(repr_of(item))
		for key: String in value.kw:
			parts.append("%s=%s" % [key, repr_of(value.kw[key])])
		return FAIL if exc != null or _failed else "functools.partial(%s)" % ", ".join(PackedStringArray(parts))
	if value.cls.show.is_valid():
		return value.cls.show.call(self, value)
	if is_same(value, O.DOTS):
		return "Ellipsis"
	if is_same(value, O.NOT_HANDLED):
		return "NotImplemented"
	return "<%s object at %s>" % [type_path(value.cls), address(value)]


func address(value: Variant) -> String:
	return "0x%016X" % identity(value)


## Jméno třídy i s modulem, u vestavěných jen jméno.
static func type_path(type: O.Type) -> String:
	return type.qualname if not type.module is String or type.module == "builtins" else type.module + "." + type.qualname


func _collection_repr(value: O.Obj) -> Variant:
	if value is O.Dict:
		var parts := PackedStringArray()
		if not work(value.m.size()):
			return FAIL
		for key: Variant in value.m.keys():
			var left: Variant = repr_of(value.original(key))
			var right: Variant = repr_of(value.m.get(key)) if not left is Vector2i else FAIL
			if right is Vector2i:
				return right
			parts.append("%s: %s" % [left, right])
		return _joined("{%s}", parts)
	if value is O.View:
		var items: Array = value.of.keys() if value.what == "keys" else (value.of.m.values() if value.what == "values" else view_items(value))
		var inside: Variant = _list_text(items)
		return inside if inside is Vector2i else "dict_%s([%s])" % [value.what, inside]
	if value is O.SetObj:
		var name: String = value.cls.name
		if value.m.is_empty():
			return name + "()"
		var inside: Variant = _list_text(set_values(value))
		if inside is Vector2i:
			return inside
		return "{%s}" % inside if value.cls == O.SET else "%s({%s})" % [name, inside]
	var out: Variant = _list_text(value.a)
	if out is Vector2i:
		return out
	if value is O.List:
		return "[" + out + "]"
	return "(" + out + (",)" if value.a.size() == 1 else ")")


## Prvky množiny v pořadí, v jakém se procházejí. Malá celá čísla řadí CPython podle velikosti, viz _int_order().
func set_values(value: O.SetObj) -> Array:
	var out: Array = value.m.values()
	if out.size() < 2 or out.size() > 5000 or not value.m.keys().all(func(key): return key is int):
		return out
	return _int_order(value)


## Napodobí tabulku množiny v CPythonu: celé číslo leží na místě hash % velikost, při shodě o kus dál.
func _int_order(value: O.SetObj) -> Array:
	var size := 8
	var table := {}
	var used := 0
	work(value.m.size() * 4)
	for key: int in value.m:
		_place_key(table, size, key)
		used += 1
		if used * 5 >= (size - 1) * 3:
			var wanted := used * (2 if used > 50000 else 4)
			while size <= wanted:
				size <<= 1
			var old := table
			table = {}
			var slots: Array = old.keys()
			slots.sort()
			for at: int in slots:
				_place_key(table, size, old[at])
	var places: Array = table.keys()
	places.sort()
	return places.map(func(at): return value.m[table[at]])


static func _place_key(table: Dictionary, size: int, key: int) -> void:
	var code := N.hash_int(key)
	var perturb := code
	var mask := size - 1
	var at := code & mask
	while true:
		if not table.has(at):
			break
		if at + 9 <= mask:
			var found := false
			for i in range(1, 10):
				if not table.has(at + i):
					at += i
					found = true
					break
			if found:
				break
		perturb = (perturb >> 5) & 0x7ffffffffffffff
		at = (at * 5 + 1 + perturb) & mask
	table[at] = key


func _joined(shape: String, parts: PackedStringArray) -> Variant:
	var text := ", ".join(parts)
	if not roomy_text(text.length()):
		return FAIL
	return shape[0] + text + shape[-1]


## repr prvků oddělené čárkou.
func _list_text(items: Array) -> Variant:
	var parts := PackedStringArray()
	if not work(items.size()):
		return FAIL
	for item: Variant in items:
		var text: Variant = str(item) if item is int else repr_of(item)
		if text is Vector2i:
			return text
		parts.append(text)
	var out := ", ".join(parts)
	return out if roomy_text(out.length()) else FAIL


func _alias_repr(value: O.Alias) -> Variant:
	if value.cls == O.TYPE_VAR:
		return value.args[0]
	var parts := PackedStringArray()
	for item: Variant in value.args:
		var text: Variant = "None" if item == null or item is O.Type and item == O.NONE else \
			(type_path(item) if item is O.Type else ("..." if is_same(item, O.DOTS) else repr_of(item)))
		if text is Vector2i:
			return text
		parts.append(text)
	if value.cls == O.UNION:
		return " | ".join(parts)
	var origin: Variant = value.origin
	return "%s[%s]" % [type_path(origin) if origin is O.Type else str(repr_of(origin)), ", ".join(parts)]


## Text v uvozovkách tak, jak ho vypisuje Python.
func quote(text: String) -> Variant:
	if not roomy_text(text.length()):
		return FAIL
	var mark := "\"" if text.contains("'") and not text.contains("\"") else "'"
	if _unprintable.search(text) == null:
		return mark + (text.replace("'", "\\'") if mark == "'" else text) + mark
	var out := PackedStringArray()
	if not work(text.length()):
		return FAIL
	for i in text.length():
		var c := text[i]
		var code := text.unicode_at(i)
		if c == mark or c == "\\":
			out.append("\\" + c)
		elif c == "\n":
			out.append("\\n")
		elif c == "\r":
			out.append("\\r")
		elif c == "\t":
			out.append("\\t")
		elif _unprintable.search(c) != null:
			out.append("\\x%02x" % code if code < 256 else "\\u%04x" % code)
		else:
			out.append(c)
	return mark + "".join(out) + mark


# ---------------------------------------------------------------- format()

## format(value, spec) vestavěných typů. __format__ hráče řeší volající.
func format_value(value: Variant, spec: String) -> Variant:
	if spec == "":
		return text_of(value)
	if value is O.Obj and not value is O.Value and not value is O.Type or value == null or value is Handle or value is Vector2 or value is O.Type:
		return fail("TypeError", "unsupported format string passed to %s.__format__" % type_name(value))
	var kind := type_name(value)
	value = plain(value)
	work(8)
	var found := _spec.search(spec)
	if found == null:
		return fail("ValueError", "Invalid format specifier '%s' for object of type '%s'" % [spec, kind])
	var fill := found.get_string(1)
	var align := found.get_string(2)
	var sign := found.get_string(3)
	var zero := found.get_string(6) != ""
	var width := _spec_number(found.get_string(7))
	var group := found.get_string(8)
	var places := _spec_number(found.get_string(9)) if found.get_start(9) >= 0 else -1
	var type := found.get_string(10)
	if width < 0 or places > 2147483647 or places < -1:
		return fail("ValueError", "Too many decimal digits in format string")
	if zero:
		if fill == "" and align == "":
			align = "=" if not value is String else "<"
		if fill == "":
			fill = "0"
	if fill == "":
		fill = " "
	if value is String:
		return _format_text(value, kind, fill, align, sign, found.get_string(5), width, group, places, type)
	var number: Variant = int(value) if value is bool else value
	if value is bool and type == "":
		number = int(value)
	var prefix := ""
	var digits := ""
	var negative := false
	if number is float or type in ["e", "E", "f", "F", "g", "G", "%"]:
		if type != "" and not type in "eEfFgGn%":
			return fail("ValueError", "Unknown format code '%s' for object of type '%s'" % [type, kind])
		var real: Variant = N.to_float(self, number)
		if real is Vector2i:
			return FAIL
		if type == "%":
			real *= 100.0
		if places > 400:
			if not roomy_text(places) or not work(places):
				return FAIL
		work(16)
		negative = real < 0.0 or real == 0.0 and 1.0 / real < 0.0
		digits = float_digits(absf(real), type, places, found.get_string(5) != "")
		if found.get_string(4) != "" and negative and digits.trim_suffix("%").replace("0", "").replace(".", "") == "":
			negative = false
	else:
		if places >= 0:
			return fail("ValueError", "Precision not allowed in integer format specifier")
		if type == "c":
			if sign != "":
				return fail("ValueError", "Sign not allowed with integer format specifier 'c'")
			if not number is int or number < 0 or number > 0x10ffff:
				return fail("OverflowError", "%c arg not in range(0x110000)")
			return _pad(String.chr(number), width, align if align != "" else "<", fill)
		if type == "s":
			return fail("ValueError", "Unknown format code 's' for object of type '%s'" % kind)
		if group == "," and type in ["b", "o", "x", "X"]:
			return fail("ValueError", "Cannot specify ',' with '%s'." % type)
		negative = N.compare(number, 0) < 0
		if type in ["b", "o", "x", "X"]:
			digits = N.based(number, {"b": 2, "o": 8, "x": 16, "X": 16}[type]).trim_prefix("-")
			if type == "X":
				digits = digits.to_upper()
			if found.get_string(5) != "":
				prefix = "0" + type
		else:
			var text: Variant = N.int_text(self, number)
			if text is Vector2i:
				return FAIL
			digits = text.trim_prefix("-")
	var lead := ("-" if negative else ("" if sign == "-" else sign)) + prefix
	if align == "":
		align = ">"
	if group != "":
		var every := 4 if type in ["b", "o", "x", "X"] else 3
		var inside := width - lead.length() if align == "=" and fill == "0" else 0
		digits = _grouped(digits, group, every, inside)
	if align == "=":
		if not roomy_text(width):
			return FAIL
		return lead + fill.repeat(maxi(width - lead.length() - digits.length(), 0)) + digits
	return _pad(lead + digits, width, align, fill)


static func _spec_number(text: String) -> int:
	return text.to_int() if text.length() < 19 else -2


func _format_text(value: String, kind: String, fill: String, align: String, sign: String, sharp: String, width: int, group: String, places: int, type: String) -> Variant:
	if type != "" and type != "s":
		return fail("ValueError", "Unknown format code '%s' for object of type '%s'" % [type, kind])
	if sign != "":
		return fail("ValueError", "Sign not allowed in string format specifier" if sign != " " else "Space not allowed in string format specifier")
	if sharp != "":
		return fail("ValueError", "Alternate form (#) not allowed in string format specifier")
	if group != "":
		return fail("ValueError", "Cannot specify '%s' with 's'." % group)
	if align == "=":
		return fail("ValueError", "'=' alignment not allowed in string format specifier")
	return _pad(value if places < 0 else value.left(places), width, align if align != "" else "<", fill)


func _pad(text: String, width: int, align: String, fill: String) -> Variant:
	var rest := width - text.length()
	if rest <= 0:
		return text
	if not roomy_text(width):
		return FAIL
	var left := rest if align == ">" else (rest >> 1 if align == "^" else 0)
	return fill.repeat(left) + text + fill.repeat(rest - left)


## Oddělí skupiny číslic; at_least doplní nuly i s oddělovači ({:08,}).
static func _grouped(digits: String, mark: String, every: int, at_least: int) -> String:
	var end := digits.length()
	for i in digits.length():
		if not digits[i] in "0123456789abcdefABCDEF" or digits[i] in "eE" and every == 3:
			end = i
			break
	var whole := digits.left(end)
	var rest := digits.substr(end)
	while true:
		var parts := PackedStringArray()
		var at := whole.length()
		while at > every:
			parts.insert(0, whole.substr(at - every, every))
			at -= every
		parts.insert(0, whole.left(at))
		var out := mark.join(parts) + rest
		if out.length() >= at_least or whole == "":
			return out
		if at == every and out.length() + 1 == at_least:
			whole = "0" + whole
			continue
		whole = "0" + whole
	return digits


## Číslice nezáporného čísla podle typu formátu.
static func float_digits(value: float, type: String, places: int, sharp := false) -> String:
	if not is_finite(value):
		var name := "nan" if is_nan(value) else "inf"
		return (name.to_upper() if type in ["E", "F", "G"] else name) + ("%" if type == "%" else "")
	match type:
		"f", "F", "%":
			return fixed(value, places if places >= 0 else 6) + ("." if sharp and places == 0 else "") + ("%" if type == "%" else "")
		"e", "E":
			var out := _scientific(value, places if places >= 0 else 6, sharp)
			return out.to_upper() if type == "E" else out
	if type == "" and places < 0:
		var plain_text := N.float_text(value)
		return plain_text
	var count := 6 if places < 0 else maxi(places, 1)
	var decimal := _rounded(value, count)
	var point: int = decimal[1]
	var digits: String = decimal[0]
	var out := ""
	if point < -3 or point > count or type == "" and point == count:
		out = _scientific(value, count - 1, sharp)
		if not sharp:
			var cut := out.find("e")
			var body := out.left(cut)
			if body.contains("."):
				body = body.rstrip("0").rstrip(".")
			out = body + out.substr(cut)
	else:
		digits = digits.rpad(count, "0")
		out = "0." + "0".repeat(-point) + digits if point <= 0 else digits.left(point) + "." + digits.substr(point)
		if not sharp:
			out = out.rstrip("0").rstrip(".")
			if type == "" and not out.contains("."):
				out += ".0"
	return out.to_upper() if type == "G" else out


## [číslice, pozice tečky] zaokrouhlené na count platných číslic, polovina k sudé.
static func _rounded(value: float, count: int) -> Array:
	if value == 0.0:
		return ["0", 1]
	var parts := Num._bits(value)
	return Num.round_digits(Num.exact_digits(parts[0], parts[1]), count, true)


static func _scientific(value: float, places: int, sharp: bool) -> String:
	var decimal := _rounded(value, places + 1)
	var digits: String = decimal[0].rpad(places + 1, "0")
	var exponent: int = decimal[1] - 1
	return "%s%s%se%s%02d" % [digits[0], "." if places > 0 or sharp else "", digits.substr(1, places), "-" if exponent < 0 else "+", absi(exponent)]


## Nezáporné číslo na daný počet desetinných míst.
static func fixed(value: float, places: int) -> String:
	var digits := "0"
	var point := 1
	if value != 0.0:
		var parts := Num._bits(value)
		var exact := Num.exact_digits(parts[0], parts[1])
		var count: int = exact[1] + places
		if count > 0:
			exact = Num.round_digits(exact, count, true)
			digits = exact[0]
			point = exact[1]
		elif count == 0 and exact[0] > "5":
			digits = "1"
			point = 1 - places
	var whole := digits.left(point).rpad(point, "0") if point > 0 else "0"
	if places == 0:
		return whole
	var rest := digits.substr(point) if point > 0 else "0".repeat(-point) + digits
	return whole + "." + rest.left(places).rpad(places, "0")


# ---------------------------------------------------------------- str.format a %

## Hodnota podle __format__ hráče nebo vestavěného formátu.
func formatted(value: Variant, spec: String) -> Variant:
	var fn: Variant = hook(value, "__format__")
	if fn != null:
		var out: Variant = call_now(fn, [value, spec])
		return out if out is Vector2i or out is String else fail("TypeError", "__format__ must return a str, not %s" % type_name(out))
	return format_value(value, spec)


func converted(value: Variant, how: String) -> Variant:
	match how:
		"r":
			return repr_of(value)
		"s":
			return text_of(value)
		"a":
			var text: Variant = repr_of(value)
			return text if text is Vector2i else ascii(text)
	return value


static func ascii(text: String) -> String:
	var out := ""
	for i in text.length():
		var code := text.unicode_at(i)
		out += text[i] if code < 128 else ("\\x%02x" % code if code < 256 else ("\\u%04x" % code if code < 65536 else "\\U%08x" % code))
	return out


## "...".format(*args, **kw); state počítá automaticky číslovaná pole.
func format_text(template: String, args: Array, kw: Variant, state := [0, ""], level := 0) -> Variant:
	if level > 2:
		return fail("ValueError", "Max string recursion exceeded")
	if not work(template.length() >> 2):
		return FAIL
	var out := PackedStringArray()
	var at := 0
	var size := template.length()
	while at < size:
		var next := at
		while next < size and template[next] != "{" and template[next] != "}":
			next += 1
		out.append(template.substr(at, next - at))
		if next >= size:
			break
		var c := template[next]
		if template.substr(next, 2) == c + c:
			out.append(c)
			at = next + 2
			continue
		if c == "}":
			return fail("ValueError", "Single '}' encountered in format string")
		var open := 1
		var end := next + 1
		while end < size and open > 0:
			open += int(template[end] == "{") - int(template[end] == "}")
			end += 1
		if open > 0:
			return fail("ValueError", "Single '{' encountered in format string" if next == size - 1 else "expected '}' before end of string")
		var text: Variant = _format_field(template.substr(next + 1, end - next - 2), args, kw, state, level)
		if text is Vector2i:
			return text
		out.append(text)
		at = end
	var joined := "".join(out)
	return joined if roomy_text(joined.length()) else FAIL


func _format_field(field: String, args: Array, kw: Variant, state: Array, level: int) -> Variant:
	var end := 0
	var square := false
	while end < field.length() and (square or not field[end] in "!:"):
		square = field[end] == "[" or square and field[end] != "]"
		end += 1
	var path := field.left(end)
	var rest := field.substr(end)
	var conversion := ""
	if rest.begins_with("!"):
		conversion = rest.substr(1, 1)
		if not conversion in ["r", "s", "a"]:
			return fail("ValueError", "Unknown conversion specifier %s" % conversion if conversion != "" else "end of string while looking for conversion specifier")
		rest = rest.substr(2)
	var spec: Variant = rest.trim_prefix(":")
	var name_end := 0
	while name_end < path.length() and not path[name_end] in ".[":
		name_end += 1
	var name := path.left(name_end)
	if name == "" or name.is_valid_int() and not name.begins_with("-"):
		var mode := "auto" if name == "" else "manual"
		if state[1] != "" and state[1] != mode:
			return fail("ValueError", "cannot switch from %s to %s" % (["automatic field numbering", "manual field specification"] if mode == "manual" else ["manual field specification", "automatic field numbering"]))
		state[1] = mode
	var value: Variant
	if name == "" or name.is_valid_int() and not name.begins_with("-"):
		var i: int = state[0] if name == "" else name.to_int()
		if name == "":
			state[0] += 1
		if i >= args.size():
			return fail("IndexError", "Replacement index %d out of range for positional args tuple" % i)
		value = args[i]
	elif kw is O.Obj:
		value = item(kw, name)
	elif kw is Dictionary and kw.has(name):
		value = kw[name]
	else:
		return fail("KeyError", name)
	path = path.substr(name_end)
	while path != "" and not value is Vector2i:
		if path[0] == ".":
			var stop := 1
			while stop < path.length() and not path[stop] in ".[":
				stop += 1
			value = settle(attribute(value, path.substr(1, stop - 1)))
			path = path.substr(stop)
		else:
			var stop := path.find("]")
			if stop < 0:
				return fail("ValueError", "Missing ']' in format string")
			var key := path.substr(1, stop - 1)
			value = item(value, key.to_int() if key.is_valid_int() else key)
			path = path.substr(stop + 1)
	if value is Vector2i:
		return value
	if conversion != "":
		value = converted(value, conversion)
	if not value is Vector2i and spec.contains("{"):
		spec = format_text(spec, args, kw, state, level + 1)
	return FAIL if value is Vector2i or spec is Vector2i else formatted(value, spec)


## VIRTUAL (py_operators.gd): value[key] hned.
func item(_value: Variant, _key: Variant) -> Variant:
	return FAIL


## text % args
func percent(template: String, args: Variant) -> Variant:
	if not work(template.length() >> 2):
		return FAIL
	var values: Array = args.a if args is O.Tuple else [args]
	var used := 0
	var named := false
	var out := PackedStringArray()
	var at := 0
	while true:
		var next := template.find("%", at)
		if next < 0:
			out.append(template.substr(at))
			break
		out.append(template.substr(at, next - at))
		var found := _percent.search(template, next)
		var type := found.get_string(5)
		at = found.get_end()
		if type == "%":
			out.append("%")
			continue
		if type == "":
			return fail("ValueError", "incomplete format")
		if not type in "srdiufFeEgGxXoca":
			return fail("ValueError", "unsupported format character '%s' (0x%x) at index %d" % [type, type.unicode_at(0), found.get_end() - 1])
		var flags := found.get_string(2)
		var sizes := [found.get_string(3), found.get_string(4)]
		for i in 2:
			if sizes[i] == "*":
				if used >= values.size():
					return fail("TypeError", "not enough arguments for format string")
				if not values[used] is int:
					return fail("TypeError", "* wants int")
				sizes[i] = values[used]
				used += 1
			else:
				sizes[i] = sizes[i].to_int() if sizes[i] != "" else (0 if i == 0 or found.get_string().contains(".") else -1)
		if sizes[0] < 0:
			flags += "-"
			sizes[0] = -sizes[0]
		var value: Variant
		if found.get_start(1) >= 0:
			if not args is O.Dict:
				return fail("TypeError", "format requires a mapping")
			named = true
			value = item(args, found.get_string(1))
			if value is Vector2i:
				return value
		elif used < values.size():
			value = values[used]
			used += 1
		else:
			return fail("TypeError", "not enough arguments for format string")
		var text: Variant = _percent_value(value, type, flags, sizes[0], sizes[1])
		if text is Vector2i:
			return text
		out.append(text)
	if used < values.size() and not named and not (args is O.Dict):
		return fail("TypeError", "not all arguments converted during string formatting")
	var joined := "".join(out)
	return joined if roomy_text(joined.length()) else FAIL


func _percent_value(value: Variant, type: String, flags: String, width: int, places: int) -> Variant:
	var align := "<" if flags.contains("-") else ">"
	if type in "sra":
		var text: Variant = converted(value, type)
		return text if text is Vector2i else _pad(text if places < 0 else text.left(places), width, align, " ")
	value = plain(value)
	if type == "c":
		if value is String and value.length() == 1:
			return _pad(value, width, align, " ")
		if not is_int(value):
			return fail("TypeError", "%c requires int or char")
		return _pad(String.chr(value), width, align, " ")
	var number := is_int(value) or value is float
	if type in "diu" and not number:
		return fail("TypeError", "%%%s format: a real number is required, not %s" % [type, type_name(value)])
	if type in "xXo" and not is_int(value):
		return fail("TypeError", "%%%s format: an integer is required, not %s" % [type, type_name(value)])
	if not number:
		return fail("TypeError", "must be real number, not %s" % type_name(value))
	var spec := "+" if flags.contains("+") else (" " if flags.contains(" ") else "")
	if type in "diuxXo":
		if value is float:
			if not is_finite(value):
				return fail("ValueError" if is_nan(value) else "OverflowError", "cannot convert float %s to integer" % ("NaN" if is_nan(value) else "infinity"))
			value = N.from_float(value)
		var digits: Variant = format_value(value, spec + ("#" if flags.contains("#") and type in "xXo" else "") + ("d" if type in "diu" else type))
		if digits is Vector2i:
			return digits
		var at := 1 if digits[0] in "+- " else 0
		digits = digits.left(at) + "0".repeat(maxi(places - digits.length() + at, 0)) + digits.substr(at)
		if flags.contains("0") and align == ">" and places < 0:
			return digits.left(at) + "0".repeat(maxi(width - digits.length(), 0)) + digits.substr(at)
		return _pad(digits, width, align, " ")
	if flags.contains("0") and align == ">":
		spec += "0"
		return format_value(value, "%s%d.%d%s" % [spec, width, 6 if places < 0 else places, type])
	return format_value(value, "%s%s%d.%d%s" % [align, spec, width, 6 if places < 0 else places, type])

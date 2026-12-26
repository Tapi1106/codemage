extends RefCounted
## Modul json: převod hodnot na text a zpět tak, jak ho píše CPython.

const O := preload("res://scripts/systems/lang/py_objects.gd")
const N := preload("res://scripts/systems/lang/py_numbers.gd")
const FAIL := O.FAIL
const OPTIONS: Array[String] = ["indent", "sort_keys", "ensure_ascii", "separators", "default", "skipkeys", "allow_nan", "cls", "check_circular"]
const ESCAPES := {"\"": "\\\"", "\\": "\\\\", "\n": "\\n", "\r": "\\r", "\t": "\\t", "\b": "\\b", "\f": "\\f"}
const UNESCAPES := {"\"": "\"", "\\": "\\", "/": "/", "n": "\n", "r": "\r", "t": "\t", "b": "\b", "f": "\f"}


static func content() -> Dictionary:
	return {
		"dumps": O.native("dumps", _dumps, 1, 1, OPTIONS),
		"loads": O.native("loads", _loads, 1, 1, ["cls", "object_hook", "parse_float", "parse_int", "object_pairs_hook"]),
	}


## Vlastní cls=... má poslední slovo: vyrobí se a zavolá se jeho encode().
static func _dumps(rt: Object, args: Array, kw: Variant) -> Variant:
	var options: Dictionary = kw.duplicate() if kw != null else {}
	var encoder: Variant = options.get("cls")
	options.erase("cls")
	if encoder == null:
		return Writer.new(rt, options).start(args[0])
	var made: Variant = rt.call_now(encoder, [], options)
	return made if made is Vector2i else rt.call_method(made, "encode", [args[0]])


class Writer extends RefCounted:
	static var special := RegEx.create_from_string("[\"\\\\\\x00-\\x1f]")

	var rt: Object
	var indent: Variant = null
	var comma := ", "
	var colon := ": "
	var options: Dictionary
	var parts := PackedStringArray()
	var open := {}

	func _init(runtime: Object, kw: Dictionary) -> void:
		rt = runtime
		options = kw
		indent = kw.get("indent")
		if indent is int:
			indent = " ".repeat(clampi(indent, 0, 100))
		if indent != null:
			comma = ","
		if kw.get("separators") != null:
			var pair: Variant = rt.collect(kw.separators)
			if pair is Array and pair.size() == 2:
				comma = pair[0]
				colon = pair[1]

	func start(value: Variant) -> Variant:
		if not put(value, 0):
			return FAIL
		var out := "".join(parts)
		return out if rt.roomy_text(out.length()) else FAIL

	func line(level: int) -> void:
		if indent != null:
			parts.append("\n" + indent.repeat(level))

	func put(value: Variant, level: int) -> bool:
		if not rt.work(8):
			return false
		value = rt.plain(value) if not value is O.Obj or value is O.Value else value
		if value is String:
			parts.append(text(value))
		elif value == null:
			parts.append("null")
		elif value is bool:
			parts.append("true" if value else "false")
		elif value is int:
			parts.append(str(value))
		elif value is float:
			if not is_finite(value) and options.has("allow_nan") and not options.allow_nan:
				rt.fail("ValueError", "Out of range float values are not JSON compliant")
				return false
			parts.append(N.float_text(value) if is_finite(value) else ("NaN" if is_nan(value) else ("Infinity" if value > 0 else "-Infinity")))
		elif value is PackedInt32Array:
			parts.append(str(rt.repr_of(value)))
		else:
			if open.has(value):
				rt.fail("ValueError", "Circular reference detected")
				return false
			open[value] = true
			var done: Variant = rt.nested(_collection.bind(value, level))
			open.erase(value)
			return done is bool and done
		return true

	func _collection(value: Variant, level: int) -> bool:
		if value is O.List or value is O.Tuple:
			if value.a.is_empty():
				parts.append("[]")
				return true
			parts.append("[")
			for i in value.a.size():
				if i > 0:
					parts.append(comma)
				line(level + 1)
				if not put(value.a[i], level + 1):
					return false
			line(level)
			parts.append("]")
			return true
		if value is O.Dict:
			return _dict(value, level)
		if options.get("default") == null:
			var number: Variant = value.d.get("_value_") if value is O.Obj and value.d is Dictionary else null
			if number is int and rt.type_of(value).library:
				return put(number, level)
			rt.fail("TypeError", "Object of type %s is not JSON serializable" % rt.type_name(value), value)
			return false
		var out: Variant = rt.call_now(options["default"], [value])
		return not out is Vector2i and put(out, level)

	func _dict(value: O.Dict, level: int) -> bool:
		if value.m.is_empty():
			parts.append("{}")
			return true
		var keys: Variant = value.keys()
		if options.has("sort_keys") and options.sort_keys:
			keys = load("res://scripts/systems/lang/py_type_list.gd").sorted(rt, keys, null)
			if keys is Vector2i:
				return false
		parts.append("{")
		var first := true
		for key: Variant in keys:
			var name: Variant = rt.plain(key)
			if name is bool or name == null:
				name = {true: "true", false: "false", null: "null"}[name]
			elif name is int or name is float or name is PackedInt32Array:
				name = rt.repr_of(name)
			elif not name is String:
				if options.has("skipkeys") and options.skipkeys:
					continue
				rt.fail("TypeError", "keys must be str, int, float, bool or None, not %s" % rt.type_name(name))
				return false
			if not first:
				parts.append(comma)
			first = false
			line(level + 1)
			parts.append(text(name) + colon)
			if not put(rt.dict_get(value, key), level + 1):
				return false
		line(level)
		parts.append("}")
		return true

	func text(value: String) -> String:
		rt.work(value.length() >> 2)
		if special.search(value) != null:
			var out := PackedStringArray()
			for i in value.length():
				var c := value[i]
				out.append(ESCAPES[c] if ESCAPES.has(c) else ("\\u%04x" % value.unicode_at(i) if value.unicode_at(i) < 32 else c))
			value = "".join(out)
		if not options.has("ensure_ascii") or options.ensure_ascii:
			if value.to_utf8_buffer().size() != value.length():
				var out := PackedStringArray()
				for i in value.length():
					var code := value.unicode_at(i)
					out.append(value[i] if code < 128 else ("\\u%04x" % code if code < 65536 else "\\u%04x\\u%04x" % [0xd800 + ((code - 65536) >> 10), 0xdc00 + ((code - 65536) & 1023)]))
				value = "".join(out)
		return "\"" + value + "\""


# ---------------------------------------------------------------- čtení

static func _loads(rt: Object, args: Array, kw: Variant) -> Variant:
	var text: Variant = rt.plain(args[0])
	if not text is String:
		return rt.fail("TypeError", "the JSON object must be str, bytes or bytearray, not %s" % rt.type_name(text))
	if not rt.work(16 + text.length() * 2):
		return FAIL
	var reader := Reader.new()
	reader.rt = rt
	reader.text = text
	reader.hook = kw.get("object_hook") if kw != null else null
	reader.space()
	var out: Variant = reader.value()
	if out is Vector2i:
		return out
	reader.space()
	return out if reader.at >= text.length() else reader.wrong("Extra data", reader.at)


class Reader extends RefCounted:
	static var number := RegEx.create_from_string("(-?(?:0|[1-9][0-9]*))(\\.[0-9]+)?([eE][-+]?[0-9]+)?")

	var rt: Object
	var text := ""
	var at := 0
	var hook: Variant = null

	func wrong(message: String, place: int) -> Variant:
		var module: Variant = rt.import_module("json")
		if module is Vector2i:
			return module
		var error: Variant = rt.call_now(module.d.JSONDecodeError, [message, text, place])
		if error is O.Exc:
			rt.exc = error
		return FAIL

	func space() -> void:
		while at < text.length() and text[at] in " \t\n\r":
			at += 1

	func value() -> Variant:
		if at >= text.length():
			return wrong("Expecting value", at)
		var c := text[at]
		if c == "\"":
			at += 1
			return string()
		if c == "[" or c == "{":
			at += 1
			return rt.nested(array if c == "[" else object)
		for word: Array in [["null", null], ["true", true], ["false", false], ["NaN", NAN], ["Infinity", INF], ["-Infinity", -INF]]:
			if text.substr(at, word[0].length()) == word[0]:
				at += word[0].length()
				return word[1]
		var found: RegExMatch = number.search(text, at) if c in "-0123456789" else null
		if found == null or found.get_start() != at:
			return wrong("Expecting value", at)
		at = found.get_end()
		if found.get_string(2) == "" and found.get_string(3) == "":
			return N.parse_int(found.get_string(1))
		return N.parse_float(found.get_string())

	func string() -> Variant:
		var begin := at - 1
		var out := PackedStringArray()
		while true:
			var end := at
			while end < text.length() and text[end] != "\"" and text[end] != "\\" and text.unicode_at(end) >= 32:
				end += 1
			out.append(text.substr(at, end - at))
			if end >= text.length():
				return wrong("Unterminated string starting at", begin)
			at = end + 1
			if text[end] == "\"":
				return "".join(out)
			if text[end] != "\\":
				return wrong("Invalid control character at", end)
			var c := text.substr(at, 1)
			if c == "u":
				var code := text.substr(at + 1, 4)
				if code.length() != 4 or not code.is_valid_hex_number():
					return wrong("Invalid \\uXXXX escape", at)
				var unit := code.hex_to_int()
				at += 5
				if unit >= 0xd800 and unit < 0xdc00 and text.substr(at, 2) == "\\u":
					unit = 65536 + ((unit - 0xd800) << 10) + (text.substr(at + 2, 4).hex_to_int() - 0xdc00)
					at += 6
				out.append(String.chr(unit))
			elif UNESCAPES.has(c):
				out.append(UNESCAPES[c])
				at += 1
			else:
				return wrong("Invalid \\escape", end)
		return FAIL

	func array() -> Variant:
		var out: Array = []
		space()
		if text.substr(at, 1) == "]":
			at += 1
			return O.list(out)
		while true:
			space()
			var item: Variant = value()
			if item is Vector2i:
				return item
			out.append(item)
			space()
			var c := text.substr(at, 1)
			at += 1
			if c == "]":
				return rt.new_list(out)
			if c != ",":
				return wrong("Expecting ',' delimiter", at - 1)
		return FAIL

	func object() -> Variant:
		var out := O.dict()
		space()
		if text.substr(at, 1) != "}":
			while true:
				space()
				if text.substr(at, 1) != "\"":
					return wrong("Expecting property name enclosed in double quotes", at)
				at += 1
				var key: Variant = string()
				if key is Vector2i:
					return key
				space()
				if text.substr(at, 1) != ":":
					return wrong("Expecting ':' delimiter", at)
				at += 1
				space()
				var item: Variant = value()
				if item is Vector2i:
					return item
				rt.dict_set(out, key, item)
				space()
				var c := text.substr(at, 1)
				at += 1
				if c == "}":
					break
				if c != ",":
					return wrong("Expecting ',' delimiter", at - 1)
		else:
			at += 1
		return out if hook == null else rt.call_now(hook, [out])

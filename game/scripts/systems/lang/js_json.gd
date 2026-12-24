extends RefCounted
## JSON.stringify a JSON.parse se stejnými výsledky a chybami jako v Node.

const V := preload("res://scripts/systems/lang/js_values.gd")
const BLANK := " \t\n\r"
const ESCAPES := {'"': '"', "\\": "\\", "/": "/", "b": "\b", "f": "\f", "n": "\n", "r": "\r", "t": "\t"}

var _rt
var _path: Array = []               ## [objekt, klíč, pod kterým je v předchozím]
var _step := ""                     ## odsazení jedné úrovně
var _replacer: V.JsFunction
var _only: Variant = null           ## vypsané klíče, když je druhý argument pole
var _size := 0
var _text := ""
var _i := 0


# ---------------------------------------------------------------- zápis

static func stringify(rt, args: Array) -> Variant:
	var writer := new()
	writer._rt = rt
	var filter: Variant = args[1] if args.size() > 1 else null
	if filter is V.JsFunction:
		writer._replacer = filter
	elif filter is V.JsArray:
		writer._only = []
		for item in rt.iterate_all(filter):
			if (item is String or item is float) and not rt.to_text(item) in writer._only:
				writer._only.append(rt.to_text(item))
	var indent: Variant = args[2] if args.size() > 2 else null
	if indent is float:
		writer._step = " ".repeat(clampi(rt.to_whole(indent), 0, 10))
	elif indent is String:
		writer._step = indent.left(10)
	var holder: Variant = null
	if writer._replacer != null:
		holder = rt.new_object()
		holder.props[""] = args[0] if not args.is_empty() else null
	var out: Variant = writer._write(holder, "", args[0] if not args.is_empty() else null, "")
	return null if rt._failed else out


static func quote(text: String) -> String:
	var out := text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t") \
		.replace("\b", "\\b").replace("\f", "\\f")
	for i in range(out.length() - 1, -1, -1):
		var code := out.unicode_at(i)
		if code < 32:
			out = out.left(i) + "\\u%04x" % code + out.substr(i + 1)
	return '"%s"' % out


## Text hodnoty, nebo null, když se hodnota vynechává (undefined a funkce).
func _write(holder: Variant, key: String, value: Variant, indent: String) -> Variant:
	if not _rt.tick():
		return null
	if value is V.JsObject:
		var own: Variant = _rt.get_member(value, "toJSON")
		if own is V.JsFunction:
			value = _rt.call_function(own, value, [key])
	elif value is PackedInt32Array:
		_rt.throw_js("TypeError", "Do not know how to serialize a BigInt", "BigInt do JSON zapsat nejde.", "A BigInt cannot be written as JSON.", "Převeď ho na text: String(x).", "Convert it to a text: String(x).")
	if _replacer != null:
		value = _rt.call_function(_replacer, holder, [key, value])
	if _rt._failed:
		return null
	match typeof(value):
		TYPE_NIL, TYPE_STRING_NAME:
			return null
		TYPE_STRING:
			return _measure(quote(value))
		TYPE_FLOAT:
			return V.Num.to_text(value) if is_finite(value) else "null"
		TYPE_BOOL, TYPE_VECTOR2I:
			return _rt.to_text(value)
	if value is V.JsFunction:
		return null
	if not value is V.JsObject:
		return "{}"
	for i in _path.size():
		if is_same(_path[i][0], value):
			_circular(i, key)
			return null
	_path.append([value, key])
	var out: Variant = _rt.nested(5, _structure.bind(value, indent)) if _rt.enter_structure() else null
	_rt.leave_structure()
	_path.pop_back()
	return out


func _structure(value: V.JsObject, indent: String) -> Variant:
	var inner := indent + _step
	var parts := PackedStringArray()
	var is_list := value is V.JsArray
	if is_list:
		for i in value.items.size():
			var part: Variant = _write(value, str(i), _rt.item_at(value.items, i), inner)
			if _rt._failed:
				return null
			parts.append(part if part != null else "null")
	else:
		for key: String in (_only if _only != null else _rt.own_keys(value)):
			var part: Variant = _write(value, key, _rt.get_member(value, key), inner)
			if _rt._failed:
				return null
			if part != null:
				parts.append(_measure(quote(key)) + (": " if not _step.is_empty() else ":") + part)
	var marks := "[]" if is_list else "{}"
	if parts.is_empty():
		return marks
	if _step.is_empty():
		return marks[0] + ",".join(parts) + marks[1]
	_size += parts.size() * inner.length()
	return "%s\n%s%s\n%s%s" % [marks[0], inner, (",\n" + inner).join(parts), indent, marks[1]]


## Opakované vložení téhož objektu může text rozrůst mnohonásobně, proto se délka hlídá průběžně.
func _measure(part: String) -> String:
	_size += part.length()
	if _size > _rt.MAX_TEXT:
		_rt.abort("Text je příliš dlouhý.", "The text is too long.")
	return part


func _circular(from: int, key: String) -> void:
	var lines := ["Converting circular structure to JSON", "    --> starting at object with constructor " + _constructor(_path[from][0])]
	var middle := range(from + 1, _path.size())
	for n in middle.size():
		if middle.size() > 3 and n > 1 and n < middle.size() - 1:
			if n == 2:
				lines.append("    |     ...")
			continue
		lines.append("    |     %s -> object with constructor %s" % [_place(middle[n] - 1, _path[middle[n]][1]), _constructor(_path[middle[n]][0])])
	lines.append("    --- %s closes the circle" % _place(_path.size() - 1, key))
	_rt.throw_js("TypeError", "\n".join(lines), "Objekt obsahuje sám sebe, do JSON ho zapsat nejde.", "The object contains itself, so it cannot be written as JSON.")


func _place(owner: int, key: String) -> String:
	return "index " + key if _path[owner][0] is V.JsArray else "property '%s'" % key


func _constructor(object: V.JsObject) -> String:
	return "'%s'" % _rt.Inspect.class_name_of(_rt, object)


# ---------------------------------------------------------------- čtení

static func parse(rt, args: Array) -> Variant:
	var reader := new()
	reader._rt = rt
	reader._text = rt.to_text(args[0] if not args.is_empty() else null)
	if rt._failed:
		return null
	rt.charge(reader._text.length() * 4)
	var out: Variant = reader._read()
	reader._skip()
	if not rt._failed and reader._i < reader._text.length():
		reader._fail("Unexpected non-whitespace character after JSON")
	if args.size() > 1 and args[1] is V.JsFunction and not rt._failed:
		var holder: V.JsObject = rt.new_object()
		holder.props[""] = out
		out = _revive(rt, holder, "", args[1])
	return null if rt._failed else out


## Druhý argument JSON.parse: funkce dostane každou hodnotu od nejhlubší a vrátí její náhradu.
static func _revive(rt, holder: V.JsObject, key: String, change: V.JsFunction) -> Variant:
	var value: Variant = rt.get_member(holder, key)
	if value is V.JsObject and rt.tick():
		for inner in rt.own_keys(value):
			var made: Variant = rt.nested(6, _revive.bind(rt, value, inner, change))
			if rt._failed:
				return null
			if made == null:
				rt.delete_member(value, inner)
			else:
				rt.set_member(value, inner, made)
	return rt.call_function(change, holder, [key, value])


func _skip() -> void:
	while _i < _text.length() and BLANK.contains(_text[_i]):
		_i += 1


func _peek() -> String:
	_skip()
	return _text[_i] if _i < _text.length() else ""


## Bez zprávy ohlásí nečekaný znak.
func _fail(message := "") -> void:
	if _rt._failed:
		return
	if not message.is_empty():
		message += " at position %d (line %d column %d)" % [_i, _text.count("\n", 0, _i) + 1 if _i > 0 else 1, _i - _text.rfind("\n", _i - 1) if _i > 0 else 1]
	elif _i >= _text.length():
		message = "Unexpected end of JSON input"
	else:
		var shown := '"%s"' % _text
		if _text in ["undefined", "[object Object]", "NaN", "Infinity"]:
			_rt.throw_js("SyntaxError", shown + " is not valid JSON", "JSON.parse čeká text, dostalo %s." % _text, "JSON.parse expects a text, got %s." % _text)
			return
		if _text.length() > 20:
			shown = '%s"%s"%s' % ["..." if _i > 10 else "", _text.substr(maxi(_i - 10, 0), mini(_i, 10) + 10), "..." if _i + 10 < _text.length() else ""]
		message = "Unexpected token '%s', %s is not valid JSON" % [_text[_i], shown]
	_rt.throw_js("SyntaxError", message, "Text není platný JSON (znak %d)." % (_i + 1), "The text is not valid JSON (character %d)." % (_i + 1),
		"Klíče i texty patří do uvozovek \" a za poslední položkou nesmí být čárka.", "Put keys and texts in double quotes \" and no comma after the last item.")


func _read() -> Variant:
	if not _rt.tick():
		return null
	var c := _peek()
	match c:
		"{", "[":
			var out: Variant = null
			if _rt.enter_structure():
				out = _rt.nested(5, _read_object if c == "{" else _read_array)
			_rt.leave_structure()
			return out
		'"':
			return _read_text()
		"t":
			return _word("true", true)
		"f":
			return _word("false", false)
		"n":
			return _word("null", V.NULL)
	if c == "-" or (c >= "0" and c <= "9" and not c.is_empty()):
		return _read_number()
	_fail()
	return null


func _word(word: String, value: Variant) -> Variant:
	for c in word:
		if _i >= _text.length() or _text[_i] != c:
			_fail()
			return null
		_i += 1
	return value


func _read_array() -> Variant:
	_i += 1
	var items := []
	if _peek() == "]":
		_i += 1
		return _rt.new_array(items)
	while true:
		items.append(_read())
		var c := _peek()
		if _rt._failed or not _rt.fits_items(items.size()):
			return null
		if c == "]":
			_i += 1
			return _rt.new_array(items)
		if c != ",":
			_fail("Expected ',' or ']' after array element in JSON")
			return null
		_i += 1
	return null


func _read_object() -> Variant:
	_i += 1
	var out: V.JsObject = _rt.new_object()
	if _peek() == "}":
		_i += 1
		return out
	var first := true
	while true:
		if _peek() != '"':
			_fail("Expected property name or '}' in JSON" if first else "Expected double-quoted property name in JSON")
			return null
		first = false
		var key: Variant = _read_text()
		if not _rt._failed and _peek() != ":":
			_fail("Expected ':' after property name in JSON")
		if _rt._failed:
			return null
		_i += 1
		out.props[key] = _read()
		var c := _peek()
		if _rt._failed:
			return null
		if c == "}":
			_i += 1
			return out
		if c != ",":
			_fail("Expected ',' or '}' after property value in JSON")
			return null
		_i += 1
	return null


func _read_text() -> Variant:
	_i += 1
	var out := ""
	var from := _i
	while _i < _text.length():
		var c := _text[_i]
		if c == '"':
			_i += 1
			return _join_pairs(out + _text.substr(from, _i - from - 1))
		if c.unicode_at(0) < 32:
			_fail("Bad control character in string literal in JSON")
			return null
		if c == "\\":
			out += _text.substr(from, _i - from)
			_i += 1
			var next := _text[_i] if _i < _text.length() else ""
			if next == "u":
				var code := 0
				for n in 4:
					_i += 1
					var digit: int = V.Num.DIGITS.find(_text[_i].to_lower()) if _i < _text.length() else -1
					if digit < 0 or digit > 15:
						_fail("Bad Unicode escape in JSON")
						return null
					code = code * 16 + digit
				out += _unit(code)
			elif ESCAPES.has(next):
				out += ESCAPES[next]
			else:
				_fail("Bad escaped character in JSON")
				return null
			from = _i + 1
		_i += 1
	_fail("Unterminated string in JSON")
	return null


## Půlky dvojic se do spojení schovají do soukromé oblasti Unicode, samotné surrogáty Godot neuloží.
static func _unit(code: int) -> String:
	return String.chr(0x100000 + code) if code >= 0xD800 and code < 0xE000 else (String.chr(code) if code > 0 else String.chr(0xFFFD))


static func _join_pairs(text: String) -> String:
	var out := text
	for i in range(text.length() - 1, -1, -1):
		var code := text.unicode_at(i) - 0x100000
		if code < 0xD800 or code >= 0xE000:
			continue
		var low := text.unicode_at(i + 1) - 0x100000 if i + 1 < text.length() else 0
		if code < 0xDC00 and low >= 0xDC00 and low < 0xE000:
			out = out.left(i) + String.chr(0x10000 + ((code - 0xD800) << 10) + low - 0xDC00) + out.substr(i + 2)
		elif code < 0xDC00 or i == 0 or text.unicode_at(i - 1) - 0x100000 < 0xD800 or text.unicode_at(i - 1) - 0x100000 >= 0xDC00:
			out = out.left(i) + String.chr(0xFFFD) + out.substr(i + 1)
	return out


func _digits() -> int:
	var from := _i
	while _i < _text.length() and _text[_i] >= "0" and _text[_i] <= "9":
		_i += 1
	return _i - from


func _read_number() -> Variant:
	var minus := _text[_i] == "-"
	if minus:
		_i += 1
	var from := _i
	if _i < _text.length() and _text[_i] == "0":
		_i += 1
		if _i < _text.length() and _text[_i] >= "0" and _text[_i] <= "9":
			_fail("Unexpected number in JSON")
			return null
	elif _digits() == 0:
		_fail("No number after minus sign in JSON")
		return null
	if _i < _text.length() and _text[_i] == ".":
		_i += 1
		if _digits() == 0:
			_fail("Unterminated fractional number in JSON")
			return null
	if _i < _text.length() and _text[_i].to_lower() == "e":
		_i += 1
		if _i < _text.length() and _text[_i] in ["+", "-"]:
			_i += 1
		if _digits() == 0:
			_fail("Exponent part is missing a number in JSON")
			return null
	var value: float = V.Num.parse(_text.substr(from, _i - from))
	return -value if minus else value

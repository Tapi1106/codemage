extends RefCounted
## Výpis hodnot stejně jako console.log v Node 24, včetně lámání dlouhých polí do sloupců. Postup a konstanty odpovídají
## lib/internal/util/inspect.js.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Builtins := preload("res://scripts/systems/lang/js_builtins.gd")
const Dates := preload("res://scripts/systems/lang/js_date.gd")

const Texts := preload("res://scripts/systems/lang/js_text.gd")

const BREAK_LENGTH := 80
const MAX_LEVEL := 2                ## hlouběji se píše jen [Object] a [Array]
const MAX_SHOWN := 100
const MAX_VALUES := 3000

static var _wide := RegEx.create_from_string("[^\\x{0}-\\x{2ff}]")

var _rt
var _seen: Array = []
var _circular: Array = []
var _indent := 0
var _level := 0                     ## nejhlubší dosažené vnoření
var _values := 0
var _levels := MAX_LEVEL
var _shown := MAX_SHOWN             ## kolik prvků se vypíše
var _break := BREAK_LENGTH


static func text(rt, value: Variant, levels := MAX_LEVEL) -> String:
	var printer := new()
	printer._levels = levels
	printer._rt = rt
	return printer._value(value, 0, false)


## Buňka console.table: jeden řádek a z větších hodnot jen náznak.
static func cell(rt, value: Variant) -> String:
	var printer := new()
	printer._rt = rt
	printer._shown = 3
	printer._break = 1 << 30
	printer._levels = -1 if value is V.JsObject and not value is V.JsArray and rt.own_keys(value).size() > 2 else 0
	return printer._value(value, 0, false)


## Krátký výpis na jeden řádek pro krokování.
static func line(rt, value: Variant) -> String:
	var out := " ".join(Array(text(rt, value).split("\n")).map(func(part): return part.strip_edges()))
	return out if out.length() <= 100 else out.left(99) + "…"


static func class_name_of(rt, object: V.JsObject) -> String:
	var at := object
	while at != null:
		if at.hidden != null and at.hidden.get("constructor") is V.JsFunction and not at.hidden["constructor"].name.is_empty():
			return at.hidden["constructor"].name
		at = Builtins.parent_of(at)
	var made: Variant = Builtins.constructor_of(object)
	return made.name if made is V.JsFunction else ""


static func quote(value: String) -> String:
	var mark := "'"
	if value.contains("'"):
		if not value.contains('"'):
			mark = '"'
		elif not value.contains("`") and not value.contains("${"):
			mark = "`"
	var out := value.replace("\\", "\\\\").replace("\n", "\\n").replace("\t", "\\t").replace("\r", "\\r").replace("\b", "\\b") \
		.replace("\f", "\\f").replace("\v", "\\v")
	if mark == "'":
		out = out.replace("'", "\\'")
	return mark + Texts.escape_controls(out, "\\x%02X", true) + mark


func _value(value: Variant, depth: int, typed: bool) -> String:
	_values += 1
	if _values > MAX_VALUES:
		_rt.abort("Výstup je příliš dlouhý.", "The output is too long.")
	_rt.charge(16)
	if _rt._failed:
		return ""
	if value is String:
		return _text(value)
	if value is float:
		return "-0" if value == 0.0 and 1.0 / value < 0.0 else _rt.to_text(value)
	if value is V.JsObject:
		return _object(value, depth) if depth < 10 else _rt.nested(7, _object.bind(value, depth))
	if value is Object:
		return "%s {}" % value.kind
	if value is PackedInt32Array:
		return _rt.to_text(value) + "n"
	return _rt.to_text(value) if not value is StringName else _rt.symbol_text(value)


func _text(value: String) -> String:
	if not _rt.charge(value.length() >> 1):
		return ""
	if value.length() > 16 and value.length() > _break - _indent - 4 and value.contains("\n"):
		_rt.charge(value.count("\n") * 12)
		var parts := []
		for part in value.split("\n"):
			parts.append(quote(part + "\n"))
		parts[-1] = quote(value.get_slice("\n", value.count("\n")))
		if value.ends_with("\n"):
			parts.pop_back()
		return (" +\n" + " ".repeat(_indent + 2)).join(parts)
	return quote(value)


func _object(object: V.JsObject, depth: int) -> String:
	for other in _seen:
		if is_same(other, object):
			if _reference(object) == 0:
				_circular.append(object)
			return "[Circular *%d]" % _reference(object)
	var name := class_name_of(_rt, object)
	var tag := _tag(object, name)
	var keys: Array = _rt.own_keys(object)
	var symbols: Array = _rt.own_symbols(object).filter(func(key): return not (object.kind == "Arguments" and key == String(V.ITERATOR)))
	var bare := keys.is_empty() and symbols.is_empty()
	var base := ""
	var opening := "{"
	var closing := "}"
	var is_list := object is V.JsArray
	if is_list:
		keys = object.props.keys()
		bare = keys.is_empty() and symbols.is_empty()
		opening = "[" if name == "Array" and tag.is_empty() else "%s(%d) %s[" % [name, object.items.size(), tag]
		closing = "]"
		if object.kind == "Arguments":
			opening = "[Arguments] {"
			closing = "}"
			is_list = false
		if object.items.is_empty() and bare:
			return opening + closing
	elif object.kind.begins_with("Weak"):
		return "%s { <items unknown> }" % name
	elif object is V.JsMap:
		opening = "%s(%d) %s{" % [name, object.entries.size(), "[%s] " % object.kind if name != object.kind and not name.contains(object.kind) else tag]
		if object.entries.is_empty() and bare:
			return opening + "}"
	elif object is V.JsIterator:
		if not object.cursor.source is V.JsMap:
			return "Object [%s] {}" % object.kind
		opening = "[%s] {" % (object.kind if object.cursor.mode != "entries" else object.kind.replace("Iterator", "Entries"))
	elif object is V.JsFunction:
		base = _function_name(object)
		if bare:
			return base
	elif object is V.JsRegExp or object is V.JsDate:
		base = _plain_value(object)
		if bare:
			return base
	elif object is V.JsPromise:
		opening = "Promise {"
	elif object is V.JsAsyncGenerator:
		return "Object [AsyncGenerator] {}"
	elif _rt.is_error(object):
		base = _error_name(object, name)
		if bare and not _has_details(object):
			return base if depth == 0 else "[%s]" % base
	elif object.kind == "Timeout":
		return "Timeout {}"
	elif object.kind != "Object" and Builtins.is_toolbox(object):
		return "Object [%s] {}" % object.kind
	else:
		if name.is_empty():
			opening = "[Object: null prototype] %s{" % tag
		elif name != "Object" or not tag.is_empty():
			opening = "%s %s{" % [name, tag]
		if bare:
			return opening + "}"
	if depth > _levels:
		return "[%s]" % ("Array" if is_list and name == "Array" else (("Object: null prototype" if name.is_empty() else name) + (" " + tag.strip_edges() if not tag.is_empty() else "")))
	_seen.append(object)
	_level = depth
	var parts := _parts(object, depth + 1)
	for key: String in keys:
		parts.append(_property(object, key, depth + 1))
	for key: String in symbols:
		parts.append(_property(object, key, depth + 1))
	if base != "" and _rt.is_error(object):
		_add_details(object, depth + 1, parts)
	_seen.pop_back()
	if _reference(object) > 0:
		base = "<ref *%d>%s" % [_reference(object), "" if base.is_empty() else " " + base]
	return _layout(parts, base, opening, closing, is_list, depth, object)


func _reference(object: V.JsObject) -> int:
	for i in _circular.size():
		if is_same(_circular[i], object):
			return i + 1
	return 0


## Vlastní označení třídy přes Symbol.toStringTag.
func _tag(object: V.JsObject, name: String) -> String:
	var tag: Variant = _rt._find(object, V.TO_STRING_TAG)
	if tag is V.Accessor:
		tag = _rt.get_member(object, V.TO_STRING_TAG)
	return "[%s] " % tag if tag is String and not tag.is_empty() and tag != name else ""


func _plain_value(object: V.JsObject) -> String:
	if object is V.JsRegExp:
		return "/%s/%s" % [object.source, object.flags]
	return Dates.iso(object.time) if not is_nan(object.time) else "Invalid Date"


## Chyba s příčinou nebo se seznamem chyb se vypíše i s nimi.
static func _has_details(object: V.JsObject) -> bool:
	return object.hidden != null and (object.hidden.has("cause") or object.hidden.has("errors"))


func _add_details(object: V.JsObject, depth: int, parts: Array) -> void:
	for key in ["cause", "errors"]:
		if object.hidden != null and object.hidden.has(key):
			_indent += 2
			parts.append("[%s]: %s" % [key, _value(object.hidden[key], depth, false)])
			_indent -= 2


func _function_name(function: V.JsFunction) -> String:
	if function.class_node == null:
		var kind := "Function"
		if function.node != null and (function.node.is_async or function.node.is_generator):
			kind = ("Async" if function.node.is_async else "") + ("Generator" if function.node.is_generator else "") + "Function"
		return "[%s: %s]" % [kind, function.name] if not function.name.is_empty() else "[%s (anonymous)]" % kind
	var out := "class " + (function.name if not function.name.is_empty() else "(anonymous)")
	if function.parent != null and not function.parent.name.is_empty():
		out += " extends " + function.parent.name
	return "[%s]" % out


## Node vypíše i místo v souboru, tady zůstane jen první řádek.
func _error_name(object: V.JsObject, name: String) -> String:
	var message: String = _rt.to_text(_rt.get_member(object, "message"))
	return name + (": " + message if not message.is_empty() else "")


func _property(object: V.JsObject, key: String, depth: int) -> String:
	var value: Variant = object.props[key] if object.props.has(key) else object.hidden[key]
	var shown := ""
	if value is V.Accessor:
		shown = "[Getter/Setter]" if value.getter != null and value.setter != null else ("[Getter]" if value.getter != null else "[Setter]")
	else:
		_indent += 2
		shown = _value(value, depth, false)
		_indent -= 2
	if key.begins_with(V.SYMBOL):
		return "%s: %s" % [_rt.symbol_text(key), shown]
	return (key if key.is_valid_ascii_identifier() else quote(key)) + ": " + shown


## Prvky pole, mapy nebo množiny.
func _parts(object: V.JsObject, depth: int) -> Array:
	var out := []
	var left := 0
	if object is V.JsArray:
		var i := 0
		var size: int = object.items.size()
		while i < size and out.size() < _shown:
			var item: Variant = object.items[i]
			if item is Vector2i and item == V.HOLE:
				var from := i
				while i < size and object.items[i] is Vector2i and object.items[i] == V.HOLE:
					i += 1
				out.append("<%d empty item%s>" % [i - from, "s" if i - from > 1 else ""])
				continue
			_indent += 2
			out.append(("'%d': " % i if object.kind == "Arguments" else "") + _value(item, depth, false))
			_indent -= 2
			i += 1
		_rt.charge(i * 2)
		left = size - i
	elif object is V.JsMap or object is V.JsIterator:
		var pairs: bool = object.kind == "Map" if object is V.JsMap else object.cursor.mode == "entries"
		var items := _peek_items(object, "entries" if pairs else ("keys" if object is V.JsMap else object.cursor.mode))
		_rt.charge(items.size() * 2)
		_indent += 2
		for item in items.slice(0, _shown):
			if not pairs:
				out.append(_value(item, depth, false))
			elif object is V.JsMap:
				out.append("%s => %s" % [_value(item[0], depth, false), _value(item[1], depth, false)])
			else:
				out.append(_layout([_value(item[0], depth, false), _value(item[1], depth, false)], "", "[", "]", true, depth - 1, null))
		_indent -= 2
		left = items.size() - _shown
	elif object is V.JsPromise:
		_indent += 2
		if object.state == V.JsPromise.WAITING:
			out.append("<pending>")
		else:
			out.append(("<rejected> " if object.state == V.JsPromise.REJECTED else "") + _value(object.result, depth, false))
		_indent -= 2
	if left > 0:
		out.append("... %d more item%s" % [left, "s" if left > 1 else ""])
	return out


## Zbývající položky bez posunutí průchodu. Dvojice jsou [klíč, hodnota].
func _peek_items(object: V.JsObject, mode: String) -> Array:
	var entries: Dictionary = {}
	var keys: Array = []
	if object is V.JsMap:
		entries = object.entries
		keys = entries.keys()
	elif object.cursor.source is V.JsMap:
		entries = object.cursor.source.entries
		keys = object.cursor.remaining()
	if mode == "keys":
		return keys
	return keys.map(func(key): return entries[key] if mode == "values" else [key, entries[key]])


func _layout(parts: Array, base: String, opening: String, closing: String, is_list: bool, depth: int, object: V.JsObject) -> String:
	var lead := base + " " if not base.is_empty() else ""
	var count := parts.size()
	if is_list and count > 6:
		parts = _columns(parts, object)
	if _level - depth < 3 and count == parts.size():
		var length := parts.size() * 2 + _indent + opening.length() + base.length() + 10
		for part: String in parts:
			length += part.length()
		var joined := ", ".join(parts)
		if length <= _break and not joined.contains("\n") and not base.contains("\n"):
			return "%s%s %s %s" % [lead, opening, joined, closing]
	var gap := "\n" + " ".repeat(_indent)
	return lead + opening + gap + "  " + ("," + gap + "  ").join(parts) + gap + closing


## Srovná krátké prvky dlouhého pole do sloupců.
func _columns(parts: Array, object: V.JsObject) -> Array:
	var count := parts.size()
	if object is V.JsArray and object.items.size() > _shown and count > _shown:
		count -= 1
	var widths := []
	var total := 0
	var widest := 0
	for i in count:
		_rt.charge(parts[i].length() >> 1)
		var width := width(parts[i])
		widths.append(width)
		total += width + 2
		widest = maxi(widest, width)
	var cell := widest + 2
	if cell * 3 + _indent >= _break or not (float(total) / cell > 5.0 or widest <= 6):
		return parts
	var biased := maxf(cell - 3 - sqrt(cell - float(total) / parts.size()), 1.0)
	var columns := mini(mini(floori(sqrt(2.5 * biased * count) / biased + 0.5), (_break - _indent) / cell), mini(12, 15))
	if columns <= 1:
		return parts
	var column_widths := []
	for i in columns:
		var width := 0
		for j in range(i, count, columns):
			width = maxi(width, widths[j])
		column_widths.append(width + 2)
	var numbers := object is V.JsArray
	if numbers:
		for i in parts.size():
			var item: Variant = object.items[i] if i < object.items.size() else null
			numbers = numbers and item is float
	var out := []
	for i in range(0, count, columns):
		var row := ""
		var last := mini(i + columns, count) - 1
		for j in range(i, last + 1):
			var padding: int = column_widths[j - i] - widths[j] - 2
			var cell_text: String = parts[j] + (", " if j < last else "")
			if numbers:
				row += " ".repeat(padding) + cell_text
			else:
				row += cell_text + (" ".repeat(padding) if j < last else "")
		out.append(row)
	if count < parts.size():
		out.append(parts[count])
	return out


## Šířka v terminálu: východoasijské znaky a obrázky zaberou dvě místa, diakritika ve zvláštním znaku žádné.
static func width(text_part: String) -> int:
	if _wide.search(text_part) == null:
		return text_part.length()
	var out := 0
	for i in text_part.length():
		var code := text_part.unicode_at(i)
		if code < 0x300:
			out += 1
		elif (code <= 0x36F) or code == 0x200B or code == 0x200D or (code >= 0xFE00 and code <= 0xFE0F):
			continue
		else:
			out += 2 if (code >= 0x1100 and code <= 0x115F) or (code >= 0x2E80 and code <= 0xA4CF) or (code >= 0xAC00 and code <= 0xD7A3) \
				or (code >= 0xF900 and code <= 0xFAFF) or (code >= 0xFF00 and code <= 0xFF60) or (code >= 0x1F300 and code <= 0x1FAFF) else 1
	return out

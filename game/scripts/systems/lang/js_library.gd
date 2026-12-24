extends RefCounted
## Vestavěné funkce, které nemají vlastní soubor: metody funkcí, čísla, chyby, Symbol, BigInt, Vec2 a volné funkce. Jméno je
## předpona podle toho, komu funkce patří, a jméno z JavaScriptu; do objektů je zařazuje js_builtins.gd. Volají se (běh, this, argumenty) a this už prošlo kontrolou druhu.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Num := preload("res://scripts/systems/lang/js_number.gd")
const Texts := preload("res://scripts/systems/lang/js_text.gd")
const Lists := preload("res://scripts/systems/lang/js_array.gd")
const Locale := preload("res://scripts/systems/lang/js_locale.gd")
const Json := preload("res://scripts/systems/lang/js_json.gd")
const Big := preload("res://scripts/systems/lang/js_bigint.gd")
const Regex := preload("res://scripts/systems/lang/js_regex.gd")
const Dates := preload("res://scripts/systems/lang/js_date.gd")
const Intl := preload("res://scripts/systems/lang/js_intl.gd")
const Collections := preload("res://scripts/systems/lang/js_collections.gd")
const Async := preload("res://scripts/systems/lang/js_async.gd")

static var _numeric_start := RegEx.create_from_string("^[+-]?(?:[0-9]+\\.?[0-9]*|\\.[0-9]+)(?:[eE][+-]?[0-9]+)?")
static var _symbols := 0            ## kolik symbolů už vzniklo, každý má jiné číslo


static func arg(args: Array, at: int) -> Variant:
	return args[at] if at < args.size() else null


# ---------------------------------------------------------------- new

## new vestavěné třídy. proto je prototyp skutečné třídy za new, u potomka tedy jeho.
static func build(rt, kind: String, args: Array, proto: V.JsObject) -> Variant:
	var first: Variant = arg(args, 0)
	match kind:
		"Object":
			if first != null and not first is Vector2i:
				if not first is Object:
					rt.abort("Objekt z čísla, textu nebo pravdivosti neumím.", "An object made from a number, a text or a boolean is not supported.")
				return first
			var out: V.JsObject = rt.new_object()
			out.proto = proto
			return out
		"Array":
			var items := args
			if args.size() == 1 and first is float:
				if not Lists.valid_length(rt, first):
					return null
				items = []
				if not rt.charge(int(first)):
					return null
				items.resize(int(first))
				items.fill(V.HOLE)
			var out: V.JsArray = rt.new_array(items)
			out.proto = proto
			return out
		"Map", "Set", "WeakMap", "WeakSet":
			return Collections.build(rt, kind, first, proto)
		"Promise":
			return Async.build(rt, args, proto)
		"RegExp":
			return Regex.build(rt, args, proto)
		"Date":
			var made := Dates.build(rt, args, proto)
			return made
		"NumberFormat", "DateTimeFormat", "Collator", "PluralRules":
			return Intl.build(rt, kind, args, proto)
		"Vec2":
			var out: V.JsObject = rt.new_vector(rt.to_number(first) if first != null else 0.0, rt.to_number(args[1]) if arg(args, 1) != null else 0.0)
			out.proto = proto
			return out
		"String", "Number", "Boolean":
			rt.abort("new %s(…) neumím." % kind, "new %s(…) is not supported." % kind, "Napiš %s(…) bez new." % kind, "Write %s(…) without new." % kind)
			return null
	var error := V.JsObject.new(proto)
	error.kind = "Error"
	rt._heap.append(error)
	if kind == "AggregateError":
		args = args.slice(1)
	if arg(args, 0) != null:
		error.hide("message", rt.to_text(args[0]))
	var options: Variant = arg(args, 1)
	if options is V.JsObject and rt.has_member(options, "cause"):
		error.hide("cause", rt.get_member(options, "cause"))
	if kind == "AggregateError":
		error.hide("errors", rt.new_array(rt.iterate_all(first)))
	return error


# ---------------------------------------------------------------- funkce

static func function_call(rt, this: Variant, args: Array) -> Variant:
	return rt.call_function(this, arg(args, 0), args.slice(1))


static func function_apply(rt, this: Variant, args: Array) -> Variant:
	var list: Variant = arg(args, 1)
	if not (list == null or list is Vector2i or list is V.JsArray):
		rt.throw_js("TypeError", "CreateListFromArrayLike called on non-object", "apply čeká argumenty v poli.", "apply expects the arguments in an array.",
			"Napiš třeba apply(null, [1, 2]).", "Write for example apply(null, [1, 2]).")
		return null
	return rt.call_function(this, arg(args, 0), rt.iterate_all(list) if list is V.JsArray else [])


static func function_bind(rt, this: V.JsFunction, args: Array) -> Variant:
	var out := V.JsFunction.new(rt.Builtins.FUNCTION)
	rt._heap.append(out)
	out.kind = "Function"
	out.name = "bound " + this.name
	out.arity = maxi(rt.arity_of(this) - maxi(args.size() - 1, 0), 0)
	# Opakované bind se skládá do jednoho, jinak by dlouhý řetěz zanořil volání.
	rt.charge(this.bound[2].size() + args.size() if not this.bound.is_empty() else args.size())
	out.bound = [this, arg(args, 0), args.slice(1)] if this.bound.is_empty() else [this.bound[0], this.bound[1], this.bound[2] + args.slice(1)]
	return out if rt.fits_items(out.bound[2].size()) and rt.fits_text(out.name) else null


static func function_toString(rt, this: V.JsFunction, _args: Array) -> Variant:
	var node: Variant = this.class_node if this.class_node != null else this.node
	return rt._source.substr(node.from, node.to - node.from) if node != null else "function %s() { [native code] }" % (this.name if this.bound.is_empty() else "")


# ---------------------------------------------------------------- pole, texty, čísla, pravdivost a chyby

static func array_isArray(_rt, _this: Variant, args: Array) -> Variant:
	return arg(args, 0) is V.JsArray and args[0].kind == "Array"


static func array_of(rt, this: Variant, args: Array) -> Variant:
	return Lists.fill_new(rt, this, args, [float(args.size())]) if this is V.JsFunction and this.class_node != null else rt.new_array(args)


## Array.from a Array.of zavolané na potomkovi vytvoří potomka.
static func _new_list(rt, cls: Variant, items: Array) -> Variant:
	return Lists.fill_new(rt, cls, items, []) if cls is V.JsFunction and cls.class_node != null and not rt._failed else rt.new_array(items)


static func array_from(rt, this: Variant, args: Array) -> Variant:
	var source: Variant = arg(args, 0)
	var change: Variant = arg(args, 1)
	if change != null and not rt.need_function(change):
		return null
	var out := []
	var cursor: V.Cursor = null
	var size := -1
	if source is V.JsObject and not rt.is_iterable(source):
		# Objekt s délkou: Array.from({ length: 5 }, (_, i) => i)
		size = maxi(rt.to_whole(rt.get_member(source, "length")), 0)
		if rt._failed or not rt.fits_items(size):
			return null
		rt.charge(size * 4)
	elif not (source is float or source is bool or source is PackedInt32Array or source is StringName):
		cursor = rt.iterate(source)
	rt.enter_loop()
	while not rt._failed and (out.size() < size or cursor != null):
		if cursor != null and (not cursor.next(rt) or rt._failed):
			break
		var item: Variant = cursor.current if cursor != null else rt.get_member(source, str(out.size()))
		var before: int = rt._stats.actions
		if change != null:
			item = rt.call_function(change, arg(args, 2), [item, float(out.size())])
			if rt._failed and cursor != null:
				rt.close_quietly(cursor)
		out.append(item)
		rt.loop_pass(before)
		if not rt.tick() or not rt.fits_items(out.size()):
			break
	rt.leave_loop()
	return _new_list(rt, this, out)


static func text_fromCharCode(rt, _this: Variant, args: Array) -> Variant:
	rt.charge(args.size() * 8)
	var codes := []
	for item in args:
		var code: int = rt.to_int32(rt.to_number(item)) & 0xFFFF
		if Texts.is_reserved(code):
			Texts.refuse_reserved(rt)
		if rt._failed:
			return null
		codes.append(code)
	return Texts.from_codes(codes)


static func text_fromCodePoint(rt, _this: Variant, args: Array) -> Variant:
	var codes := []
	rt.charge(args.size() * 8)
	for item in args:
		var code: float = rt.to_number(item)
		if not (code >= 0.0 and code <= 0x10FFFF and code == floorf(code)):
			rt.throw_js("RangeError", "Invalid code point " + rt.to_text(item), "Znak s číslem %s neexistuje." % rt.to_text(item), "There is no character number %s." % rt.to_text(item))
			return null
		if Texts.is_reserved(int(code)):
			Texts.refuse_reserved(rt)
			return null
		codes.append(int(code))
	return Texts.from_codes(codes)


## String.raw`…`
static func text_raw(rt, _this: Variant, args: Array) -> Variant:
	var parts: Variant = rt.get_member(arg(args, 0), "raw")
	var out := ""
	var size: int = rt.to_whole(rt.get_member(parts, "length")) if not rt._failed else 0
	for i in size:
		out += rt.to_text(rt.get_member(parts, str(i))) + (rt.to_text(args[i + 1]) if i + 1 < size and i + 1 < args.size() else "")
		if rt._failed or not rt.tick() or not rt.fits_text(out):
			return null
	return Texts.mend(rt, out)


static func number_isFinite(_rt, _this: Variant, args: Array) -> Variant:
	return arg(args, 0) is float and is_finite(args[0])


static func number_isInteger(_rt, _this: Variant, args: Array) -> Variant:
	return arg(args, 0) is float and is_finite(args[0]) and args[0] == floorf(args[0])


static func number_isNaN(_rt, _this: Variant, args: Array) -> Variant:
	return arg(args, 0) is float and is_nan(args[0])


static func number_isSafeInteger(rt, _this: Variant, args: Array) -> Variant:
	return number_isInteger(rt, null, args) and absf(args[0]) <= V.MAX_SAFE


## Počet míst v mezích, jinak chyba a -1.
static func _places(rt, name: String, places: Variant, from: int, to: int, value := 0.0) -> int:
	rt.charge(Num.effort(value) << 4)
	var count: int = rt.to_whole(places)
	if count >= from and count <= to:
		return count
	rt.throw_js("RangeError", "%s must be between %d and %d" % [name, from, to], "Počet musí být od %d do %d." % [from, to], "The count must be from %d to %d." % [from, to])
	return -1


static func number_toFixed(rt, this: float, args: Array) -> Variant:
	var places := _places(rt, "toFixed() digits argument", arg(args, 0), 0, 100, this)
	if places < 0:
		return null
	return Num.fixed(this, places) if is_finite(this) and absf(this) < 1e21 else Num.to_text(this)


static func number_toPrecision(rt, this: float, args: Array) -> Variant:
	if arg(args, 0) == null or not is_finite(this):
		return Num.to_text(this)
	var count := _places(rt, "toPrecision() argument", args[0], 1, 100, this)
	return Num.precision(this, count) if count > 0 else null


static func number_toString(rt, this: float, args: Array) -> Variant:
	var base := _places(rt, "toString() radix argument", args[0], 2, 36) if arg(args, 0) != null else 10
	if base < 0:
		return null
	if base == 10 or not is_finite(this):
		return rt.to_text(this)
	var out := Num.in_base(this, base)
	rt.charge(out.length() * 8)
	return out


static func number_toExponential(rt, this: float, args: Array) -> Variant:
	if not is_finite(this):
		return Num.to_text(this)
	var places := _places(rt, "toExponential() argument", args[0], 0, 100, this * 1.1) if arg(args, 0) != null else -1
	rt.charge(Num.effort(this) << 5)
	return Num.exponential(this, places) if not rt._failed else null


static func number_toLocaleString(rt, this: Variant, args: Array) -> Variant:
	var language := Locale.choose(rt, arg(args, 0))
	return Locale.number(rt, this, language, arg(args, 1)) if not rt._failed else null


static func number_valueOf(_rt, this: float, _args: Array) -> Variant:
	return this


static func boolean_toString(rt, this: bool, _args: Array) -> Variant:
	return rt.to_text(this)


static func boolean_valueOf(_rt, this: bool, _args: Array) -> Variant:
	return this


static func error_toString(rt, this: Variant, _args: Array) -> Variant:
	var name: String = rt.to_text(rt.get_member(this, "name"))
	var message: String = rt.to_text(rt.get_member(this, "message"))
	return name + ": " + message if not (name.is_empty() or message.is_empty()) else name + message


## Místo v programu tu Node popisuje soubory, které hráč nemá; stačí první řádek.
static func error_stack(rt, this: Variant, args: Array) -> Variant:
	return error_toString(rt, this, args) + "\n    at <anonymous>"


static func error_captureStackTrace(_rt, _this: Variant, _args: Array) -> Variant:
	return null


# ---------------------------------------------------------------- Symbol a BigInt

static func symbol_new(rt, _this: Variant, args: Array) -> Variant:
	_symbols += 1
	return StringName("%s%d%s" % [V.SYMBOL, _symbols, "\uE0F1" + rt.to_text(args[0]) if arg(args, 0) != null else ""])


static func symbol_for(rt, _this: Variant, args: Array) -> Variant:
	return StringName("%sfor\uE0F1%s" % [V.SYMBOL, rt.to_text(arg(args, 0))])


static func symbol_keyFor(_rt, _this: Variant, args: Array) -> Variant:
	var text := str(arg(args, 0))
	return text.get_slice("\uE0F1", 1) if text.begins_with(V.SYMBOL + "for\uE0F1") else null


static func symbol_toString(rt, this: Variant, _args: Array) -> Variant:
	return rt.symbol_text(this)


static func symbol_valueOf(_rt, this: Variant, _args: Array) -> Variant:
	return this


static func symbol_description(_rt, this: Variant, _args: Array) -> Variant:
	return str(this).get_slice("\uE0F1", 1) if str(this).contains("\uE0F1") else null


static func bigint_new(rt, _this: Variant, args: Array) -> Variant:
	var value: Variant = rt.to_primitive(arg(args, 0))
	if rt._failed or value is PackedInt32Array:
		return value
	if value is bool:
		return Big.from_int(int(value))
	if value is float:
		if is_finite(value) and value == floorf(value):
			return Big.from_float(value)
		rt.throw_js("RangeError", "The number %s cannot be converted to a BigInt because it is not an integer" % rt.to_text(value), "BigInt je celé číslo, %s jím není." % rt.to_text(value),
			"A BigInt is a whole number, %s is not." % rt.to_text(value), "Nejdřív zaokrouhli: BigInt(Math.trunc(x)).", "Round first: BigInt(Math.trunc(x)).")
		return null
	var out: Variant = null
	if value is String:
		var digits: int = value.length()
		if value.left(3).strip_edges().left(2).to_lower() in ["0x", "0b", "0o"]:
			digits = mini(digits, 24000)
			if not rt.charge(digits * digits / 60):
				return null
		if not rt.charge(digits * 4):
			return null
		out = Big.from_text(value) if value.length() <= 24000 else null
		if out != null:
			return rt._fits_big(out)
	if out == null:
		var shown: String = rt.to_text(value) if not value is StringName else rt.symbol_text(value)
		rt.throw_js("SyntaxError" if value is String else "TypeError", "Cannot convert %s to a BigInt" % shown, "%s nejde převést na BigInt." % shown, "%s cannot be converted to a BigInt." % shown)
	return out


static func bigint_toString(rt, this: PackedInt32Array, args: Array) -> Variant:
	var base := _places(rt, "toString() radix", args[0], 2, 36) if arg(args, 0) != null else 10
	if base == 10 or base < 0:
		return rt.to_text(this) if base > 0 else null
	return Big.to_base(this, base) if rt.charge(this.size() * this.size() / 4 + this.size() * 32) else null


static func bigint_valueOf(_rt, this: PackedInt32Array, _args: Array) -> Variant:
	return this


static func bigint_toLocaleString(rt, this: PackedInt32Array, args: Array) -> Variant:
	rt.charge(this.size() * 32)
	return number_toLocaleString(rt, this, args)


static func bigint_asUintN(rt, _this: Variant, args: Array) -> Variant:
	var bits: int = rt.to_whole(arg(args, 0))
	if not arg(args, 1) is PackedInt32Array or bits < 0 or bits > 4096:
		rt.throw_js("TypeError", "Cannot convert %s to a BigInt" % rt.to_text(arg(args, 1)), "Tady měl být počet bitů a BigInt.", "A number of bits and a BigInt were expected here.")
		return null
	var size := Big.power(Big.from_int(2), bits)
	if not rt.charge(size.size() * (size.size() + args[1].size() * 2)):
		return null
	return Big.sub(args[1], Big.mul(Big.floor_divide(args[1], size), size))


static func bigint_asIntN(rt, _this: Variant, args: Array) -> Variant:
	var out: Variant = bigint_asUintN(rt, null, args)
	var bits: int = rt.to_whole(arg(args, 0))
	if out == null or bits == 0:
		return out
	return Big.sub(out, Big.power(Big.from_int(2), bits)) if Big.compare(out, Big.power(Big.from_int(2), bits - 1)) >= 0 else out


# ---------------------------------------------------------------- Vec2

## Souřadnice vektoru, nebo prázdné pole po chybě. Vector2 z Godotu by je zaokrouhlil na menší přesnost.
static func _pair(rt, value: Variant) -> Array:
	if value is V.JsObject:
		var pair := [rt.get_member(value, "x"), rt.get_member(value, "y")]
		if pair[0] is float and pair[1] is float:
			return pair
	rt.throw_js("TypeError", "Vec2 expected", "Tady měl být směr Vec2.", "A Vec2 was expected here.", "Vytvoř ho přes new Vec2(x, y).", "Create it with new Vec2(x, y).")
	return []


static func _add(rt, a: Variant, b: Variant, by: float) -> Variant:
	var first := _pair(rt, a)
	var second := _pair(rt, b) if not first.is_empty() else []
	return rt.new_vector(first[0] + by * second[0], first[1] + by * second[1]) if not second.is_empty() else null


static func vector_add(rt, this: Variant, args: Array) -> Variant:
	return _add(rt, this, arg(args, 0), 1.0)


static func vector_sub(rt, this: Variant, args: Array) -> Variant:
	return _add(rt, this, arg(args, 0), -1.0)


static func vector_scale(rt, this: Variant, args: Array) -> Variant:
	var pair := _pair(rt, this)
	var by: float = rt.to_number(arg(args, 0))
	return rt.new_vector(pair[0] * by, pair[1] * by) if not pair.is_empty() else null


static func vector_length(rt, this: Variant, _args: Array) -> Variant:
	var pair := _pair(rt, this)
	return sqrt(pair[0] * pair[0] + pair[1] * pair[1]) if not pair.is_empty() else null


static func vector_normalized(rt, this: Variant, _args: Array) -> Variant:
	var size: Variant = vector_length(rt, this, [])
	if size == null:
		return null
	return vector_scale(rt, this, [1.0 / size]) if size > 0.0 else rt.new_vector(0.0, 0.0)


static func vector_dot(rt, this: Variant, args: Array) -> Variant:
	var first := _pair(rt, this)
	var second := _pair(rt, arg(args, 0)) if not first.is_empty() else []
	return first[0] * second[0] + first[1] * second[1] if not second.is_empty() else null


# ---------------------------------------------------------------- JSON a volné funkce

static func json_stringify(rt, _this: Variant, args: Array) -> Variant:
	return Json.stringify(rt, args)


static func json_parse(rt, _this: Variant, args: Array) -> Variant:
	return Json.parse(rt, args)


static func global_isNaN(rt, _this: Variant, args: Array) -> Variant:
	return is_nan(rt.to_number(arg(args, 0)))


static func global_isFinite(rt, _this: Variant, args: Array) -> Variant:
	return is_finite(rt.to_number(arg(args, 0)))


static func global_parseInt(rt, _this: Variant, args: Array) -> Variant:
	var text: String = rt.to_text(arg(args, 0)).lstrip(Texts.BLANK)
	var base: int = rt.to_int32(rt.to_number(arg(args, 1)))
	var minus := text.begins_with("-")
	if minus or text.begins_with("+"):
		text = text.substr(1)
	if (base == 0 or base == 16) and text.left(2).to_lower() == "0x":
		text = text.substr(2)
		base = 16
	if base == 0:
		base = 10
	if rt._failed or base < 2 or base > 36:
		return NAN
	var end := 0
	var out := 0.0
	while end < text.length():
		var digit := Num.DIGITS.find(text[end].to_lower())
		if digit < 0 or digit >= base:
			break
		out = out * base + digit
		end += 1
	rt.charge(end)
	if end == 0:
		return NAN
	if base == 10 and end > 15:
		out = Num.parse(text.left(end))
	return -out if minus else out


static func global_parseFloat(rt, _this: Variant, args: Array) -> Variant:
	var text: String = rt.to_text(arg(args, 0)).lstrip(Texts.BLANK)
	var found := _numeric_start.search(text)
	if found != null:
		return rt.to_number(found.get_string())
	if text.trim_prefix("+").begins_with("Infinity"):
		return INF
	return -INF if text.begins_with("-Infinity") else NAN


static func global_readline(rt, _this: Variant, _args: Array) -> Variant:
	var line: Variant = rt.read_line()
	return line if line != null else V.NULL


static func global_performance_now(rt, _this: Variant, _args: Array) -> Variant:
	return rt._now + rt._steps / 200.0


const KEPT_IN_URI := "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_.!~*'()"
const URI_MARKS := ";/?:@&=+$,#"


static func _encode(rt, args: Array, kept: String) -> Variant:
	var parts := PackedStringArray()
	var text: String = rt.to_text(arg(args, 0))
	if not rt.charge(text.length() * 8):
		return null
	for c in text:
		var code := c.unicode_at(0)
		if kept.contains(c):
			parts.append(c)
		elif code == Texts.ZERO:
			parts.append("%00")
		elif Texts.is_reserved(code):
			_malformed(rt)
			return null
		else:
			for byte in c.to_utf8_buffer():
				parts.append("%%%02X" % byte)
	var out := "".join(parts)
	return out if rt.fits_text(out) else null


static func _malformed(rt) -> void:
	rt.throw_js("URIError", "URI malformed", "Text obsahuje neúplný znak nebo neúplný zápis přes %.", "The text contains a broken character or a broken % sequence.")


static func _decode(rt, args: Array, kept: String) -> Variant:
	var text: String = rt.to_text(arg(args, 0))
	if not rt.charge(text.length() * 8):
		return null
	var out := PackedStringArray()
	var i := 0
	while i < text.length():
		var from := i
		i = text.find("%", from)
		if i != from:
			out.append(text.substr(from, i - from if i > 0 else -1))
			if i < 0:
				break
		from = i
		var bytes := PackedByteArray()
		var size := 1
		while bytes.size() < size and text.substr(i, 1) == "%" and text.substr(i + 1, 2).length() == 2 and text.substr(i + 1, 2).is_valid_hex_number():
			bytes.append(text.substr(i + 1, 2).hex_to_int())
			if bytes.size() == 1:
				size = 1 if bytes[0] < 0x80 else (2 if bytes[0] >= 0xC2 and bytes[0] < 0xE0 else (3 if bytes[0] >= 0xE0 and bytes[0] < 0xF0 else (4 if bytes[0] >= 0xF0 and bytes[0] < 0xF5 else 9)))
			elif bytes[-1] & 0xC0 != 0x80:
				size = 9
				break
			i += 3
		if bytes.size() != size:
			_malformed(rt)
			return null
		var c := bytes.get_string_from_utf8() if bytes[0] > 0 else Texts.from_code(0)
		out.append(c if not kept.contains(c) else text.substr(from, i - from))
	return "".join(out)


static func global_encodeURIComponent(rt, _this: Variant, args: Array) -> Variant:
	return _encode(rt, args, KEPT_IN_URI)


static func global_encodeURI(rt, _this: Variant, args: Array) -> Variant:
	return _encode(rt, args, KEPT_IN_URI + URI_MARKS)


static func global_decodeURIComponent(rt, _this: Variant, args: Array) -> Variant:
	return _decode(rt, args, "")


static func global_decodeURI(rt, _this: Variant, args: Array) -> Variant:
	return _decode(rt, args, URI_MARKS)

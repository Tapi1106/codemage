extends RefCounted
## Vestavěné funkce kromě polí, textů a Math. Jméno je předpona podle toho, komu funkce patří, a jméno z JavaScriptu;
## do objektů je zařazuje js_builtins.gd. Volají se (běh, this, argumenty) a this už prošlo kontrolou druhu.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Num := preload("res://scripts/systems/lang/js_number.gd")
const Texts := preload("res://scripts/systems/lang/js_text.gd")
const Lists := preload("res://scripts/systems/lang/js_array.gd")
const Json := preload("res://scripts/systems/lang/js_json.gd")
const Runtime := preload("res://scripts/systems/lang/lang_runtime.gd")

static var _numeric_start := RegEx.create_from_string("^[+-]?(?:[0-9]+\\.?[0-9]*|\\.[0-9]+)(?:[eE][+-]?[0-9]+)?")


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
				items.resize(int(first))
				items.fill(V.HOLE)
			var out: V.JsArray = rt.new_array(items)
			out.proto = proto
			return out
		"Map", "Set":
			return _build_collection(rt, kind, first, proto)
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
	if first != null:
		error.hide("message", rt.to_text(first))
	var options: Variant = arg(args, 1)
	if options is V.JsObject and rt.has_member(options, "cause"):
		error.hide("cause", rt.get_member(options, "cause"))
	return error


static func _build_collection(rt, kind: String, source: Variant, proto: V.JsObject) -> V.JsMap:
	var out := V.JsMap.new(proto)
	out.kind = kind
	rt._heap.append(out)
	if source == null or source is Vector2i:
		return out
	var items: V.Cursor = rt.iterate(source)
	while items != null and rt.tick() and items.next(rt):
		if kind == "Set":
			out.put(items.current, items.current)
		elif items.current is V.JsObject:
			out.put(rt.get_member(items.current, "0"), rt.get_member(items.current, "1"))
		else:
			_not_an_entry(rt, items.current)
		if not rt.fits_items(out.entries.size()):
			break
	return out


static func _not_an_entry(rt, item: Variant) -> void:
	rt.throw_js("TypeError", "Iterator value %s is not an entry object" % rt.to_text(item), "Čekám dvojice [klíč, hodnota], přišlo %s." % rt.inspect(item),
		"Pairs [key, value] are expected, got %s." % rt.inspect(item), "Napiš třeba [[\"a\", 1], [\"b\", 2]].", "Write for example [[\"a\", 1], [\"b\", 2]].")


# ---------------------------------------------------------------- Object a metody všech objektů

static func _need_object(rt, target: Variant) -> bool:
	if target == null or target is Vector2i:
		rt.throw_js("TypeError", "Cannot convert undefined or null to object", "Tady měl být objekt, přišlo %s." % rt.to_text(target), "An object was expected, got %s." % rt.to_text(target))
		return false
	return true


static func object_keys(rt, _this: Variant, args: Array) -> Variant:
	return rt.new_array(rt.own_keys(args[0])) if _need_object(rt, arg(args, 0)) else null


static func object_values(rt, _this: Variant, args: Array) -> Variant:
	if not _need_object(rt, arg(args, 0)):
		return null
	var found: Array = rt.own_keys(args[0])
	rt.charge(found.size())
	return rt.new_array(found.map(func(key): return rt.get_member(args[0], key)))


static func object_entries(rt, _this: Variant, args: Array) -> Variant:
	if not _need_object(rt, arg(args, 0)):
		return null
	var found: Array = rt.own_keys(args[0])
	rt.charge(found.size() * 4)
	return rt.new_array(found.map(func(key): return rt.new_array([key, rt.get_member(args[0], key)])))


static func object_assign(rt, _this: Variant, args: Array) -> Variant:
	if not _need_object(rt, arg(args, 0)):
		return null
	for source in args.slice(1):
		for key in rt.own_keys(source):
			rt.set_member(args[0], key, rt.get_member(source, key))
			if rt._failed or not rt.tick():
				return null
	return args[0]


static func object_freeze(_rt, _this: Variant, args: Array) -> Variant:
	if arg(args, 0) is V.JsObject:
		args[0].frozen = true
	return arg(args, 0)


static func object_isFrozen(_rt, _this: Variant, args: Array) -> Variant:
	return args[0].frozen if arg(args, 0) is V.JsObject else true


static func object_fromEntries(rt, _this: Variant, args: Array) -> Variant:
	var out: V.JsObject = rt.new_object()
	var items: V.Cursor = rt.iterate(arg(args, 0), rt.to_text(arg(args, 0)) if arg(args, 0) == null or arg(args, 0) is Vector2i else "")
	while items != null and rt.tick() and items.next(rt):
		if not items.current is V.JsObject:
			_not_an_entry(rt, items.current)
			break
		out.props[rt.to_key(rt.get_member(items.current, "0"))] = rt.get_member(items.current, "1")
	return out


static func object_is(rt, _this: Variant, args: Array) -> Variant:
	var a: Variant = arg(args, 0)
	var b: Variant = arg(args, 1)
	if a is float and b is float:
		return (is_nan(a) and is_nan(b)) or (a == b and (a != 0.0 or 1.0 / a == 1.0 / b))
	return rt.same(a, b)


static func object_create(rt, _this: Variant, args: Array) -> Variant:
	var proto: Variant = arg(args, 0)
	if not (proto is V.JsObject or proto is Vector2i):
		rt.throw_js("TypeError", "Object prototype may only be an Object or null: " + rt.to_text(proto), "Object.create čeká objekt nebo null.", "Object.create expects an object or null.")
		return null
	if arg(args, 1) != null:
		rt.abort("Object.create s druhým argumentem neumím.", "Object.create with a second argument is not supported.")
	var out: V.JsObject = rt.new_object()
	out.proto = proto if proto is V.JsObject else null
	return out


static func object_getPrototypeOf(rt, _this: Variant, args: Array) -> Variant:
	if not _need_object(rt, arg(args, 0)):
		return null
	var proto: V.JsObject = args[0].proto if args[0] is V.JsObject else rt.prototype_for(args[0])
	return proto if proto != null else V.NULL


static func object_hasOwn(rt, _this: Variant, args: Array) -> Variant:
	return rt.has_own(args[0], rt.to_key(arg(args, 1))) if _need_object(rt, arg(args, 0)) else null


static func object_hasOwnProperty(rt, this: Variant, args: Array) -> Variant:
	return object_hasOwn(rt, null, [this, arg(args, 0)])


static func object_propertyIsEnumerable(rt, this: Variant, args: Array) -> Variant:
	return rt.to_key(arg(args, 0)) in rt.own_keys(this)


static func object_isPrototypeOf(_rt, this: Variant, args: Array) -> Variant:
	var at: V.JsObject = args[0].proto if arg(args, 0) is V.JsObject else null
	while at != null and not is_same(at, this):
		at = at.proto
	return at != null


static func object_toString(_rt, this: Variant, _args: Array) -> Variant:
	var name := "Object"
	if this is V.JsArray or this is V.JsMap or this is V.JsFunction or this is V.JsIterator or this is Runtime.Handle:
		name = this.kind
	elif this is V.JsObject:
		if this.kind in ["Error", "Math", "JSON", "console"]:
			name = this.kind
	else:
		name = {TYPE_NIL: "Undefined", TYPE_VECTOR2I: "Null", TYPE_STRING: "String", TYPE_FLOAT: "Number", TYPE_BOOL: "Boolean"}[typeof(this)]
	return "[object %s]" % name


static func object_valueOf(_rt, this: Variant, _args: Array) -> Variant:
	return this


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
	out.bound = [this, arg(args, 0), args.slice(1)] if this.bound.is_empty() else [this.bound[0], this.bound[1], this.bound[2] + args.slice(1)]
	return out if rt.fits_items(out.bound[2].size()) and rt.fits_text(out.name) else null


static func function_toString(rt, this: V.JsFunction, _args: Array) -> Variant:
	var node: Variant = this.class_node if this.class_node != null else this.node
	return rt._source.substr(node.from, node.to - node.from) if node != null else "function %s() { [native code] }" % (this.name if this.bound.is_empty() else "")


# ---------------------------------------------------------------- pole, texty, čísla, pravdivost a chyby

static func array_isArray(_rt, _this: Variant, args: Array) -> Variant:
	return arg(args, 0) is V.JsArray


static func array_of(rt, _this: Variant, args: Array) -> Variant:
	return rt.new_array(args)


static func array_from(rt, _this: Variant, args: Array) -> Variant:
	var source: Variant = arg(args, 0)
	var change: Variant = arg(args, 1)
	if change != null and not rt.need_function(change):
		return null
	var items := []
	if source is V.JsObject and not (source is V.JsArray or source is V.JsMap or source is V.JsIterator):
		# Objekt s délkou: Array.from({ length: 5 }, (_, i) => i)
		var size: int = maxi(rt.to_whole(rt.get_member(source, "length")), 0)
		if rt._failed or not rt.fits_items(size):
			return null
		rt.charge(size * 4)
		for i in size:
			items.append(rt.get_member(source, str(i)))
	elif not (source is float or source is bool):
		items = rt.iterate_all(source)
	if change == null or rt._failed:
		return rt.new_array(items)
	var out := []
	rt.enter_loop()
	for i in items.size():
		var before: int = rt._stats.actions
		out.append(rt.call_function(change, arg(args, 2), [items[i], float(i)]))
		rt.loop_pass(before)
		if not rt.tick():
			break
	rt.leave_loop()
	return rt.new_array(out)


static func text_fromCharCode(rt, _this: Variant, args: Array) -> Variant:
	return Texts.from_codes(args.map(func(value): return rt.to_int32(rt.to_number(value)) & 0xFFFF))


static func text_fromCodePoint(rt, _this: Variant, args: Array) -> Variant:
	var codes := []
	for item in args:
		var code: float = rt.to_number(item)
		if not (code >= 0.0 and code <= 0x10FFFF and code == floorf(code)):
			rt.throw_js("RangeError", "Invalid code point " + rt.to_text(item), "Znak s číslem %s neexistuje." % rt.to_text(item), "There is no character number %s." % rt.to_text(item))
			return null
		codes.append(int(code))
	return Texts.from_codes(codes)


static func number_isFinite(_rt, _this: Variant, args: Array) -> Variant:
	return arg(args, 0) is float and is_finite(args[0])


static func number_isInteger(_rt, _this: Variant, args: Array) -> Variant:
	return arg(args, 0) is float and is_finite(args[0]) and args[0] == floorf(args[0])


static func number_isNaN(_rt, _this: Variant, args: Array) -> Variant:
	return arg(args, 0) is float and is_nan(args[0])


static func number_isSafeInteger(rt, _this: Variant, args: Array) -> Variant:
	return number_isInteger(rt, null, args) and absf(args[0]) <= V.MAX_SAFE


## Počet míst v mezích, jinak chyba a -1.
static func _places(rt, name: String, places: Variant, from: int, to: int) -> int:
	var count: int = rt.to_whole(places)
	if count >= from and count <= to:
		return count
	rt.throw_js("RangeError", "%s must be between %d and %d" % [name, from, to], "Počet musí být od %d do %d." % [from, to], "The count must be from %d to %d." % [from, to])
	return -1


static func number_toFixed(rt, this: float, args: Array) -> Variant:
	var places := _places(rt, "toFixed() digits argument", arg(args, 0), 0, 100)
	if places < 0:
		return null
	return Num.fixed(this, places) if is_finite(this) and absf(this) < 1e21 else Num.to_text(this)


static func number_toPrecision(rt, this: float, args: Array) -> Variant:
	if arg(args, 0) == null or not is_finite(this):
		return Num.to_text(this)
	var count := _places(rt, "toPrecision() argument", args[0], 1, 100)
	return Num.precision(this, count) if count > 0 else null


static func number_toString(rt, this: float, args: Array) -> Variant:
	var base := _places(rt, "toString() radix argument", args[0], 2, 36) if arg(args, 0) != null else 10
	if base < 0:
		return null
	if base == 10 or not is_finite(this):
		return Num.to_text(this)
	if this != floorf(this) or absf(this) > V.MAX_SAFE:
		rt.abort("Desetinné nebo obrovské číslo v jiné než desítkové soustavě neumím.", "Fractions and huge numbers in a base other than ten are not supported.",
			"Nejdřív ho zaokrouhli přes Math.trunc.", "Round it first with Math.trunc.")
		return null
	return Num.in_base(this, base)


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


## Mění jen vlastnost stack, kterou tu nejde přečíst.
static func error_captureStackTrace(_rt, _this: Variant, _args: Array) -> Variant:
	return null


# ---------------------------------------------------------------- Map, Set a průchody

static func map_get(_rt, this: V.JsMap, args: Array) -> Variant:
	return this.entries.get(arg(args, 0))


static func map_set(rt, this: V.JsMap, args: Array) -> Variant:
	this.put(arg(args, 0), arg(args, 1))
	return this if rt.fits_items(this.entries.size()) else null


static func map_has(_rt, this: V.JsMap, args: Array) -> Variant:
	return this.entries.has(arg(args, 0))


static func map_delete(_rt, this: V.JsMap, args: Array) -> Variant:
	return this.remove(arg(args, 0))


static func map_clear(_rt, this: V.JsMap, _args: Array) -> Variant:
	this.entries = {}
	this.stamps = {}
	return null


static func map_forEach(rt, this: V.JsMap, args: Array) -> Variant:
	if not rt.need_function(arg(args, 0)):
		return null
	var cursor := V.Cursor.new(this, "keys")
	rt.enter_loop()
	while rt.tick() and cursor.next(rt):
		var before: int = rt._stats.actions
		rt.call_function(args[0], arg(args, 1), [this.entries[cursor.current], cursor.current, this])
		rt.loop_pass(before)
	rt.leave_loop()
	return null


static func map_keys(rt, this: V.JsMap, _args: Array) -> Variant:
	return rt.Builtins.new_iterator(rt, "Map Iterator", this, "keys")


static func map_values(rt, this: V.JsMap, _args: Array) -> Variant:
	return rt.Builtins.new_iterator(rt, "Map Iterator", this, "values")


static func map_entries(rt, this: V.JsMap, _args: Array) -> Variant:
	return rt.Builtins.new_iterator(rt, "Map Iterator", this, "entries")


static func set_add(rt, this: V.JsMap, args: Array) -> Variant:
	return map_set(rt, this, [arg(args, 0), arg(args, 0)])


static func set_has(rt, this: V.JsMap, args: Array) -> Variant:
	return map_has(rt, this, args)


static func set_delete(rt, this: V.JsMap, args: Array) -> Variant:
	return map_delete(rt, this, args)


static func set_clear(rt, this: V.JsMap, args: Array) -> Variant:
	return map_clear(rt, this, args)


static func set_forEach(rt, this: V.JsMap, args: Array) -> Variant:
	return map_forEach(rt, this, args)


static func set_keys(rt, this: V.JsMap, _args: Array) -> Variant:
	return rt.Builtins.new_iterator(rt, "Set Iterator", this, "keys")


static func set_values(rt, this: V.JsMap, _args: Array) -> Variant:
	return set_keys(rt, this, [])


static func set_entries(rt, this: V.JsMap, _args: Array) -> Variant:
	return rt.Builtins.new_iterator(rt, "Set Iterator", this, "entries")


static func iterator_next(rt, this: V.JsIterator, _args: Array) -> Variant:
	var out: V.JsObject = rt.new_object()
	var more := this.cursor.next(rt)
	out.props = {"value": this.cursor.current if more else null, "done": not more}
	return out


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
		return rt.text_to_number(found.get_string())
	if text.trim_prefix("+").begins_with("Infinity"):
		return INF
	return -INF if text.begins_with("-Infinity") else NAN


static func global_readline(rt, _this: Variant, _args: Array) -> Variant:
	var line: Variant = rt.read_line()
	return line if line != null else V.NULL


static func _need_callback(rt, function: Variant) -> bool:
	if function is V.JsFunction:
		return true
	var shown := "undefined"
	if function is Vector2i:
		shown = "null"
	elif function is Object:
		shown = "an instance of " + rt.Inspect.class_name_of(rt, function) if function is V.JsObject else "an instance of Object"
	elif function != null:
		shown = "type %s (%s)" % [rt.type_name(function), rt.inspect(function)]
	rt.throw_js("TypeError", "The \"callback\" argument must be of type function. Received " + shown, "Tady měla být funkce, která se má zavolat později.", "A function to call later was expected here.",
		"Předej jméno funkce bez závorek, nebo napiš () => ….", "Pass the function name without brackets, or write () => ….")
	return false


static func global_setTimeout(rt, _this: Variant, args: Array) -> Variant:
	if not _need_callback(rt, arg(args, 0)):
		return null
	var delay: float = rt.to_number(arg(args, 1))
	return rt.add_timer(args[0], int(delay) if delay >= 1.0 and delay <= 2147483647.0 else 1, args.slice(2))


static func global_clearTimeout(rt, _this: Variant, args: Array) -> Variant:
	rt.drop_timer(arg(args, 0))
	return null


static func global_queueMicrotask(rt, _this: Variant, args: Array) -> Variant:
	if _need_callback(rt, arg(args, 0)):
		rt.add_microtask(args[0])
	return null


# ---------------------------------------------------------------- výpis

static func global_print(rt, _this: Variant, args: Array) -> Variant:
	var parts := PackedStringArray()
	var at := 0
	if args.size() > 1 and args[0] is String and args[0].contains("%"):
		var used := [1]
		parts.append(_format(rt, args, used))
		at = used[0]
	for value in args.slice(at):
		parts.append(value if value is String else rt.inspect(value))
		if rt._failed:
			return null
	rt.write(" ".join(parts) + "\n")
	return null


## Zástupné znaky v prvním textu console.log: %s, %d, %i, %f, %j, %O, %c a %%. used[0] je počet použitých argumentů.
static func _format(rt, args: Array, used: Array) -> String:
	var text: String = args[0]
	var out := ""
	var i := 0
	while i < text.length():
		var mark := text.substr(i + 1, 1)
		if text[i] != "%" or not mark in ["s", "d", "i", "f", "j", "o", "O", "c", "%"] or (mark != "%" and used[0] >= args.size()):
			out += text[i]
			i += 1
			continue
		i += 2
		if mark == "%":
			out += "%"
		else:
			out += _format_value(rt, mark, args[used[0]])
			used[0] += 1
	return out


static func _format_value(rt, mark: String, value: Variant) -> String:
	match mark:
		"c":
			return ""
		"j":
			var text: Variant = Json.stringify(rt, [value])
			return text if text != null else "undefined"
		"O":
			return rt.inspect(value)
		"o":
			rt.abort("%o v console.log neumím.", "%o in console.log is not supported.", "Napiš %O.", "Write %O.")
			return ""
		"d":
			return rt.inspect(NAN if value is Object else rt.to_number(value))
		"i":
			return rt.inspect(NAN if value is Object else global_parseInt(rt, null, [value]))
		"f":
			return rt.inspect(global_parseFloat(rt, null, [value]))
	if value is float:
		return rt.inspect(value)
	if value is V.JsObject and not value is V.JsFunction and not rt.is_error(value):
		# Objekt bez vlastní metody toString se vypíše jako jindy, jen mělčeji.
		var own: Variant = rt.get_member(value, "toString")
		if not own is V.JsFunction or own.node == null:
			return rt.inspect(value, 0)
	return rt.to_text(value)

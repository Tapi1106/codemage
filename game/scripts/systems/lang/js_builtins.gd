extends RefCounted
## Vestavěná jména JavaScriptu a hry: Math, Object, Map, Element, wait… Objekty vzniknou jednou při načtení skriptu, jsou
## zmrazené a sdílí je všechny běhy. Zapisovat do nich nejde, takže se programy nemůžou ovlivnit navzájem.
## Samotné funkce jsou v js_library.gd, js_array.gd, js_text.gd, js_math.gd a js_json.gd.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Num := preload("res://scripts/systems/lang/js_number.gd")
const Texts := preload("res://scripts/systems/lang/js_text.gd")
const Lists := preload("res://scripts/systems/lang/js_array.gd")
const Maths := preload("res://scripts/systems/lang/js_math.gd")
const Library := preload("res://scripts/systems/lang/js_library.gd")
const Runtime := preload("res://scripts/systems/lang/lang_runtime.gd")

## Jaké this metoda potřebuje.
enum Needs { ANYTHING, TEXT, NUMBER, BOOLEAN, LIST, MAP, SET, ITERATOR, FUNCTION, VECTOR, HANDLE }

const ERRORS := ["Error", "TypeError", "RangeError", "SyntaxError", "ReferenceError", "EvalError", "URIError"]
const TOOLS := ["Math", "JSON", "console"]
const PROTOTYPE := "prototype "     ## začátek kind u vestavěných prototypů, za ním je jméno třídy
## Rada k tomu, co JavaScript má a CodeMage ne.
const INSTEAD := {
	"error": ["Napiš console.log(…).", "Write console.log(…)."],
	"warn": ["Napiš console.log(…).", "Write console.log(…)."],
	"table": ["Napiš console.log(…).", "Write console.log(…)."],
	"match": ["Použij includes, indexOf nebo split.", "Use includes, indexOf or split."],
	"matchAll": ["Použij includes, indexOf nebo split.", "Use includes, indexOf or split."],
	"search": ["Použij indexOf.", "Use indexOf."],
	"localeCompare": ["Texty porovnej přes < a >.", "Compare texts with < and >."],
	"toLocaleString": ["Použij String(x) nebo x.toFixed(2).", "Use String(x) or x.toFixed(2)."],
	"toLocaleUpperCase": ["Použij toUpperCase().", "Use toUpperCase()."],
	"toLocaleLowerCase": ["Použij toLowerCase().", "Use toLowerCase()."],
	"defineProperty": ["Použij get a set v objektu nebo třídě.", "Use get and set in an object or a class."],
	"setPrototypeOf": ["Použij class a extends.", "Use class and extends."],
	"toArray": ["Napiš [...hodnoty].", "Write [...values]."],
	"stack": ["Použij name a message.", "Use name and message."],
}

static var OBJECT := _prototype("Object", null)
static var FUNCTION := _prototype("Function", OBJECT)
static var ARRAY := _prototype("Array", OBJECT)
static var TEXT := _prototype("String", OBJECT)
static var NUMBER := _prototype("Number", OBJECT)
static var BOOLEAN := _prototype("Boolean", OBJECT)
static var MAP := _prototype("Map", OBJECT)
static var SET := _prototype("Set", OBJECT)
static var ITERATOR := _prototype("Object", OBJECT)
static var VECTOR := _prototype("Vec2", OBJECT)
static var HANDLES := {}            ## druh objektu hry -> prototyp s jeho metodami
static var _errors := {}
static var _classes := {}
static var _globals := {"undefined": null, "NaN": NAN, "Infinity": INF}


static func _static_init() -> void:
	_fill_prototypes()
	_fill_classes()
	_fill_tools()
	_fill_game()
	for name in _globals:
		if _globals[name] is V.JsObject:
			_globals[name].frozen = true


static func _prototype(name: String, parent: V.JsObject) -> V.JsObject:
	var out := V.JsObject.new(parent)
	out.kind = PROTOTYPE + name
	out.hidden = {}
	out.frozen = true
	return out


static func _native(name: String, function: Callable, arity := 0, owner := Needs.ANYTHING) -> V.JsFunction:
	var out := V.JsFunction.new(FUNCTION)
	out.kind = "Function"
	out.name = name
	out.native = function
	out.arity = arity
	out.owner = owner
	return out


## Přidá funkce ze skriptu. Funkce v GDScriptu se jmenuje prefix a jméno z JavaScriptu.
static func _add(target: V.JsObject, script: GDScript, prefix: String, names_with_arity: Dictionary, owner := Needs.ANYTHING) -> void:
	for name: String in names_with_arity:
		target.hide(name, _native(name, Callable(script, prefix + name), names_with_arity[name], owner))


## Jména, která JavaScript zná a tady nejsou. Bez nich by obj.jmeno bylo undefined a program by tiše dělal něco jiného.
static func _unsupported(target: V.JsObject, missing: Array) -> void:
	for name: String in missing:
		target.hide(name, _native(name, _not_here.bind(name), -1))


static func _not_here(rt, _this: Variant, _args: Array, name: String) -> Variant:
	var hint: Array = INSTEAD.get(name, ["", ""])
	rt.abort("%s tady neumím." % name, "%s is not supported here." % name, hint[0], hint[1])
	return null


static func _fill_prototypes() -> void:
	_add(OBJECT, Library, "object_", {"hasOwnProperty": 1, "isPrototypeOf": 1, "propertyIsEnumerable": 1, "toString": 0, "valueOf": 0})
	_unsupported(OBJECT, ["toLocaleString", "__defineGetter__", "__defineSetter__", "__lookupGetter__", "__lookupSetter__"])
	_add(FUNCTION, Library, "function_", {"call": 1, "apply": 2, "bind": 1, "toString": 0}, Needs.FUNCTION)
	_add(ARRAY, Lists, "", Lists.METHODS, Needs.LIST)
	ARRAY.hidden["with"].native = Lists.with_item
	_unsupported(ARRAY, Lists.UNSUPPORTED)
	_add(TEXT, Texts, "", Texts.METHODS, Needs.TEXT)
	_unsupported(TEXT, Texts.UNSUPPORTED)
	_add(NUMBER, Library, "number_", {"toFixed": 1, "toPrecision": 1, "toString": 1, "valueOf": 0}, Needs.NUMBER)
	_unsupported(NUMBER, ["toExponential", "toLocaleString"])
	_add(BOOLEAN, Library, "boolean_", {"toString": 0, "valueOf": 0}, Needs.BOOLEAN)
	_add(MAP, Library, "map_", {"get": 1, "set": 2, "has": 1, "delete": 1, "clear": 0, "forEach": 1, "keys": 0, "values": 0, "entries": 0}, Needs.MAP)
	_unsupported(MAP, ["getOrInsert", "getOrInsertComputed"])
	_add(SET, Library, "set_", {"add": 1, "has": 1, "delete": 1, "clear": 0, "forEach": 1, "keys": 0, "values": 0, "entries": 0}, Needs.SET)
	_unsupported(SET, ["union", "intersection", "difference", "symmetricDifference", "isSubsetOf", "isSupersetOf", "isDisjointFrom"])
	_add(ITERATOR, Library, "iterator_", {"next": 0}, Needs.ITERATOR)
	_unsupported(ITERATOR, ["map", "filter", "take", "drop", "flatMap", "reduce", "toArray", "forEach", "some", "every", "find"])
	_add(VECTOR, Library, "vector_", {"add": 1, "sub": 1, "scale": 1, "length": 0, "normalized": 0, "dot": 1}, Needs.VECTOR)


# ---------------------------------------------------------------- hledání jmen

static func value(name: String) -> Variant:
	return _globals.get(name, V.MISSING)


static func names() -> Array:
	return _globals.keys()


static func _lookup(object: V.JsObject, key: String) -> Variant:
	while object != null:
		if object.props.has(key):
			return object.props[key]
		if object.hidden != null and object.hidden.has(key):
			return object.hidden[key]
		if object is V.JsFunction and key in ["name", "length", "prototype"]:
			return true
		object = object.proto
	return true if key == "constructor" else V.MISSING


static func _is_unsupported(found: Variant) -> bool:
	return found is V.JsFunction and found.arity < 0


static func has(object: V.JsObject, key: String) -> bool:
	var found: Variant = _lookup(object, key)
	return not (found is Vector2i or _is_unsupported(found))


## JavaScript tu vlastnost má, CodeMage ne.
static func lacks(object: V.JsObject, key: String) -> bool:
	return _is_unsupported(_lookup(object, key))


## Všechna jména objektu a jeho předků pro návrhy oprav.
static func keys(object: V.JsObject) -> Array:
	var out := []
	var at := object
	while at != null:
		out.append_array(at.props.keys())
		if at.hidden != null:
			out.append_array(at.hidden.keys().filter(func(key): return not _is_unsupported(at.hidden[key])))
		at = at.proto
	if object is V.JsArray or object == ARRAY or object == TEXT:
		out.append("length")
	return out


static func error_prototype(type: String) -> V.JsObject:
	return _errors.get(type, _errors["Error"])


## Prototyp na svou třídu neukazuje, aby se objekty nedržely navzájem; najde se podle jména.
static func constructor_of(object: V.JsObject) -> Variant:
	var at := object
	while at != null:
		if at.kind.begins_with(PROTOTYPE):
			return _classes[at.kind.trim_prefix(PROTOTYPE)]
		at = at.proto
	return V.MISSING


static func is_toolbox(object: V.JsObject) -> bool:
	return object.kind in TOOLS


## Ověří this vestavěné metody, třeba po const pridej = pole.push.
static func accepts(rt, function: V.JsFunction, receiver: Variant) -> bool:
	var fits := false
	match function.owner:
		Needs.TEXT:
			fits = receiver is String
		Needs.NUMBER:
			fits = receiver is float
		Needs.BOOLEAN:
			fits = receiver is bool
		Needs.LIST:
			fits = receiver is V.JsArray
		Needs.MAP:
			fits = receiver is V.JsMap and receiver.kind == "Map"
		Needs.SET:
			fits = receiver is V.JsMap and receiver.kind == "Set"
		Needs.ITERATOR:
			fits = receiver is V.JsIterator
		Needs.FUNCTION:
			fits = receiver is V.JsFunction
		Needs.VECTOR:
			fits = receiver is V.JsObject and receiver.kind == "Vec2"
		Needs.HANDLE:
			fits = receiver is Runtime.Handle and receiver.kind == function.api.get_slice(".", 0)
	if not fits:
		rt.throw_js("TypeError", "%s called on incompatible receiver %s" % [function.name, rt.inspect(receiver)],
			"Metodě %s chybí správný objekt před tečkou." % function.name, "The method %s needs the right object before the dot." % function.name,
			"Volej ji jako objekt.%s(…)." % function.name, "Call it as object.%s(…)." % function.name)
	return fits


static func new_iterator(rt, kind: String, source: Variant, mode: String) -> V.JsIterator:
	var out := V.JsIterator.new(ITERATOR)
	out.kind = kind
	out.cursor = V.Cursor.new(source, mode)
	rt._heap.append(out)
	return out


# ---------------------------------------------------------------- třídy

static func _class(name: String, prototype: V.JsObject, call: Callable, arity: int) -> V.JsFunction:
	var out := _native(name, call, arity)
	out.builds = name
	out.prototype = prototype
	_classes[name] = out
	return out


static func _fill_classes() -> void:
	var object := _class("Object", OBJECT, func(rt, _this, args): return Library.build(rt, "Object", args, OBJECT), 1)
	_add(object, Library, "object_", {"keys": 1, "values": 1, "entries": 1, "assign": 2, "freeze": 1, "isFrozen": 1, "fromEntries": 1,
		"is": 2, "create": 2, "getPrototypeOf": 1, "hasOwn": 2})
	_unsupported(object, ["defineProperty", "defineProperties", "getOwnPropertyNames", "getOwnPropertyDescriptor", "getOwnPropertyDescriptors",
		"getOwnPropertySymbols", "groupBy", "isExtensible", "isSealed", "preventExtensions", "seal", "setPrototypeOf"])
	var array := _class("Array", ARRAY, func(rt, _this, args): return Library.build(rt, "Array", args, ARRAY), 1)
	_add(array, Library, "array_", {"from": 1, "isArray": 1, "of": 0})
	_unsupported(array, ["fromAsync"])
	var text := _class("String", TEXT, func(rt, _this, args): return rt.to_text(args[0]) if not args.is_empty() else "", 1)
	_add(text, Library, "text_", {"fromCharCode": 1, "fromCodePoint": 1})
	_unsupported(text, ["raw"])
	var number := _class("Number", NUMBER, func(rt, _this, args): return rt.to_number(args[0]) if not args.is_empty() else 0.0, 1)
	_add(number, Library, "number_", {"isFinite": 1, "isInteger": 1, "isNaN": 1, "isSafeInteger": 1})
	_add(number, Library, "global_", {"parseFloat": 1, "parseInt": 2})
	for item in [["MAX_SAFE_INTEGER", V.MAX_SAFE], ["MIN_SAFE_INTEGER", -V.MAX_SAFE], ["EPSILON", pow(2.0, -52.0)],
			["MAX_VALUE", Num.parse("1.7976931348623157e308")], ["MIN_VALUE", Num.parse("5e-324")], ["NaN", NAN], ["POSITIVE_INFINITY", INF], ["NEGATIVE_INFINITY", -INF]]:
		number.hide(item[0], item[1])
	_class("Boolean", BOOLEAN, func(rt, _this, args): return rt.truthy(args[0] if not args.is_empty() else null), 1)
	_class("Map", MAP, _needs_new.bind("Map"), 0)
	_class("Set", SET, _needs_new.bind("Set"), 0)
	_class("Vec2", VECTOR, _needs_new.bind("Vec2"), 2)
	_unsupported(_classes["Map"], ["groupBy"])
	for type: String in ERRORS:
		var prototype := _prototype(type, _errors["Error"] if type != "Error" else OBJECT)
		prototype.hide("name", type)
		prototype.hide("message", "")
		_errors[type] = prototype
		var made := _class(type, prototype, func(rt, _this, args): return Library.build(rt, type, args, prototype), 1)
		if type != "Error":
			made.proto = _classes["Error"]
	_add(_errors["Error"], Library, "error_", {"toString": 0})
	var stack := V.Accessor.new()
	stack.getter = _native("stack", _not_here.bind("stack"), -1)
	_errors["Error"].hide("stack", stack)
	_add(_classes["Error"], Library, "error_", {"captureStackTrace": 2})
	_globals.merge(_classes)
	_class("Function", FUNCTION, _not_here.bind("Function"), 1)


static func _needs_new(rt, _this: Variant, _args: Array, name: String) -> Variant:
	rt.throw_js("TypeError", "Constructor %s requires 'new'" % name, "Před %s chybí new." % name, "new is missing before %s." % name,
		"Napiš new %s(…)." % name, "Write new %s(…)." % name)
	return null


# ---------------------------------------------------------------- Math, JSON, console a volné funkce

static func _tool(name: String) -> V.JsObject:
	var out := V.JsObject.new(OBJECT)
	out.kind = name
	_globals[name] = out
	return out


static func _fill_tools() -> void:
	var math := _tool("Math")
	for name: String in Maths.CONSTANTS:
		math.hide(name, Num.parse(Maths.CONSTANTS[name]))
	for name: String in Maths.ONE:
		math.hide(name, _native(name, _math_one.bind(Callable(Maths, "of_" + name)), 1))
	for name: String in Maths.MANY:
		math.hide(name, _native(name, _math_many.bind(Callable(Maths, "of_" + name)), 2))
	math.hide("random", _native("random", func(rt, _this, _args): return rt.random()))
	_unsupported(math, ["fround", "f16round", "sumPrecise"])
	_add(_tool("JSON"), Library, "json_", {"stringify": 3, "parse": 2})
	var console := _tool("console")
	for name in ["log", "info", "debug"]:
		console.hide(name, _native(name, Library.global_print))
	_unsupported(console, ["error", "warn", "table", "group", "groupEnd", "dir", "time", "timeEnd", "assert", "count", "trace", "clear"])
	var free := V.JsObject.new(null)
	_add(free, Library, "global_", {"print": 0, "readline": 0, "isNaN": 1, "isFinite": 1, "setTimeout": 2, "clearTimeout": 1, "queueMicrotask": 1})
	_globals.merge(free.hidden)
	for name in ["parseInt", "parseFloat"]:
		_globals[name] = _globals["Number"].hidden[name]


static func _math_one(rt, _this: Variant, args: Array, function: Callable) -> Variant:
	return function.call(rt.to_number(args[0]) if not args.is_empty() else NAN)


static func _math_many(rt, _this: Variant, args: Array, function: Callable) -> Variant:
	rt.charge(args.size())
	return function.call(args.map(func(item): return rt.to_number(item)))


# ---------------------------------------------------------------- hra

static func _fill_game() -> void:
	for api: String in Runtime.API:
		var owner := api.get_slice(".", 0) if api.contains(".") else ""
		var name := api.get_slice(".", 1) if not owner.is_empty() else api
		var function := _native(name, func(rt, this, args): return rt.call_game(api, this, args), Runtime.API[api].replace("?", "").length(),
			Needs.HANDLE if not owner.is_empty() else Needs.ANYTHING)
		function.api = api
		if owner.is_empty():
			_globals[name] = function
			continue
		if not HANDLES.has(owner):
			HANDLES[owner] = _prototype("Object", OBJECT)
		HANDLES[owner].hide(name, function)
	_globals["Element"] = _enumeration(Runtime.ELEMENTS)
	_globals["Event"] = _enumeration(Equipment.RingEvent.keys())


static func _enumeration(in_order: Array) -> V.JsObject:
	var out := V.JsObject.new(OBJECT)
	for i in in_order.size():
		out.props[in_order[i]] = float(i)
	return out

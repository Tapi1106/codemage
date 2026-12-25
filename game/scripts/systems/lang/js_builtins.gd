extends RefCounted
## Vestavěná jména JavaScriptu a hry: Math, Object, Map, Element, wait… Objekty vzniknou jednou při načtení skriptu, jsou
## zmrazené a sdílí je všechny běhy. Zapisovat do nich nejde, takže se programy nemůžou ovlivnit navzájem.
## Samotné funkce jsou v js_library.gd a v souborech, které se načítají níže.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Num := preload("res://scripts/systems/lang/js_number.gd")
const Texts := preload("res://scripts/systems/lang/js_text.gd")
const Lists := preload("res://scripts/systems/lang/js_array.gd")
const Maths := preload("res://scripts/systems/lang/js_math.gd")
const Library := preload("res://scripts/systems/lang/js_library.gd")
const Objects := preload("res://scripts/systems/lang/js_object.gd")
const Collections := preload("res://scripts/systems/lang/js_collections.gd")
const Async := preload("res://scripts/systems/lang/js_async.gd")
const Console := preload("res://scripts/systems/lang/js_console.gd")
const Regex := preload("res://scripts/systems/lang/js_regex.gd")
const Dates := preload("res://scripts/systems/lang/js_date.gd")
const Iterators := preload("res://scripts/systems/lang/js_iterators.gd")
const Runtime := preload("res://scripts/systems/lang/lang_runtime.gd")

## Jaké this metoda potřebuje.
enum Needs { ANYTHING, TEXT, NUMBER, BOOLEAN, LIST, MAP, SET, ITERATOR, FUNCTION, VECTOR, HANDLE, SYMBOL, BIGINT, GENERATOR,
	ASYNC_GENERATOR, PROMISE, REGEXP, DATE, WEAK_MAP, WEAK_SET, ERROR }

const ERRORS := ["Error", "TypeError", "RangeError", "SyntaxError", "ReferenceError", "EvalError", "URIError", "AggregateError"]
const TOOLS := ["Math", "JSON", "console", "Reflect", "Intl"]
const PROTOTYPE := "prototype "     ## začátek kind u vestavěných prototypů, za ním je jméno třídy
## Rada k tomu, co JavaScript má a CodeMage ne.
const INSTEAD := {
	"fromAsync": ["Použij for await.", "Use for await."],
	"getYear": ["Použij getFullYear().", "Use getFullYear()."],
	"setYear": ["Použij setFullYear(rok).", "Use setFullYear(year)."],
	"__defineGetter__": ["Použij get v objektu nebo třídě.", "Use get in an object or a class."],
	"__defineSetter__": ["Použij set v objektu nebo třídě.", "Use set in an object or a class."],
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
static var GENERATOR := _prototype("Object", ITERATOR)
static var ASYNC_GENERATOR := _prototype("Object", OBJECT)
static var PROMISE := _prototype("Promise", OBJECT)
static var SYMBOL := _prototype("Symbol", OBJECT)
static var BIGINT := _prototype("BigInt", OBJECT)
static var REGEXP := _prototype("RegExp", OBJECT)
static var DATE := _prototype("Date", OBJECT)
static var TIMEOUT := _prototype("Object", OBJECT)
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
	var out := V.JsFunction.new(null)  # předka doplní parent_of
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


## Vlastnost, která se počítá při čtení.
static func _getter(target: V.JsObject, name: String, function: Callable, owner := Needs.ANYTHING, setter := Callable()) -> void:
	var out := V.Accessor.new()
	out.getter = _native(name, function, 0, owner)
	if not setter.is_null():
		out.setter = _native(name, setter, 1, owner)
	target.hide(name, out)


static func _fill_prototypes() -> void:
	_add(OBJECT, Objects, "object_", {"hasOwnProperty": 1, "isPrototypeOf": 1, "propertyIsEnumerable": 1, "toString": 0, "valueOf": 0, "toLocaleString": 0})
	_getter(OBJECT, "__proto__", Objects.object_get_proto, Needs.ANYTHING, Objects.object_set_proto)
	_unsupported(OBJECT, ["__defineGetter__", "__defineSetter__", "__lookupGetter__", "__lookupSetter__"])
	_add(FUNCTION, Library, "function_", {"call": 1, "apply": 2, "bind": 1, "toString": 0}, Needs.FUNCTION)
	_add(ARRAY, Lists, "", Lists.METHODS, Needs.LIST)
	ARRAY.hidden["with"].native = Lists.with_item
	ARRAY.hide(V.ITERATOR, ARRAY.hidden["values"])
	_add(TEXT, Texts, "", Texts.METHODS, Needs.TEXT)
	TEXT.hidden["match"].native = Texts.match_expression
	TEXT.hide(V.ITERATOR, _native("[Symbol.iterator]", func(rt, this, _args): return new_iterator(rt, "String Iterator", this, "values"), 0, Needs.TEXT))
	_unsupported(TEXT, Texts.UNSUPPORTED)
	_add(NUMBER, Library, "number_", {"toExponential": 1, "toFixed": 1, "toLocaleString": 0, "toPrecision": 1, "toString": 1, "valueOf": 0}, Needs.NUMBER)
	_add(BOOLEAN, Library, "boolean_", {"toString": 0, "valueOf": 0}, Needs.BOOLEAN)
	_add(SYMBOL, Library, "symbol_", {"toString": 0, "valueOf": 0}, Needs.SYMBOL)
	_getter(SYMBOL, "description", Library.symbol_description, Needs.SYMBOL)
	_add(BIGINT, Library, "bigint_", {"toLocaleString": 0, "toString": 0, "valueOf": 0}, Needs.BIGINT)
	_add(VECTOR, Library, "vector_", {"add": 1, "sub": 1, "scale": 1, "length": 0, "normalized": 0, "dot": 1}, Needs.VECTOR)
	_fill_collections()
	_fill_async()
	_add(REGEXP, Regex, "regexp_", {"exec": 1, "test": 1, "toString": 0}, Needs.REGEXP)
	for name in ["source", "flags", "global", "ignoreCase", "multiline", "dotAll", "unicode", "sticky", "hasIndices"]:
		_getter(REGEXP, name, Regex.regexp_property.bind(name), Needs.REGEXP)
	_unsupported(REGEXP, ["compile"])
	_fill_date()


static func _fill_collections() -> void:
	var common := {"clear": 0, "delete": 1, "entries": 0, "forEach": 1, "has": 1, "keys": 0, "values": 0}
	_add(MAP, Collections, "map_", common.merged({"get": 1, "set": 2}), Needs.MAP)
	MAP.hide(V.ITERATOR, MAP.hidden["entries"])
	_unsupported(MAP, ["getOrInsert", "getOrInsertComputed"])
	_add(SET, Collections, "set_", common.merged({"add": 1, "union": 1, "intersection": 1, "difference": 1, "symmetricDifference": 1,
		"isSubsetOf": 1, "isSupersetOf": 1, "isDisjointFrom": 1}), Needs.SET)
	SET.hide(V.ITERATOR, SET.hidden["values"])
	MAP.hide(V.TO_STRING_TAG, "Map")
	SET.hide(V.TO_STRING_TAG, "Set")
	_add(ITERATOR, Collections, "iterator_", {"every": 1, "find": 1, "forEach": 1, "next": 0, "reduce": 1, "some": 1, "toArray": 0}, Needs.ITERATOR)
	for how in ["map", "filter", "take", "drop", "flatMap"]:
		ITERATOR.hide(how, _native(how, Collections.iterator_pipe.bind(how), 1, Needs.ITERATOR))
	ITERATOR.hide(V.ITERATOR, _native("[Symbol.iterator]", Collections.iterator_self))
	_getter(ITERATOR, V.TO_STRING_TAG, func(_rt, this, _args): return this.kind, Needs.ITERATOR)
	_add(GENERATOR, Collections, "generator_", {"return": 1, "throw": 1}, Needs.GENERATOR)


static func _fill_async() -> void:
	_add(PROMISE, Async, "promise_", {"then": 2, "catch": 1, "finally": 1}, Needs.PROMISE)
	PROMISE.hide(V.TO_STRING_TAG, "Promise")
	var ways := {"next": V.Resume.NEXT, "return": V.Resume.RETURN, "throw": V.Resume.THROW}
	for name: String in ways:
		ASYNC_GENERATOR.hide(name, _native(name, Async.generator_ask.bind(ways[name]), 1, Needs.ASYNC_GENERATOR))
	ASYNC_GENERATOR.hide(V.ASYNC_ITERATOR, _native("[Symbol.asyncIterator]", Collections.iterator_self))
	ASYNC_GENERATOR.hide(V.TO_STRING_TAG, "AsyncGenerator")
	for name in ["ref", "unref", "refresh"]:
		TIMEOUT.hide(name, _native(name, Async.timeout_self))


static func _fill_date() -> void:
	for part: String in Dates.PARTS:
		for zone in ["", "UTC"]:
			var get_name: String = "get" + zone + part
			DATE.hide(get_name, _native(get_name, func(_rt, this, _args): return Dates.get_part(this, part), 0, Needs.DATE))
			if part != "Day":
				var set_name: String = "set" + zone + part
				DATE.hide(set_name, _native(set_name, func(rt, this, args): return Dates.set_part(rt, this, args, part), 1, Needs.DATE))
	for what: String in Dates.WRITERS:
		DATE.hide(what, _native(what, func(rt, this, args): return Dates.write(rt, this, args, what), 0, Needs.DATE))
	_add(DATE, Dates, "date_", {"getTime": 0, "getTimezoneOffset": 0, "setTime": 1}, Needs.DATE)
	DATE.hide("valueOf", _native("valueOf", Dates.date_getTime, 0, Needs.DATE))
	_unsupported(DATE, ["getYear", "setYear", "toGMTString"])


# ---------------------------------------------------------------- hledání jmen

static func value(name: String) -> Variant:
	return _globals.get(name, V.MISSING)


static func names() -> Array:
	return _globals.keys()


## Předek objektu. Vestavěná funkce na Function.prototype sama neukazuje, protože ten drží jiné vestavěné funkce a paměť by
## se neuvolnila.
static func parent_of(object: V.JsObject) -> V.JsObject:
	return FUNCTION if object.proto == null and object is V.JsFunction and object.node == null else object.proto


static func _lookup(object: V.JsObject, key: String) -> Variant:
	while object != null:
		if object.props.has(key):
			return object.props[key]
		if object.hidden != null and object.hidden.has(key):
			return object.hidden[key]
		if object is V.JsFunction and key in ["name", "length", "prototype"]:
			return true
		object = parent_of(object)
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
			out.append_array(at.hidden.keys().filter(func(key): return not key.begins_with(V.SYMBOL) and not _is_unsupported(at.hidden[key])))
		at = parent_of(at)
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
		at = parent_of(at)
	return V.MISSING


static func is_toolbox(object: V.JsObject) -> bool:
	return object.kind in TOOLS


## Ověří this vestavěné metody, třeba po const pridej = pole.push.
static func accepts(rt, function: V.JsFunction, receiver: Variant) -> bool:
	var fits := false
	match function.owner:
		Needs.TEXT:
			fits = receiver is String
			if fits:
				rt.charge_text(receiver.length())  # skoro každá metoda text projde nebo zkopíruje
		Needs.NUMBER:
			fits = receiver is float
		Needs.BOOLEAN:
			fits = receiver is bool
		Needs.LIST:
			fits = receiver is V.JsArray
		Needs.SYMBOL:
			fits = receiver is StringName
		Needs.BIGINT:
			fits = receiver is PackedInt32Array
		Needs.GENERATOR:
			fits = receiver is V.JsIterator and receiver.cursor is Iterators.Generator
		Needs.ASYNC_GENERATOR:
			fits = receiver is V.JsAsyncGenerator
		Needs.PROMISE:
			fits = receiver is V.JsPromise
		Needs.REGEXP:
			fits = receiver is V.JsRegExp
		Needs.DATE:
			fits = receiver is V.JsDate
		Needs.WEAK_MAP:
			fits = receiver is V.JsMap and receiver.kind == "WeakMap"
		Needs.WEAK_SET:
			fits = receiver is V.JsMap and receiver.kind == "WeakSet"
		Needs.ERROR:
			fits = receiver is V.JsObject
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
	_add(object, Objects, "object_", {"keys": 1, "values": 1, "entries": 1, "assign": 2, "freeze": 1, "isFrozen": 1, "fromEntries": 1,
		"is": 2, "create": 2, "getPrototypeOf": 1, "hasOwn": 2, "defineProperty": 3, "defineProperties": 2, "getOwnPropertyNames": 1,
		"getOwnPropertyDescriptor": 2, "getOwnPropertyDescriptors": 1, "getOwnPropertySymbols": 1, "groupBy": 2, "isExtensible": 1,
		"isSealed": 1, "preventExtensions": 1, "seal": 1, "setPrototypeOf": 2})
	var array := _class("Array", ARRAY, func(rt, _this, args): return Library.build(rt, "Array", args, ARRAY), 1)
	_add(array, Library, "array_", {"from": 1, "isArray": 1, "of": 0})
	_unsupported(array, ["fromAsync"])
	var text := _class("String", TEXT, _call_string, 1)
	_add(text, Library, "text_", {"fromCharCode": 1, "fromCodePoint": 1, "raw": 1})
	var number := _class("Number", NUMBER, _call_number, 1)
	_add(number, Library, "number_", {"isFinite": 1, "isInteger": 1, "isNaN": 1, "isSafeInteger": 1})
	_add(number, Library, "global_", {"parseFloat": 1, "parseInt": 2})
	for item in [["MAX_SAFE_INTEGER", V.MAX_SAFE], ["MIN_SAFE_INTEGER", -V.MAX_SAFE], ["EPSILON", pow(2.0, -52.0)],
			["MAX_VALUE", Num.parse("1.7976931348623157e308")], ["MIN_VALUE", Num.parse("5e-324")], ["NaN", NAN], ["POSITIVE_INFINITY", INF], ["NEGATIVE_INFINITY", -INF]]:
		number.hide(item[0], item[1])
	_class("Boolean", BOOLEAN, func(rt, _this, args): return rt.truthy(args[0] if not args.is_empty() else null), 1)
	_class("Map", MAP, _needs_new.bind("Map"), 0)
	_class("Set", SET, _needs_new.bind("Set"), 0)
	_class("Vec2", VECTOR, _needs_new.bind("Vec2"), 2)
	_add(_classes["Map"], Collections, "map_", {"groupBy": 2})
	_fill_weak()
	_fill_new_types()
	for type: String in ERRORS:
		var prototype := _prototype(type, _errors["Error"] if type != "Error" else OBJECT)
		prototype.hide("name", type)
		prototype.hide("message", "")
		_errors[type] = prototype
		var made := _class(type, prototype, func(rt, _this, args): return Library.build(rt, type, args, prototype), 1)
		if type != "Error":
			made.proto = _classes["Error"]
	_add(_errors["Error"], Library, "error_", {"toString": 0})
	_getter(_errors["Error"], "stack", Library.error_stack, Needs.ERROR)
	_add(_classes["Error"], Library, "error_", {"captureStackTrace": 2})
	_classes["Error"].props["stackTraceLimit"] = 10.0
	for name: String in _classes:
		if not _globals["Intl"].hidden.has(name):
			_globals[name] = _classes[name]
	_class("Function", FUNCTION, _not_here.bind("Function"), 1)


static func _call_string(rt, _this: Variant, args: Array) -> Variant:
	if args.is_empty():
		return ""
	return rt.symbol_text(args[0]) if args[0] is StringName else rt.to_text(args[0])


static func _call_number(rt, _this: Variant, args: Array) -> Variant:
	var value: Variant = rt.to_numeric(args[0]) if not args.is_empty() else 0.0
	return Library.Big.to_float(value) if value is PackedInt32Array else value


static func _fill_weak() -> void:
	var map := _prototype("WeakMap", OBJECT)
	_add(map, Collections, "map_", {"get": 1, "set": 2, "has": 1, "delete": 1}, Needs.WEAK_MAP)
	map.hide(V.TO_STRING_TAG, "WeakMap")
	_class("WeakMap", map, _needs_new.bind("WeakMap"), 0)
	var set_ := _prototype("WeakSet", OBJECT)
	_add(set_, Collections, "set_", {"add": 1, "has": 1, "delete": 1}, Needs.WEAK_SET)
	set_.hide(V.TO_STRING_TAG, "WeakSet")
	_class("WeakSet", set_, _needs_new.bind("WeakSet"), 0)


static func _fill_new_types() -> void:
	var symbol := _class("Symbol", SYMBOL, Library.symbol_new, 0)
	symbol.builds = ""
	_add(symbol, Library, "symbol_", {"for": 1, "keyFor": 1})
	for known: StringName in [V.ITERATOR, V.ASYNC_ITERATOR, V.HAS_INSTANCE, V.TO_PRIMITIVE, V.TO_STRING_TAG]:
		symbol.hide(str(known).get_slice("Symbol.", 1), known)
	_unsupported(symbol, ["isConcatSpreadable", "match", "matchAll", "replace", "search", "species", "split", "unscopables", "dispose", "asyncDispose"])
	var big := _class("BigInt", BIGINT, Library.bigint_new, 1)
	big.builds = ""
	_add(big, Library, "bigint_", {"asIntN": 2, "asUintN": 2})
	var promise := _class("Promise", PROMISE, _needs_new_promise, 1)
	_add(promise, Async, "promise_", {"resolve": 1, "reject": 1, "withResolvers": 0, "try": 1})
	for how in ["all", "allSettled", "any", "race"]:
		promise.hide(how, _native(how, Async.promise_combine.bind(how), 1))
	_class("RegExp", REGEXP, func(rt, _this, args): return Regex.build(rt, args, REGEXP), 2)
	_unsupported(_classes["RegExp"], ["escape"])
	var date := _class("Date", DATE, func(rt, _this, _args): return Dates.text(Dates.now(rt)), 7)
	_add(date, Dates, "date_", {"now": 0, "parse": 1})
	date.hide("UTC", _native("UTC", Dates.date_utc, 7))
	var intl := _tool("Intl")
	for name in ["NumberFormat", "DateTimeFormat", "Collator", "PluralRules"]:
		intl.hide(name, _class(name, _prototype(name, OBJECT), func(rt, _this, args): return Library.Intl.build(rt, name, args, _classes[name].prototype), 0))
	_unsupported(intl, ["DisplayNames", "DurationFormat", "ListFormat", "Locale", "RelativeTimeFormat", "Segmenter", "getCanonicalLocales", "supportedValuesOf"])


static func _needs_new_promise(rt, _this: Variant, _args: Array) -> Variant:
	rt.throw_js("TypeError", "Promise constructor cannot be invoked without 'new'", "Před Promise chybí new.", "new is missing before Promise.",
		"Napiš new Promise(…).", "Write new Promise(…).")
	return null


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
	_unsupported(math, ["f16round", "sumPrecise"])
	_add(_tool("JSON"), Library, "json_", {"stringify": 3, "parse": 2})
	var console := _tool("console")
	for name in ["log", "info", "debug", "warn", "error"]:
		console.hide(name, _native(name, Console.console_log))
	_add(console, Console, "console_", {"assert": 0, "clear": 0, "count": 0, "countReset": 0, "dir": 0, "group": 0, "groupEnd": 0,
		"table": 1, "time": 0, "timeEnd": 0, "timeLog": 0, "trace": 0})
	console.hide("groupCollapsed", _native("groupCollapsed", Console.console_group))
	_unsupported(console, ["dirxml", "profile", "profileEnd", "timeStamp"])
	_add(_tool("Reflect"), Objects, "reflect_", {"apply": 3, "construct": 2, "deleteProperty": 2, "get": 2, "getPrototypeOf": 1, "has": 2,
		"ownKeys": 1, "set": 3})
	_unsupported(_globals["Reflect"], ["defineProperty", "getOwnPropertyDescriptor", "isExtensible", "preventExtensions", "setPrototypeOf"])
	var performance := _tool("performance")
	performance.hide("now", _native("now", Library.global_performance_now))
	_unsupported(performance, ["mark", "measure", "timeOrigin", "getEntries"])
	var free := V.JsObject.new(null)
	_add(free, Library, "global_", {"readline": 0, "isNaN": 1, "isFinite": 1, "encodeURIComponent": 1, "encodeURI": 1, "decodeURIComponent": 1, "decodeURI": 1})
	_add(free, Async, "global_", {"setTimeout": 2, "clearTimeout": 1, "setInterval": 2, "clearInterval": 1, "setImmediate": 1, "clearImmediate": 1,
		"queueMicrotask": 1})
	_add(free, Objects, "global_", {"structuredClone": 1})
	free.hide("print", _native("print", Console.console_log))
	_globals.merge(free.hidden)
	for name in ["parseInt", "parseFloat"]:
		_globals[name] = _globals["Number"].hidden[name]


static func _math_one(rt, _this: Variant, args: Array, function: Callable) -> Variant:
	return function.call(rt.to_number(args[0]) if not args.is_empty() else NAN)


static func _math_many(rt, _this: Variant, args: Array, function: Callable) -> Variant:
	rt.charge(args.size() * 4)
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

extends RefCounted
## Metody a statické funkce Object, Reflect a structuredClone.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Runtime := preload("res://scripts/systems/lang/lang_runtime.gd")


static func arg(args: Array, at: int) -> Variant:
	return args[at] if at < args.size() else null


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
	return rt.new_array(_pairs(rt, args[0]).map(func(pair): return pair[1]))


static func object_entries(rt, _this: Variant, args: Array) -> Variant:
	if not _need_object(rt, arg(args, 0)):
		return null
	return rt.new_array(_pairs(rt, args[0]).map(func(pair): return rt.new_array(pair)))


## Vlastní vlastnosti jako [klíč, hodnota]. Text se kvůli tomu nepřevádí pro každý znak znovu.
static func _pairs(rt, target: Variant) -> Array:
	var keys: Array = rt.own_keys(target)
	rt.charge(keys.size() * 8)
	if target is String:
		var letters: Variant = rt.Builtins.Texts.split(rt, target, [""])
		return keys.map(func(key): return [key, letters.items[int(key)]]) if not rt._failed else []
	var out := []
	for key in keys:
		out.append([key, rt.get_member(target, key)])
		if rt._failed:
			return []
	return out


static func object_assign(rt, _this: Variant, args: Array) -> Variant:
	if not _need_object(rt, arg(args, 0)):
		return null
	for source in args.slice(1):
		for key in rt.own_keys(source) + rt.own_symbols(source):
			rt.set_member(args[0], key, rt.get_member(source, key))
			if rt._failed or not rt.tick():
				return null
	return args[0]


static func object_freeze(_rt, _this: Variant, args: Array) -> Variant:
	if arg(args, 0) is V.JsObject:
		args[0].frozen = true
	return arg(args, 0)


static func object_seal(_rt, _this: Variant, args: Array) -> Variant:
	if arg(args, 0) is V.JsObject:
		args[0].closed = true
		args[0].sealed = true
	return arg(args, 0)


static func object_preventExtensions(_rt, _this: Variant, args: Array) -> Variant:
	if arg(args, 0) is V.JsObject:
		args[0].closed = true
	return arg(args, 0)


## Objekt, do kterého nejde přidávat a nic v něm není, je zmrazený i bez freeze.
static func _is_bare(rt, target: V.JsObject) -> bool:
	return target.closed and target.hidden == null and rt.own_keys(target).is_empty()


static func object_isFrozen(rt, _this: Variant, args: Array) -> Variant:
	return args[0].frozen or _is_bare(rt, args[0]) if arg(args, 0) is V.JsObject else true


static func object_isSealed(rt, _this: Variant, args: Array) -> Variant:
	return args[0].frozen or args[0].sealed or _is_bare(rt, args[0]) if arg(args, 0) is V.JsObject else true


static func object_isExtensible(_rt, _this: Variant, args: Array) -> Variant:
	return not (args[0].frozen or args[0].closed) if arg(args, 0) is V.JsObject else false


static func object_fromEntries(rt, _this: Variant, args: Array) -> Variant:
	var out: V.JsObject = rt.new_object()
	var items: V.Cursor = rt.iterate(arg(args, 0), rt.to_text(arg(args, 0)) if arg(args, 0) == null or arg(args, 0) is Vector2i else "")
	while items != null and rt.tick() and items.next(rt):
		if not items.current is V.JsObject:
			rt.Builtins.Collections.not_an_entry(rt, items.current)
			break
		rt.set_member(out, rt.to_key(rt.get_member(items.current, "0")), rt.get_member(items.current, "1"))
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
	var out: V.JsObject = rt.new_object()
	out.proto = proto if proto is V.JsObject else null
	return object_defineProperties(rt, null, [out, args[1]]) if arg(args, 1) != null else out


static func object_getPrototypeOf(rt, _this: Variant, args: Array) -> Variant:
	if not _need_object(rt, arg(args, 0)):
		return null
	var proto: V.JsObject = rt.parent_of(args[0]) if args[0] is V.JsObject else rt.prototype_for(args[0])
	return proto if proto != null else V.NULL


static func object_hasOwn(rt, _this: Variant, args: Array) -> Variant:
	return rt.has_own(args[0], rt.to_key(arg(args, 1))) if _need_object(rt, arg(args, 0)) else null


static func object_hasOwnProperty(rt, this: Variant, args: Array) -> Variant:
	return object_hasOwn(rt, null, [this, arg(args, 0)])


static func object_propertyIsEnumerable(rt, this: Variant, args: Array) -> Variant:
	return _shows(rt, this, rt.to_key(arg(args, 0)))


## Je klíč ve výčtu, tedy v own_keys?
static func _shows(rt, target: Variant, key: String) -> bool:
	return (target is V.JsObject and target.props.has(key)) or (rt.to_position(key) >= 0 and rt.has_own(target, key) and (target is String or target is V.JsArray))


static func object_isPrototypeOf(rt, this: Variant, args: Array) -> Variant:
	var at: V.JsObject = rt.parent_of(args[0]) if arg(args, 0) is V.JsObject else null
	while at != null and not is_same(at, this) and rt.charge(16):
		at = rt.parent_of(at)
	return at != null


static func object_toString(rt, this: Variant, _args: Array) -> Variant:
	var name := "Object"
	if this is V.JsObject:
		var tag: Variant = rt.get_member(this, V.TO_STRING_TAG)
		if tag is String:
			name = tag
		elif this is V.JsArray or this is V.JsFunction or this.kind in ["Error", "Math", "JSON", "console", "Date", "RegExp"]:
			name = this.kind
	elif this is Runtime.Handle:
		name = this.kind
	else:
		name = {TYPE_NIL: "Undefined", TYPE_VECTOR2I: "Null", TYPE_STRING: "String", TYPE_FLOAT: "Number", TYPE_BOOL: "Boolean",
			TYPE_STRING_NAME: "Symbol", TYPE_PACKED_INT32_ARRAY: "BigInt"}[typeof(this)]
	return "[object %s]" % name


static func object_toLocaleString(rt, this: Variant, _args: Array) -> Variant:
	return rt.to_text(this)


static func object_valueOf(_rt, this: Variant, _args: Array) -> Variant:
	return this


static func object_groupBy(rt, _this: Variant, args: Array) -> Variant:
	var out: V.JsObject = rt.new_object()
	out.proto = null
	for pair in rt.Builtins.Collections.groups(rt, args, true):
		out.props[pair[0]] = rt.new_array(pair[1])
	return out


# ---------------------------------------------------------------- popisy vlastností

static func object_getOwnPropertyNames(rt, _this: Variant, args: Array) -> Variant:
	return rt.new_array(_own_names(rt, args[0])) if _need_object(rt, arg(args, 0)) else null


static func _own_names(rt, target: Variant) -> Array:
	var out: Array = rt.own_keys(target)
	if target is V.JsArray or target is String:
		out.append("length")
	elif target is V.JsFunction:
		out = ["length", "name"] + (["prototype"] if rt.prototype_of(target) != null else []) + out
	if target is V.JsObject and target.hidden != null:
		out.append_array(target.hidden.keys().filter(func(key): return not key.begins_with(V.SYMBOL) and not key in out))
	return out


static func object_getOwnPropertySymbols(rt, _this: Variant, args: Array) -> Variant:
	return rt.new_array(rt.own_symbols(args[0]).map(func(key): return StringName(key))) if _need_object(rt, arg(args, 0)) else null


## Vlastní hodnota bez zavolání getteru.
static func _raw(rt, target: Variant, key: String) -> Variant:
	if target is V.JsObject:
		if target.props.has(key):
			return target.props[key]
		if target.hidden != null and target.hidden.has(key):
			return target.hidden[key]
	return rt.get_member(target, key)


static func object_getOwnPropertyDescriptor(rt, _this: Variant, args: Array) -> Variant:
	if not _need_object(rt, arg(args, 0)):
		return null
	return _describe(rt, args[0], rt.to_key(arg(args, 1)))


static func _describe(rt, target: Variant, key: String) -> Variant:
	if not rt.has_own(target, key):
		return null
	var value: Variant = _raw(rt, target, key)
	var out: V.JsObject = rt.new_object()
	var limits := 0
	if target is V.JsObject:
		limits = 3 if target.frozen else (target.locked.get(key, 0) if target.locked != null else 0) | (2 if target.sealed else 0)
	if value is V.Accessor:
		out.props = {"get": value.getter, "set": value.setter}
	else:
		out.props = {"value": value, "writable": limits & 1 == 0 and not (target is V.JsFunction and key in ["name", "length"])}
	out.props["enumerable"] = _shows(rt, target, key)
	out.props["configurable"] = limits & 2 == 0 and not (target is V.JsArray and key == "length")
	return out


static func object_getOwnPropertyDescriptors(rt, _this: Variant, args: Array) -> Variant:
	if not _need_object(rt, arg(args, 0)):
		return null
	var out: V.JsObject = rt.new_object()
	for key in _own_names(rt, args[0]):
		out.props[key] = _describe(rt, args[0], key) if rt.tick() else null
	return out


static func object_defineProperty(rt, _this: Variant, args: Array) -> Variant:
	if not arg(args, 0) is V.JsObject:
		rt.throw_js("TypeError", "Object.defineProperty called on non-object", "defineProperty čeká objekt.", "defineProperty expects an object.")
		return null
	_define(rt, args[0], rt.to_key(arg(args, 1)), arg(args, 2))
	return args[0]


static func object_defineProperties(rt, _this: Variant, args: Array) -> Variant:
	if not arg(args, 0) is V.JsObject or not _need_object(rt, arg(args, 1)):
		return null
	for key in rt.own_keys(args[1]):
		if rt.tick():
			_define(rt, args[0], key, rt.get_member(args[1], key))
	return args[0]


static func _define(rt, target: V.JsObject, key: String, about: Variant) -> void:
	if rt._failed:
		return
	var shown: String = rt.shown_key(key)
	if not about is V.JsObject:
		rt.throw_js("TypeError", "Property description must be an object: " + rt.to_text(about), "Popis vlastnosti %s má být objekt, třeba { value: 1 }." % shown,
			"The description of %s should be an object such as { value: 1 }." % shown)
		return
	var own: bool = rt.has_own(target, key)
	if not own and (target.frozen or target.closed):
		rt.throw_js("TypeError", "Cannot define property %s, object is not extensible" % shown, "Do tohohle objektu nejde nic přidat.", "Nothing can be added to this object.")
		return
	if own and (target.frozen or (target.locked != null and target.locked.get(key, 0) & 2)):
		rt.throw_js("TypeError", "Cannot redefine property: " + shown, "Vlastnost %s už změnit nejde." % shown, "The property %s cannot be changed any more." % shown)
		return
	var value: Variant = _raw(rt, target, key) if own else null
	var accessor := V.Accessor.new()
	for part in ["get", "set"]:
		var function: Variant = rt.get_member(about, part)
		if function == null:
			continue
		if not function is V.JsFunction:
			rt.throw_js("TypeError", "%s must be a function: %s" % ["Getter" if part == "get" else "Setter", rt.to_text(function)], "%s má být funkce." % part, "%s should be a function." % part)
			return
		accessor.set(part + "ter", function)
		value = accessor
	if rt.has_member(about, "value"):
		value = rt.get_member(about, "value")
	if target is V.JsFunction and key == "name" and value is String:
		target.name = value
		return
	if target is V.JsArray and (rt.to_position(key) >= 0 or key == "length"):
		rt.set_member(target, key, value)
		return
	var shows: bool = key in target.props
	if rt.has_member(about, "enumerable"):
		shows = rt.truthy(rt.get_member(about, "enumerable"))
	if shows and not key.begins_with(V.SYMBOL):
		if target.hidden != null:
			target.hidden.erase(key)
		target.props[key] = value
	else:
		target.props.erase(key)
		target.hide(key, value)
	var limits := 0
	if not value is V.Accessor and not (rt.truthy(rt.get_member(about, "writable")) if rt.has_member(about, "writable") else own):
		limits |= 1
	if not (rt.truthy(rt.get_member(about, "configurable")) if rt.has_member(about, "configurable") else own):
		limits |= 2
	if limits > 0 or target.locked != null:
		if target.locked == null:
			target.locked = {}
		target.locked[key] = limits


static func object_setPrototypeOf(rt, _this: Variant, args: Array) -> Variant:
	var proto: Variant = arg(args, 1)
	if not _need_object(rt, arg(args, 0)):
		return null
	if not (proto is V.JsObject or proto is Vector2i):
		rt.throw_js("TypeError", "Object prototype may only be an Object or null: " + rt.to_text(proto), "Prototyp má být objekt nebo null.", "A prototype should be an object or null.")
	elif args[0] is V.JsObject:
		set_proto(rt, args[0], proto)
	return args[0]


static func set_proto(rt, target: V.JsObject, proto: Variant) -> void:
	if target.frozen or target.closed:
		rt.throw_js("TypeError", "%s is not extensible" % rt._shape(target), "Zamčenému objektu nejde změnit prototyp.", "The prototype of a locked object cannot be changed.")
		return
	var at: V.JsObject = proto if proto is V.JsObject else null
	while at != null:
		if is_same(at, target):
			rt.throw_js("TypeError", "Cyclic __proto__ value", "Objekt nemůže být předkem sám sobě.", "An object cannot be its own ancestor.")
			return
		at = at.proto
		rt.charge(16)
	target.proto = proto if proto is V.JsObject else null


static func object_get_proto(rt, this: Variant, _args: Array) -> Variant:
	return object_getPrototypeOf(rt, null, [this])


static func object_set_proto(rt, this: Variant, args: Array) -> Variant:
	if this is V.JsObject and (arg(args, 0) is V.JsObject or arg(args, 0) is Vector2i):
		set_proto(rt, this, args[0])
	return null


# ---------------------------------------------------------------- Reflect

static func _need_target(rt, args: Array, name: String) -> bool:
	if arg(args, 0) is V.JsObject:
		return true
	rt.throw_js("TypeError", "Reflect.%s called on non-object" % name, "Reflect.%s čeká objekt." % name, "Reflect.%s expects an object." % name)
	return false


static func reflect_ownKeys(rt, _this: Variant, args: Array) -> Variant:
	if not _need_target(rt, args, "ownKeys"):
		return null
	return rt.new_array(_own_names(rt, args[0]) + rt.own_symbols(args[0]).map(func(key): return StringName(key)))


static func reflect_has(rt, _this: Variant, args: Array) -> Variant:
	return rt.has_member(args[0], rt.to_key(arg(args, 1))) if _need_target(rt, args, "has") else null


static func reflect_get(rt, _this: Variant, args: Array) -> Variant:
	return rt.get_member(args[0], rt.to_key(arg(args, 1))) if _need_target(rt, args, "get") else null


static func reflect_set(rt, _this: Variant, args: Array) -> Variant:
	if not _need_target(rt, args, "set"):
		return null
	rt.set_member(args[0], rt.to_key(arg(args, 1)), arg(args, 2))
	return not rt._failed or not rt.catch_error()


static func reflect_deleteProperty(rt, _this: Variant, args: Array) -> Variant:
	if not _need_target(rt, args, "deleteProperty"):
		return null
	return rt.delete_member(args[0], rt.to_key(arg(args, 1))) or not rt.catch_error()


static func reflect_getPrototypeOf(rt, _this: Variant, args: Array) -> Variant:
	return object_getPrototypeOf(rt, null, args) if _need_target(rt, args, "getPrototypeOf") else null


static func reflect_apply(rt, _this: Variant, args: Array) -> Variant:
	return rt.call_function(args[0], arg(args, 1), rt.iterate_all(arg(args, 2))) if rt.need_function(arg(args, 0)) else null


static func reflect_construct(rt, _this: Variant, args: Array) -> Variant:
	if not rt.is_constructor(arg(args, 0)):
		rt.throw_js("TypeError", "%s is not a constructor" % rt.inspect(arg(args, 0)), "Tohle se přes new vytvořit nedá.", "This cannot be created with new.")
		return null
	return rt.construct(args[0], rt.iterate_all(arg(args, 1)), arg(args, 2) if rt.is_constructor(arg(args, 2)) else args[0])


# ---------------------------------------------------------------- structuredClone

static func global_structuredClone(rt, _this: Variant, args: Array) -> Variant:
	return _clone(rt, arg(args, 0), {})


## done drží už zkopírované objekty, aby odkazy na totéž zůstaly odkazy na totéž.
static func _clone(rt, value: Variant, done: Dictionary) -> Variant:
	if not value is Object and not value is StringName:
		return value
	if value is V.JsObject and done.has(value):
		return done[value]
	if not value is V.JsObject or value is V.JsFunction or value is V.JsPromise or value is V.JsIterator or value.kind.begins_with("Weak"):
		var shown: String = rt.to_text(value) if value is V.JsFunction else (rt.symbol_text(value) if value is StringName else "#<%s>" % value.kind)
		rt.throw_js("Error", "%s could not be cloned." % shown, "Funkci ani symbol zkopírovat nejde.", "A function or a symbol cannot be copied.", "Kopírují se jen data.", "Only data can be copied.")
		if rt._thrown is V.JsObject:
			rt._thrown.hide("name", "DataCloneError")
		return null
	var out: Variant = rt.nested(5, _clone_object.bind(rt, value, done)) if rt.tick() and rt.enter_structure() else null
	rt.leave_structure()
	return out


static func _clone_object(rt, value: V.JsObject, done: Dictionary) -> Variant:
	var out: V.JsObject = null
	if value is V.JsArray:
		out = rt.new_array([])
		done[value] = out
		rt.charge(value.items.size() * 2)
		for item in value.items:
			out.items.append(_clone(rt, item, done))
			if rt._failed:
				return null
	elif value is V.JsMap:
		out = V.JsMap.new(rt.Builtins.MAP if value.kind == "Map" else rt.Builtins.SET)
		out.kind = value.kind
		rt._heap.append(out)
		done[value] = out
		rt.charge(value.entries.size() * 8)
		for key in value.entries:
			out.put(_clone(rt, key, done), _clone(rt, value.entries[key], done))
			if rt._failed:
				return null
	elif value is V.JsDate:
		out = V.JsDate.new(rt.Builtins.DATE, value.time)
	elif value is V.JsRegExp:
		out = rt.Builtins.Regex.create(rt, value.source, value.flags)
	elif value.kind == "Error":
		out = rt.new_error(rt.to_text(rt.get_member(value, "name")), rt.to_text(rt.get_member(value, "message")))
	else:
		out = rt.new_object()
	done[value] = out
	rt.charge(value.props.size() * 2)
	for key in (rt.own_keys(value) if not value is V.JsArray else value.props.keys()):
		out.props[key] = _clone(rt, rt.get_member(value, key), done)
		if rt._failed:
			return null
	return out

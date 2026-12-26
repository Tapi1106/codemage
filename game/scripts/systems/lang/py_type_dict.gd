extends RefCounted
## Typy dict, set, frozenset a pohledy na slovník.

const O := preload("res://scripts/systems/lang/py_objects.gd")
const Base := preload("res://scripts/systems/lang/py_type_object.gd")
const FAIL := O.FAIL


static func install() -> void:
	_dict()
	_views()
	_sets()


static func _none(done: bool) -> Variant:
	return null if done else FAIL


# ---------------------------------------------------------------- dict

static func _dict() -> void:
	var type := O.DICT
	type.ns["__hash__"] = null
	type.make = func(rt, args, kw):
		var out := O.dict()
		if args.size() > 1:
			return rt.fail("TypeError", "dict expected at most 1 argument, got %d" % args.size())
		return out if _fill(rt, out, args, kw) else FAIL
	Base.operators(type, ["or"], ["or"])
	Base.container(type, true)
	O.methods(type, {
		"__init__": [func(rt, a, k): return _none(_fill(rt, a[0], a.slice(1), k)), 0, 1, ["*"]],
		"__ior__": [func(rt, a, _k): return a[0] if rt.update_dict(a[0], a[1]) else FAIL, 1],
		"__reversed__": [func(rt, a, _k): return _reversed_keys(rt, a[0], "keys")],
		"get": [func(rt, a, _k):
			var out: Variant = rt.dict_get(a[0], a[1])
			if out is Vector2i and out == O.UNSET:
				return a[2] if a.size() > 2 else null
			return out, 1, 2],
		"keys": [func(_rt, a, _k): return view(a[0], "keys")],
		"values": [func(_rt, a, _k): return view(a[0], "values")],
		"items": [func(_rt, a, _k): return view(a[0], "items")],
		"update": [func(rt, a, k): return _none(_fill(rt, a[0], a.slice(1), k)), 0, 1, ["*"]],
		"setdefault": [func(rt, a, _k):
			var out: Variant = rt.dict_get(a[0], a[1])
			if out is Vector2i and out == O.UNSET:
				out = a[2] if a.size() > 2 else null
				return out if rt.dict_set(a[0], a[1], out) else FAIL
			return out, 1, 2],
		"pop": [func(rt, a, _k):
			var key: Variant = rt.key_of(a[1])
			if key is Vector2i:
				return key
			if a[0].m.has(key):
				var out: Variant = a[0].m[key]
				rt.dict_erase(a[0], key)
				return out
			return a[2] if a.size() > 2 else rt.fail_with("KeyError", [a[1]], a[0]), 1, 2],
		"popitem": [func(rt, a, _k):
			if a[0].m.is_empty():
				return rt.fail_with("KeyError", ["popitem(): dictionary is empty"])
			var key: Variant = a[0].m.keys().back()
			var out := O.tuple([a[0].original(key), a[0].m[key]])
			rt.dict_erase(a[0], key)
			return out if rt.work(a[0].m.size() >> 5) else FAIL],
		"clear": [func(_rt, a, _k):
			a[0].m.clear()
			a[0].odd.clear()
			return null],
		"copy": [func(rt, a, _k): return copy(rt, a[0])],
	})
	type.ns["fromkeys"] = O.wrapped("fromkeys", _fromkeys, O.CLASSMETHOD, 2, 3)


static func _fill(rt: Object, dict: O.Dict, args: Array, kw: Variant) -> bool:
	if not args.is_empty() and not rt.update_dict(dict, args[0]):
		return false
	if kw != null:
		for key: String in kw:
			rt.dict_set(dict, key, kw[key])
	return true


static func copy(rt: Object, dict: O.Dict) -> Variant:
	if not rt.roomy(dict.m.size() * 2):
		return FAIL
	var out := O.dict(dict.m.duplicate())
	out.odd = dict.odd.duplicate()
	rt.hold(out, out)
	return out


static func _fromkeys(rt: Object, args: Array, _kw: Variant) -> Variant:
	var out: Variant = O.dict() if args[0] == O.DICT else rt.settle(rt.enter(args[0], []))
	var keys: Variant = rt.collect(args[1]) if not out is Vector2i else FAIL
	if keys is Vector2i:
		return FAIL
	for key: Variant in keys:
		if not rt.dict_set(out, key, args[2] if args.size() > 2 else null):
			return FAIL
	return out


static func view(dict: O.Dict, what: String) -> O.View:
	var out := O.View.new()
	out.cls = O.DICT_KEYS if what == "keys" else (O.DICT_VALUES if what == "values" else O.DICT_ITEMS)
	out.of = dict
	out.what = what
	return out


static func _reversed_keys(rt: Object, dict: O.Dict, what: String) -> Variant:
	var out: Variant = rt.iterate(view(dict, what))
	if out is O.Iter:
		out.items.reverse()
	return out


static func _views() -> void:
	for type: O.Type in [O.DICT_KEYS, O.DICT_VALUES, O.DICT_ITEMS]:
		type.final = true
		Base.container(type, false, false)
		O.methods(type, {"__reversed__": [func(rt, a, _k): return _reversed_keys(rt, a[0].of, a[0].what)]})
		O.slots(type, {"mapping": func(_rt, x): return x.of})
	for type: O.Type in [O.DICT_KEYS, O.DICT_ITEMS]:
		type.ns["__hash__"] = null
		Base.operators(type, ["sub", "and", "or", "xor"], ["sub", "and", "or", "xor"])
		O.methods(type, {"isdisjoint": [_isdisjoint, 1]})


# ---------------------------------------------------------------- set

static func _sets() -> void:
	O.SET.ns["__hash__"] = null
	O.SET.make = func(rt, args, kw): return _make(rt, args, kw, O.SET)
	O.FROZENSET.make = func(rt, args, kw):
		if args.size() == 1 and args[0] is O.SetObj and args[0].cls == O.FROZENSET:
			return args[0]
		return _make(rt, args, kw, O.FROZENSET)
	for type: O.Type in [O.SET, O.FROZENSET]:
		Base.operators(type, ["sub", "and", "or", "xor"], ["sub", "and", "or", "xor"])
		Base.container(type, false, false)
		O.methods(type, {
			"union": [func(rt, a, _k): return _combine(rt, a, 10), 0, -1],
			"intersection": [func(rt, a, _k): return _combine(rt, a, 9), 0, -1],
			"difference": [func(rt, a, _k): return _combine(rt, a, 1), 0, -1],
			"symmetric_difference": [func(rt, a, _k): return _combine(rt, a, 11), 1],
			"issubset": [func(rt, a, _k):
				var other: Variant = as_keys(rt, a[1])
				return FAIL if other == null else other.has_all(a[0].m.keys()), 1],
			"issuperset": [func(rt, a, _k):
				var other: Variant = as_keys(rt, a[1])
				return FAIL if other == null else a[0].m.has_all(other.keys()), 1],
			"isdisjoint": [_isdisjoint, 1],
			"copy": [func(rt, a, _k): return O.set_of(a[0].m.duplicate(), a[0].cls.layout) if rt.roomy(a[0].m.size()) else FAIL],
		})
	O.methods(O.SET, {
		"__init__": [func(rt, a, _k):
			a[0].m.clear()
			return null if a.size() == 1 else _change(rt, a, 10), 0, 1],
		"add": [func(rt, a, _k):
			rt.hold_set(a[0], a[1])
			return _none(rt.set_add(a[0], a[1])), 1],
		"discard": [func(rt, a, _k):
			var key: Variant = _key(rt, a[1])
			if key is Vector2i:
				return key
			a[0].m.erase(key)
			return null, 1],
		"remove": [func(rt, a, _k):
			var key: Variant = _key(rt, a[1])
			if key is Vector2i:
				return key
			return null if a[0].m.erase(key) else rt.fail_with("KeyError", [a[1]], a[0]), 1],
		"pop": [func(rt, a, _k):
			if a[0].m.is_empty():
				return rt.fail_with("KeyError", ["pop from an empty set"])
			for key: Variant in a[0].m:
				var out: Variant = rt.set_values(a[0])[0] if a[0].m.size() < 200 else a[0].m[key]
				a[0].m.erase(rt.key_of(out))
				return out if rt.work(a[0].m.size() >> 4) else FAIL],
		"clear": [func(_rt, a, _k):
			a[0].m.clear()
			return null],
		"update": [func(rt, a, _k): return _change(rt, a, 10), 0, -1],
		"intersection_update": [func(rt, a, _k): return _change(rt, a, 9), 0, -1],
		"difference_update": [func(rt, a, _k): return _change(rt, a, 1), 0, -1],
		"symmetric_difference_update": [func(rt, a, _k): return _change(rt, a, 11), 1],
	})


static func _make(rt: Object, args: Array, kw: Variant, type: O.Type) -> Variant:
	if args.size() > 1 or kw != null and not kw.is_empty():
		return rt.fail("TypeError", "%s expected at most 1 argument, got %d" % [type.name, args.size()] if args.size() > 1 else type.name + "() takes no keyword arguments")
	if args.is_empty():
		return O.set_of({}, type)
	var keys: Variant = as_keys(rt, args[0])
	return FAIL if keys == null else O.set_of(keys if not args[0] is O.SetObj else keys.duplicate(), type)


## Množinu smí hledat i podle množiny: ta se porovná jako frozenset.
static func _key(rt: Object, value: Variant) -> Variant:
	if value is O.SetObj and value.cls == O.SET:
		return rt.key_of(O.set_of(value.m, O.FROZENSET))
	return rt.key_of(value)


## Prvky čehokoli procházitelného jako {základní tvar: hodnota}; null = výjimka.
static func as_keys(rt: Object, value: Variant) -> Variant:
	if value is O.SetObj:
		return value.m if rt.work(value.m.size() >> 3) else null
	var items: Variant = rt.collect(value)
	if items is Vector2i:
		return null
	var out := O.set_of({})
	for item: Variant in items:
		if not rt.set_add(out, item):
			return null
	return out.m


static func _combine(rt: Object, args: Array, which: int) -> Variant:
	var out: Variant = O.set_of(args[0].m.duplicate(), args[0].cls.layout) if rt.roomy(args[0].m.size()) else FAIL
	for i in range(1, args.size()):
		var keys: Variant = as_keys(rt, args[i]) if not out is Vector2i else null
		if keys == null:
			return FAIL
		out = rt.set_operation(which, out, keys)
	return out


static func _change(rt: Object, args: Array, which: int) -> Variant:
	var out: Variant = _combine(rt, args, which)
	if out is Vector2i:
		return out
	args[0].m = out.m
	if not out.m.is_empty():
		rt.hold_set(args[0], out.m.values()[0])
	return null


static func _isdisjoint(rt: Object, args: Array, _kw: Variant) -> Variant:
	var own: Dictionary = rt.keys_of(args[0])
	var other: Variant = as_keys(rt, args[1])
	if other == null:
		return FAIL
	return not other.keys().any(func(key: Variant) -> bool: return own.has(key))

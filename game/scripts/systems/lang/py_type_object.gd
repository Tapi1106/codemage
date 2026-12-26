extends RefCounted
## Atributy a metody základních typů: object, type, funkce, property, super, výjimky, iterátory a generátory.

const O := preload("res://scripts/systems/lang/py_objects.gd")
const Op := preload("res://scripts/systems/lang/py_ops.gd")
const FAIL := O.FAIL


static func install() -> void:
	_object()
	_type()
	_functions()
	_wrappers()
	_exceptions()
	_iterators()
	_rest()


# ---------------------------------------------------------------- object

static func _object() -> void:
	var type := O.OBJECT
	type.ns["__doc__"] = null
	type.ns["__module__"] = "builtins"
	type.ns["__new__"] = O.wrapped("__new__", _new, O.STATICMETHOD, 1, -1, ["*"])
	type.ns["__init_subclass__"] = O.wrapped("__init_subclass__", _nothing, O.CLASSMETHOD, 1, 1)
	O.slots(type, {
		"__class__": [func(rt, x): return rt.type_of(x), _set_class],
		"__dict__": [_get_dict, func(rt, x, value):
			if not value is O.Dict or not x is O.Obj or not x.d is Dictionary:
				return rt.fail("TypeError", "__dict__ must be set to a dictionary, not a '%s'" % rt.type_name(value))
			x.d = value.m
			return null],
	})
	type.make = func(rt, args, kw):
		return rt.allocate(type, [], null) if args.is_empty() and kw == null else rt.fail("TypeError", "object() takes no arguments")
	O.methods(type, {
		"__init__": [_init_object, 0, -1, ["*"]],
		"__repr__": [func(rt, a, _k): return rt.builtin_repr(a[0])],
		"__str__": [func(rt, a, _k): return rt.enter_text(a[0], true) if _plain_text(a[0]) else rt.builtin_text(a[0])],
		"__format__": [func(rt, a, _k): return rt.format_value(a[0], a[1]) if a[0] is O.Value or a[1] != "" else rt.enter_text(a[0], false), 1],
		"__hash__": [func(rt, a, _k): return _hash(rt, a[0])],
		"__eq__": [_equal, 1],
		"__ne__": [func(rt, a, _k):
			var same: Variant = _equal(rt, a, null)
			return same if not same is bool else not same, 1],
		"__getattribute__": [func(rt, a, _k):
			var out: Variant = rt.look(a[0], a[1])
			return rt.no_attribute(a[0], a[1]) if out is Vector2i and out == O.UNSET else out, 1],
		"__setattr__": [func(rt, a, _k): return rt.put_attribute(a[0], a[1], a[2]), 2],
		"__delattr__": [func(rt, a, _k): return rt.put_attribute(a[0], a[1], O.UNSET), 1],
		"__dir__": [func(rt, a, _k): return rt.new_list(rt.names_of(a[0]))],
		"__sizeof__": [func(_rt, _a, _k): return 48],
	})
	for which in 4:
		var name := Op.ORDER_DUNDERS[which]
		type.ns[name] = O.native(name, func(rt, a, _k): return rt.order_builtin(which, a[0], a[1]), 1, 1, null, type)
	O.seal(type)


## str(objekt) používá __repr__ třídy; výjimky a texty mají vlastní.
static func _plain_text(value: Variant) -> bool:
	return value is O.Obj and not value is O.Exc and not (value is O.Value and value.v is String)


static func _nothing(_rt: Object, _args: Array, _kw: Variant) -> Variant:
	return null


static func _new(rt: Object, args: Array, kw: Variant) -> Variant:
	var type: Variant = args[0]
	if not type is O.Type:
		return rt.fail("TypeError", "object.__new__(X): X is not a type object (%s)" % rt.type_name(type))
	var rest := args.slice(1)
	if not type.user:
		return rt.create(type, rest, kw)
	if not type.abstract.is_empty():
		return rt.create(type, rest, kw)
	if type.layout == O.OBJECT and (not rest.is_empty() or kw != null and not kw.is_empty()):
		var maker: Variant = type.find("__new__")
		if maker is O.Wrapper and not maker.fn is O.Native:
			return rt.fail("TypeError", "object.__new__() takes exactly one argument (the type to instantiate)")
	return rt.allocate(type, rest, kw)


static func _init_object(rt: Object, args: Array, kw: Variant) -> Variant:
	if args.size() == 1 and (kw == null or kw.is_empty()):
		return null
	var type: O.Type = rt.type_of(args[0])
	if type.layout != O.OBJECT:
		return null
	if type.find("__init__") is O.Func:
		return rt.fail("TypeError", "object.__init__() takes exactly one argument (the instance to initialize)")
	var maker: Variant = type.find("__new__")
	if maker is O.Wrapper and maker.fn is O.Native:
		return rt.fail("TypeError", "%s() takes no arguments" % type.name, [type])
	return null


static func _hash(rt: Object, value: Variant) -> Variant:
	if value is O.Obj and value.cls.user and value.cls.layout == O.OBJECT:
		return rt.identity(value) >> 4
	return rt.hash_of(rt.plain(value))


static func _equal(rt: Object, args: Array, _kw: Variant) -> Variant:
	var same: Variant = rt.equal_builtin(args[0], args[1]) if args[0] is O.Obj or args[1] is O.Obj else rt.equal(args[0], args[1])
	if same is bool and not same and (args[0] is O.Obj and args[0].cls.layout == O.OBJECT or rt.type_of(args[0]).layout != rt.type_of(args[1]).layout):
		return O.NOT_HANDLED
	return same


static func _get_dict(rt: Object, value: Variant) -> Variant:
	if (value is O.Func or value is O.Exc) and value.d == null:
		value.d = {}
	if not value is O.Obj or not value.d is Dictionary or value is O.RangeObj:
		return rt.no_attribute(value, "__dict__")
	return O.dict(value.d)


static func _set_class(rt: Object, value: Variant, type: Variant) -> Variant:
	if not type is O.Type:
		return rt.fail("TypeError", "__class__ must be set to a class, not '%s' object" % rt.type_name(type))
	if not type.user or not value is O.Obj or not value.cls.user or value.cls.layout != type.layout:
		return rt.fail("TypeError", "__class__ assignment only supported for mutable types or ModuleType subclasses")
	value.cls = type
	return null


# ---------------------------------------------------------------- type

static func _type() -> void:
	var type := O.TYPE
	type.make = func(rt, args, kw):
		if args.size() == 1:
			return rt.type_of(args[0])
		if args.size() != 3:
			return rt.fail("TypeError", "type() takes 1 or 3 arguments")
		return rt.allocate(O.TYPE, args, kw)
	O.slots(type, {
		"__name__": [func(_rt, x): return x.name, func(_rt, x, value):
			x.name = str(value)
			return null],
		"__qualname__": [func(_rt, x): return x.qualname, func(_rt, x, value):
			x.qualname = str(value)
			return null],
		"__module__": [func(_rt, x): return x.module, func(_rt, x, value):
			x.module = value
			return null],
		"__bases__": func(_rt, x): return O.tuple(x.bases.duplicate() if x != O.OBJECT else []),
		"__base__": func(_rt, x): return x.bases[0] if x != O.OBJECT else null,
		"__mro__": func(_rt, x): return O.tuple(x.mro.duplicate()),
		"__dict__": func(_rt, x): return O.dict(x.ns.duplicate()),
		"__abstractmethods__": func(rt, x): return O.set_of(_keyed(x.abstract), O.FROZENSET) if x.cls.all.has(rt.ABC_META) else rt.no_attribute(x, "__abstractmethods__"),
		"__annotations__": [func(_rt, x):
			if not x.ns.has("__annotations__"):
				if not x.user:
					return O.dict()
				x.ns["__annotations__"] = O.dict()
			return x.ns["__annotations__"], func(_rt, x, value):
			x.ns["__annotations__"] = value
			return null],
	})
	O.methods(type, {
		"__init__": [_nothing, 0, -1, ["*"]],
		"__call__": [func(rt, a, k): return rt.create(a[0], a.slice(1), k), 0, -1, ["*"]],
		"mro": [func(rt, a, _k): return rt.new_list(a[0].mro.duplicate())],
		"__subclasses__": [func(rt, a, _k): return rt.new_list(a[0].children.duplicate())],
		"__instancecheck__": [func(rt, a, _k): return rt.type_of(a[1]).all.has(a[0]), 1],
		"__subclasscheck__": [func(_rt, a, _k): return a[1] is O.Type and a[1].all.has(a[0]), 1],
		"__or__": [func(rt, a, _k): return rt.binary_builtin(10, a[0], a[1]), 1],
	})


static func _keyed(items: Array) -> Dictionary:
	var out := {}
	for item: Variant in items:
		out[item] = item
	return out


# ---------------------------------------------------------------- funkce

static func _functions() -> void:
	var text := func(field: String) -> Array:
		return [func(_rt, x): return x.get(field), func(rt, x, value):
			if not value is String:
				return rt.fail("TypeError", "__%s__ must be set to a string object" % field)
			x.set(field, value)
			return null]
	O.slots(O.FUNCTION, {
		"__name__": text.call("name"),
		"__qualname__": text.call("qualname"),
		"__doc__": [func(_rt, x): return x.doc, func(_rt, x, value):
			x.doc = value if not value is Vector2i else null
			return null],
		"__module__": [func(_rt, x): return x.d["__module__"] if x.d is Dictionary and x.d.has("__module__") else x.globals.get("__name__"), func(_rt, x, value):
			if x.d == null:
				x.d = {}
			x.d["__module__"] = value
			return null],
		"__defaults__": [func(_rt, x): return O.tuple(x.defaults) if not x.defaults.is_empty() else null, func(_rt, x, value):
			x.defaults = value.a if value is O.Tuple else []
			return null],
		"__kwdefaults__": func(_rt, x): return O.dict(x.kw_defaults) if not x.kw_defaults.is_empty() else null,
		"__globals__": func(_rt, x): return O.dict(x.globals),
		"__closure__": func(_rt, x): return O.tuple(x.cells.duplicate()) if not x.cells.is_empty() else null,
		"__annotations__": [func(_rt, x):
			if x.annotations == null:
				x.annotations = O.dict()
			return x.annotations, func(_rt, x, value):
			x.annotations = value
			return null],
		"__code__": _code,
	})
	O.methods(O.FUNCTION, {
		"__call__": [func(rt, a, k): return rt.enter(a[0], a.slice(1), k), 0, -1, ["*"]],
		"__get__": [func(_rt, a, _k): return O.bound(a[0], a[1]) if a[1] != null else a[0], 1, 2],
	})
	O.FUNCTION.final = true
	O.slots(O.CODE, {})
	O.slots(O.NATIVE, {
		"__name__": func(_rt, x): return x.name if x is O.Native else x.fn.name,
		"__qualname__": func(_rt, x):
			if x is O.Bound:
				x = x.fn
			return x.name if x.owner == null else x.owner.name + "." + x.name,
		"__module__": func(_rt, x): return "builtins" if x is O.Native and x.owner == null else null,
		"__doc__": func(_rt, _x): return null,
		"__self__": func(_rt, x): return x.me,
	})
	O.methods(O.NATIVE, {"__call__": [func(rt, a, k): return rt.enter(a[0], a.slice(1), k), 0, -1, ["*"]]})
	var through := func(name: String) -> Callable:
		return func(rt, x): return rt.attribute(x.fn, name)
	O.slots(O.METHOD, {
		"__self__": func(_rt, x): return x.me,
		"__func__": func(_rt, x): return x.fn,
		"__name__": through.call("__name__"),
		"__qualname__": through.call("__qualname__"),
		"__doc__": through.call("__doc__"),
		"__module__": through.call("__module__"),
	})
	O.methods(O.METHOD, {"__call__": [func(rt, a, k): return rt.enter(a[0], a.slice(1), k), 0, -1, ["*"]]})
	O.slots(O.CELL, {"cell_contents": func(rt, x): return rt.fail("ValueError", "Cell is empty") if x.v is Vector2i else x.v})
	O.PARTIAL.make = func(rt, args, kw):
		if args.is_empty():
			return rt.fail("TypeError", "type 'partial' takes at least one argument")
		var out := O.Partial.new()
		out.cls = O.PARTIAL
		out.fn = args[0]
		out.args = args.slice(1)
		out.kw = kw.duplicate() if kw != null else {}
		out.d = {}
		rt.keep(out)
		return out
	O.slots(O.PARTIAL, {
		"func": func(_rt, x): return x.fn,
		"args": func(_rt, x): return O.tuple(x.args),
		"keywords": func(_rt, x): return O.dict(x.kw),
	})


static func _code(_rt: Object, fn: O.Func) -> Variant:
	var out := O.Obj.new()
	var code := fn.code
	out.cls = O.CODE
	out.d = {"co_name": code.name, "co_qualname": code.qualname, "co_filename": code.file, "co_firstlineno": code.line,
		"co_argcount": code.positional, "co_posonlyargcount": code.positional_only, "co_kwonlyargcount": code.keyword_only,
		"co_varnames": O.tuple(code.params + code.names.keys().filter(func(name): return not name in code.params)),
		"co_freevars": O.tuple(code.free_names.duplicate())}
	return out


# ---------------------------------------------------------------- property, classmethod, super

static func _wrappers() -> void:
	O.PROPERTY.make = func(rt, args, kw):
		var out := O.Property.new()
		out.cls = O.PROPERTY
		var fields := ["fget", "fset", "fdel", "doc"]
		if args.size() > 4:
			return rt.fail("TypeError", "property expected at most 4 arguments, got %d" % args.size())
		for i in 4:
			var value: Variant = args[i] if i < args.size() else (kw.get(fields[i]) if kw != null else null)
			out.set(["getter", "setter", "deleter", "doc"][i], value)
		if out.doc == null and out.getter is O.Func:
			out.doc = out.getter.doc
		return out
	var changed := func(field: String) -> Array:
		return [func(_rt, a, _k):
			var out := O.Property.new()
			out.cls = O.PROPERTY
			for name: String in ["getter", "setter", "deleter", "doc", "name"]:
				out.set(name, a[0].get(name))
			out.set(field, a[1])
			return out, 1]
	O.methods(O.PROPERTY, {
		"getter": changed.call("getter"), "setter": changed.call("setter"), "deleter": changed.call("deleter"),
		"__get__": [func(rt, a, _k): return a[0] if a[1] == null else rt.enter(a[0].getter, [a[1]]), 1, 2],
		"__set__": [func(rt, a, _k): return rt.enter(a[0].setter, [a[1], a[2]]), 2],
	})
	O.slots(O.PROPERTY, {
		"fget": func(_rt, x): return x.getter,
		"fset": func(_rt, x): return x.setter,
		"fdel": func(_rt, x): return x.deleter,
		"__doc__": [func(_rt, x): return x.doc, func(_rt, x, value):
			x.doc = value
			return null],
	})
	for type: O.Type in [O.CLASSMETHOD, O.STATICMETHOD]:
		type.make = func(rt, args, _kw):
			if args.size() != 1:
				return rt.fail("TypeError", "%s expected 1 argument, got %d" % [type.name, args.size()])
			return rt.wrapper(args[0], type)
		O.slots(type, {
			"__func__": func(_rt, x): return x.fn,
			"__wrapped__": func(_rt, x): return x.fn,
			"__name__": func(rt, x): return rt.attribute(x.fn, "__name__"),
			"__doc__": func(rt, x): return rt.attribute(x.fn, "__doc__"),
		})
	O.SUPER.make = func(rt, args, _kw):
		if args.is_empty():
			return rt.fail("RuntimeError", "super(): no arguments")
		if args.size() != 2 or not args[0] is O.Type:
			return rt.fail("TypeError", "super() argument 1 must be a type, not %s" % rt.type_name(args[0]))
		return rt.make_super(args[0], args[1])


# ---------------------------------------------------------------- výjimky

static func _exceptions() -> void:
	var base := O.BASE_EXCEPTION
	base.ns["__hash__"] = O.OBJECT.ns["__hash__"]
	for name: String in O.EXCEPTIONS:
		var type: O.Type = O.types[name]
		type.make = func(rt, args, kw): return rt.make_exception(type, args, kw)
	O.methods(base, {
		"__init__": [func(rt, a, k):
			if k != null and not k.is_empty() and not a[0].cls.all.has(O.types.ImportError) and not a[0].cls.all.has(O.types.AttributeError) and not a[0].cls.all.has(O.types.NameError):
				return rt.fail("TypeError", "%s() takes no keyword arguments" % a[0].cls.name)
			a[0].args = a.slice(1)
			return null, 0, -1, ["*"]],
		"with_traceback": [func(_rt, a, _k): return a[0], 1],
		"add_note": [func(rt, a, _k):
			if not a[1] is String:
				return rt.fail("TypeError", "note must be a str, not '%s'" % rt.type_name(a[1]))
			if a[0].d == null:
				a[0].d = {}
			if not a[0].d.has("__notes__"):
				a[0].d["__notes__"] = rt.new_list([])
			a[0].d["__notes__"].a.append(a[1])
			return null, 1],
	})
	var other := func(field: String) -> Array:
		return [func(_rt, x): return x.get(field), func(rt, x, value):
			if value != null and not value is O.Exc:
				return rt.fail("TypeError", "exception %s must be None or derive from BaseException" % field)
			x.set(field, value)
			x.suppress = x.suppress or field == "cause"
			return null]
	O.slots(base, {
		"args": [func(_rt, x): return O.tuple(x.args), func(rt, x, value):
			var items: Variant = rt.collect(value)
			if items is Vector2i:
				return items
			x.args = items
			return null],
		"__cause__": other.call("cause"),
		"__context__": other.call("context"),
		"__suppress_context__": [func(_rt, x): return x.suppress, func(_rt, x, value):
			x.suppress = value
			return null],
		"__traceback__": [func(_rt, _x): return null, func(_rt, _x, _value): return null],
	})
	var first := func(_rt, x): return x.args[0] if not x.args.is_empty() else null
	var own := func(field: String, read: Callable) -> Array:
		return [func(rt, x): return x.d[field] if x.d is Dictionary and x.d.has(field) else read.call(rt, x), func(_rt, x, value):
			if x.d == null:
				x.d = {}
			x.d[field] = value
			return null]
	O.slots(O.types.StopIteration, {"value": own.call("value", first)})
	O.slots(O.types.SystemExit, {"code": own.call("code", first)})
	var name_of := func(_rt, x):
		return x.info if x.info is String else (x.info[1] if x.info is Array and x.info.size() > 1 and x.info[1] is String else null)
	for name: String in ["AttributeError", "NameError", "ImportError"]:
		O.slots(O.types[name], {"name": own.call("name", name_of)})
	O.slots(O.types.AttributeError, {"obj": own.call("obj", func(_rt, x): return x.info[0] if x.info is Array else null)})
	O.slots(O.types.ImportError, {"msg": own.call("msg", first)})
	O.slots(O.types.SyntaxError, {"msg": own.call("msg", first)})
	for name: String in ["errno", "strerror", "filename"]:
		O.types.OSError.ns[name] = null
	for name: String in ["lineno", "offset", "text", "filename"]:
		O.types.SyntaxError.ns[name] = null
	O.types.ImportError.ns["path"] = null
	for name: String in O.EXCEPTIONS:
		O.seal(O.types[name])


# ---------------------------------------------------------------- iterátory

static func _iterators() -> void:
	var next := func(rt, a, _k): return _stopped(rt, a[0], rt.advance(a[0]))
	O.methods(O.ITERATOR, {
		"__iter__": [func(_rt, a, _k): return a[0]],
		"__next__": [next],
	})
	O.ITERATOR.final = true
	O.methods(O.GENERATOR, {
		"__iter__": [func(_rt, a, _k): return a[0]],
		"__next__": [next],
		"send": [func(rt, a, _k): return _stopped(rt, a[0], rt.resume(a[0], a[1])), 1],
		"throw": [func(rt, a, _k):
			var error: Variant = a[1]
			if error is O.Type and error.all.has(O.BASE_EXCEPTION):
				error = rt.settle(rt.enter(error, a.slice(2, 3) if a.size() > 2 and a[2] != null else []))
			if not error is O.Exc:
				return FAIL if error is Vector2i else rt.fail("TypeError", "exceptions must be classes or instances deriving from BaseException, not %s" % rt.type_name(error))
			return _stopped(rt, a[0], rt.throw_in(a[0], error)), 1, 3],
		"close": [func(rt, a, _k): return rt.close(a[0])],
	})
	O.slots(O.GENERATOR, {
		"__name__": func(_rt, x): return x.name,
		"__qualname__": func(_rt, x): return x.qualname,
		"gi_running": func(_rt, x): return x.state == 2,
	})
	O.GENERATOR.final = true


## Konec iterátoru jako výjimka StopIteration s hodnotou z return.
static func _stopped(rt: Object, iterator: Variant, value: Variant) -> Variant:
	var finish := func() -> Variant:
		var out: Variant = iterator.result if iterator is O.Generator else null
		if iterator is O.Generator:
			iterator.result = null
		return rt.fail_with("StopIteration", [] if out == null else [out])
	return rt.after(value, func(out: Variant) -> Variant: return finish.call() if out is Vector2i and out == O.DONE else out)


# ---------------------------------------------------------------- zbytek

static func _rest() -> void:
	for type: O.Type in [O.NONE, O.ELLIPSIS, O.NOT_IMPLEMENTED]:
		type.final = true
	O.NONE.make = func(_rt, _args, _kw): return null
	O.MODULE.make = func(_rt, args, _kw): return O.module(args[0], {"__name__": args[0]})
	O.slots(O.ALIAS, {
		"__origin__": func(_rt, x): return x.origin,
		"__args__": func(_rt, x): return O.tuple(x.args),
	})
	O.ALIAS.make = func(_rt, args, _kw): return O.alias(args[0], args[1].a if args[1] is O.Tuple else [args[1]])
	O.slots(O.UNION, {"__args__": func(_rt, x): return O.tuple(x.args)})
	O.slots(O.TYPE_VAR, {"__name__": func(_rt, x): return x.args[0]})
	O.slots(O.VECTOR, {"x": func(_rt, v): return float(v.x), "y": func(_rt, v): return float(v.y)})
	O.methods(O.VECTOR, {
		"length": [func(_rt, a, _k): return a[0].length()],
		"normalized": [func(_rt, a, _k): return a[0].normalized()],
		"dot": [func(rt, a, _k): return a[0].dot(a[1]) if a[1] is Vector2 else rt.fail("TypeError", "dot() argument must be Vector2, not %s" % rt.type_name(a[1])), 1],
	})


# ---------------------------------------------------------------- pomůcky pro ostatní typy

## Operátory vestavěného typu jako metody: __add__, případně i __radd__.
static func operators(type: O.Type, names: Array, reflected: Array) -> void:
	for name: String in names:
		var which := Op.DUNDERS.find(name)
		var label := "__%s__" % name
		type.ns[label] = O.native(label, func(rt, a, _k): return rt.binary_builtin(which, a[0], a[1]), 1, 1, null, type)
	for name: String in reflected:
		var which := Op.DUNDERS.find(name)
		var label := "__r%s__" % name
		type.ns[label] = O.native(label, func(rt, a, _k): return rt.binary_builtin(which, a[1], a[0]), 1, 1, null, type)


## Metody, kterými se kolekce chová jako kolekce.
static func container(type: O.Type, writable := false, indexed := true) -> void:
	O.methods(type, {
		"__len__": [func(rt, a, _k): return builtin_length(rt, a[0])],
		"__iter__": [func(rt, a, _k): return iterate_builtin(rt, a[0])],
		"__contains__": [func(rt, a, _k): return contains_builtin(rt, a[0], a[1]), 1],
	})
	if indexed:
		O.methods(type, {"__getitem__": [func(rt, a, _k): return rt.item_builtin(a[0], a[1]), 1]})
	if writable:
		O.methods(type, {
			"__setitem__": [func(rt, a, _k): return rt.set_item_builtin(a[0], a[1], a[2]), 2],
			"__delitem__": [func(rt, a, _k): return rt.delete_item_builtin(a[0], a[1]), 1],
		})


## Totéž bez metod hráče v potomkovi: volá se ze super().__len__() a podobně.
static func builtin_length(rt: Object, value: Variant) -> Variant:
	value = rt.plain(value)
	if value is O.List or value is O.Tuple:
		return value.a.size()
	if value is O.Dict or value is O.SetObj:
		return value.m.size()
	return rt.length(value)


static func bare(value: Variant) -> Variant:
	if not value is O.Obj or not value.cls.user:
		return value
	if value is O.Value:
		return value.v
	var out: O.Obj
	if value is O.List:
		out = O.List.new()
		out.a = value.a
	elif value is O.Tuple:
		out = O.Tuple.new()
		out.a = value.a
	elif value is O.Dict:
		out = O.Dict.new()
		out.m = value.m
		out.odd = value.odd
	elif value is O.SetObj:
		out = O.SetObj.new()
		out.m = value.m
	else:
		return value
	out.cls = value.cls.layout
	return out


static func iterate_builtin(rt: Object, value: Variant) -> Variant:
	return rt.iterate(bare(value))


static func contains_builtin(rt: Object, value: Variant, wanted: Variant) -> Variant:
	return rt.contains(bare(value), wanted)


## Hodnota argumentu podle pořadí, nebo podle jména.
static func option(args: Array, at: int, kw: Variant, name: String, default: Variant = null) -> Variant:
	if at < args.size():
		return args[at]
	return kw.get(name, default) if kw != null else default

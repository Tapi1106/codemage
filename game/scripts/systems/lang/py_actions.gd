extends "res://scripts/systems/lang/py_operators.gd"
## Vzácnější instrukce (Op.RARE a dál). Funkce dostane rámec a místo instrukce a vrátí hodnotu pro její registr d,
## nebo FAIL či CALL.

var _actions: Array[Callable] = [_dict, _new_set, _slice, _unpack, _format, _unary, _iter, _get_iter, _func, _class, _import, _import_from,
	_import_all, _raise, _reraise, _matches, _handling, _with, _exit, _unset, _clear, _delete_global, _delete_item, _delete_attribute,
	_load_name, _store_name, _delete_name, _load_cell_name, _assert, _extend, _set_add, _set_extend, _update, _to_tuple, _call_named,
	_call_spread, _send, _result_of, _sequence, _part, _parts, _mapping, _instance, _annotate, _super, _trace_name, _trace_line,
	_loop_mark, _loop_pass, _make_cell, _delegate, _abandon]
const GAME_FUNCTIONS: Array[String] = ["level", "rand", "wait", "vec2"]

var _quiet := false                 ## záznam běhu nesmí spouštět metody hráče


func _dict(f: O.Frame, pc: int) -> Variant:
	var ops := f.code.ops
	var out := O.dict()
	for i in ops[pc + 3]:
		if not dict_set(out, f.r[ops[pc + 2] + i * 2], f.r[ops[pc + 2] + i * 2 + 1]):
			return FAIL
	return out


func _new_set(f: O.Frame, pc: int) -> Variant:
	var ops := f.code.ops
	var out := O.set_of({})
	for i in ops[pc + 3]:
		if not set_add(out, f.r[ops[pc + 2] + i]):
			return FAIL
	return out


func _slice(f: O.Frame, pc: int) -> Variant:
	var at := f.code.ops[pc + 2]
	return make_slice(f.r[at], f.r[at + 1], f.r[at + 2])


func make_slice(from: Variant, to: Variant, by: Variant) -> O.Slice:
	var out := O.Slice.new()
	out.cls = O.SLICE
	out.start = from
	out.stop = to
	out.step = by
	return out


func _unpack(f: O.Frame, pc: int) -> Variant:
	var ops := f.code.ops
	var value: Variant = f.r[ops[pc + 2]]
	var start_at := ops[pc + 3]
	var count := ops[pc + 4]
	var star := ops[pc + 5]
	var items: Array
	if (value is O.List or value is O.Tuple) and not value.cls.user:
		items = value.a
	else:
		var iterator: Variant = settle(iterate(value))
		if iterator is Vector2i:
			if caught("TypeError"):
				return fail("TypeError", "cannot unpack non-iterable %s object" % type_name(value))
			return iterator
		while star < count or items.size() <= count:
			var next: Variant = step(iterator)
			if next is Vector2i:
				if next == FAIL:
					return next
				break
			items.append(next)
			if not work(2):
				return FAIL
	if star == count:
		if items.size() < count:
			return fail("ValueError", "not enough values to unpack (expected %d, got %d)" % [count, items.size()], [count, items.size()])
		if items.size() > count:
			return fail("ValueError", "too many values to unpack (expected %d)" % count, [count, items.size()])
		for i in count:
			f.r[start_at + i] = items[i]
		return null
	if items.size() < count - 1:
		return fail("ValueError", "not enough values to unpack (expected at least %d, got %d)" % [count - 1, items.size()], [count - 1, items.size()])
	var more := items.size() - count + 1
	if not work(more >> 2):
		return FAIL
	for i in count:
		f.r[start_at + i] = items[i] if i < star else (new_list(items.slice(star, star + more)) if i == star else items[i + more - 1])
	return null


func _format(f: O.Frame, pc: int) -> Variant:
	var ops := f.code.ops
	var value: Variant = f.r[ops[pc + 2]]
	var how: String = f.r[ops[pc + 3]]
	var spec: String = f.r[ops[pc + 4]]
	if how == "" and value is O.Obj and value.cls.user:
		var fn: Variant = hook(value, "__format__")
		if fn != null:
			return defer(fn, [value, spec], null, func(out: Variant) -> Variant:
				return out if out is String else fail("TypeError", "__format__ must return a str, not %s" % type_name(out)))
	if spec == "":
		if value is String and how == "":
			return value
		if how == "a":
			return converted(value, how)
		return enter_text(value, how == "r")
	if how != "":
		return after(enter_text(value, how != "s"), func(text: Variant) -> Variant: return format_value(ascii(text) if how == "a" else text, spec))
	return format_value(value, spec)


func _unary(f: O.Frame, pc: int) -> Variant:
	return unary(f.code.ops[pc + 3], f.r[f.code.ops[pc + 2]])


## Připraví tři registry pro FOR: u seznamu [pole, index], u range [číslo, zbývá, krok], jinak iterátor.
func _iter(f: O.Frame, pc: int) -> Variant:
	var at := f.code.ops[pc + 1]
	var value: Variant = f.r[f.code.ops[pc + 2]]
	if value is O.Obj and not value.cls.user:
		if value is O.List or value is O.Tuple:
			f.r[at + 1] = 0
			return value.a
		if value is O.RangeObj:
			f.r[at + 1] = value.count
			f.r[at + 2] = value.step
			return value.start
	return iterate(value)


func _get_iter(f: O.Frame, pc: int) -> Variant:
	var value: Variant = f.r[f.code.ops[pc + 2]]
	if value is O.List or value is O.Tuple or value is O.RangeObj or value is String:
		return value
	return iterate(value)


func _func(f: O.Frame, pc: int) -> Variant:
	var ops := f.code.ops
	var out := O.Func.new()
	out.cls = O.FUNCTION
	out.code = f.r[ops[pc + 2]]
	out.name = out.code.name
	out.qualname = out.code.qualname
	out.doc = out.code.doc
	out.globals = f.globals
	if f.r[ops[pc + 3]] != null:
		out.defaults = f.r[ops[pc + 3]].a
	if f.r[ops[pc + 4]] != null:
		out.kw_defaults = f.r[ops[pc + 4]].m
	out.annotations = f.r[ops[pc + 5]]
	for at: int in out.code.outer:
		out.cells.append(f.r[at])
	if out.code.kind != "comp":
		keep(out)
	return out


func _class(f: O.Frame, pc: int) -> Variant:
	var ops := f.code.ops
	return class_statement(f.r[ops[pc + 2]], f.r[ops[pc + 3]].a, f.r[ops[pc + 4]].m)


# ---------------------------------------------------------------- import

## VIRTUAL (python_runtime.gd): modul podle jména.
func import_module(name: String) -> Variant:
	return fail("ModuleNotFoundError", "No module named '%s'" % name, name)


func _import(f: O.Frame, pc: int) -> Variant:
	var name: String = f.r[f.code.ops[pc + 2]]
	if f.code.ops[pc + 3] == 0 or not name.contains("."):
		return import_module(name)
	return after(import_module(name), func(_module: Variant) -> Variant: return import_module(name.get_slice(".", 0)))


func _import_from(f: O.Frame, pc: int) -> Variant:
	var module: O.Module = f.r[f.code.ops[pc + 2]]
	var name: String = f.r[f.code.ops[pc + 3]]
	if module.d.has(name):
		return module.d[name]
	return after(import_module(module.name + "." + name), Callable(), func() -> Variant:
		if not caught("ModuleNotFoundError"):
			return FAIL
		return fail("ImportError", "cannot import name '%s' from '%s' (%s)" % [name, module.name, module.path if module.path != "" else "unknown location"], [module, name]))


func _import_all(f: O.Frame, pc: int) -> Variant:
	var module: O.Module = f.r[f.code.ops[pc + 2]]
	var names: Array = module.d.keys().filter(func(name): return not name.begins_with("_"))
	if module.d.has("__all__"):
		names = collect(module.d["__all__"]) as Array
	for name: String in names:
		if not module.d.has(name):
			return fail("AttributeError", "module '%s' has no attribute '%s'" % [module.name, name])
		f.globals[name] = module.d[name]
	return null


# ---------------------------------------------------------------- výjimky

## Výjimka, kterou právě obsluhuje except v této nebo volající funkci.
func handled(frame: O.Frame) -> Variant:
	while frame != null:
		if frame.handling != null:
			return frame.handling
		frame = frame.back
	return null


func _raise(f: O.Frame, pc: int) -> Variant:
	var ops := f.code.ops
	var parts := ops[pc + 4]
	if parts == 0:
		var old: Variant = handled(f)
		if old == null:
			return fail("RuntimeError", "No active exception to reraise")
		old.live = true
		exc = old
		return FAIL
	return _raise_value(f.r[ops[pc + 2]], f.r[ops[pc + 3]], parts == 2)


func _raise_value(value: Variant, cause: Variant, caused: bool) -> Variant:
	if value is O.Type and value.all.has(O.BASE_EXCEPTION):
		return after(enter(value, []), func(made: Variant) -> Variant: return _raise_value(made, cause, caused))
	if not value is O.Exc:
		return fail("TypeError", "exceptions must derive from BaseException")
	if caused:
		if cause is O.Type and cause.all.has(O.BASE_EXCEPTION):
			return after(enter(cause, []), func(made: Variant) -> Variant: return _raise_value(value, made, true))
		if cause != null and not cause is O.Exc:
			return fail("TypeError", "exception causes must derive from BaseException")
		value.cause = cause
		value.suppress = true
	exc = value
	return FAIL


func _reraise(f: O.Frame, pc: int) -> Variant:
	f.handling = f.r[f.code.ops[pc + 3]]
	exc = f.r[f.code.ops[pc + 2]]
	exc.live = true
	return FAIL


func _matches(f: O.Frame, pc: int) -> Variant:
	return _is_caught(f.r[f.code.ops[pc + 2]], f.r[f.code.ops[pc + 3]])


func _is_caught(error: O.Exc, kind: Variant) -> Variant:
	if kind is O.Type and kind.all.has(O.BASE_EXCEPTION):
		return error.cls.all.has(kind)
	if kind is O.Tuple:
		for one: Variant in kind.a:
			var out: Variant = _is_caught(error, one)
			if out is Vector2i or out:
				return out
		return false
	return fail("TypeError", "catching classes that do not inherit from BaseException is not allowed")


func _handling(f: O.Frame, pc: int) -> Variant:
	if f.code.ops[pc + 3] == 0:
		return f.handling
	f.handling = f.r[f.code.ops[pc + 2]]
	return f.handling


## Metoda jako obj.__enter__, hledaná jen ve třídě. UNSET, když není.
func special(object: Variant, name: String) -> Variant:
	var type := type_of(object)
	var found: Variant = type.find(name)
	return found if found is Vector2i else bind_member(found, object, type)


func _with(f: O.Frame, pc: int) -> Variant:
	var manager: Variant = f.r[f.code.ops[pc + 2]]
	var entry: Variant = special(manager, "__enter__")
	var exit: Variant = special(manager, "__exit__")
	if entry is Vector2i or exit is Vector2i:
		return fail("TypeError", "'%s' object does not support the context manager protocol%s" % [type_name(manager),
			"" if entry is Vector2i else " (missed __exit__ method)"])
	f.r[f.code.ops[pc + 3]] = exit
	return enter(entry, [])


func _exit(f: O.Frame, pc: int) -> Variant:
	var error: O.Exc = f.r[f.code.ops[pc + 3]]
	return after(enter(f.r[f.code.ops[pc + 2]], [error.cls, error, null]), func(out: Variant) -> Variant: return truth(out))


func _assert(f: O.Frame, pc: int) -> Variant:
	return fail_with("AssertionError", [] if f.code.ops[pc + 3] == 0 else [f.r[f.code.ops[pc + 2]]])


# ---------------------------------------------------------------- jména

func _unset(_f: O.Frame, _pc: int) -> Variant:
	return UNSET


func _clear(f: O.Frame, pc: int) -> Variant:
	f.r[f.code.ops[pc + 2]].v = UNSET
	return null


func _delete_global(f: O.Frame, pc: int) -> Variant:
	var name: String = f.r[f.code.ops[pc + 2]]
	return null if f.globals.erase(name) else unknown_name(name)


func _delete_item(f: O.Frame, pc: int) -> Variant:
	return after(delete_item(f.r[f.code.ops[pc + 2]], f.r[f.code.ops[pc + 3]]), _nothing)


func _delete_attribute(f: O.Frame, pc: int) -> Variant:
	return after(delete_attribute(f.r[f.code.ops[pc + 2]], f.r[f.code.ops[pc + 3]]), _nothing)


## Jméno, které není v modulu: vestavěné, nebo NameError.
func builtin_name(name: String) -> Variant:
	return builtins[name] if builtins.has(name) else unknown_name(name)


func unknown_name(name: String) -> Variant:
	return fail("NameError", "name '%s' is not defined" % name, name)


func _load_name(f: O.Frame, pc: int) -> Variant:
	var name: String = f.r[f.code.ops[pc + 2]]
	if f.space.has(name):
		return f.space[name]
	return f.globals[name] if f.globals.has(name) else builtin_name(name)


func _store_name(f: O.Frame, pc: int) -> Variant:
	f.space[f.r[f.code.ops[pc + 2]]] = f.r[f.code.ops[pc + 3]]
	return null


func _delete_name(f: O.Frame, pc: int) -> Variant:
	var name: String = f.r[f.code.ops[pc + 2]]
	return null if f.space.erase(name) else unknown_name(name)


func _load_cell_name(f: O.Frame, pc: int) -> Variant:
	var name: String = f.r[f.code.ops[pc + 2]]
	if f.space != null and f.space.has(name):
		return f.space[name]
	var out: Variant = f.r[f.code.ops[pc + 3]].v
	return unset_name(f, name) if out is Vector2i else out


## Místní proměnná nebo buňka bez hodnoty.
func unset_name(f: O.Frame, name: String) -> Variant:
	if name in GAME_FUNCTIONS and builtins.has(name):
		return builtins[name]        # stará kouzla píšou level = level()
	if name in f.code.free_names:
		return fail("NameError", "cannot access free variable '%s' where it is not associated with a value in enclosing scope" % name, name)
	return fail("UnboundLocalError", "cannot access local variable '%s' where it is not associated with a value" % name, name)


func _make_cell(f: O.Frame, pc: int) -> Variant:
	return _new_cell(f.r[f.code.ops[pc + 2]])


func _annotate(f: O.Frame, pc: int) -> Variant:
	var space: Dictionary = f.space if f.space != null else f.globals
	if not space.has("__annotations__"):
		space["__annotations__"] = O.dict()
	space["__annotations__"].m[f.r[f.code.ops[pc + 2]]] = f.r[f.code.ops[pc + 3]]
	return null


func _super(f: O.Frame, pc: int) -> Variant:
	return make_super(f.r[f.code.ops[pc + 2]], f.r[f.code.ops[pc + 3]])


func make_super(type: Variant, me: Variant) -> Variant:
	var out := O.Super.new()
	out.cls = O.SUPER
	out.after = type
	out.me = me
	if me is O.Type and me.all.has(type):
		out.start = me
	elif is_a(me, type):
		out.start = type_of(me)
	else:
		return fail("TypeError", "super(type, obj): obj must be an instance or subtype of type")
	return out


# ---------------------------------------------------------------- kolekce a volání

func _extend(f: O.Frame, pc: int) -> Variant:
	var list: O.List = f.r[f.code.ops[pc + 1]]
	var more: Variant = f.r[f.code.ops[pc + 2]]
	if extend(list, more):
		return list
	if exc != null and exc.info is Array == false and is_same(exc.info, more) and caught("TypeError"):
		return fail("TypeError", "Value after * must be an iterable, not %s" % type_name(more))
	return FAIL


func _set_add(f: O.Frame, pc: int) -> Variant:
	var target: O.SetObj = f.r[f.code.ops[pc + 1]]
	return target if set_add(target, f.r[f.code.ops[pc + 2]]) else FAIL


func _set_extend(f: O.Frame, pc: int) -> Variant:
	var target: O.SetObj = f.r[f.code.ops[pc + 1]]
	var items: Variant = collect(f.r[f.code.ops[pc + 2]])
	if items is Vector2i:
		return items
	for one: Variant in items:
		if not set_add(target, one):
			return FAIL
	return target


func _update(f: O.Frame, pc: int) -> Variant:
	var dict: O.Dict = f.r[f.code.ops[pc + 1]]
	var more: Variant = f.r[f.code.ops[pc + 2]]
	var fn: Variant = f.r[f.code.ops[pc + 3]]
	if type_of(more).find("keys") is Vector2i:
		if fn == null:
			return fail("TypeError", "'%s' object is not a mapping" % type_name(more))
		return fail("TypeError", "%s() argument after ** must be a mapping, not %s" % [called_name(fn), type_name(more)])
	if fn != null and more is O.Dict:
		for key: Variant in more.m:
			if dict.m.has(key):
				return fail("TypeError", "%s() got multiple values for keyword argument '%s'" % [called_name(fn), key])
	return dict if update_dict(dict, more) else FAIL


static func called_name(fn: Variant) -> String:
	if fn is O.Bound:
		fn = fn.fn
	if fn is O.Func:
		return "%s.%s" % [fn.globals.get("__name__", "__main__"), fn.qualname]
	if fn is O.Type:
		return "%s.%s" % [fn.module, fn.qualname] if fn.user else fn.name
	return fn.name if fn is O.Native else "function"


func _to_tuple(f: O.Frame, pc: int) -> Variant:
	return new_tuple(f.r[f.code.ops[pc + 2]].a)


func _call_named(f: O.Frame, pc: int) -> Variant:
	var ops := f.code.ops
	var names: Array = f.r[ops[pc + 5]]
	var from := ops[pc + 3]
	var plain_count := ops[pc + 4] - names.size()
	var kw := {}
	for i in names.size():
		kw[names[i]] = f.r[from + plain_count + i]
	return enter(f.r[ops[pc + 2]], f.r.slice(from, from + plain_count), kw)


func _call_spread(f: O.Frame, pc: int) -> Variant:
	var ops := f.code.ops
	var kw: Dictionary = f.r[ops[pc + 4]].m
	return enter(f.r[ops[pc + 2]], f.r[ops[pc + 3]].a, null if kw.is_empty() else kw)


# ---------------------------------------------------------------- yield from

func _delegate(f: O.Frame, pc: int) -> Variant:
	return iterate(f.r[f.code.ops[pc + 2]])


func _send(f: O.Frame, pc: int) -> Variant:
	var inner: Variant = f.r[f.code.ops[pc + 2]]
	var value: Variant = f.r[f.code.ops[pc + 3]]
	f.generator.inner = inner
	if value == null:
		return advance(inner)
	if inner is O.Generator:
		return resume(inner, value)
	return defer(attribute(inner, "send"), [value], null, Callable(), func() -> Variant:
		return DONE if caught("StopIteration") else FAIL)


func _result_of(f: O.Frame, pc: int) -> Variant:
	var inner: Variant = f.r[f.code.ops[pc + 2]]
	f.generator.inner = null
	return inner.result if inner is O.Generator else null


# ---------------------------------------------------------------- match

func _sequence(f: O.Frame, pc: int) -> Variant:
	var value: Variant = f.r[f.code.ops[pc + 2]]
	var least := f.code.ops[pc + 3]
	var items: Variant = null
	if value is O.List or value is O.Tuple:
		items = value.a
	elif value is O.RangeObj or value is O.Obj and value.cls.user and value.cls.library and not value.cls.find("__getitem__") is Vector2i and not value is O.Dict:
		items = collect(value)
	if not items is Array:
		return false if items == null else items
	if items.size() < least or items.size() > least and f.code.ops[pc + 4] == 0:
		return false
	return O.list(items) if least > 0 or f.code.ops[pc + 4] == 1 else true


func _part(f: O.Frame, pc: int) -> Variant:
	return f.r[f.code.ops[pc + 2]].a[f.r[f.code.ops[pc + 3]]]


func _parts(f: O.Frame, pc: int) -> Variant:
	var items: Array = f.r[f.code.ops[pc + 2]].a
	return new_list(items.slice(f.r[f.code.ops[pc + 3]], items.size() - f.r[f.code.ops[pc + 4]]))


func _mapping(f: O.Frame, pc: int) -> Variant:
	var value: Variant = f.r[f.code.ops[pc + 2]]
	if not value is O.Dict:
		return false
	var out: Array = []
	var rest := O.dict(value.m.duplicate())
	rest.odd = value.odd.duplicate()
	for key: Variant in f.r[f.code.ops[pc + 3]].a:
		var found: Variant = dict_get(value, key)
		if found is Vector2i:
			return FAIL if found == FAIL else false
		out.append(found)
		dict_erase(rest, key_of(key))
	out.append(rest)
	return O.list(out)


func _instance(f: O.Frame, pc: int) -> Variant:
	var ops := f.code.ops
	var value: Variant = f.r[ops[pc + 2]]
	var type: Variant = f.r[ops[pc + 3]]
	var count := ops[pc + 4]
	var names: Array = f.r[ops[pc + 5]]
	if not type is O.Type:
		return fail("TypeError", "called match pattern must be a class")
	var fits: Variant = is_instance(value, type)
	if fits is Vector2i or not fits:
		return fits
	var out: Array = []
	if count > 0:
		var keys: Variant = settle(look(type, "__match_args__"))
		if keys is Vector2i:
			if count == 1 and type.layout in [O.BOOL, O.DICT, O.FLOAT, O.FROZENSET, O.INT, O.LIST, O.SET, O.STR, O.TUPLE]:
				out.append(value)
				keys = null
			else:
				return fail("TypeError", "%s() accepts 0 positional sub-patterns (%d given)" % [type.name, count])
		else:
			if count > keys.a.size():
				return fail("TypeError", "%s() accepts %d positional sub-pattern%s (%d given)" % [type.name, keys.a.size(), "" if keys.a.size() == 1 else "s", count])
			names = keys.a.slice(0, count) + names
	for name: String in names:
		var found: Variant = settle(attribute(value, name))
		if found is Vector2i:
			return false if caught("AttributeError") else FAIL
		out.append(found)
	return O.list(out) if not out.is_empty() else true


# ---------------------------------------------------------------- záznam běhu a hodnocení kouzel

func _trace_name(f: O.Frame, pc: int) -> Variant:
	if _trace.size() >= _trace_limit:
		return null
	var name: String = f.r[f.code.ops[pc + 2]]
	var value: Variant = f.r[f.code.ops[pc + 3]]
	if value is O.Func or value is O.Type or value is O.Module or value is O.Native:
		return null   # def, class a import nejsou krabičky s hodnotou
	var steps := _steps
	var spare := _spare
	_quiet = true
	_line = f.code.lines[pc]
	var text: Variant = builtin_repr(value) if not value is O.Obj or value is O.List or value is O.Tuple or value is O.Dict or value is O.SetObj else "<%s>" % type_name(value)
	_quiet = false
	exc = null
	if _failed and _out_of_steps:
		_failed = false              # záznam nesmí rozhodnout o tom, jestli program doběhne
		_out_of_steps = false
		_error = {}
	_steps = steps
	_spare = spare
	if not f.traced.has(name):
		f.traced[name] = false
	_stack.clear()
	var frame := f
	while frame != null:
		if frame.code.kind == "def":
			_stack.push_front(frame.fn.name)
		frame = frame.back
	trace_variable(name, type_name(value), str(text).left(200), not f.traced[name])
	f.traced[name] = true
	return null


func hook(value: Variant, name: String) -> Variant:
	return null if _quiet else super(value, name)


func _trace_line(f: O.Frame, pc: int) -> Variant:
	if not f.code.library:
		trace_statement(f.code.lines[pc])
	return null


## Zavře generátor, na který kromě tohoto cyklu nikdo neukazuje. Počítají se odkazy z úklidu, z jeho rámce,
## z registrů a z proměnné tady.
func _abandon(f: O.Frame, pc: int) -> Variant:
	var at := f.code.ops[pc + 2]
	var source := f.code.ops[pc + 3]
	var generator: Variant = f.r[at]
	if not generator is O.Generator or generator.state != 1:
		return null
	var own := 4 + int(source != at and is_same(f.r[source], generator))
	return close(generator) if generator.get_reference_count() <= own else null


func _loop_mark(_f: O.Frame, _pc: int) -> Variant:
	return _stats.actions


func _loop_pass(f: O.Frame, pc: int) -> Variant:
	if _stats.actions > f.r[f.code.ops[pc + 2]]:
		_stats.loop_iterations += 1
	return null

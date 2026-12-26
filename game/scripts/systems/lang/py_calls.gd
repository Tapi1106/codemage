extends "res://scripts/systems/lang/py_attributes.gd"
## Volání: předání argumentů, vznik instancí a tříd, iterátory a generátory. Funkce Pythonu se tu jen připraví do
## rámce _top a vrátí se CALL; provede ji hlavní smyčka v py_machine.gd, takže hloubka volání nezávisí na GDScriptu.

static var ABC_META: O.Type = _abstract_meta()

var virtual_children := {}          ## abstraktní třída -> třídy přihlášené přes register()

var _deepest := 0                   ## nejvíc rozběhnutých volání jedné funkce (hodnocení rekurze v kouzlech)


# ---------------------------------------------------------------- volání

func enter(fn: Variant, args: Array, kw: Variant = null) -> Variant:
	while true:
		if fn is O.Func:
			return _enter_function(fn, args, kw)
		if fn is O.Native:
			return call_native(fn, args, kw)
		if fn is O.Bound:
			args = [fn.me] + args
			fn = fn.fn
			continue
		if fn is O.Type:
			return _instantiate(fn, args, kw)
		if fn is O.Partial:
			args = fn.args + args
			if not fn.kw.is_empty():
				kw = fn.kw if kw == null else fn.kw.merged(kw, true)
			fn = fn.fn
			continue
		if fn is O.Wrapper:
			fn = fn.fn
			continue
		if fn is O.Alias and fn.cls == O.ALIAS:
			fn = fn.origin
			continue
		var type := type_of(fn)
		var found: Variant = type.find("__call__") if type.user else UNSET
		if found is Vector2i:
			return fail("TypeError", "'%s' object is not callable" % type.name, fn)
		fn = bind_member(found, fn, type)
	return FAIL


func call_native(fn: O.Native, args: Array, kw: Variant) -> Variant:
	var count := args.size()
	if fn.owner != null:
		if count == 0:
			return fail("TypeError", "unbound method %s.%s() needs an argument" % [fn.owner.name, fn.name])
		if not is_a(args[0], fn.owner):
			if fn.name.begins_with("__"):
				return fail("TypeError", "descriptor '%s' requires a '%s' object but received a '%s'" % [fn.name, fn.owner.name, type_name(args[0])])
			return fail("TypeError", "descriptor '%s' for '%s' objects doesn't apply to a '%s' object" % [fn.name, fn.owner.name, type_name(args[0])])
		count -= 1
	if kw != null and not kw.is_empty():
		if fn.keys == null:
			return fail("TypeError", "%s() takes no keyword arguments" % _native_name(fn))
		if not "*" in fn.keys:
			for key: String in kw:
				if not key in fn.keys:
					return fail("TypeError", "'%s' is an invalid keyword argument for %s()" % [key, "sort" if fn.name == "sorted" else fn.name])
	if count < fn.least and (kw == null or count + kw.size() < fn.least):
		if fn.least == fn.most and fn.least == 1:
			return fail("TypeError", "%s() takes exactly one argument (%d given)" % [_native_name(fn), count])
		return fail("TypeError", "%s expected %s %d argument%s, got %d" % [fn.name, "exactly" if fn.least == fn.most else "at least", fn.least, "" if fn.least == 1 else "s", count])
	if fn.most >= 0 and count > fn.most:
		if fn.most == 0:
			return fail("TypeError", "%s() takes no arguments (%d given)" % [_native_name(fn), count])
		if fn.least == fn.most and fn.least == 1:
			return fail("TypeError", "%s() takes exactly one argument (%d given)" % [_native_name(fn), count])
		return fail("TypeError", "%s expected %s %d argument%s, got %d" % [fn.name, "exactly" if fn.least == fn.most else "at most", fn.most, "" if fn.most == 1 else "s", count])
	return fn.fn.call(self, args, kw)


static func _native_name(fn: O.Native) -> String:
	return "%s.%s" % [fn.owner.name, fn.name] if fn.owner != null else fn.name


## Zavolá funkci a výsledek předá then. Když vznikne výjimka, rescue ji smí zachránit: vrátí náhradní hodnotu, nebo FAIL.
func defer(fn: Variant, args: Array, kw: Variant, then: Callable, rescue := Callable()) -> Variant:
	return after(enter(fn, args, kw), then, rescue)


func after(value: Variant, then: Callable, rescue := Callable()) -> Variant:
	if value is Vector2i:
		if value == CALL:
			_top.then.append([then, rescue])
			_top.plain = false
			return CALL
		if value == FAIL:
			return rescue.call() if rescue.is_valid() and exc != null and not _failed else FAIL
	return then.call(value) if then.is_valid() else value


func _enter_function(fn: O.Func, args: Array, kw: Variant) -> Variant:
	var code := fn.code
	var r: Array = code.registers.duplicate()
	if kw == null and code.star < 0 and code.keyword_only == 0 and args.size() == code.positional:
		for i in args.size():
			r[i] = args[i]
		if code.star_star >= 0:
			r[code.star_star] = O.dict()
	elif not _bind_arguments(fn, r, args, kw):
		return FAIL
	return start(fn, r)


## Připraví rámec s hotovými registry. Generátor se jen založí.
func start(fn: O.Func, r: Array) -> Variant:
	var code := fn.code
	if not code.cell_params.is_empty():
		for i: int in code.cell_params:
			r[i] = _new_cell(r[i])
	if not code.cell_locals.is_empty():
		for i: int in code.cell_locals:
			r[i] = _new_cell(UNSET)
	if not code.free.is_empty():
		for i in code.free.size():
			r[code.free[i]] = fn.cells[i]
	var frame := O.Frame.new()
	frame.code = code
	frame.r = r
	frame.fn = fn
	frame.globals = fn.globals
	if code.generator:
		var out := O.Generator.new()
		out.cls = O.GENERATOR
		out.name = fn.name
		out.qualname = fn.qualname
		out.frame = frame
		frame.generator = out
		frame.plain = false
		keep(out)
		return out
	if _depth >= MAX_FRAMES:
		return fail("RecursionError", "maximum recursion depth exceeded")
	_depth += 1
	_steps += 1
	fn.active += 1
	if fn.active > _deepest:
		_deepest = fn.active
	_top = frame
	return CALL


func _new_cell(value: Variant) -> O.Cell:
	var out := O.Cell.new()
	out.cls = O.CELL
	out.v = value
	keep(out)
	return out


func _bind_arguments(fn: O.Func, r: Array, args: Array, kw: Variant) -> bool:
	var code := fn.code
	var given := args.size()
	var positional := code.positional
	var name := fn.qualname
	for i in mini(given, positional):
		r[i] = args[i]
	if code.star >= 0:
		r[code.star] = new_tuple(args.slice(positional) if given > positional else [])
	var rest := {}
	if kw != null:
		var wrong: Array = []
		for key: Variant in kw:
			if not key is String:
				fail("TypeError", "keywords must be strings")
				return false
			var at := code.params.find(key)
			if at < 0 or at == code.star or at == code.star_star or at < code.positional_only:
				if code.star_star >= 0:
					rest[key] = kw[key]
				elif at >= 0 and at < code.positional_only:
					wrong.append(key)
				else:
					fail("TypeError", "%s() got an unexpected keyword argument '%s'" % [name, key], [fn, key])
					return false
				continue
			if at < given and at < positional:
				fail("TypeError", "%s() got multiple values for argument '%s'" % [name, key])
				return false
			r[at] = kw[key]
		if not wrong.is_empty():
			fail("TypeError", "%s() got some positional-only arguments passed as keyword arguments: '%s'" % [name, ", ".join(PackedStringArray(wrong))])
			return false
	if code.star_star >= 0:
		r[code.star_star] = O.dict(rest)
	if given > positional and code.star < 0:
		_too_many(fn, given, r)
		return false
	var missing: Array = []
	var first_default := positional - fn.defaults.size()
	for i in range(given, positional):
		if r[i] is Vector2i:
			if i >= first_default:
				r[i] = fn.defaults[i - first_default]
			else:
				missing.append(code.params[i])
	if not missing.is_empty():
		fail("TypeError", "%s() missing %d required positional argument%s: %s" % [name, missing.size(), "" if missing.size() == 1 else "s", _listed(missing)], [fn, missing])
		return false
	for i in range(positional, positional + code.keyword_only + int(code.star >= 0)):
		if i != code.star and r[i] is Vector2i:
			if fn.kw_defaults.has(code.params[i]):
				r[i] = fn.kw_defaults[code.params[i]]
			else:
				missing.append(code.params[i])
	if not missing.is_empty():
		fail("TypeError", "%s() missing %d required keyword-only argument%s: %s" % [name, missing.size(), "" if missing.size() == 1 else "s", _listed(missing)])
		return false
	return true


func _too_many(fn: O.Func, given: int, r: Array) -> void:
	var code := fn.code
	var least := code.positional - fn.defaults.size()
	var takes := str(code.positional) if fn.defaults.is_empty() else "from %d to %d" % [least, code.positional]
	var named := 0
	for i in range(code.positional, code.positional + code.keyword_only):
		named += int(not r[i] is Vector2i)
	var extra := "" if named == 0 else " positional argument%s (and %d keyword-only argument%s)" % ["" if given == 1 else "s", named, "" if named == 1 else "s"]
	fail("TypeError", "%s() takes %s positional argument%s but %d%s %s given" % [fn.qualname, takes,
		"" if code.positional == 1 and fn.defaults.is_empty() else "s", given, extra, "was" if given == 1 and named == 0 else "were"], [fn, given])


## 'a', 'b', and 'c'
static func _listed(names: Array) -> String:
	var quoted := names.map(func(name): return "'%s'" % name)
	if quoted.size() < 3:
		return " and ".join(PackedStringArray(quoted))
	return "%s, and %s" % [", ".join(PackedStringArray(quoted.slice(0, -1))), quoted.back()]


# ---------------------------------------------------------------- vznik objektů

func _instantiate(type: O.Type, args: Array, kw: Variant) -> Variant:
	if type.cls.user:
		var fn: Variant = hook(type, "__call__")
		if fn != null:
			return enter(fn, [type] + args, kw)
	return create(type, args, kw)


## type.__call__: __new__ a po něm __init__.
func create(type: O.Type, args: Array, kw: Variant) -> Variant:
	if not type.user:
		if not type.make.is_valid():
			return fail("TypeError", "cannot create '%s' instances" % type.name)
		return type.make.call(self, args, kw)
	if not type.abstract.is_empty():
		return fail("TypeError", "Can't instantiate abstract class %s without an implementation for abstract method%s %s" % [type.name,
			"" if type.abstract.size() == 1 else "s", ", ".join(PackedStringArray(type.abstract.map(func(name): return "'%s'" % name)))], [type])
	var maker: Variant = type.find("__new__")
	if maker is O.Wrapper and not maker.fn is O.Native:
		return defer(maker.fn, [type] + args, kw, func(made: Variant) -> Variant:
			return _initialize(made, args, kw) if not made is Vector2i and is_a(made, type) else made)
	var object: Variant = allocate(type, args, kw)
	if object is Vector2i:
		return object
	return _initialize(object, args, kw)


static func _abstract_meta() -> O.Type:
	var out := O.builtin("ABCMeta", O.TYPE, "abc")
	out.layout = O.TYPE
	out.make = func(rt, args, kw): return rt.allocate(out, args, kw)
	return out


func _initialize(object: Variant, args: Array, kw: Variant) -> Variant:
	var fn: Variant = type_of(object).find("__init__")
	if fn is O.Func:
		var out: Variant = enter(fn, [object] + args, kw)
		if not out is Vector2i:
			return fail("TypeError", "__init__() should return None, not '%s'" % type_name(out))
		if out == CALL:
			_top.made = object
			_top.plain = false
		return out
	if fn is O.Native:
		var out: Variant = call_native(fn, [object] + args, kw)
		return out if out is Vector2i else object
	return defer(bind_member(fn, object, type_of(object)), args, kw, func(_out: Variant) -> Variant: return object)


## object.__new__ a obdoby: prázdná instance se správným základem.
func allocate(type: O.Type, args: Array, kw: Variant) -> Variant:
	var base := type.layout
	var out: O.Obj
	if base == O.OBJECT:
		out = O.Obj.new()
	elif base == O.LIST:
		out = O.List.new()
	elif base == O.DICT:
		out = O.Dict.new()
	elif base == O.SET:
		out = O.SetObj.new()
	elif base.all.has(O.BASE_EXCEPTION):
		var error := O.Exc.new()
		error.args = args
		out = error
	elif base == O.TYPE:
		if args.size() != 3 or not args[0] is String or not args[1] is O.Tuple or not args[2] is O.Dict:
			return fail("TypeError", "type.__new__() takes exactly 3 arguments (%d given)" % args.size())
		return make_type(type, args[0], args[1].a.duplicate(), args[2].m, kw if kw is Dictionary else {})
	else:
		if not base.make.is_valid():
			return fail("TypeError", "cannot create '%s' instances" % type.name)
		var content: Variant = settle(base.make.call(self, args, kw if base == O.INT else null))
		if content is Vector2i:
			return content
		if content is O.Tuple:
			var tuple := O.Tuple.new()
			tuple.a = content.a
			tuple.deep = content.deep
			out = tuple
		elif content is O.SetObj:
			var frozen := O.SetObj.new()
			frozen.m = content.m
			out = frozen
		elif content is O.Obj:
			out = content
		else:
			var value := O.Value.new()
			value.v = content
			out = value
	out.cls = type
	out.d = {}
	if out is O.Exc:
		_exception_fields(out, kw)
	keep(out)
	return out


## Atributy, které si vestavěné výjimky berou z argumentů.
func _exception_fields(error: O.Exc, kw: Variant) -> void:
	var type := error.cls
	if type.all.has(O.types.OSError) and error.args.size() >= 2:
		error.d.errno = error.args[0]
		error.d.strerror = error.args[1]
		error.d.filename = error.args[2] if error.args.size() > 2 else null
		error.args = error.args.slice(0, 2)
	elif type.all.has(O.types.ImportError):
		error.d.name = kw.get("name") if kw is Dictionary else null
	elif type.all.has(O.types.AttributeError) or type.all.has(O.types.NameError):
		if kw is Dictionary:
			error.d.merge(kw)


## Vestavěná výjimka z volání ValueError("x").
func make_exception(type: O.Type, args: Array, kw: Variant) -> Variant:
	if kw is Dictionary and not kw.is_empty() and not (type.all.has(O.types.ImportError) or type.all.has(O.types.AttributeError) or type.all.has(O.types.NameError)):
		return fail("TypeError", "%s() takes no keyword arguments" % type.name)
	var out := O.Exc.new()
	out.cls = type
	out.args = args
	out.d = {}
	if type == O.types.OSError and args.size() >= 2:
		var kinds := {2: "FileNotFoundError", 13: "PermissionError", 17: "FileExistsError", 21: "IsADirectoryError", 20: "NotADirectoryError"}
		if args[0] is int and kinds.has(args[0]):
			out.cls = O.types[kinds[args[0]]]
	_exception_fields(out, kw)
	keep(out)
	return out


# ---------------------------------------------------------------- třídy

## Příkaz class: provede tělo a z jeho jmen založí třídu.
func class_statement(body: O.Func, bases: Array, kw: Dictionary) -> Variant:
	var parents: Array = []
	var origins: Variant = null
	for base: Variant in bases:
		if base is O.Alias and base.cls == O.ALIAS:
			origins = O.tuple(bases)
			if not base.origin is O.Type:
				return fail("TypeError", "type 'typing' is not an acceptable base type")
			if not base.origin in parents:
				parents.append(base.origin)
			continue
		if not base is O.Type:
			var fn: Variant = hook(base, "__mro_entries__")
			if fn == null:
				return fail("TypeError", "metaclass conflict: '%s' object is not an acceptable base type" % type_name(base) if base is O.Obj and not base is O.Func else "function() argument 'code' must be code, not str")
			var more: Variant = call_now(fn, [base, O.tuple(bases)])
			if not more is O.Tuple:
				return FAIL if more is Vector2i else fail("TypeError", "__mro_entries__ must return a tuple")
			parents.append_array(more.a)
			continue
		parents.append(base)
	kw = kw.duplicate()
	var meta: Variant = kw.get("metaclass", O.TYPE)
	kw.erase("metaclass")
	if meta is O.Type:
		for base: O.Type in parents:
			if base.cls.all.has(meta):
				meta = base.cls
			elif not meta.all.has(base.cls):
				return fail("TypeError", "metaclass conflict: the metaclass of a derived class must be a (non-strict) subclass of the metaclasses of all its bases")
	var space := {"__module__": body.globals.get("__name__", "__main__"), "__qualname__": body.code.qualname}
	if body.code.doc != null:
		space["__doc__"] = body.code.doc
	if origins != null:
		space["__orig_bases__"] = origins
	if meta is O.Type and meta.user and not meta.find("__prepare__") is Vector2i:
		var made: Variant = call_now(class_member(meta.find("__prepare__"), meta), [body.name, O.tuple(parents)], kw)
		if made is Vector2i:
			return made
		if made is O.Dict:
			made.m.merge(space)
			space = made.m
	var entered: Variant = start(body, body.code.registers.duplicate())
	if not entered is Vector2i or entered != CALL:
		return entered
	var frame := _top
	frame.space = space
	return after(CALL, func(_out: Variant) -> Variant:
		if body.code.names.has("__class__") and not "__class__" in body.code.free_names:
			space["__classcell__"] = frame.r[body.code.names["__class__"]]
		if meta is O.Type and not meta.user:
			return make_type(meta, body.name, parents, space, kw)
		return enter(meta, [body.name, new_tuple(parents), O.dict(space)], kw))


## type(name, bases, ns, **kw)
func make_type(meta: O.Type, name: String, bases: Array, space: Dictionary, kw: Dictionary) -> Variant:
	var out := O.Type.new()
	out.cls = meta
	out.name = name
	out.user = true
	out.ns = space.duplicate()
	out.qualname = space.get("__qualname__", name)
	out.ns.erase("__qualname__")
	out.module = space.get("__module__", _frame.globals.get("__name__", "__main__") if _frame != null else "__main__")
	out.ns["__module__"] = out.module
	out.library = _frame != null and _frame.code.library
	if not out.ns.has("__doc__"):
		out.ns["__doc__"] = null
	out.bases = bases if not bases.is_empty() else [O.OBJECT]
	out.layout = O.OBJECT
	for base: Variant in out.bases:
		if not base is O.Type:
			return fail("TypeError", "type() argument 2 must be tuple of types")
		if base.final:
			return fail("TypeError", "type '%s' is not an acceptable base type" % base.name)
		if base.layout == O.OBJECT or base.layout == out.layout or out.layout.all.has(base.layout):
			continue
		if out.layout != O.OBJECT and not base.layout.all.has(out.layout):
			return fail("TypeError", "multiple bases have instance lay-out conflict")
		out.layout = base.layout
	if not _linearize(out):
		return FAIL
	for type: O.Type in out.mro:
		out.all[type] = true
	for key in ["__new__", "__init_subclass__", "__class_getitem__"]:
		if out.ns.get(key) is O.Func:
			out.ns[key] = wrapper(out.ns[key], O.STATICMETHOD if key == "__new__" else O.CLASSMETHOD)
	if out.ns.has("__eq__") and not out.ns.has("__hash__"):
		out.ns["__hash__"] = null
	if not _read_slots(out):
		return FAIL
	var cell: Variant = out.ns.get("__classcell__")
	out.ns.erase("__classcell__")
	if cell is O.Cell:
		cell.v = out
	keep(out)
	for base: O.Type in out.bases:
		if base.user:
			base.children.append(out)
	out.refresh()
	if meta.all.has(ABC_META):
		_find_abstract(out)
	for key: String in out.ns.keys():
		var value: Variant = out.ns[key]
		if value is O.Property:
			value.name = key
		var fn: Variant = hook(value, "__set_name__")
		if fn != null and call_now(fn, [value, out, key]) is Vector2i:
			return FAIL
	for i in range(1, out.mro.size()):
		if out.mro[i].ns.has("__init_subclass__"):
			var fn: Variant = out.mro[i].ns["__init_subclass__"]
			if out.mro[i].user:
				if call_now(class_member(fn, out), [], kw) is Vector2i:
					return FAIL
			elif not kw.is_empty():
				return fail("TypeError", "%s.__init_subclass__() takes no keyword arguments" % name)
			break
	return out


func wrapper(fn: Variant, type: O.Type) -> O.Wrapper:
	var out := O.Wrapper.new()
	out.cls = type
	out.fn = fn
	return out


## Pořadí tříd C3.
func _linearize(type: O.Type) -> bool:
	if type.bases.size() == 1:
		type.mro = [type] + type.bases[0].mro
		return true
	var lists: Array = []
	for base: O.Type in type.bases:
		if type.bases.count(base) > 1:
			fail("TypeError", "duplicate base class %s" % base.name)
			return false
		lists.append(base.mro.duplicate())
	lists.append(type.bases.duplicate())
	type.mro = [type]
	while true:
		lists = lists.filter(func(list): return not list.is_empty())
		if lists.is_empty():
			return true
		var chosen: O.Type = null
		for list: Array in lists:
			var head: O.Type = list[0]
			if lists.all(func(other): return other.find(head, 1) < 0):
				chosen = head
				break
		if chosen == null:
			fail("TypeError", "Cannot create a consistent method resolution\norder (MRO) for bases %s" % ", ".join(PackedStringArray(type.bases.map(func(base): return base.name))))
			return false
		type.mro.append(chosen)
		for list: Array in lists:
			if list[0] == chosen:
				list.pop_front()
	return true


## __slots__ omezí atributy jen tehdy, když je mají i všichni uživatelští předci.
func _read_slots(type: O.Type) -> bool:
	if not type.ns.has("__slots__"):
		return true
	var own: Variant = type.ns["__slots__"]
	var names: Array = [own] if own is String else collect(own) as Array
	for base: O.Type in type.mro:
		if base == type or not base.user:
			continue
		if base.slots == null:
			return true
		names.append_array(base.slots)
	for name: Variant in names:
		if name is String and type.ns.has(name) and name != "__slots__":
			fail("ValueError", "'%s' in __slots__ conflicts with class variable" % name)
			return false
	if not "__dict__" in names:
		type.slots = names
	return true


func _find_abstract(type: O.Type) -> void:
	var names := {}
	for base: O.Type in type.bases:
		for name: String in base.abstract:
			if is_abstract(type.find(name)):
				names[name] = true
	for name: String in type.ns:
		if is_abstract(type.ns[name]):
			names[name] = true
	type.abstract = names.keys()
	type.abstract.sort()


func is_abstract(member: Variant) -> bool:
	if member is O.Func:
		return member.d is Dictionary and member.d.get("__isabstractmethod__") == true
	if member is O.Wrapper:
		return is_abstract(member.fn)
	if member is O.Property:
		return is_abstract(member.getter) or is_abstract(member.setter) or is_abstract(member.deleter)
	return false


# ---------------------------------------------------------------- iterátory

## Iterátor nad seznamem, který se smí za běhu měnit.
class ListIter extends O.Iter:
	var of: Array
	var at := 0
	var step := 1

	func next(_rt: Object) -> Variant:
		if at < 0 or at >= of.size():
			of = []
			return DONE
		at += step
		return of[at - step]


class TextIter extends O.Iter:
	var of := ""
	var at := 0

	func next(_rt: Object) -> Variant:
		if at >= of.length():
			return DONE
		at += 1
		return of[at - 1]


class RangeIter extends O.Iter:
	var at := 0
	var step := 1
	var left := 0

	func next(_rt: Object) -> Variant:
		if left <= 0:
			return DONE
		left -= 1
		at += step
		return at - step


## Prochází snímek klíčů a hlídá, že se velikost slovníku nebo množiny nezměnila.
class HashIter extends O.Iter:
	var items: Array
	var at := 0
	var of: O.Obj
	var size := 0
	var pairs := false

	func next(rt: Object) -> Variant:
		if of == null:
			return DONE
		if of.m.size() != size:
			var text := "dictionary changed size during iteration" if of is O.Dict else "Set changed size during iteration"
			of = null
			return rt.fail("RuntimeError", text)
		if at >= items.size():
			of = null
			return DONE
		at += 1
		var key: Variant = items[at - 1]
		return O.tuple([of.original(key), of.m.get(key)]) if pairs else key


## Objekt s __getitem__ bez __iter__.
class ItemIter extends O.Iter:
	var of: Variant
	var at := 0

	func next(rt: Object) -> Variant:
		at += 1
		return rt.after(rt.get_item(of, at - 1), Callable(), func() -> Variant:
			return DONE if rt.caught("IndexError") or rt.caught("StopIteration") else FAIL)


## iter(x): iterátor, FAIL nebo CALL.
func iterate(value: Variant) -> Variant:
	if value is String:
		var text := TextIter.new()
		text.of = value
		return text
	if value is O.Obj:
		if value.cls.user:
			var type: O.Type = value.cls
			var fn: Variant = type.find("__iter__")
			if fn == null:
				return fail("TypeError", "'%s' object is not iterable" % type.name)
			if not fn is Vector2i and not fn is O.Native:
				return defer(bind_member(fn, value, type), [], null, func(out: Variant) -> Variant:
					if out is Vector2i or out is O.Iter or not type_of(out).find("__next__") is Vector2i:
						return out
					return fail("TypeError", "iter() returned non-iterator of type '%s'" % type_name(out)))
			if fn is Vector2i and not type.find("__getitem__") is Vector2i:
				var out := ItemIter.new()
				out.of = value
				return out
		if value is O.Iter:
			return value
		if value is O.List or value is O.Tuple:
			var out := ListIter.new()
			out.of = value.a
			return out
		if value is O.RangeObj:
			var out := RangeIter.new()
			out.at = value.start
			out.step = value.step
			out.left = value.count
			return out
		if value is O.Dict or value is O.SetObj or value is O.View:
			var out := HashIter.new()
			var of: O.Obj = value.of if value is O.View else value
			out.of = of
			out.size = of.m.size()
			if not work(out.size >> 3):
				return FAIL
			if value is O.SetObj:
				out.items = set_values(value)
			elif value is O.View and value.what == "values":
				out.items = of.m.values()
			elif value is O.View and value.what == "items":
				out.items = of.m.keys()
				out.pairs = true
			else:
				out.items = of.keys()
			return out
		if value is O.Value and value.v is String:
			return iterate(value.v)
		if value is O.Type and value.cls.user:
			var fn: Variant = hook(value, "__iter__")
			if fn != null:
				return enter(fn, [value])
	return fail("TypeError", "'%s' object is not iterable" % type_name(value), value)



## Další hodnota iterátoru: hodnota, DONE, FAIL nebo CALL.
func advance(iterator: Variant) -> Variant:
	if iterator is O.Iter and not iterator.cls.user:
		return iterator.next(self)
	var type := type_of(iterator)
	var fn: Variant = type.find("__next__")
	if fn is Vector2i:
		return fail("TypeError", "'%s' object is not an iterator" % type.name)
	return defer(bind_member(fn, iterator, type), [], null, Callable(), func() -> Variant:
		return DONE if caught("StopIteration") else FAIL)


## Další hodnota hned: hodnota, DONE nebo FAIL.
func step(iterator: Variant) -> Variant:
	var out: Variant = iterator.next(self) if iterator is O.Iter and not iterator.cls.user else advance(iterator)
	return settle(out) if out is Vector2i else out


## Všechny prvky jako nové pole, nebo FAIL.
func collect(value: Variant) -> Variant:
	if value is O.Obj and not value.cls.user:
		if value is O.List or value is O.Tuple:
			return value.a.duplicate() if roomy(value.a.size()) else FAIL
		if value is O.Dict:
			return value.keys() if roomy(value.m.size()) else FAIL
		if value is O.SetObj:
			return set_values(value) if roomy(value.m.size()) else FAIL
		if value is O.RangeObj:
			if not roomy(value.count):
				return FAIL
			if value.step == 1 or value.count == 0:
				return range(value.start, value.start + value.count)
			return range(value.start, value.start + value.step * value.count, value.step)
		if value is O.View:
			if not roomy(value.of.m.size() * 2):
				return FAIL
			return value.of.keys() if value.what == "keys" else (value.of.m.values() if value.what == "values" else view_items(value))
	if value is String:
		return Array(value.split("")) if value != "" and roomy(value.length()) else ([] if value == "" else FAIL)
	var iterator: Variant = settle(iterate(value))
	if iterator is Vector2i:
		return iterator
	var out: Array = []
	while true:
		var item: Variant = step(iterator)
		if item is Vector2i:
			return out if item == DONE else FAIL
		out.append(item)
		if not work(4) or out.size() > MAX_ITEMS:
			return FAIL if _failed else fail_with("MemoryError", [])
	return out


# ---------------------------------------------------------------- generátory

## Pokračuje v generátoru do dalšího yield. Vrací CALL, DONE nebo FAIL.
func resume(generator: O.Generator, value: Variant) -> Variant:
	match generator.state:
		2:
			return fail("ValueError", "generator already executing")
		3:
			return DONE
		0:
			if value != null:
				return fail("TypeError", "can't send non-None value to a just-started generator")
		1:
			generator.frame.r[generator.wanted] = value
	if _depth >= MAX_FRAMES:
		return fail("RecursionError", "maximum recursion depth exceeded")
	return _wake(generator)


func _wake(generator: O.Generator) -> Variant:
	_depth += 1
	_steps += 1
	generator.state = 2
	var frame := generator.frame
	frame.base = false
	frame.then = []
	_top = frame
	return CALL


## generator.throw(error): hodnota dalšího yield, DONE nebo FAIL.
func throw_in(generator: O.Generator, error: O.Exc) -> Variant:
	if generator.state == 2:
		return fail("ValueError", "generator already executing")
	if generator.state != 1:
		generator.state = 3
		generator.frame = null
		exc = error
		return FAIL
	if generator.inner != null:
		var inner: Variant = generator.inner
		var out: Variant = UNSET
		if inner is O.Generator:
			out = throw_in(inner, error)
		else:
			var fn: Variant = hook(inner, "throw")
			if fn != null:
				out = call_now(fn, [inner, error])
		if out is Vector2i:
			if out == DONE:
				return settle(resume(generator, null))
			if _failed:
				return FAIL
			if exc != null:
				error = exc
				exc = null
		else:
			return out
	_wake(generator)
	return nested(_run_throwing.bind(error))


func _run_throwing(error: O.Exc) -> Variant:
	var frame := _frame
	_top.back = frame
	_top.base = true
	exc = error
	var out: Variant = _run(_top, true)
	_frame = frame
	return out


## generator.close(): null, nebo FAIL.
## Generátory, které držel jen právě zavřený generátor (for x in jiny(): yield x). Počítají se odkazy z úklidu,
## z rámce, z registrů a z proměnné tady.
func _close_held(held: Array) -> Variant:
	for item: Variant in held:
		if item is O.Generator and item.state == 1:
			var places := 0
			for i in held.size():
				places += int(is_same(held[i], item))
			if item.get_reference_count() <= 3 + places and nested(close.bind(item)) is Vector2i:
				return FAIL
	return null


func close(generator: O.Generator) -> Variant:
	if generator.state == 2:
		return fail("ValueError", "generator already executing")
	if generator.state != 1:
		generator.state = 3
		return null
	fail_with("GeneratorExit", [])
	var error := exc
	exc = null
	var held: Array = generator.frame.r
	var out: Variant = throw_in(generator, error)
	if out is Vector2i:
		if out == DONE or caught("GeneratorExit") or caught("StopIteration"):
			return _close_held(held)
		return FAIL
	return fail("RuntimeError", "generator ignored GeneratorExit")

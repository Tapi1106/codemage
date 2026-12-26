extends "res://scripts/systems/lang/py_format.gd"
## Atributy: hledání podle mro, vázané metody, property a další deskriptory, objekty hry.
## Výsledek může být CALL, když atribut počítá funkce hráče.


## objekt.jméno; AttributeError, když neexistuje.
func attribute(object: Variant, name: String) -> Variant:
	var getter: Variant = null
	if object is O.Obj and object.cls.user:
		getter = hook(object, "__getattr__")
		if object.cls.guarded:
			var fn: Variant = hook(object, "__getattribute__")
			if fn != null:
				return defer(fn, [object, name], null, Callable(), _use_getter.bind(object, name, getter))
	var out: Variant = look(object, name)
	if not out is Vector2i:
		return out
	if out == UNSET:
		if getter != null:
			return enter(getter, [object, name])
		return no_attribute(object, name)
	if getter != null:
		return after(out, Callable(), _use_getter.bind(object, name, getter))
	return out


func _use_getter(object: Variant, name: String, getter: Variant) -> Variant:
	if getter == null or not caught("AttributeError"):
		return FAIL
	return enter(getter, [object, name])


## VIRTUAL (py_calls.gd): upraví výsledek, který už je, nebo teprve přijde.
func after(_value: Variant, _then: Callable, _rescue := Callable()) -> Variant:
	return FAIL


func no_attribute(object: Variant, name: String) -> Variant:
	var text: String
	if object is O.Type:
		text = "type object '%s' has no attribute '%s'" % [object.name, name]
	elif object is O.Module:
		text = "module '%s' has no attribute '%s'" % [object.name, name]
	else:
		text = "'%s' object has no attribute '%s'" % [type_name(object), name]
	return fail("AttributeError", text, [object, name])


## Jako attribute(), ale chybějící atribut je UNSET a __getattr__ se nevolá.
func look(object: Variant, name: String) -> Variant:
	if object is O.Type:
		return _look_type(object, name)
	if object is Handle:
		return _game_method(object, name)
	if object is O.Super:
		return _look_super(object, name)
	var type := type_of(object)
	var found: Variant = type.find(name)
	if type.data.has(name):
		return bind_member(found, object, type)
	if object is O.Obj and object.d is Dictionary and object.d.has(name):
		return object.d[name]
	if not found is Vector2i:
		return bind_member(found, object, type)
	if object is O.Bound and object.fn is O.Func:
		return look(object.fn, name)
	return UNSET


## Hodnota z třídy tak, jak ji uvidí instance.
func bind_member(found: Variant, object: Variant, type: O.Type) -> Variant:
	if not found is O.Obj:
		return found
	if found is O.Func:
		return O.bound(found, object)
	if found is O.Native:
		return O.bound(found, object) if found.owner != null or found.binds else found
	if found is O.Wrapper:
		return O.bound(found.fn, type) if found.cls == O.CLASSMETHOD else found.fn
	if found is O.Property:
		if found.getter == null:
			return fail("AttributeError", "property '%s' of '%s' object has no getter" % [found.name, type.name])
		return enter(found.getter, [object])
	if found is O.Slot:
		return found.read.call(self, object)
	if found.cls.user:
		var fn: Variant = hook(found, "__get__")
		if fn != null:
			return enter(fn, [found, object, type])
	return found


func _look_type(type: O.Type, name: String) -> Variant:
	var meta: O.Type = type.cls
	var above: Variant = meta.find(name)
	if meta.data.has(name):
		return bind_member(above, type, meta)
	var found: Variant = type.find(name)
	if not found is Vector2i:
		return class_member(found, type)
	return above if above is Vector2i else bind_member(above, type, meta)


## Hodnota z třídy čtená přes třídu samu: A.metoda.
func class_member(found: Variant, type: O.Type) -> Variant:
	if found is O.Wrapper:
		return O.bound(found.fn, type) if found.cls == O.CLASSMETHOD else found.fn
	if found is O.Obj and found.cls.user:
		var fn: Variant = hook(found, "__get__")
		if fn != null:
			return enter(fn, [found, null, type])
	return found


func _look_super(proxy: O.Super, name: String) -> Variant:
	if name == "__class__":
		return proxy.cls
	var at := proxy.start.mro.find(proxy.after)
	for i in range(at + 1, proxy.start.mro.size()):
		var type: O.Type = proxy.start.mro[i]
		if type.ns.has(name):
			var found: Variant = type.ns[name]
			if proxy.me is O.Type and proxy.me == proxy.start:
				return class_member(found, proxy.start)
			return bind_member(found, proxy.me, proxy.start)
	return UNSET


# ---------------------------------------------------------------- zápis a mazání

## objekt.jméno = hodnota. Vrací null, FAIL nebo CALL.
func set_attribute(object: Variant, name: String, value: Variant) -> Variant:
	if object is O.Obj and object.cls.guarded:
		var fn: Variant = hook(object, "__setattr__")
		if fn != null:
			return enter(fn, [object, name, value])
	return put_attribute(object, name, value)


func delete_attribute(object: Variant, name: String) -> Variant:
	if object is O.Obj and object.cls.guarded:
		var fn: Variant = hook(object, "__delattr__")
		if fn != null:
			return enter(fn, [object, name])
	return put_attribute(object, name, UNSET)


## Zápis bez __setattr__ hráče (object.__setattr__); hodnota UNSET atribut smaže.
func put_attribute(object: Variant, name: String, value: Variant) -> Variant:
	var type := type_of(object)
	if type.data.has(name):
		var found: Variant = type.find(name)
		if not (value is Vector2i and object is O.Obj and object.d is Dictionary and object.d.has(name) and not found is O.Property):
			return _put_descriptor(found, object, name, value, type)
	if object is O.Type:
		return _put_type(object, name, value)
	if (object is O.Func or object is O.Exc) and object.d == null and not value is Vector2i:
		object.d = {}
	if not object is O.Obj or not object.d is Dictionary or object is O.Type:
		if type.find(name) is Vector2i:
			return no_attribute(object, name)
		return fail("AttributeError", "'%s' object attribute '%s' is read-only" % [type.name, name])
	if value is Vector2i:
		if not object.d.has(name):
			return no_attribute(object, name)
		object.d.erase(name)
		return null
	if type.slots is Array and not name in type.slots:
		return no_attribute(object, name)
	object.d[name] = value
	return null


func _put_descriptor(found: Variant, object: Variant, name: String, value: Variant, type: O.Type) -> Variant:
	var erase := value is Vector2i
	if found is O.Property:
		var fn: Variant = found.deleter if erase else found.setter
		if fn == null:
			return fail("AttributeError", "property '%s' of '%s' object has no %s" % [name, type.name, "deleter" if erase else "setter"])
		return defer(fn, [object] if erase else [object, value], null, _nothing)
	if found is O.Slot:
		if not found.write.is_valid():
			return fail("AttributeError", "attribute '%s' of '%s' objects is not writable" % [name, type.name])
		return found.write.call(self, object, value)
	var fn: Variant = hook(found, "__delete__" if erase else "__set__")
	if fn == null:
		return fail("AttributeError", "__delete__" if erase else "__set__")
	return defer(fn, [found, object] if erase else [found, object, value], null, _nothing)


func _nothing(_value: Variant) -> Variant:
	return null


func _put_type(type: O.Type, name: String, value: Variant) -> Variant:
	if not type.user:
		return fail("TypeError", "cannot set '%s' attribute of immutable type '%s'" % [name, type.name])
	if value is Vector2i:
		if not type.ns.has(name):
			return no_attribute(type, name)
		type.ns.erase(name)
	else:
		type.ns[name] = value
	type.refresh()
	return null


# ---------------------------------------------------------------- objekty hry

## Jména metod hry, která se píší i podle zvyklostí Pythonu.
const GAME_NAMES := {"max_hp": "maxHp", "max_mana": "maxMana", "nearest_enemy": "nearestEnemy", "is_boss": "isBoss", "recover_mana": "recoverMana"}


func _game_method(object: Handle, name: String) -> Variant:
	if name == "__class__":
		return type_of(object)
	var api := "%s.%s" % [object.kind, GAME_NAMES.get(name, name)]
	if not API.has(api):
		return UNSET
	return O.native(name, func(_rt: Object, args: Array, _kw: Variant) -> Variant: return game_call(api, object, args))


## Volání hry: převede hodnoty tam i zpět.
func game_call(api: String, object: Handle, args: Array) -> Variant:
	var values: Array = args.map(func(value): return int(value) if value is bool else plain(value))
	_stack.clear()
	var frame := _frame
	while frame != null:             # zásobník volání potřebuje hra jen tady
		if frame.fn != null and frame.code.kind in ["def", "lambda"]:
			_stack.push_front(frame.fn.name)
		frame = frame.back
	var actions: int = _stats.actions
	var out: Variant = api_call(api, object, values)
	if _stats.actions > actions:
		_count_loops()
	if _failed:
		return FAIL
	if out is Array:
		return O.list(out)
	return out


## VIRTUAL (py_machine.gd): akce proběhla uvnitř cyklů.
func _count_loops() -> void:
	pass


## Seznam všech atributů pro dir() a rady.
func names_of(object: Variant) -> Array:
	var out := {}
	if object is Handle:
		for api: String in API:
			if api.begins_with(object.kind + "."):
				out[api.get_slice(".", 1)] = true
		return out.keys()
	if object is O.Obj and object.d is Dictionary:
		for name: Variant in object.d:
			out[name] = true
	if not object is O.Module:
		for type: O.Type in (object.mro if object is O.Type else type_of(object).mro):
			out.merge(type.ns)
	return out.keys()

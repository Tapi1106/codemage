extends "res://scripts/systems/lang/py_core.gd"
## Rovnost, pořadí a hash. Klíče slovníků a množin mají základní tvar (key_of): stejně velká čísla a rovné n-tice jsou
## v něm stejná hodnota GDScriptu, takže hledání je jedno sáhnutí do Dictionary.

const FROZEN := Vector2i(7, 7)      ## začátek základního tvaru frozenset, aby se nerovnal n-tici

var _twins := {}                    ## hash -> objekty s vlastním __eq__, které už někde byly klíčem


# ---------------------------------------------------------------- rovnost

## a == b jako bool, nebo FAIL.
func equal(a: Variant, b: Variant) -> Variant:
	var left := typeof(a)
	var right := typeof(b)
	if left != TYPE_OBJECT and right != TYPE_OBJECT:
		return _same_value(a, b, left, right)
	if a is O.Obj and a.cls.user or b is O.Obj and b.cls.user:
		var out: Variant = _ask_equal(a, b)
		if not is_same(out, O.NOT_HANDLED):
			return out
	return equal_builtin(a, b)


static func _same_value(a: Variant, b: Variant, left: int, right: int) -> bool:
	if left == right:
		return a == b
	var numbers := [TYPE_BOOL, TYPE_INT, TYPE_FLOAT, TYPE_PACKED_INT32_ARRAY]
	if not left in numbers or not right in numbers:
		return false
	if left == TYPE_BOOL:
		a = int(a)
	if right == TYPE_BOOL:
		b = int(b)
	if a is int and b is int:
		return a == b
	if a is float:
		return is_finite(a) and N.compare_float(b, a) == 0
	if b is float:
		return is_finite(b) and N.compare_float(a, b) == 0
	return false


## Zeptá se __eq__ hráče; NOT_HANDLED, když žádné nerozhodlo.
func _ask_equal(a: Variant, b: Variant) -> Variant:
	var first: Variant = hook(a, "__eq__")
	var second: Variant = hook(b, "__eq__")
	if second != null and first != null and b.cls != a.cls and b.cls.all.has(a.cls):
		var out: Variant = call_now(second, [b, a])
		if not is_same(out, O.NOT_HANDLED):
			return out if out is Vector2i else truth(out)
		second = null
	if first != null:
		var out: Variant = call_now(first, [a, b])
		if not is_same(out, O.NOT_HANDLED):
			return out if out is Vector2i else truth(out)
	if second != null:
		var out: Variant = call_now(second, [b, a])
		if not is_same(out, O.NOT_HANDLED):
			return out if out is Vector2i else truth(out)
	return O.NOT_HANDLED


## Rovnost vestavěných typů a jejich potomků bez vlastního __eq__.
func equal_builtin(a: Variant, b: Variant) -> Variant:
	if is_same(a, b):
		return true
	if a is O.Value or b is O.Value:
		return equal(plain(a), plain(b)) if typeof(plain(a)) != TYPE_OBJECT and typeof(plain(b)) != TYPE_OBJECT else false
	if a is Handle and b is Handle:
		return a.kind == b.kind and a.id == b.id
	if not a is O.Obj or not b is O.Obj:
		return false
	if a is O.List and b is O.List or a is O.Tuple and b is O.Tuple:
		if a.a.size() != b.a.size():
			return false
		return nested(_equal_items.bind(a.a, b.a))
	if a is O.Dict and b is O.Dict:
		if a.m.size() != b.m.size():
			return false
		return nested(_equal_dicts.bind(a, b))
	if set_like(a) and set_like(b):
		var x: Dictionary = keys_of(a)
		var y: Dictionary = keys_of(b)
		return x.size() == y.size() and work(x.size()) and x.has_all(y.keys())
	if a is O.RangeObj and b is O.RangeObj:
		return a.count == b.count and (a.count == 0 or a.start == b.start and (a.count == 1 or a.step == b.step))
	if a is O.Bound and b is O.Bound:
		return is_same(a.fn, b.fn) and is_same(a.me, b.me)
	if a is O.Alias and b is O.Alias:
		if a.cls == O.UNION and b.cls == O.UNION:
			return a.args.size() == b.args.size() and a.args.all(func(item): return item in b.args)
		return a.cls == b.cls and is_same(a.origin, b.origin) and _equal_items(a.args, b.args)
	if a is O.Slice and b is O.Slice:
		return _equal_items([a.start, a.stop, a.step], [b.start, b.stop, b.step])
	return false


func _equal_items(a: Array, b: Array) -> Variant:
	if not work(a.size()):
		return FAIL
	for i in a.size():
		if i >= b.size() or i >= a.size():
			return false
		var x: Variant = a[i]
		var y: Variant = b[i]
		if is_same(x, y):
			continue
		var same: Variant = equal(x, y)
		if same is Vector2i or not same:
			return same
	return true


func _equal_dicts(a: O.Dict, b: O.Dict) -> Variant:
	if not work(a.m.size() * 2):
		return FAIL
	for key: Variant in a.m:
		if not b.m.has(key):
			return false
		var same: Variant = is_same(a.m[key], b.m[key]) or equal(a.m[key], b.m[key])
		if same is Vector2i or not same:
			return same
	return true


## Je hodnota množina nebo pohled, který se chová jako množina?
func set_like(value: Variant) -> bool:
	return value is O.SetObj or value is O.View and value.what != "values"


## Základní tvary prvků množiny jako klíče slovníku.
func keys_of(value: Variant) -> Dictionary:
	if value is O.View and value.what == "items":
		var out := {}
		for item: O.Tuple in view_items(value):
			var key: Variant = key_of(item)
			if key is Vector2i:
				exc = null           # neporovnatelná hodnota se žádnému prvku nerovná
				continue
			out[key] = item
		return out
	return value.of.m if value is O.View else value.m


func view_items(view: O.View) -> Array:
	var out: Array = []
	var dict := view.of
	for key: Variant in dict.m:
		out.append(O.tuple([dict.original(key), dict.m[key]]))
	return out


# ---------------------------------------------------------------- pořadí

## Porovnání vestavěných hodnot: which je pořadí v Op.ORDER (0 <, 1 <=, 2 >, 3 >=). NOT_HANDLED, když pořadí nemají.
func order_builtin(which: int, a: Variant, b: Variant) -> Variant:
	a = plain(a)
	b = plain(b)
	if a is bool:
		a = int(a)
	if b is bool:
		b = int(b)
	if a is String and b is String or a is float and b is float or a is int and b is int:
		match which:
			0:
				return a < b
			1:
				return a <= b
			2:
				return a > b
		return a >= b
	var result := 0
	if (is_int(a) or a is float) and (is_int(b) or b is float):
		if a is float:
			if is_nan(a):
				return false
			result = -N.compare_float(b, a)
		elif b is float:
			if is_nan(b):
				return false
			result = N.compare_float(a, b)
		else:
			result = N.compare(a, b)
	elif a is O.List and b is O.List or a is O.Tuple and b is O.Tuple:
		return nested(_order_items.bind(which, a.a, b.a))
	elif set_like(a) and set_like(b):
		var x: Dictionary = keys_of(a)
		var y: Dictionary = keys_of(b)
		if not work(x.size() + y.size()):
			return FAIL
		if which == 0:
			return x.size() < y.size() and y.has_all(x.keys())
		if which == 1:
			return y.has_all(x.keys())
		if which == 2:
			return x.size() > y.size() and x.has_all(y.keys())
		return x.has_all(y.keys())
	else:
		return O.NOT_HANDLED
	return _decide(which, result)


static func _decide(which: int, result: int) -> bool:
	match which:
		0:
			return result < 0
		1:
			return result <= 0
		2:
			return result > 0
	return result >= 0


func _order_items(which: int, a: Array, b: Array) -> Variant:
	var size := mini(a.size(), b.size())
	for i in size:
		if not work(1):
			return FAIL
		var x: Variant = a[i]
		var y: Variant = b[i]
		if is_same(x, y):
			continue
		var same: Variant = equal(x, y)
		if same is Vector2i:
			return same
		if not same:
			return ordered(which, x, y)
	return _decide(which, a.size() - b.size())


## VIRTUAL (py_operators.gd): a < b včetně metod hráče.
func ordered(_which: int, _a: Variant, _b: Variant) -> Variant:
	return FAIL


# ---------------------------------------------------------------- hash

func hash_of(value: Variant) -> Variant:
	match typeof(value):
		TYPE_NIL:
			return 4238894208554
		TYPE_BOOL:
			return int(value)
		TYPE_INT, TYPE_PACKED_INT32_ARRAY:
			return N.hash_int(value)
		TYPE_FLOAT:
			return N.hash_float(value)
		TYPE_STRING:
			return _mix(value.hash()) if value != "" else 0
		TYPE_VECTOR2:
			return _mix(hash(value))
	if value is Handle:
		return _mix(hash([value.kind, value.id]))
	var type: O.Type = value.cls
	var fn: Variant = type.find("__hash__")
	if fn == null:
		return fail("TypeError", "unhashable type: '%s'" % type.name)
	if type.user and not fn is O.Native and not fn is Vector2i:
		var out: Variant = call_now(fn, [value])
		if out is Vector2i:
			return out
		if not is_int(plain(out)):
			return fail("TypeError", "__hash__ method should return an integer")
		return N.hash_int(plain(out))
	if value is O.Value:
		return hash_of(value.v)
	if value is O.Tuple:
		return nested(_hash_items.bind(value.a))
	if value is O.SetObj:
		var total := 0
		for key: Variant in value.m:
			var part: Variant = hash_of(value.m[key])
			if part is Vector2i:
				return part
			total ^= _mix(part)
		return _mix(total + value.m.size())
	if value is O.Bound:
		return _mix(value.fn.get_instance_id())
	return identity(value) >> 4


static func _mix(value: int) -> int:
	return (value * 2654435761 + 1013904223) & 0xfffffffffffffff


func _hash_items(items: Array) -> Variant:
	var hashes: Array = []
	if not work(items.size() * 2):
		return FAIL
	for item: Variant in items:
		var part: Variant = hash_of(item)
		if part is Vector2i:
			return part
		hashes.append(part)
	return N.hash_tuple(hashes)


## id(): pro objekty stálé číslo, pro hodnoty podle obsahu.
func identity(value: Variant) -> int:
	if value is Object:
		return 140000000000000 + (value.get_instance_id() & 0xffffffffff) * 16
	return 140700000000000 + (hash(value) & 0xffffffff) * 16


# ---------------------------------------------------------------- klíče

## Základní tvar klíče slovníku, nebo FAIL pro hodnotu bez hashe.
func key_of(value: Variant) -> Variant:
	match typeof(value):
		TYPE_STRING, TYPE_INT, TYPE_NIL, TYPE_VECTOR2, TYPE_PACKED_INT32_ARRAY:
			return value
		TYPE_BOOL:
			return int(value)
		TYPE_FLOAT:
			return N.from_float(value) if is_finite(value) and value == floorf(value) else value
	if not value is O.Obj:
		return value                 # objekt hry
	var type: O.Type = value.cls
	if type.user:
		var fn: Variant = type.find("__hash__")
		if fn == null:
			return fail("TypeError", "unhashable type: '%s'" % type.name)
		if not fn is O.Native or hook(value, "__eq__") != null:
			return _twin(value)
	if value is O.Tuple:
		if value.key == null:
			var key: Variant = nested(_key_items.bind(value.a))
			if key is Vector2i:
				return key
			value.key = key
		return value.key
	if value is O.Value:
		return key_of(value.v)
	if value is O.SetObj and value.cls.all.has(O.FROZENSET):
		if value.key == null:
			var keys: Array = value.m.keys()
			if not work(keys.size() * 4):
				return FAIL
			keys.sort_custom(func(a, b): return hash(a) < hash(b))
			value.key = [FROZEN, keys]
		return value.key
	if type.find("__hash__") == null:
		return fail("TypeError", "unhashable type: '%s'" % type.name)
	return value


func _key_items(items: Array) -> Variant:
	if not work(items.size()):
		return FAIL
	var out: Array = []
	for item: Variant in items:
		var key: Variant = key_of(item)
		if key is Vector2i:
			return key
		out.append(key)
	return out


## Objekt s vlastním __eq__ zastupuje první, který se mu rovnal.
func _twin(value: O.Obj) -> Variant:
	var code: Variant = hash_of(value)
	if code is Vector2i:
		return code
	if not _twins.has(code):
		_twins[code] = [value]
		return value
	for other: O.Obj in _twins[code]:
		if is_same(other, value):
			return other
	for other: O.Obj in _twins[code]:
		var same: Variant = equal(other, value)
		if same is Vector2i:
			return same
		if same:
			return other
	_twins[code].append(value)
	return value


# ---------------------------------------------------------------- slovník

## Hodnota podle klíče: UNSET, když chybí, FAIL, když klíč nemá hash.
func dict_get(dict: O.Dict, key: Variant) -> Variant:
	if not key is String and not key is int:
		key = key_of(key)
		if key is Vector2i:
			return key
	return dict.m.get(key, UNSET)


## Uloží hodnotu; false = klíč nemá hash.
func dict_set(dict: O.Dict, key: Variant, value: Variant) -> bool:
	if key is String or key is int:
		dict.m[key] = value
	else:
		var base: Variant = key_of(key)
		if base is Vector2i:
			return false
		if not dict.m.has(base) and not is_same(base, key):
			dict.odd[base] = key
		dict.m[base] = value
		if key is O.Obj and not dict.kept:
			hold(dict, key)
	if value is O.Obj and not dict.kept:
		hold(dict, value)
	return true


func dict_erase(dict: O.Dict, base: Variant) -> void:
	dict.m.erase(base)
	if not dict.odd.is_empty():
		dict.odd.erase(base)


## Přidá prvek do množiny; false = nemá hash.
func set_add(target: O.SetObj, value: Variant) -> bool:
	var key: Variant = value if value is String or value is int else key_of(value)
	if key is Vector2i:
		return false
	if not target.m.has(key):
		target.m[key] = value
	return true

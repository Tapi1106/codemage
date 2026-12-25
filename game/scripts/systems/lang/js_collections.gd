extends RefCounted
## Map, Set, WeakMap, WeakSet a metody iterátorů a generátorů.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Iterators := preload("res://scripts/systems/lang/js_iterators.gd")


static func arg(args: Array, at: int) -> Variant:
	return args[at] if at < args.size() else null


static func build(rt, kind: String, source: Variant, proto: V.JsObject) -> V.JsMap:
	var out := V.JsMap.new(proto)
	out.kind = kind
	rt._heap.append(out)
	if source == null or source is Vector2i:
		return out
	var items: V.Cursor = rt.iterate(source)
	while items != null and rt.tick() and items.next(rt):
		if kind.ends_with("Set"):
			_put(rt, out, items.current, items.current)
		elif items.current is V.JsObject:
			_put(rt, out, rt.get_member(items.current, "0"), rt.get_member(items.current, "1"))
		else:
			not_an_entry(rt, items.current)
		if rt._failed or not rt.fits_items(out.entries.size()):
			rt.close_quietly(items)
			break
	return out


static func _put(rt, target: V.JsMap, key: Variant, value: Variant) -> void:
	if target.kind.begins_with("Weak") and not (key is Object or key is StringName):
		var map := target.kind == "WeakMap"
		rt.throw_js("TypeError", "Invalid value used as weak map key" if map else "Invalid value used in weak set", "Do %s patří jen objekty, přišlo %s." % [target.kind, rt.inspect(key)],
			"Only objects can be stored in a %s, got %s." % [target.kind, rt.inspect(key)], "Použij %s." % target.kind.trim_prefix("Weak"), "Use %s." % target.kind.trim_prefix("Weak"))
		return
	if key is String:
		rt.charge_text(key.length() * 2)
	target.put(key, value)


## Skupiny pro groupBy jako dvojice [klíč, hodnoty].
static func groups(rt, args: Array, as_keys: bool) -> Array:
	var found := V.JsMap.new(null)
	if not rt.need_function(arg(args, 1)):
		return []
	var cursor: V.Cursor = rt.iterate(arg(args, 0))
	var at := 0
	rt.enter_loop()
	while cursor != null and rt.tick() and cursor.next(rt):
		var before: int = rt._stats.actions
		var key: Variant = rt.call_function(args[1], null, [cursor.current, float(at)])
		if as_keys and not rt._failed:
			key = rt.to_key(key)
		if key is String:
			rt.charge_text(key.length() * 3)
		if rt._failed:
			rt.close_quietly(cursor)
			break
		if not found.entries.has(key):
			found.put(key, [])
		found.entries[key].append(cursor.current)
		at += 1
		rt.loop_pass(before)
	rt.leave_loop()
	return found.entries.keys().map(func(key): return [key, found.entries[key]]) if not rt._failed else []


static func map_groupBy(rt, _this: Variant, args: Array) -> Variant:
	var out: V.JsMap = build(rt, "Map", null, rt.Builtins.MAP)
	for pair in groups(rt, args, false):
		out.put(pair[0], rt.new_array(pair[1]))
	return out


static func not_an_entry(rt, item: Variant) -> void:
	rt.throw_js("TypeError", "Iterator value %s is not an entry object" % rt.to_text(item), "Čekám dvojice [klíč, hodnota], přišlo %s." % rt.inspect(item),
		"Pairs [key, value] are expected, got %s." % rt.inspect(item), "Napiš třeba [[\"a\", 1], [\"b\", 2]].", "Write for example [[\"a\", 1], [\"b\", 2]].")


# ---------------------------------------------------------------- Map, Set a průchody

## Klíč z argumentu; dlouhý text se při hledání celý přečte.
static func _key(rt, args: Array) -> Variant:
	var key: Variant = arg(args, 0)
	if key is String:
		rt.charge_text(key.length())
	return key


static func map_get(rt, this: V.JsMap, args: Array) -> Variant:
	return this.entries.get(_key(rt, args))


static func map_set(rt, this: V.JsMap, args: Array) -> Variant:
	_put(rt, this, arg(args, 0), arg(args, 1))
	return this if rt.fits_items(this.entries.size()) else null


static func map_has(rt, this: V.JsMap, args: Array) -> Variant:
	return this.entries.has(_key(rt, args))


static func map_delete(rt, this: V.JsMap, args: Array) -> Variant:
	return this.remove(_key(rt, args))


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


# ---------------------------------------------------------------- množinové operace

## Druhá množina operace, nebo null po chybě.
static func _other(rt, this: V.JsMap, args: Array) -> V.JsMap:
	if arg(args, 0) is V.JsMap and args[0].kind in ["Map", "Set"]:
		return args[0] if rt.charge((this.entries.size() + args[0].entries.size()) * 4) else null
	rt.throw_js("TypeError", "The \"size\" property must be a number" if arg(args, 0) is V.JsObject else "%s is not an object" % rt.to_text(arg(args, 0)),
		"Tady měla být druhá množina Set.", "Another Set was expected here.", "Z pole ji uděláš přes new Set(pole).", "Make it from an array with new Set(list).")
	return null


static func _set_of(rt, keys: Array) -> Variant:
	var out: V.JsMap = build(rt, "Set", null, rt.Builtins.SET)
	for key in keys:
		out.put(key, key)
	return out if rt.fits_items(keys.size()) else null


static func set_union(rt, this: V.JsMap, args: Array) -> Variant:
	var other := _other(rt, this, args)
	return _set_of(rt, this.entries.keys() + other.entries.keys()) if other != null else null


## Průnik jde v pořadí menší množiny, stejně jako v Node.
static func set_intersection(rt, this: V.JsMap, args: Array) -> Variant:
	var other := _other(rt, this, args)
	if other == null:
		return null
	var small := this if this.entries.size() <= other.entries.size() else other
	var large := other if small == this else this
	return _set_of(rt, small.entries.keys().filter(func(key): return large.entries.has(key)))


static func set_difference(rt, this: V.JsMap, args: Array) -> Variant:
	var other := _other(rt, this, args)
	return _set_of(rt, this.entries.keys().filter(func(key): return not other.entries.has(key))) if other != null else null


static func set_symmetricDifference(rt, this: V.JsMap, args: Array) -> Variant:
	var other := _other(rt, this, args)
	if other == null:
		return null
	return _set_of(rt, this.entries.keys().filter(func(key): return not other.entries.has(key)) + other.entries.keys().filter(func(key): return not this.entries.has(key)))


static func set_isSubsetOf(rt, this: V.JsMap, args: Array) -> Variant:
	var other := _other(rt, this, args)
	return other != null and this.entries.keys().all(func(key): return other.entries.has(key))


static func set_isSupersetOf(rt, this: V.JsMap, args: Array) -> Variant:
	var other := _other(rt, this, args)
	return other != null and other.entries.keys().all(func(key): return this.entries.has(key))


static func set_isDisjointFrom(rt, this: V.JsMap, args: Array) -> Variant:
	var other := _other(rt, this, args)
	return other != null and not this.entries.keys().any(func(key): return other.entries.has(key))


# ---------------------------------------------------------------- iterátory a generátory

static func iterator_self(_rt, this: Variant, _args: Array) -> Variant:
	return this


static func _step(rt, cursor: V.Cursor, more: bool) -> Variant:
	return rt._result(cursor.current if more else cursor.get("last"), not more) if not rt._failed else null


static func iterator_next(rt, this: V.JsIterator, args: Array) -> Variant:
	if this.cursor is Iterators.Generator:
		return _step(rt, this.cursor, this.cursor.send(rt, V.Resume.NEXT, arg(args, 0)))
	return _step(rt, this.cursor, this.cursor.next(rt))


static func generator_return(rt, this: V.JsIterator, args: Array) -> Variant:
	return _step(rt, this.cursor, this.cursor.send(rt, V.Resume.RETURN, arg(args, 0)))


static func generator_throw(rt, this: V.JsIterator, args: Array) -> Variant:
	return _step(rt, this.cursor, this.cursor.send(rt, V.Resume.THROW, arg(args, 0)))


## Zbylé metody jen berou hodnoty, dokud je průchod má. how je jméno metody.
static func iterator_pipe(rt, this: V.JsIterator, args: Array, how: String) -> Variant:
	var count := 0
	var change: Variant = null
	if how in ["take", "drop"]:
		var limit: float = rt.to_number(arg(args, 0))
		if not limit >= 0.0:
			rt.throw_js("RangeError", "%s must be positive" % rt.to_text(arg(args, 0)), "%s čeká počet od nuly výš." % how, "%s expects a count of zero or more." % how)
		count = rt.to_whole(limit)
	elif rt.need_function(arg(args, 0)):
		change = args[0]
	if rt._failed:
		return null
	var out: V.JsIterator = rt.Builtins.new_iterator(rt, "Iterator Helper", null, "values")
	out.cursor = Iterators.Pipe.new(this.cursor, how, change, count)
	return out


static func iterator_toArray(rt, this: V.JsIterator, _args: Array) -> Variant:
	var out := []
	while rt.tick() and this.cursor.next(rt) and rt.fits_items(out.size() + 1):
		out.append(this.cursor.current)
	return rt.new_array(out)


## forEach, some, every a find: volá funkci, dokud neskončí. stop je pravdivost, při které přestane.
static func _visit(rt, this: V.JsIterator, args: Array, stop: Variant) -> bool:
	if not rt.need_function(arg(args, 0)):
		return false
	var at := 0
	while rt.tick() and this.cursor.next(rt):
		var out: Variant = rt.call_function(args[0], null, [this.cursor.current, float(at)])
		at += 1
		if rt._failed:
			rt.close_quietly(this.cursor)
			return false
		if stop != null and rt.truthy(out) == stop:
			this.cursor.close(rt)
			return true
	return false


static func iterator_forEach(rt, this: V.JsIterator, args: Array) -> Variant:
	_visit(rt, this, args, null)
	return null


static func iterator_some(rt, this: V.JsIterator, args: Array) -> Variant:
	return _visit(rt, this, args, true)


static func iterator_every(rt, this: V.JsIterator, args: Array) -> Variant:
	return not _visit(rt, this, args, false)


static func iterator_find(rt, this: V.JsIterator, args: Array) -> Variant:
	var test: Variant = arg(args, 0)
	if not rt.need_function(test):
		return null
	while rt.tick() and this.cursor.next(rt):
		var found: Variant = this.cursor.current
		if rt.truthy(rt.call_function(test, null, [found])):
			this.cursor.close(rt)
			return found
		if rt._failed:
			rt.close_quietly(this.cursor)
			break
	return null


static func iterator_reduce(rt, this: V.JsIterator, args: Array) -> Variant:
	if not rt.need_function(arg(args, 0)):
		return null
	var out: Variant = arg(args, 1)
	var at := 0
	if args.size() < 2:
		if not this.cursor.next(rt):
			rt.throw_js("TypeError", "Reduce of a done iterator with no initial value", "reduce nemá z čeho počítat, průchod je prázdný.", "reduce has nothing to work with, the iterator is empty.",
				"Přidej výchozí hodnotu jako druhý argument.", "Add a starting value as the second argument.")
			return null
		out = this.cursor.current
		at = 1
	while rt.tick() and this.cursor.next(rt):
		out = rt.call_function(args[0], null, [out, this.cursor.current, float(at)])
		at += 1
		if rt._failed:
			rt.close_quietly(this.cursor)
			return null
	return out

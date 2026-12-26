extends RefCounted
## Typy list, tuple, range a slice. Pole seznamu se mění jen na místě, protože ho může zrovna procházet cyklus.

const O := preload("res://scripts/systems/lang/py_objects.gd")
const Base := preload("res://scripts/systems/lang/py_type_object.gd")
const Text := preload("res://scripts/systems/lang/py_type_str.gd")
const FAIL := O.FAIL


static func install() -> void:
	_list()
	_tuple()
	_range()


static func _none(done: bool) -> Variant:
	return null if done else FAIL


static func _list() -> void:
	var type := O.LIST
	type.ns["__hash__"] = null
	type.make = func(rt, args, kw):
		if args.size() > 1 or kw != null and not kw.is_empty():
			return rt.fail("TypeError", "list expected at most 1 argument, got %d" % args.size() if args.size() > 1 else "list() takes no keyword arguments")
		if args.is_empty():
			return O.list([])
		var items: Variant = rt.collect(args[0])
		return items if items is Vector2i else rt.new_list(items)
	Base.operators(type, ["add", "mul"], ["mul"])
	Base.container(type, true)
	O.methods(type, {
		"__init__": [func(rt, a, _k):
			a[0].a.clear()
			return _none(a.size() == 1 or rt.extend(a[0], a[1])), 0, 1],
		"__iadd__": [func(rt, a, _k): return a[0] if rt.extend(a[0], a[1]) else FAIL, 1],
		"__reversed__": [func(rt, a, _k): return backwards(rt, a[0].a)],
		"append": [func(rt, a, _k):
			a[0].a.append(a[1])
			if a[0].a.size() > rt.MAX_ITEMS:
				return rt.fail_with("MemoryError", [])
			rt.hold(a[0], a[1])
			return null, 1],
		"extend": [func(rt, a, _k): return _none(rt.extend(a[0], a[1])), 1],
		"insert": [func(rt, a, _k):
			var at: Variant = rt.small_index(a[1])
			if at is Vector2i or not rt.work(a[0].a.size() >> 4):
				return FAIL
			var size: int = a[0].a.size()
			a[0].a.insert(clampi(at + size if at < 0 else at, 0, size), a[2])
			rt.hold(a[0], a[2])
			return null, 2],
		"pop": [_pop, 0, 1],
		"remove": [func(rt, a, _k):
			var at: Variant = rt.find_item(a[0].a, a[1])
			if at is Vector2i or not rt.work(a[0].a.size() >> 4):
				return FAIL
			if at < 0:
				return rt.fail("ValueError", "list.remove(x): x not in list")
			a[0].a.remove_at(at)
			return null, 1],
		"clear": [func(_rt, a, _k):
			a[0].a.clear()
			return null],
		"reverse": [func(rt, a, _k):
			a[0].a.reverse()
			return _none(rt.work(a[0].a.size() >> 3))],
		"copy": [func(rt, a, _k): return rt.new_list(a[0].a.duplicate()) if rt.roomy(a[0].a.size()) else FAIL],
		"index": [_index, 1, 3],
		"count": [_count, 1],
		"sort": [func(rt, a, k):
			var out: Variant = sorted(rt, a[0].a, k)
			if out is Vector2i:
				return out
			a[0].a.assign(out)
			return null, 0, 0, ["key", "reverse"]],
	})


static func _pop(rt: Object, args: Array, _kw: Variant) -> Variant:
	var items: Array = args[0].a
	if items.is_empty():
		return rt.fail("IndexError", "pop from empty list")
	if args.size() == 1:
		return items.pop_back()
	var at: Variant = rt.small_index(args[1])
	if at is Vector2i:
		return at
	if at < 0:
		at += items.size()
	if at < 0 or at >= items.size():
		return rt.fail("IndexError", "pop index out of range", [items.size(), args[1]])
	return items.pop_at(at) if rt.work((items.size() - at) >> 5) else FAIL


static func _index(rt: Object, args: Array, _kw: Variant) -> Variant:
	var items: Array = args[0].a
	var bounds: Variant = Text.bounds(rt, args, 2, items.size())
	if bounds is Vector2i:
		return bounds
	var at: Variant = rt.find_item(items, args[1], bounds[0], maxi(bounds[1], 0))
	if at is Vector2i or at >= 0:
		return at
	if args[0] is O.Tuple:
		return rt.fail("ValueError", "tuple.index(x): x not in tuple")
	var text: Variant = rt.repr_of(args[1])
	return text if text is Vector2i else rt.fail("ValueError", text + " is not in list")


static func _count(rt: Object, args: Array, _kw: Variant) -> Variant:
	var total := 0
	if not rt.work(args[0].a.size()):
		return FAIL
	for item: Variant in args[0].a:
		var same: Variant = is_same(item, args[1]) or rt.equal(item, args[1])
		if same is Vector2i:
			return same
		total += int(same)
	return total


## Obrácený průchod, list_reverseiterator.
static func backwards(rt: Object, items: Array) -> Variant:
	var out: O.Iter = rt.ListIter.new()
	out.of = items
	out.at = items.size() - 1
	out.step = -1
	return out


static func _tuple() -> void:
	var type := O.TUPLE
	type.make = func(rt, args, kw):
		if args.size() > 1 or kw != null and not kw.is_empty():
			return rt.fail("TypeError", "tuple expected at most 1 argument, got %d" % args.size() if args.size() > 1 else "tuple() takes no keyword arguments")
		if args.is_empty():
			return O.tuple([])
		if args[0] is O.Tuple and not args[0].cls.user:
			return args[0]
		var items: Variant = rt.collect(args[0])
		return items if items is Vector2i else rt.new_tuple(items)
	Base.operators(type, ["add", "mul"], ["mul"])
	Base.container(type)
	O.methods(type, {"index": [_index, 1, 3], "count": [_count, 1]})


static func _range() -> void:
	var type := O.RANGE
	type.final = true
	type.make = _make_range
	Base.container(type)
	var field := func(name: String) -> Callable:
		return func(_rt, x): return x.start + x.step * x.count if name == "stop" and x.d == null else (x.d.stop if name == "stop" else x.get(name))
	O.slots(type, {"start": field.call("start"), "stop": field.call("stop"), "step": field.call("step")})
	O.methods(type, {
		"index": [func(rt, a, _k):
			var found: Variant = rt.contains(a[0], a[1])
			if found is Vector2i:
				return found
			return (int(a[1]) - a[0].start) / a[0].step if found else rt.fail("ValueError", "%s is not in range" % rt.repr_of(a[1])), 1],
		"count": [func(rt, a, _k):
			var found: Variant = rt.contains(a[0], a[1])
			return found if found is Vector2i else int(found), 1],
		"__reversed__": [func(rt, a, _k): return rt.iterate(O.range_of(a[0].start + a[0].step * (a[0].count - 1), -a[0].step, a[0].count))],
	})
	O.SLICE.final = true
	O.SLICE.ns["__hash__"] = null
	O.SLICE.make = func(rt, args, _kw):
		if args.is_empty() or args.size() > 3:
			return rt.fail("TypeError", "slice expected at %s, got %d" % ["least 1 argument" if args.is_empty() else "most 3 arguments", args.size()])
		return rt.make_slice(null, args[0], null) if args.size() == 1 else rt.make_slice(args[0], args[1], args[2] if args.size() > 2 else null)
	O.slots(O.SLICE, {"start": func(_rt, x): return x.start, "stop": func(_rt, x): return x.stop, "step": func(_rt, x): return x.step})
	O.methods(O.SLICE, {
		"indices": [func(rt, a, _k):
			var out: Variant = rt.slice_bounds(a[0], a[1])
			return out if out is Vector2i else O.tuple(out.slice(0, 3)), 1],
	})


static func _make_range(rt: Object, args: Array, kw: Variant) -> Variant:
	if kw != null and not kw.is_empty():
		return rt.fail("TypeError", "range() takes no keyword arguments")
	if args.is_empty() or args.size() > 3:
		return rt.fail("TypeError", "range expected at %s, got %d" % ["least 1 argument" if args.is_empty() else "most 3 arguments", args.size()])
	var numbers: Array = []
	for one: Variant in args:
		var value: Variant = one if one is int else rt.index_of(one)
		if value is Vector2i:
			return value
		if not value is int or absi(value) > 1 << 61:
			return rt.fail("OverflowError", "range() is too large for the game")
		numbers.append(value)
	var start: int = numbers[0] if numbers.size() > 1 else 0
	var stop: int = numbers[1] if numbers.size() > 1 else numbers[0]
	var step: int = numbers[2] if numbers.size() > 2 else 1
	if step == 0:
		return rt.fail("ValueError", "range() arg 3 must not be zero")
	var count := 0
	if step > 0 and stop > start:
		count = (stop - start - 1) / step + 1
	elif step < 0 and stop < start:
		count = (start - stop - 1) / -step + 1
	var out := O.range_of(start, step, count)
	if start + step * count != stop:
		out.d = {"stop": stop}       # vypisuje se původní konec
	return out


# ---------------------------------------------------------------- řazení

## Seřazené prvky jako nové pole. kw může mít key a reverse.
static func sorted(rt: Object, items: Array, kw: Variant) -> Variant:
	var key: Variant = kw.get("key") if kw != null else null
	var reverse: Variant = rt.truth(kw.get("reverse", false)) if kw != null else false
	if reverse is Vector2i:
		return reverse
	items = items.duplicate()
	var size := items.size()
	var width := 1
	var levels := 1
	while width < size:
		width *= 2
		levels += 1
	if not rt.work(8 + size * levels):
		return FAIL
	var keys := items
	if key != null:
		keys = []
		for item: Variant in items:
			var value: Variant = rt.enter(key, [item])
			if value is Vector2i:
				value = rt.settle(value)
				if value is Vector2i:
					return value
			keys.append(value)
	if size < 2:
		return items
	return _sort_plain(items, keys, reverse) if _comparable(keys) else _merge(rt, items, keys, reverse)


## Čísla nebo texty jednoho druhu porovná Godot stejně jako Python.
static func _comparable(keys: Array) -> bool:
	var type := typeof(keys[0])
	if type != TYPE_INT and type != TYPE_FLOAT and type != TYPE_STRING:
		return false
	for key: Variant in keys:
		if typeof(key) != type or type == TYPE_FLOAT and is_nan(key):
			return false
	return true


## Řazení v Godotu není stabilní, proto při shodě rozhodne původní pořadí.
static func _sort_plain(items: Array, keys: Array, reverse: bool) -> Array:
	if is_same(items, keys):
		items.sort()
		if reverse:
			items.reverse()
		return items
	var rows: Array = []
	for i in keys.size():
		rows.append([keys[i], -i if reverse else i])
	rows.sort()
	if reverse:
		rows.reverse()
	return rows.map(func(row: Array) -> Variant: return items[absi(row[1])])


static func _merge(rt: Object, items: Array, keys: Array, reverse: bool) -> Variant:
	var size := items.size()
	var order: Array = range(size)
	# Už seřazený začátek se jen přečte, jako v CPythonu.
	var width := 1
	while width < size:
		var out: Array = []
		var from := 0
		while from < size:
			var mid := mini(from + width, size)
			var end := mini(mid + width, size)
			var i := from
			var j := mid
			while i < mid and j < end:
				if not rt.work(2):
					return FAIL
				var a: Variant = keys[order[i]]
				var b: Variant = keys[order[j]]
				var second: Variant = rt.ordered(0, a, b) if reverse else rt.ordered(0, b, a)
				if second is Vector2i:
					return second
				if second:
					out.append(order[j])
					j += 1
				else:
					out.append(order[i])
					i += 1
			while i < mid:
				out.append(order[i])
				i += 1
			while j < end:
				out.append(order[j])
				j += 1
			from = end
		order = out
		width *= 2
	return order.map(func(at: int) -> Variant: return items[at])

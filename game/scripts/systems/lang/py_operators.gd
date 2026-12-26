extends "res://scripts/systems/lang/py_calls.gd"
## Operátory, porovnávání, indexování a příslušnost. Funkce vrací hodnotu, FAIL, nebo CALL, když rozhodne metoda hráče.

const Op := preload("res://scripts/systems/lang/py_ops.gd")


# ---------------------------------------------------------------- aritmetika

## a (operátor) b; which je pořadí v Op.NAMES.
func binary(which: int, a: Variant, b: Variant, sign := "") -> Variant:
	if a is O.Obj and a.cls.user or b is O.Obj and b.cls.user:
		var own: Variant = hook(a, "__%s__" % Op.DUNDERS[which])
		var other: Variant = hook(b, "__r%s__" % Op.DUNDERS[which])
		if own != null or other != null:
			var first: bool = other != null and (own == null or b.cls != type_of(a) and b.cls.all.has(type_of(a)))
			return _ask_binary(which, a, b, other if first else own, own if first else other, first, sign)
	var out: Variant = binary_builtin(which, a, b)
	return _no_operator(which, a, b, sign) if is_same(out, O.NOT_HANDLED) else out


func _ask_binary(which: int, a: Variant, b: Variant, first: Variant, second: Variant, swapped: bool, sign: String) -> Variant:
	return defer(bind_member(first, b if swapped else a, type_of(b if swapped else a)), [a if swapped else b], null, func(out: Variant) -> Variant:
		if not is_same(out, O.NOT_HANDLED):
			return out
		if second != null and type_of(a) != type_of(b):
			return _ask_binary(which, a, b, second, null, not swapped, sign)
		out = binary_builtin(which, a, b)
		return _no_operator(which, a, b, sign) if is_same(out, O.NOT_HANDLED) else out)


func _no_operator(which: int, a: Variant, b: Variant, sign: String) -> Variant:
	var left := type_name(a)
	var right := type_name(b)
	var name := Op.NAMES[which] + sign
	if which == 0 and sign == "" and (plain(a) is String or a is O.List or a is O.Tuple):
		var kind := type_of(a).layout.name
		return fail("TypeError", "can only concatenate %s (not \"%s\") to %s" % [kind, right, kind], [a, b])
	if which == 2 and (_repeats(a) or _repeats(b)):
		return fail("TypeError", "can't multiply sequence by non-int of type '%s'" % (right if _repeats(a) else left), [a, b])
	if which == 6 and sign == "":
		name = "** or pow()"
	return fail("TypeError", "unsupported operand type(s) for %s: '%s' and '%s'" % [name, left, right], [a, b])


func _repeats(value: Variant) -> bool:
	return plain(value) is String or value is O.List or value is O.Tuple


## Operátor vestavěných typů, NOT_HANDLED, když pro ně není.
func binary_builtin(which: int, a: Variant, b: Variant) -> Variant:
	a = plain(a)
	b = plain(b)
	if a is bool and (not b is bool or which < 9 or which > 11):
		a = int(a)
	if b is bool and not a is bool:
		b = int(b)
	var left := typeof(a)
	var right := typeof(b)
	if (left == TYPE_INT or left == TYPE_PACKED_INT32_ARRAY) and (right == TYPE_INT or right == TYPE_PACKED_INT32_ARRAY):
		return _integers(which, a, b)
	if left == TYPE_FLOAT and (right == TYPE_INT or right == TYPE_FLOAT or right == TYPE_PACKED_INT32_ARRAY) \
			or right == TYPE_FLOAT and (left == TYPE_INT or left == TYPE_PACKED_INT32_ARRAY):
		return _floats(which, a, b)
	if left == TYPE_BOOL and right == TYPE_BOOL:
		return a and b if which == 9 else (a or b if which == 10 else a != b)
	if left == TYPE_STRING:
		if which == 0 and right == TYPE_STRING:
			return a + b if roomy_text(b.length()) and a.length() + b.length() <= MAX_TEXT else (FAIL if _failed or exc != null else fail_with("MemoryError", []))
		if which == 2 and (right == TYPE_INT or right == TYPE_PACKED_INT32_ARRAY):
			return _repeat_text(a, b)
		if which == 3:
			return percent(a, b)
	if right == TYPE_STRING and which == 2 and (left == TYPE_INT or left == TYPE_PACKED_INT32_ARRAY):
		return _repeat_text(b, a)
	if left == TYPE_VECTOR2 or right == TYPE_VECTOR2:
		return _vectors(which, a, b, left, right)
	if left != TYPE_OBJECT and right != TYPE_OBJECT:
		return O.NOT_HANDLED
	return _collections(which, a, b)


func _integers(which: int, a: Variant, b: Variant) -> Variant:
	match which:
		0:
			return N.add(self, a, b)
		1:
			return N.sub(self, a, b)
		2:
			return N.mul(self, a, b)
		3:
			return N.modulo(self, a, b)
		4:
			return N.floor_div(self, a, b)
		5:
			return N.true_div(self, a, b)
		6:
			return N.power(self, a, b)
		7:
			return N.shift_left(self, a, b)
		8:
			return N.shift_right(self, a, b)
		9:
			return a & b if a is int and b is int else N.bits(self, "&", a, b)
		10:
			return a | b if a is int and b is int else N.bits(self, "|", a, b)
		11:
			return a ^ b if a is int and b is int else N.bits(self, "^", a, b)
	return O.NOT_HANDLED


func _floats(which: int, a: Variant, b: Variant) -> Variant:
	if which > 6:
		return O.NOT_HANDLED
	var x: Variant = a if a is float else N.to_float(self, a)
	var y: Variant = b if b is float else N.to_float(self, b)
	if x is Vector2i or y is Vector2i:
		return FAIL
	match which:
		0:
			return x + y
		1:
			return x - y
		2:
			return x * y
		3, 4:
			var parts: Variant = N.float_divide(self, x, y, "float modulo" if which == 3 else "float floor division by zero")
			return parts if parts is Vector2i else parts[1 if which == 3 else 0]
		5:
			return x / y if y != 0.0 else fail("ZeroDivisionError", "float division by zero")
	return N.float_power(self, x, y)


## Směry a pozice ze hry.
func _vectors(which: int, a: Variant, b: Variant, left: int, right: int) -> Variant:
	if left == right:
		if which == 0:
			return a + b
		if which == 1:
			return a - b
	elif which == 2 and (left == TYPE_INT or left == TYPE_FLOAT or right == TYPE_INT or right == TYPE_FLOAT):
		return a * b
	elif which == 5 and (right == TYPE_INT or right == TYPE_FLOAT):
		return a / float(b) if b != 0 else fail("ZeroDivisionError", "float division by zero")
	return O.NOT_HANDLED


func _repeat_text(text: String, count: Variant) -> Variant:
	var times: int = small_index(count)
	if times <= 0 or text == "":
		return ""
	if times > MAX_TEXT or not roomy_text(text.length() * times):
		return FAIL if _failed or exc != null else fail_with("MemoryError", [])
	return text.repeat(times)


func _repeat_items(items: Array, count: Variant) -> Variant:
	var times: Variant = small_index(count)
	if times is Vector2i:
		return times
	if times <= 0 or items.is_empty():
		return []
	if times > MAX_ITEMS or not roomy(items.size() * times):
		return FAIL if _failed or exc != null else fail_with("MemoryError", [])
	var out: Array = []
	if items.size() == 1:
		out.resize(times)
		out.fill(items[0])
		return out
	if not work(times):
		return FAIL
	for i in times:
		out.append_array(items)
	return out


func _collections(which: int, a: Variant, b: Variant) -> Variant:
	if which == 0:
		if a is O.List and b is O.List and roomy(a.a.size() + b.a.size()):
			return new_list(a.a + b.a)
		if a is O.Tuple and b is O.Tuple and roomy(a.a.size() + b.a.size()):
			return new_tuple(a.a + b.a)
		return FAIL if exc != null or _failed else O.NOT_HANDLED
	if which == 2:
		if b is O.List or b is O.Tuple:
			var other: Variant = a
			a = b
			b = other
		if (a is O.List or a is O.Tuple) and (is_int(b) or hook(b, "__index__") != null):
			var out: Variant = _repeat_items(a.a, b)
			return out if out is Vector2i else (new_list(out) if a is O.List else new_tuple(out))
		return O.NOT_HANDLED
	if set_like(a) and set_like(b) and which in [1, 9, 10, 11]:
		return set_operation(which, a, keys_of(b))
	if which == 10:
		if a is O.Dict and b is O.Dict:
			if not roomy(a.m.size() + b.m.size()):
				return FAIL
			var out := O.dict(a.m.merged(b.m, true))
			out.odd = a.odd.merged(b.odd)
			out.cls = a.cls if a.cls.user else O.DICT
			if a.cls.user:
				out.d = {}
			hold(out, out)
			return out
		if _is_type(a) and _is_type(b):
			var parts: Array = []
			for part: Variant in [a, b]:
				for item: Variant in (part.args if part is O.Alias and part.cls == O.UNION else [O.NONE if part == null else part]):
					if not item in parts:
						parts.append(item)
			return parts[0] if parts.size() == 1 else O.alias(null, parts, O.UNION)
	return O.NOT_HANDLED


func _is_type(value: Variant) -> bool:
	return value == null or value is O.Type or value is O.Alias


## Množinová operace: 1 rozdíl, 9 průnik, 10 sjednocení, 11 to, co je jen v jedné.
func set_operation(which: int, a: Variant, other: Dictionary) -> Variant:
	var own: Dictionary = keys_of(a)
	if not roomy((own.size() + other.size()) * 2):
		return FAIL
	var values: Dictionary = own
	if a is O.View and a.what == "keys":
		values = {}
		for key: Variant in own:
			values[key] = a.of.original(key)
	var out := {}
	match which:
		10:
			out = values.duplicate()
			out.merge(other)
		9:
			for key: Variant in own:
				if other.has(key):
					out[key] = values[key]
		_:
			for key: Variant in own:
				if not other.has(key):
					out[key] = values[key]
			if which == 11:
				for key: Variant in other:
					if not own.has(key):
						out[key] = other[key]
	return O.set_of(out, O.FROZENSET if a is O.SetObj and a.cls.all.has(O.FROZENSET) else O.SET)


## a (operátor)= b
func inplace(which: int, a: Variant, b: Variant) -> Variant:
	if a is O.Obj:
		if a.cls.user:
			var fn: Variant = hook(a, "__i%s__" % Op.DUNDERS[which])
			if fn != null:
				return defer(fn, [a, b], null, func(out: Variant) -> Variant:
					return binary(which, a, b, "=") if is_same(out, O.NOT_HANDLED) else out)
		if a is O.List:
			if which == 0:
				return a if extend(a, b) else FAIL
			if which == 2 and is_int(b):
				var out: Variant = _repeat_items(a.a, b)
				if out is Vector2i:
					return out
				a.a.assign(out)
				return a
		if a is O.SetObj and a.cls.all.has(O.SET) and set_like(b) and which in [1, 9, 10, 11]:
			var out: Variant = set_operation(which, a, keys_of(b))
			if out is Vector2i:
				return out
			a.m = out.m
			return a
		if a is O.Dict and which == 10:
			return a if update_dict(a, b) else FAIL
	return binary(which, a, b, "=")


## list.extend; false = výjimka.
func extend(list: O.List, more: Variant) -> bool:
	var items: Variant = collect(more)
	if items is Vector2i:
		return false
	list.a.append_array(items)
	if list.a.size() > MAX_ITEMS:
		fail_with("MemoryError", [])
		return false
	if not list.kept:
		for item: Variant in items:
			if item is O.Obj:
				hold(list, item)
				break
	return true


## dict.update: slovník, objekt s keys(), nebo dvojice.
func update_dict(dict: O.Dict, more: Variant) -> bool:
	if more is O.Dict and hook(more, "__getitem__") == null and hook(more, "keys") == null:
		if not roomy(more.m.size() * 2):
			return false
		dict.m.merge(more.m, true)
		for key: Variant in more.odd:
			if not dict.odd.has(key):
				dict.odd[key] = more.odd[key]
		if not dict.kept:
			hold(dict, more)
		return true
	if not type_of(more).find("keys") is Vector2i:
		var keys: Variant = collect(settle(enter(attribute(more, "keys"), [])))
		if keys is Vector2i:
			return false
		for key: Variant in keys:
			var value: Variant = item(more, key)
			if value is Vector2i or not dict_set(dict, key, value):
				return false
		return true
	var pairs: Variant = collect(more)
	if pairs is Vector2i:
		return false
	for i in pairs.size():
		if not type_of(pairs[i]).find("__iter__") is Vector2i or pairs[i] is String:
			var pair: Variant = collect(pairs[i])
			if pair is Vector2i:
				return false
			if pair.size() != 2:
				fail("ValueError", "dictionary update sequence element #%d has length %d; 2 is required" % [i, pair.size()])
				return false
			if not dict_set(dict, pair[0], pair[1]):
				return false
		else:
			fail("TypeError", "cannot convert dictionary update sequence element #%d to a sequence" % i)
			return false
	return true


## - + ~ podle pořadí v "-+~"
func unary(which: int, value: Variant) -> Variant:
	var fn: Variant = hook(value, ["__neg__", "__pos__", "__invert__"][which])
	if fn != null:
		return enter(fn, [value])
	var x: Variant = plain(value)
	if x is bool:
		x = int(x)
	if x is int or x is PackedInt32Array:
		if which == 1:
			return x
		if which == 0:
			return N.negate(x)
		return ~x if x is int else N.sub(self, N.negate(x), 1)
	if which < 2 and (x is float or x is Vector2):
		return -x if which == 0 else x
	return fail("TypeError", "bad operand type for unary %s: '%s'" % ["-+~"[which], type_name(value)])


# ---------------------------------------------------------------- porovnání

## a (porovnání) b; which je pořadí v Op.ORDER.
func compare(which: int, a: Variant, b: Variant) -> Variant:
	if a is O.Obj and a.cls.user or b is O.Obj and b.cls.user:
		var own: Variant = hook(a, Op.ORDER_DUNDERS[which])
		var other: Variant = hook(b, Op.ORDER_DUNDERS[Op.ORDER_SWAPPED[which]])
		if which == 5 and (own == null and hook(a, "__eq__") != null or other == null and hook(b, "__eq__") != null):
			if own == null and other == null:
				return after(compare(4, a, b), func(out: Variant) -> Variant:
					out = truth(out)
					return out if out is Vector2i else not out)
		if own != null or other != null:
			var first: bool = other != null and (own == null or b.cls != type_of(a) and b.cls.all.has(type_of(a)))
			return _ask_compare(which, a, b, other if first else own, own if first else other, first)
	return _compare_builtin(which, a, b)


func _ask_compare(which: int, a: Variant, b: Variant, first: Variant, second: Variant, swapped: bool) -> Variant:
	return defer(bind_member(first, b if swapped else a, type_of(b if swapped else a)), [a if swapped else b], null, func(out: Variant) -> Variant:
		if not is_same(out, O.NOT_HANDLED):
			return out
		if second != null:
			return _ask_compare(which, a, b, second, null, not swapped)
		return _compare_builtin(which, a, b))


func _compare_builtin(which: int, a: Variant, b: Variant) -> Variant:
	if which >= 4:
		var same: Variant = equal_builtin(a, b) if a is O.Obj or b is O.Obj else equal(a, b)
		return same if same is Vector2i else same == (which == 4)
	var out: Variant = order_builtin(which, a, b)
	if is_same(out, O.NOT_HANDLED):
		return fail("TypeError", "'%s' not supported between instances of '%s' and '%s'" % [Op.ORDER[which], type_name(a), type_name(b)], [a, b])
	return out


func ordered(which: int, a: Variant, b: Variant) -> Variant:
	var out: Variant = settle(compare(which, a, b))
	return out if out is bool or out is Vector2i else truth(out)


## item in container: bool, nebo FAIL.
func contains(container: Variant, wanted: Variant) -> Variant:
	if container is String:
		wanted = plain(wanted)
		if not wanted is String:
			return fail("TypeError", "'in <string>' requires string as left operand, not %s" % type_name(wanted))
		return wanted == "" or container.contains(wanted) if work(container.length() >> 5) else FAIL
	var fn: Variant = hook(container, "__contains__")
	if fn != null:
		var out: Variant = call_now(fn, [container, wanted])
		return truth(out) if not out is Vector2i else out
	if container is O.Dict or container is O.SetObj or container is O.View and container.what != "values":
		if container is O.View and container.what == "items":
			if not wanted is O.Tuple or wanted.a.size() != 2:
				return false
			var value: Variant = dict_get(container.of, wanted.a[0])
			return value if value is Vector2i and value == FAIL else (false if value is Vector2i else equal(value, wanted.a[1]))
		var key: Variant = key_of(wanted)
		return key if key is Vector2i else (container.of if container is O.View else container).m.has(key)
	if container is O.RangeObj and is_int(wanted):
		if not wanted is int and not wanted is bool or container.count == 0:
			return false
		var offset: int = int(wanted) - container.start
		return offset % container.step == 0 and offset / container.step >= 0 and offset / container.step < container.count
	if (container is O.List or container is O.Tuple) and hook(container, "__iter__") == null:
		var at: Variant = find_item(container.a, wanted)
		return at if at is Vector2i else at >= 0
	if container is O.Value:
		return contains(container.v, wanted)
	var iterator: Variant = settle(iterate(container))
	if iterator is Vector2i:
		if caught("TypeError"):
			return fail("TypeError", "argument of type '%s' is not iterable" % type_name(container))
		return iterator
	while true:
		var next: Variant = step(iterator)
		if next is Vector2i:
			return false if next == DONE else FAIL
		var same: Variant = is_same(next, wanted) or equal(next, wanted)
		if same is Vector2i or same:
			return same
		if not work(3):
			return FAIL
	return false


## Index prvku rovného hledanému od místa from, -1, nebo FAIL.
func find_item(items: Array, wanted: Variant, from := 0, to := -1) -> Variant:
	if to < 0:
		to = items.size()
	if wanted is String or wanted is int:
		for i in range(from, to):     # rychlá cesta pro stejný druh hodnoty
			var x: Variant = items[i]
			if typeof(x) == typeof(wanted):
				if x == wanted:
					return i if work(i - from) else FAIL
			elif x is float or x is bool or x is O.Obj:
				var same: Variant = equal(x, wanted)
				if same is Vector2i:
					return same
				if same:
					return i if work(i - from) else FAIL
		return -1 if work(to - from) else FAIL
	var i := from
	while i < to and i < items.size():
		var same: Variant = is_same(items[i], wanted) or equal(items[i], wanted)
		if same is Vector2i:
			return same
		if same:
			return i
		if not work(2):
			return FAIL
		i += 1
	return -1


# ---------------------------------------------------------------- indexování

## value[key]
func get_item(value: Variant, key: Variant) -> Variant:
	if value is O.Obj and value.cls.user:
		var fn: Variant = hook(value, "__getitem__")
		if fn != null:
			return enter(bind_member(fn, value, value.cls), [key])
	return item_builtin(value, key)


func item(value: Variant, key: Variant) -> Variant:
	return settle(get_item(value, key))


func item_builtin(value: Variant, key: Variant) -> Variant:
	if value is O.Dict:
		var found: Variant = dict_get(value, key)
		if not found is Vector2i or found == FAIL:
			return found
		var fn: Variant = hook(value, "__missing__")
		return fail_with("KeyError", [key], value) if fn == null else enter(fn, [value, key])
	if value is O.List or value is O.Tuple:
		var name := "list" if value is O.List else "tuple"
		if key is O.Slice:
			var out: Variant = _cut(value.a, key)
			return out if out is Vector2i else (new_list(out) if value is O.List else new_tuple(out))
		var at: Variant = small_index(key, name + " indices must be integers or slices, not %s" % type_name(key))
		if at is Vector2i:
			return at
		var size: int = value.a.size()
		if at < 0:
			at += size
		return value.a[at] if at >= 0 and at < size else fail("IndexError", name + " index out of range", [size, key])
	if value is O.Value:
		value = value.v
	if value is String:
		if key is O.Slice:
			var bounds: Variant = slice_bounds(key, value.length())
			if bounds is Vector2i or not roomy_text(bounds[3]):
				return FAIL
			if bounds[2] == 1:
				return value.substr(bounds[0], bounds[3])
			if bounds[2] == -1 and bounds[3] == value.length():
				return value.reverse()
			if not work(bounds[3]):
				return FAIL
			var out := PackedStringArray()
			for i in bounds[3]:
				out.append(value[bounds[0] + i * bounds[2]])
			return "".join(out)
		var at: Variant = small_index(key, "string indices must be integers, not '%s'" % type_name(key))
		if at is Vector2i:
			return at
		if at < 0:
			at += value.length()
		return value[at] if at >= 0 and at < value.length() else fail("IndexError", "string index out of range", [value.length(), key])
	if value is O.RangeObj:
		if key is O.Slice:
			var bounds: Variant = slice_bounds(key, value.count)
			return bounds if bounds is Vector2i else O.range_of(value.start + bounds[0] * value.step, value.step * bounds[2], bounds[3])
		var at: Variant = small_index(key, "range indices must be integers or slices, not %s" % type_name(key))
		if at is Vector2i:
			return at
		if at < 0:
			at += value.count
		return value.start + at * value.step if at >= 0 and at < value.count else fail("IndexError", "range object index out of range")
	if value is O.Type:
		return _generic(value, key)
	if value is O.Alias:
		var args: Array = key.a if key is O.Tuple else [key]
		return O.alias(value.origin, args)
	var getter: Variant = type_of(value).find("__getitem__")
	if getter is O.Native:
		return call_native(getter, [value, key], null)
	return fail("TypeError", "'%s' object is not subscriptable" % type_name(value), value)


## list[int], MojeTrida[T]
func _generic(type: O.Type, key: Variant) -> Variant:
	var fn: Variant = type.find("__class_getitem__")
	if not fn is Vector2i:
		return enter(class_member(fn, type), [key])
	if type in [O.LIST, O.DICT, O.TUPLE, O.SET, O.FROZENSET, O.TYPE] or type.library or type.module in ["collections", "typing", "collections.abc", "functools"] \
			or type.user and type.ns.has("__type_params__"):
		return O.alias(type, key.a if key is O.Tuple else [key])
	return fail("TypeError", "type '%s' is not subscriptable" % type.name)


## [začátek, konec, krok, počet] výřezu, nebo FAIL.
func slice_bounds(key: O.Slice, size: int) -> Variant:
	var text := "slice indices must be integers or None or have an __index__ method"
	var step_by: Variant = 1 if key.step == null else small_index(key.step, text)
	if step_by is Vector2i:
		return step_by
	if step_by == 0:
		return fail("ValueError", "slice step cannot be zero")
	var low := 0 if step_by > 0 else -1
	var high := size if step_by > 0 else size - 1
	var start_at: Variant = (low if step_by > 0 else high) if key.start == null else small_index(key.start, text)
	if start_at is Vector2i:
		return start_at
	if key.start != null:
		start_at = clampi(start_at + size if start_at < 0 else start_at, low, high)
	var stop_at: Variant = (high if step_by > 0 else low) if key.stop == null else small_index(key.stop, text)
	if stop_at is Vector2i:
		return stop_at
	if key.stop != null:
		stop_at = clampi(stop_at + size if stop_at < 0 else stop_at, low, high)
	var count := 0
	if step_by > 0 and start_at < stop_at:
		count = (stop_at - start_at - 1) / step_by + 1
	elif step_by < 0 and start_at > stop_at:
		count = (start_at - stop_at - 1) / absi(step_by) + 1
	return [start_at, stop_at, step_by, count]


func _cut(items: Array, key: O.Slice) -> Variant:
	var bounds: Variant = slice_bounds(key, items.size())
	if bounds is Vector2i or not roomy(bounds[3]):
		return FAIL
	if bounds[2] == 1:
		return items.slice(bounds[0], bounds[0] + bounds[3])
	var out: Array = []
	if not work(bounds[3]):
		return FAIL
	for i in bounds[3]:
		out.append(items[bounds[0] + i * bounds[2]])
	return out


## value[key] = content. Vrací null, FAIL nebo CALL.
func set_item(value: Variant, key: Variant, content: Variant) -> Variant:
	var fn: Variant = hook(value, "__setitem__")
	return set_item_builtin(value, key, content) if fn == null else enter(fn, [value, key, content])


func set_item_builtin(value: Variant, key: Variant, content: Variant) -> Variant:
	if value is O.Dict:
		return null if dict_set(value, key, content) else FAIL
	if value is O.List:
		if key is O.Slice:
			return _put_slice(value, key, content)
		var at: Variant = small_index(key, "list indices must be integers or slices, not %s" % type_name(key))
		if at is Vector2i:
			return at
		if at < 0:
			at += value.a.size()
		if at < 0 or at >= value.a.size():
			return fail("IndexError", "list assignment index out of range", [value.a.size(), key])
		value.a[at] = content
		if content is O.Obj and not value.kept:
			hold(value, content)
		return null
	var setter: Variant = type_of(value).find("__setitem__")
	if setter is O.Native:
		return call_native(setter, [value, key, content], null)
	return fail("TypeError", "'%s' object does not support item assignment" % type_name(value))


func _put_slice(list: O.List, key: O.Slice, content: Variant) -> Variant:
	var items: Variant = collect(content) if type_of(content).find("__iter__") is O.Obj or content is String else fail("TypeError", "can only assign an iterable")
	if items is Vector2i:
		return items
	var bounds: Variant = slice_bounds(key, list.a.size())
	if bounds is Vector2i or not work(list.a.size() >> 3):
		return FAIL
	if bounds[2] == 1:
		var rest: Array = list.a.slice(maxi(bounds[0], bounds[0] + bounds[3]))
		list.a.resize(bounds[0])
		list.a.append_array(items)
		list.a.append_array(rest)
	else:
		if items.size() != bounds[3]:
			return fail("ValueError", "attempt to assign sequence of size %d to extended slice of size %d" % [items.size(), bounds[3]])
		for i in bounds[3]:
			list.a[bounds[0] + i * bounds[2]] = items[i]
	for one: Variant in items:
		if one is O.Obj:
			hold(list, one)
			break
	return null


func delete_item(value: Variant, key: Variant) -> Variant:
	var fn: Variant = hook(value, "__delitem__")
	return delete_item_builtin(value, key) if fn == null else enter(fn, [value, key])


func delete_item_builtin(value: Variant, key: Variant) -> Variant:
	if value is O.Dict:
		var base: Variant = key_of(key)
		if base is Vector2i:
			return base
		if not value.m.has(base):
			return fail_with("KeyError", [key], value)
		dict_erase(value, base)
		return null
	if value is O.List:
		if key is O.Slice:
			var bounds: Variant = slice_bounds(key, value.a.size())
			if bounds is Vector2i or not work(value.a.size() >> 3):
				return FAIL
			var gone := {}
			for i in bounds[3]:
				gone[bounds[0] + i * bounds[2]] = true
			var rest: Array = []
			for i in value.a.size():
				if not gone.has(i):
					rest.append(value.a[i])
			value.a.assign(rest)
			return null
		var at: Variant = small_index(key, "list indices must be integers or slices, not %s" % type_name(key))
		if at is Vector2i:
			return at
		if at < 0:
			at += value.a.size()
		if at < 0 or at >= value.a.size():
			return fail("IndexError", "list assignment index out of range", [value.a.size(), key])
		value.a.remove_at(at)
		return null
	var remover: Variant = type_of(value).find("__delitem__")
	if remover is O.Native:
		return call_native(remover, [value, key], null)
	return fail("TypeError", "'%s' object doesn't support item deletion" % type_name(value))


# ---------------------------------------------------------------- isinstance

## isinstance(value, kind): bool, nebo FAIL.
func is_instance(value: Variant, kind: Variant) -> Variant:
	if kind is O.Type:
		if type_of(value).all.has(kind):
			return true
		var fn: Variant = hook(kind, "__instancecheck__")
		if fn == null:
			return _registered(type_of(value), kind)
		var out: Variant = call_now(fn, [kind, value])
		return out if out is Vector2i else truth(out)
	var asked: Variant = hook(kind, "__instancecheck__")
	if asked != null:
		var out: Variant = call_now(asked, [kind, value])
		return out if out is Vector2i else truth(out)
	return _any_kind(kind, func(one): return is_instance(value, one), "isinstance() arg 2 must be a type, a tuple of types, or a union")


func is_subclass(type: Variant, kind: Variant) -> Variant:
	if not type is O.Type:
		return fail("TypeError", "issubclass() arg 1 must be a class")
	if kind is O.Type:
		if type.all.has(kind):
			return true
		var fn: Variant = hook(kind, "__subclasscheck__")
		if fn == null:
			return _registered(type, kind)
		var out: Variant = call_now(fn, [kind, type])
		return out if out is Vector2i else truth(out)
	var asked: Variant = hook(kind, "__subclasscheck__")
	if asked != null:
		var out: Variant = call_now(asked, [kind, type])
		return out if out is Vector2i else truth(out)
	return _any_kind(kind, func(one): return is_subclass(type, one), "issubclass() arg 2 must be a class, a tuple of classes, or a union")


func _registered(type: O.Type, kind: O.Type) -> bool:
	return virtual_children.has(kind) and virtual_children[kind].any(func(one: O.Type) -> bool: return type.all.has(one))


func _any_kind(kind: Variant, test: Callable, message: String) -> Variant:
	if kind is O.Alias and kind.cls == O.ALIAS:
		return fail("TypeError", "isinstance() argument 2 cannot be a parameterized generic")
	if not (kind is O.Tuple or kind is O.Alias):
		return fail("TypeError", message)
	for one: Variant in (kind.a if kind is O.Tuple else kind.args):
		var out: Variant = test.call(one)
		if out is Vector2i or out:
			return out
	return false

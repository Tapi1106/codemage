extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: pole, Arrays a Collections.

const C = preload("res://scripts/systems/lang/typed_collections.gd")
const Lists = preload("res://scripts/systems/lang/typed_lib_lists.gd")
const Console = preload("res://scripts/systems/lang/typed_lib_console.gd")


# ---------------------------------------------------------------- pole C#

static func array_length(_rt, o, _a: Array) -> Variant:
	return o.a.size()


static func array_rank(_rt, o, _a: Array) -> Variant:
	return maxi(o.dims.size(), 1)


static func array_getLength(rt, o, a: Array) -> Variant:
	var dims: Array = o.dims if not o.dims.is_empty() else [o.a.size()]
	if a[0] < 0 or a[0] >= dims.size():
		rt.array_bounds(a[0], dims.size())
		return null
	return dims[a[0]]


static func array_getUpperBound(rt, o, a: Array) -> Variant:
	var n: Variant = array_getLength(rt, o, a)
	return n - 1 if n != null else null


static func array_getLowerBound(_rt, _o, _a: Array) -> Variant:
	return 0


static func array_clone(rt, o, _a: Array) -> Variant:
	var out: Arr = rt.new_array(o.t, Lists.copy_of(rt, o))
	out.dims = o.dims
	return out


static func array_copyTo(rt, o, a: Array) -> Variant:
	return Lists.col_copyTo(rt, o, a)


static func array_getValue(rt, o, a: Array) -> Variant:
	if a[0] < 0 or a[0] >= o.a.size():
		rt.array_bounds(a[0], o.a.size())
		return null
	return o.a[a[0]]


static func array_setValue(rt, o, a: Array) -> Variant:
	if a[1] < 0 or a[1] >= o.a.size():
		rt.array_bounds(a[1], o.a.size())
	else:
		o.a[a[1]] = a[0]
	return null


static func _given(rt, x: Variant) -> bool:
	return not Lists.missing(rt, x, "array")


static func array_sort(rt, _o, a: Array) -> Variant:
	if _given(rt, a[0]):
		Lists.sort(rt, a[0].a, a[1] if a.size() > 1 else null)
	return null


## Je část pole od from, dlouhá count, uvnitř?
static func _part(rt, x: Arr, from: int, count: int) -> bool:
	if from < 0 or count < 0:
		rt.fail("ArgumentOutOfRangeException", "Non-negative number required. (Parameter '%s')" % ("index" if from < 0 else "length"), "Začátek ani délka nesmí být záporné.", "The start and the length must not be negative.")
	elif from + count > x.a.size():
		rt.fail("ArgumentException", Lists.BAD_RANGE, "Část sahá za konec pole.", "The part reaches past the end of the array.")
	return not rt._failed


static func _sort_part(rt, x: Arr, from: int, count: int, by: Variant = null) -> void:
	var part: Array = x.a.slice(from, from + count)
	rt.spend(count >> 3)
	Lists.sort(rt, part, by)
	for i in part.size():
		x.a[from + i] = part[i]


static func array_sortRange(rt, _o, a: Array) -> Variant:
	if _given(rt, a[0]) and _part(rt, a[0], a[1], a[2]):
		_sort_part(rt, a[0], a[1], a[2])
	return null


static func array_sortKeys(rt, _o, a: Array) -> Variant:
	if not _given(rt, a[0]) or not _given(rt, a[1]):
		return null
	var pairs := []
	if not rt.spend(a[0].a.size() >> 1):
		return null
	for i in a[0].a.size():
		pairs.append([a[0].a[i], a[1].a[i] if i < a[1].a.size() else null])
	Lists.sort(rt, pairs, rt.native_fn(func(r, x): return r.compare(x[0][0], x[1][0])))
	for i in pairs.size():
		a[0].a[i] = pairs[i][0]
		if i < a[1].a.size():
			a[1].a[i] = pairs[i][1]
	return null


static func array_reverse(rt, _o, a: Array) -> Variant:
	if not _given(rt, a[0]) or not rt.spend(a[0].a.size() >> 4):
		return null
	if a.size() == 1:
		a[0].a.reverse()
	elif _part(rt, a[0], a[1], a[2]):
		var part: Array = a[0].a.slice(a[1], a[1] + a[2])
		part.reverse()
		for i in part.size():
			a[0].a[a[1] + i] = part[i]
	return null


static func array_indexOf(rt, _o, a: Array) -> Variant:
	return Lists.find(rt, a[0].a, a[1], a[2] if a.size() > 2 else 0) if _given(rt, a[0]) else null


static func array_lastIndexOf(rt, _o, a: Array) -> Variant:
	return Lists.find(rt, a[0].a, a[1], a[0].a.size() - 1, -1) if _given(rt, a[0]) else null


static func array_fill(rt, _o, a: Array) -> Variant:
	if not _given(rt, a[0]):
		return null
	if a.size() == 2:
		a[0].a.fill(a[1])
		rt.spend(a[0].a.size() >> 6)
	elif _part(rt, a[0], a[2], a[3]) and rt.spend(a[3] >> 2):
		for i in range(a[2], a[2] + a[3]):
			a[0].a[i] = a[1]
	return null


static func array_clear(rt, _o, a: Array) -> Variant:
	if _given(rt, a[0]):
		_clear(rt, a[0], 0, a[0].a.size())
	return null


static func array_clearRange(rt, _o, a: Array) -> Variant:
	if _given(rt, a[0]) and _part(rt, a[0], a[1], a[2]):
		_clear(rt, a[0], a[1], a[2])
	return null


static func _clear(rt, x: Arr, from: int, count: int) -> void:
	rt.spend(count >> 2)
	for i in range(from, from + count):
		x.a[i] = rt.default_of(x.t.args[0])


static func array_copy(rt, _o, a: Array) -> Variant:
	return array_copyRange(rt, null, [a[0], 0, a[1], 0, a[2]])


static func array_copyRange(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "sourceArray") or Lists.missing(rt, a[2], "destinationArray"):
		return null
	if a[1] < 0 or a[3] < 0 or a[4] < 0:
		rt.fail("ArgumentOutOfRangeException", "Non-negative number required. (Parameter '%s')" % ("length" if a[4] < 0 else ("sourceIndex" if a[1] < 0 else "destinationIndex")), "Začátek ani délka nesmí být záporné.", "The start and the length must not be negative.")
		return null
	if a[1] + a[4] > a[0].a.size():
		rt.fail("ArgumentException", "Source array was not long enough. Check the source index, length, and the array's lower bounds. (Parameter 'sourceArray')", "Zdrojové pole je krátké.", "The source array is too short.")
		return null
	if a[3] + a[4] > a[2].a.size():
		rt.fail("ArgumentException", "Destination array was not long enough. Check the destination index, length, and the array's lower bounds. (Parameter 'destinationArray')", "Cílové pole je krátké.", "The target array is too short.")
		return null
	_copy(rt, a[0], a[1], a[2], a[3], a[4])
	return null


static func _copy(rt, from: Arr, start: int, to: Arr, at: int, count: int) -> void:
	rt.spend(count >> 2)
	var part: Array = from.a.slice(start, start + count)
	for i in part.size():
		to.a[at + i] = part[i]


static func array_resize(rt, _o, a: Array) -> Variant:
	if a[1] < 0:
		rt.fail("ArgumentOutOfRangeException", "Non-negative number required. (Parameter 'newSize')", "Délka nesmí být záporná.", "The length must not be negative.")
		return null
	var old: Arr = a[0][0]
	var type: Type = old.t if old != null else rt.L.array(rt.L.object_t)
	a[0][0] = _resized(rt, old.a if old != null else [], type, 0, a[1])
	return null


## Nové pole s částí původního, zbytek má výchozí hodnotu.
static func _resized(rt, data: Array, type: Type, from: int, count: int) -> Variant:
	var out: Arr = rt.make_array(type, [count], 1)
	if out != null:
		for i in mini(count, data.size() - from):
			out.a[i] = data[from + i]
		rt.spend(count >> 3)
	return out


static func array_empty(rt, _o, _a: Array) -> Variant:
	return rt.new_array(rt._want if rt._want.kind == ARRAY else rt.L.array(rt._want), [])


static func array_exists(rt, _o, a: Array) -> Variant:
	return Lists.index_where(rt, a[0].a, a[1]) >= 0 if _given(rt, a[0]) else null


static func array_find(rt, _o, a: Array) -> Variant:
	return Lists.list_find(rt, a[0], [a[1]]) if _given(rt, a[0]) else null


static func array_findLast(rt, _o, a: Array) -> Variant:
	return Lists.list_findLast(rt, a[0], [a[1]]) if _given(rt, a[0]) else null


static func array_findAll(rt, _o, a: Array) -> Variant:
	return rt.new_array(a[0].t, Lists.filtered(rt, a[0].a, a[1])) if _given(rt, a[0]) else null


static func array_findIndex(rt, _o, a: Array) -> Variant:
	return Lists.index_where(rt, a[0].a, a[1]) if _given(rt, a[0]) else null


static func array_findLastIndex(rt, _o, a: Array) -> Variant:
	return Lists.index_where(rt, a[0].a, a[1], -1) if _given(rt, a[0]) else null


static func array_forEach(rt, _o, a: Array) -> Variant:
	if _given(rt, a[0]):
		Lists.each(rt, a[0], a[1])
	return null


static func array_trueForAll(rt, _o, a: Array) -> Variant:
	return Lists.every(rt, a[0].a, a[1]) if _given(rt, a[0]) else null


static func array_convertAll(rt, _o, a: Array) -> Variant:
	if not _given(rt, a[0]):
		return null
	var type: Type = rt._want
	return rt.new_array(type, Lists.converted(rt, a[0].a, a[1]))


static func array_binarySearch(rt, _o, a: Array) -> Variant:
	return Lists.search(rt, a[0].a, a[1]) if _given(rt, a[0]) else null


# ---------------------------------------------------------------- Arrays Javy

static func arrays_toString(rt, _o, a: Array) -> Variant:
	return "[" + rt._joined_items(a[0], a[0].a, false) + "]" if a[0] != null else "null"


static func arrays_deepToString(rt, _o, a: Array) -> Variant:
	return _deep_text(rt, a[0], 0)


static func _deep_text(rt, v: Variant, depth: int) -> String:
	if not v is Arr or depth > 50:
		return rt.text(v)
	var parts := PackedStringArray()
	var size := 0
	for x in v.a:
		parts.append(_deep_text(rt, x, depth + 1))
		size += parts[-1].length()
		if not rt.spend():
			break
		if size > rt.MAX_TEXT:
			rt.too_long()
			break
	return "[" + ", ".join(parts) + "]"


static func arrays_sort(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]):
		return null
	rt.sort_items(a[0].a, a[1] if a.size() > 1 else null)
	return null


static func _between(rt, x: Arr, from: int, to: int) -> bool:
	if from > to:
		rt.fail("IllegalArgumentException", "fromIndex(%d) > toIndex(%d)" % [from, to], "Začátek je za koncem.", "The start is after the end.")
	elif from < 0 or to > x.a.size():
		rt.fail("ArrayIndexOutOfBoundsException", "Array index out of range: %d" % (from if from < 0 else to), "Část sahá mimo pole.", "The part reaches outside the array.")
	return not rt._failed


static func array_sortBetween(rt, _o, a: Array) -> Variant:
	if not Lists.missing(rt, a[0]) and _between(rt, a[0], a[1], a[2]):
		_sort_part(rt, a[0], a[1], a[2] - a[1])
	return null


static func arrays_fill(rt, _o, a: Array) -> Variant:
	if not Lists.missing(rt, a[0]):
		a[0].a.fill(a[1])
		rt.spend(a[0].a.size() >> 6)
	return null


static func arrays_fillBetween(rt, _o, a: Array) -> Variant:
	if not Lists.missing(rt, a[0]) and _between(rt, a[0], a[1], a[2]) and rt.spend((a[2] - a[1]) >> 2):
		for i in range(a[1], a[2]):
			a[0].a[i] = a[3]
	return null


static func arrays_copyOf(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]):
		return null
	if a[1] < 0:
		rt.bad_size(a[1])
		return null
	return _resized(rt, a[0].a, a[0].t, 0, a[1])


static func arrays_copyOfRange(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]):
		return null
	if a[1] > a[2]:
		rt.fail("IllegalArgumentException", "%d > %d" % [a[1], a[2]], "Začátek je za koncem.", "The start is after the end.")
		return null
	if a[1] < 0 or a[1] > a[0].a.size():
		rt.fail("ArrayIndexOutOfBoundsException", "Array index out of range: %d" % a[1], "Začátek je mimo pole.", "The start is outside the array.")
		return null
	return _resized(rt, a[0].a, a[0].t, a[1], a[2] - a[1])


static func arrays_equals(rt, _o, a: Array) -> Variant:
	if a[0] == null or a[1] == null:
		return a[0] == null and a[1] == null
	return rt.same_items(a[0].a, a[1].a)


static func arrays_deepEquals(rt, _o, a: Array) -> Variant:
	return _deep_equal(rt, a[0], a[1], 0)


static func _deep_equal(rt, x: Variant, y: Variant, depth: int) -> bool:
	if not x is Arr or not y is Arr or depth > 50:
		return rt.equal(x, y)
	if x.a.size() != y.a.size():
		return false
	for i in x.a.size():
		if not _deep_equal(rt, x.a[i], y.a[i], depth + 1) or not rt.spend():
			return false
	return true


static func arrays_hashCode(rt, _o, a: Array) -> Variant:
	return rt.list_hash(a[0].a) if a[0] != null else 0


## Seznam nad polem: změna jednoho je vidět v druhém.
static func arrays_asList(rt, _o, a: Array) -> Variant:
	var data: Array = a[0].a if a.size() == 1 and a[0] is Arr else a
	return rt.new_list(null, data, 1)


static func arrays_binarySearch(rt, _o, a: Array) -> Variant:
	return Lists.search(rt, a[0].a, a[1], a[2] if a.size() > 2 else null) if not Lists.missing(rt, a[0]) else null


static func arrays_setAll(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]):
		return null
	for i in a[0].a.size():
		var v: Variant = rt.call_fn(a[1], [i])
		if rt._failed:
			break
		a[0].a[i] = v
	return null


# ---------------------------------------------------------------- Collections

static func _items(rt, a: Array) -> Array:
	return a[0].a if not Lists.missing(rt, a[0]) and Lists.may_change(rt, a[0], false) else []


static func colls_reverse(rt, _o, a: Array) -> Variant:
	var data := _items(rt, a)
	rt.spend(data.size() >> 5)
	data.reverse()
	_done(a[0])
	return null


static func _done(o: Variant) -> void:
	if o is C.Part:
		o.sync()


static func colls_shuffle(rt, _o, a: Array) -> Variant:
	var data := _items(rt, a)
	var random: Variant = a[1] if a.size() > 1 else Console.random_shared(rt, null, [])
	for i in range(data.size(), 1, -1):
		var at: Variant = Console.random_next(rt, random, [i])
		if rt._failed or not rt.spend():
			return null
		var x: Variant = data[i - 1]
		data[i - 1] = data[at]
		data[at] = x
	_done(a[0])
	return null


static func colls_swap(rt, _o, a: Array) -> Variant:
	var data := _items(rt, a)
	if rt._failed or not Lists._bounds(rt, a[0], a[1]) or not Lists._bounds(rt, a[0], a[2]):
		return null
	var x: Variant = data[a[1]]
	data[a[1]] = data[a[2]]
	data[a[2]] = x
	_done(a[0])
	return null


static func _best(rt, a: Array, side: int) -> Variant:
	var data: Array = rt.all(a[0]) if not Lists.missing(rt, a[0]) else []
	if rt._failed:
		return null
	if data.is_empty():
		return Lists.no_items(rt, null)
	var out: Variant = data[0]
	for i in range(1, data.size()):
		if rt.compare_by(a[1] if a.size() > 1 else null, data[i], out) * side > 0:
			out = data[i]
		if not rt.spend():
			return null
	return out


static func colls_max(rt, _o, a: Array) -> Variant:
	return _best(rt, a, 1)


static func colls_min(rt, _o, a: Array) -> Variant:
	return _best(rt, a, -1)


static func colls_unmodifiableList(rt, _o, a: Array) -> Variant:
	return rt.new_list(null, a[0].a, 3) if not Lists.missing(rt, a[0]) else null


static func colls_unmodifiableCollection(rt, _o, a: Array) -> Variant:
	if a[0] is Lst:
		return colls_unmodifiableList(rt, null, a)
	return colls_unmodifiableSet(rt, null, a) if a[0] is C.Bag else rt.new_list(null, Lists.copy_of(rt, a[0]), 3)


static func colls_unmodifiableSet(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]):
		return null
	var out := C.Bag.new()
	out.t = rt._want
	out.m = a[0].m
	out.ro = true
	return out


static func colls_unmodifiableMap(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]):
		return null
	var out := C.MapOf.new()
	out.t = rt._want
	out.m = a[0].m
	out.ro = true
	return out


static func colls_emptyList(rt, _o, _a: Array) -> Variant:
	return rt.new_list(null, [], 3)


static func colls_emptySet(rt, _o, _a: Array) -> Variant:
	var out: C.Bag = rt.new_set(null)
	out.ro = true
	return out


static func colls_emptyMap(rt, _o, _a: Array) -> Variant:
	var out: C.MapOf = rt.new_map(null)
	out.ro = true
	return out


static func colls_singletonList(rt, _o, a: Array) -> Variant:
	return rt.new_list(null, [a[0]], 3)


static func colls_singleton(rt, _o, a: Array) -> Variant:
	var out: C.Bag = rt.new_set(null, [a[0]])
	out.ro = true
	return out


static func colls_frequency(rt, _o, a: Array) -> Variant:
	var out := 0
	for x in rt.all(a[0]):
		out += int(rt.equal(x, a[1]))
		if not rt.spend():
			break
	return out


static func colls_nCopies(rt, _o, a: Array) -> Variant:
	if a[0] < 0:
		rt.fail("IllegalArgumentException", "List length = %d" % a[0], "Počet nesmí být záporný.", "The count must not be negative.")
		return null
	if not rt.reserve(mini(a[0], rt.MAX_ROOM + 1)):
		return null
	var data := []
	data.resize(a[0])
	data.fill(a[1])
	return rt.new_list(null, data, 3)


static func colls_reverseOf(rt, _o, a: Array) -> Variant:
	return rt.native_fn(func(r, x): return r.compare_by(a[0], x[1], x[0]))


static func colls_addAll(rt, _o, a: Array) -> Variant:
	var out := false
	for x in a[1].a:
		out = Lists.append(rt, a[0], x) or out
		if not rt.spend():
			break
	return out


static func colls_binarySearch(rt, _o, a: Array) -> Variant:
	return Lists.search(rt, a[0].a, a[1], a[2] if a.size() > 2 else null) if not Lists.missing(rt, a[0]) else null


static func colls_disjoint(rt, _o, a: Array) -> Variant:
	for x in rt.all(a[0]):
		if Lists.col_contains(rt, a[1], [x]) or not rt.spend():
			return false
	return true


static func colls_fill(rt, _o, a: Array) -> Variant:
	_items(rt, a).fill(a[1])
	_done(a[0])
	return null


static func colls_rotate(rt, _o, a: Array) -> Variant:
	var data := _items(rt, a)
	if not data.is_empty():
		var by := posmod(a[1], data.size())
		data.assign(data.slice(data.size() - by) + data.slice(0, data.size() - by))
		rt.spend(data.size() >> 4)
	_done(a[0])
	return null

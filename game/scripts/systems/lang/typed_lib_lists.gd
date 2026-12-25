extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: seznamy a společné metody kolekcí. Fronty a spojové seznamy jsou v typed_lib_queues.gd.

const C = preload("res://scripts/systems/lang/typed_collections.gd")
const NOT_IN := "Index was out of range. Must be non-negative and less than the size of the collection. (Parameter 'index')"
const BAD_RANGE := "Offset and length were out of bounds for the array or count is greater than the number of elements from index to the end of the source collection."


# ---------------------------------------------------------------- pomocné

## Text k indexu mimo seznam.
static func outside(rt, name: String, message: String, at: int, size: int) -> Variant:
	rt.fail(name, message, "Index %d je mimo kolekci o %d prvcích." % [at, size], "The index %d is outside a collection of %d items." % [at, size],
		"Platné indexy jsou 0 až %d." % (size - 1) if size > 0 else "Kolekce je prázdná.", "Valid indexes are 0 to %d." % (size - 1) if size > 0 else "The collection is empty.")
	return null


static func no_items(rt, message: Variant) -> Variant:
	if rt.java:
		rt.no_element(message)
	else:
		rt.fail("InvalidOperationException", message, "Kolekce je prázdná.", "The collection is empty.", "Nejdřív ověř, že v ní něco je (Count, Any()).", "Check that it has items first (Count, Any()).")
	return null


## Smí se do kolekce zapisovat? size = mění se i počet prvků.
static func may_change(rt, o: Variant, size := true) -> bool:
	if o is Arr:
		if size:
			rt.fail("NotSupportedException", "Collection was of a fixed size.", "Pole má pevnou délku.", "An array has a fixed length.", "Použij List.", "Use a List.")
		return not size
	if o is C.View or o is C.Bag or o is C.MapOf:
		if o.ro:
			rt.read_only_error()
		return not o.ro
	if o is Lst and (o.ro > 1 or o.ro == 1 and size):
		rt.read_only_error()
		return false
	return true


## Seznam se změnil: průchody, které na něm stojí, to musí poznat.
static func changed(o: Variant) -> void:
	if o is Lst:
		o.version += 1
		if o is C.Part:
			o.sync()


static func missing(rt, source: Variant, name := "collection") -> bool:
	if source != null:
		return false
	if rt.java:
		rt.null_error()
	else:
		rt.fail("ArgumentNullException", "Value cannot be null. (Parameter '%s')" % name, "Kolekce je null.", "The collection is null.")
	return true


## Prvky v novém poli, které už smí patřit jiné kolekci.
static func copy_of(rt, source: Variant) -> Array:
	if missing(rt, source):
		return []
	var data: Array = rt.all(source)
	if rt._failed or not rt.reserve(data.size()):
		return []
	return data.duplicate() if source is Arr or source is Lst or source is C.Bag or source is C.MapOf or source is C.View else data


## Místo prvku od from dál (dozadu při step -1), nebo -1.
static func find(rt, a: Array, x: Variant, from := 0, step := 1) -> int:
	var plain: bool = not x is Object and x != null and not x is float and not x is Dictionary and not (rt.java and x is String)
	if plain and (a.is_empty() or typeof(a[0]) == typeof(x) and typeof(a[-1]) == typeof(x)):
		rt.spend(a.size() >> 6)
		return a.find(x, from) if step > 0 else a.rfind(x, from)
	var i := from
	while i >= 0 and i < a.size():
		if rt.equal(a[i], x):
			return i
		if not rt.spend():
			return -1
		i += step
	return -1


## Projde prvky seznamu a volá na ně funkci. false = konec kvůli chybě nebo změně seznamu.
static func each(rt, o: Variant, f: Variant) -> bool:
	if f == null:
		return not missing(rt, f, "action")
	if o is Lst and not o is C.Pile:
		var version: int = o.version
		var i := 0
		while i < o.a.size():
			rt.call_fn(f, [o.a[i]])
			if rt._failed:
				return false
			if o.version != version:
				rt.changed_inside()
				return false
			i += 1
		return true
	var it = rt.iterate(o)
	while it != null and it.move(rt):
		rt.call_fn(f, [it.cur])
	return not rt._failed


## Seřadí a výjimku z porovnávání zabalí jako .NET.
static func sort(rt, a: Array, by: Variant, stable := false) -> void:
	rt.sort_items(a, by, stable)
	if not rt._failed or rt.java or rt._thrown == null:
		return
	var saved: Array = rt.take_error()
	rt.fail("InvalidOperationException", "Failed to compare two elements in the array.", "Prvky nejde porovnat, a tak ani seřadit.", "The items cannot be compared, so they cannot be sorted.",
		"Dej třídě rozhraní IComparable, nebo Sort předej porovnání (a, b) => ….", "Give the class IComparable or pass a comparison (a, b) => … to Sort.")
	rt._thrown.ext.cause = saved[0]


# ---------------------------------------------------------------- společné metody kolekcí

static func col_count(rt, o, _a: Array) -> Variant:
	return rt.size_of(o)


static func col_isReadOnly(_rt, o, _a: Array) -> Variant:
	return o is Arr or not o is C.Links and not o is C.Pile and (o.ro is bool and o.ro or o.ro is int and o.ro > 0)


## Přidá prvek do jakékoli kolekce. false = množina ho už měla.
static func append(rt, o: Variant, x: Variant) -> bool:
	if not may_change(rt, o):
		return false
	if o is C.Bag:
		if o.keys:
			rt.read_only_error()
			return false
		return o.m.put(rt, x, null) == null and not rt._failed
	if o is C.Heap:
		return Queues.push_up(rt, o, x)
	if o is C.Links:
		Queues.links_addLast(rt, o, [x])
		return true
	if o is C.MapOf:
		o.m.put(rt, x.key, x.value)
		return true
	if not o is Lst:
		rt.read_only_error()
		return false
	if x == null and rt.java and o.t != null and o.t.info.name == "ArrayDeque":
		rt.null_error()
		return false
	if rt.reserve(1):
		o.a.append(x)
		changed(o)
	return true


static func col_add(rt, o, a: Array) -> Variant:
	append(rt, o, a[0])
	return null


static func col_contains(rt, o, a: Array) -> Variant:
	if o is C.Bag:
		return o.m.find(rt, a[0]) != null
	if o is C.MapOf:
		var e = o.m.find(rt, a[0].key)
		return e != null and rt.equal(e.value, a[0].value)
	return find(rt, rt.all(o), a[0]) >= 0


## Smaže první prvek, který se rovná x.
static func take_out(rt, o: Variant, x: Variant) -> bool:
	if not may_change(rt, o):
		return false
	if o is C.Bag:
		return o.m.erase(rt, x) != null
	if o is C.MapOf:
		return o.m.erase(rt, x.key) != null
	if o is C.Links:
		return Queues.links_remove(rt, o, [x])
	if o is C.View:
		for e: C.Entry in o.m.list(rt):
			if not rt.spend():
				return false
			if o.entries and rt.equal(e, x) or not o.entries and rt.equal(e.value, x):
				o.m.erase(rt, e.key)
				return true
		return false
	var at := find(rt, o.a, x)
	if at < 0:
		return false
	if o is C.Heap:
		Queues.remove_at(rt, o, at)
	else:
		o.a.remove_at(at)
		changed(o)
	return true


static func col_remove(rt, o, a: Array) -> Variant:
	return take_out(rt, o, a[0])


static func empty_out(rt, o: Variant) -> void:
	if not may_change(rt, o):
		return
	if o is C.Links:
		Queues.links_clear(rt, o, [])
	elif o is Lst:
		o.a.clear()
		if o is C.Heap:
			o.ranks.clear()
		changed(o)
	else:
		o.m.clear()


static func col_clear(rt, o, _a: Array) -> Variant:
	empty_out(rt, o)
	return null


static func col_copyTo(rt, o, a: Array) -> Variant:
	if missing(rt, a[0], "array"):
		return null
	var at: int = a[1] if a.size() > 1 else 0
	var data: Array = rt.all(o)
	if at < 0 or at + data.size() > a[0].a.size():
		rt.fail("ArgumentException", "Destination array was not long enough. Check the destination index, length, and the array's lower bounds. (Parameter 'destinationArray')", "Cílové pole je krátké.", "The target array is too short.")
		return null
	for i in data.size():
		a[0].a[at + i] = data[i]
	return null


static func col_toArray(rt, o, _a: Array) -> Variant:
	return rt.new_array(rt._want, copy_of(rt, o))


# ---------------------------------------------------------------- společné metody kolekcí Javy

static func jcol_iterator(rt, o, _a: Array) -> Variant:
	return rt.iterate(o)


static func jcol_forEach(rt, o, a: Array) -> Variant:
	each(rt, o, a[0])
	return null


static func jcol_isEmpty(rt, o, _a: Array) -> Variant:
	return rt.size_of(o) == 0


static func jcol_contains(rt, o, a: Array) -> Variant:
	if a[0] == null and o is Lst and o.ro == 2:
		rt.null_error()
		return null
	return col_contains(rt, o, a)


static func jcol_add(rt, o, a: Array) -> Variant:
	return append(rt, o, a[0])


static func jcol_remove(rt, o, a: Array) -> Variant:
	return take_out(rt, o, a[0])


static func jcol_addAll(rt, o, a: Array) -> Variant:
	if not may_change(rt, o):
		return null
	var out := false
	for x in copy_of(rt, a[0]):
		if not rt.spend():
			return null
		out = append(rt, o, x) or out
	return out


## Nechá v kolekci jen prvky, pro které keep(x) vrátí true.
static func keep_only(rt, o: Variant, keep: Callable) -> bool:
	if not may_change(rt, o):
		return false
	var before: Array = rt.all(o)
	var gone := []
	var left := []
	for x in before:
		if keep.call(x):
			left.append(x)
		else:
			gone.append(x)
		if rt._failed or not rt.spend():
			return false
	if gone.is_empty():
		return false
	if o is C.Heap:
		o.a.clear()
		o.a.append_array(left)
		Queues.heapify(rt, o)
	elif o is Lst:
		o.a.assign(left)
		changed(o)
	elif o is C.View:
		var hit: Array = o.m.list(rt).filter(func(e): return (e if o.entries else e.value) in gone)
		for e: C.Entry in hit:
			o.m.erase(rt, e.key)
	else:
		for x in gone:
			o.m.erase(rt, x)
	return true


static func jcol_removeAll(rt, o, a: Array) -> Variant:
	if missing(rt, a[0]):
		return null
	return keep_only(rt, o, func(x): return not col_contains(rt, a[0], [x]))


static func jcol_retainAll(rt, o, a: Array) -> Variant:
	if missing(rt, a[0]):
		return null
	return keep_only(rt, o, func(x): return col_contains(rt, a[0], [x]))


static func jcol_removeIf(rt, o, a: Array) -> Variant:
	return keep_only(rt, o, func(x): return rt.call_fn(a[0], [x]) != true)


static func jcol_containsAll(rt, o, a: Array) -> Variant:
	for x in rt.all(a[0]):
		if not col_contains(rt, o, [x]) or not rt.spend():
			return false
	return true


static func jcol_clear(rt, o, _a: Array) -> Variant:
	empty_out(rt, o)
	return null


static func jcol_toArray(rt, o, a: Array) -> Variant:
	return rt.new_array(rt.L.array(rt.L.object_t) if a.is_empty() else a[0].t, copy_of(rt, o))


static func jcol_toArrayBy(rt, o, a: Array) -> Variant:
	var made: Variant = rt.call_fn(a[0], [0])
	return rt.new_array(made.t, copy_of(rt, o)) if made != null else null


# ---------------------------------------------------------------- List C#

static func list_new(rt, _o, a: Array) -> Variant:
	if a.is_empty():
		return rt.new_list(null, [])
	if a[0] is int:
		if a[0] < 0:
			rt.fail("ArgumentOutOfRangeException", "Non-negative number required. (Parameter 'capacity')", "Kapacita nemůže být záporná.", "The capacity cannot be negative.")
			return null
		var out: Lst = rt.new_list(null, [])
		out.cap = a[0]
		return out
	return rt.new_list(null, copy_of(rt, a[0]))


## Pohled, přes který měnit nejde. Sdílí pole původního seznamu.
static func list_newView(rt, _o, a: Array) -> Variant:
	return rt.new_list(null, a[0].a, 3) if not missing(rt, a[0], "list") else null


static func list_asReadOnly(rt, o, _a: Array) -> Variant:
	return rt.new_list(null, o.a, 3)


static func list_asReadOnlyOf(rt, _o, a: Array) -> Variant:
	return list_newView(rt, null, a)


static func list_capacity(_rt, o, _a: Array) -> Variant:
	return maxi(o.cap, o.a.size())


static func list_set_capacity(rt, o, a: Array) -> Variant:
	if a[0] < o.a.size():
		rt.fail("ArgumentOutOfRangeException", "capacity was less than the current size. (Parameter 'value')", "Kapacita je menší než počet prvků.", "The capacity is smaller than the number of items.")
	else:
		o.cap = a[0]
	return null


static func list_ensureCapacity(_rt, o, a: Array) -> Variant:
	if o is Lst:
		if a[0] > o.cap:
			_grow(o, a[0])
		return o.cap
	return a[0]


static func _grow(o: Lst, size: int) -> void:
	o.cap = maxi(maxi(4, 2 * o.cap), size)


static func list_item(rt, o, a: Array) -> Variant:
	var i: int = a[0]
	if i < 0 or i >= o.a.size():
		if o is Arr:
			rt.array_bounds(i, o.a.size())
			return null
		return outside(rt, "ArgumentOutOfRangeException", NOT_IN, i, o.a.size())
	return o.a[i]


static func list_set_item(rt, o, a: Array) -> Variant:
	var i: int = a[0]
	if not may_change(rt, o, false):
		return null
	if i < 0 or i >= o.a.size():
		return list_item(rt, o, a)
	o.a[i] = a[1]
	if o is Lst:
		o.version += 1
	return null


static func list_add(rt, o, a: Array) -> Variant:
	if o.ro > 0 or not rt.reserve(1):
		may_change(rt, o)
		return null
	if o.a.size() >= o.cap:
		o.cap = maxi(4, 2 * maxi(o.cap, o.a.size()))
	o.a.append(a[0])
	o.version += 1
	return null


static func list_addRange(rt, o, a: Array) -> Variant:
	var data := copy_of(rt, a[0])
	if not rt._failed and not data.is_empty():
		if o.a.size() + data.size() > o.cap:
			_grow(o, o.a.size() + data.size())
		o.a.append_array(data)
		o.version += 1
	return null


static func list_insert(rt, o, a: Array) -> Variant:
	if not may_change(rt, o):
		return null
	if a[0] < 0 or a[0] > o.a.size():
		return outside(rt, "ArgumentOutOfRangeException", "Index must be within the bounds of the List. (Parameter 'index')", a[0], o.a.size())
	if rt.reserve(1) and rt.spend(o.a.size() >> 9):
		o.a.insert(a[0], a[1])
		o.version += 1
	return null


static func list_insertRange(rt, o, a: Array) -> Variant:
	if a[0] < 0 or a[0] > o.a.size():
		return outside(rt, "ArgumentOutOfRangeException", "Index was out of range. Must be non-negative and less than or equal to the size of the collection. (Parameter 'index')", a[0], o.a.size())
	var data := copy_of(rt, a[1])
	if not rt._failed and rt.spend(o.a.size() >> 6):
		o.a.assign(o.a.slice(0, a[0]) + data + o.a.slice(a[0]))
		o.version += 1
	return null


static func list_remove(rt, o, a: Array) -> Variant:
	return take_out(rt, o, a[0])


static func list_removeAt(rt, o, a: Array) -> Variant:
	if not may_change(rt, o):
		return null
	if a[0] < 0 or a[0] >= o.a.size():
		return outside(rt, "ArgumentOutOfRangeException", NOT_IN, a[0], o.a.size())
	rt.spend(o.a.size() >> 9)
	o.a.remove_at(a[0])
	o.version += 1
	return null


## Je část from, count uvnitř seznamu?
static func _range(rt, o: Variant, from: int, count: int) -> bool:
	if from < 0 or count < 0:
		outside(rt, "ArgumentOutOfRangeException", "Non-negative number required. (Parameter '%s')" % ("index" if from < 0 else "count"), from if from < 0 else count, o.a.size())
	elif from + count > o.a.size():
		rt.fail("ArgumentException", BAD_RANGE, "Část sahá za konec seznamu.", "The part reaches past the end of the list.")
	return not rt._failed


static func list_removeRange(rt, o, a: Array) -> Variant:
	if _range(rt, o, a[0], a[1]) and a[1] > 0 and rt.spend(o.a.size() >> 6):
		o.a.assign(o.a.slice(0, a[0]) + o.a.slice(a[0] + a[1]))
		o.version += 1
	return null


static func list_getRange(rt, o, a: Array) -> Variant:
	if not _range(rt, o, a[0], a[1]) or not rt.reserve(a[1]):
		return null
	return rt.new_list(null, o.a.slice(a[0], a[0] + a[1]))


static func list_removeAll(rt, o, a: Array) -> Variant:
	var before: int = o.a.size()
	keep_only(rt, o, func(x): return rt.call_fn(a[0], [x]) != true)
	return before - o.a.size()


static func list_indexOf(rt, o, a: Array) -> Variant:
	return find(rt, o.a, a[0], a[1] if a.size() > 1 else 0)


static func list_lastIndexOf(rt, o, a: Array) -> Variant:
	return find(rt, o.a, a[0], o.a.size() - 1, -1)


static func list_sort(rt, o, a: Array) -> Variant:
	sort(rt, o.a, a[0] if not a.is_empty() else null)
	o.version += 1
	return null


static func list_reverse(rt, o, a: Array) -> Variant:
	rt.spend(o.a.size() >> 5)
	if a.is_empty():
		o.a.reverse()
	elif _range(rt, o, a[0], a[1]):
		var part: Array = o.a.slice(a[0], a[0] + a[1])
		part.reverse()
		o.a.assign(o.a.slice(0, a[0]) + part + o.a.slice(a[0] + a[1]))
	o.version += 1
	return null


## Dvojkové hledání v seřazených prvcích; nenalezený vrátí -(kam patří) - 1.
static func search(rt, a: Array, x: Variant, by: Variant = null) -> int:
	var low := 0
	var high := a.size() - 1
	while low <= high and rt.spend():
		var middle := (low + high) >> 1
		var c: int = rt.compare_by(by, a[middle], x)
		if c == 0:
			return middle
		if c < 0:
			low = middle + 1
		else:
			high = middle - 1
	return -low - 1


static func list_binarySearch(rt, o, a: Array) -> Variant:
	return search(rt, o.a, a[0])


## Místo prvního prvku, který splní podmínku.
static func index_where(rt, a: Array, f: Variant, step := 1) -> int:
	var i := 0 if step > 0 else a.size() - 1
	while i >= 0 and i < a.size():
		if rt.call_fn(f, [a[i]]) == true:
			return i
		if rt._failed or not rt.spend():
			return -1
		i += step
	return -1


static func default_item(rt, o: Variant) -> Variant:
	return rt.default_of(o.t.args[0])


static func list_find(rt, o, a: Array) -> Variant:
	var at := index_where(rt, o.a, a[0])
	return o.a[at] if at >= 0 else default_item(rt, o)


static func list_findLast(rt, o, a: Array) -> Variant:
	var at := index_where(rt, o.a, a[0], -1)
	return o.a[at] if at >= 0 else default_item(rt, o)


static func filtered(rt, a: Array, f: Variant) -> Array:
	var out := []
	for x in a:
		if rt.call_fn(f, [x]) == true:
			out.append(x)
		if rt._failed or not rt.spend():
			break
	rt.reserve(out.size())
	return out


static func list_findAll(rt, o, a: Array) -> Variant:
	return rt.new_list(o.t, filtered(rt, o.a, a[0]))


static func list_findIndex(rt, o, a: Array) -> Variant:
	return index_where(rt, o.a, a[0])


static func list_findLastIndex(rt, o, a: Array) -> Variant:
	return index_where(rt, o.a, a[0], -1)


static func list_exists(rt, o, a: Array) -> Variant:
	return index_where(rt, o.a, a[0]) >= 0


static func every(rt, a: Array, f: Variant) -> bool:
	for x in a:
		if rt.call_fn(f, [x]) != true or not rt.spend():
			return false
	return true


static func list_trueForAll(rt, o, a: Array) -> Variant:
	return every(rt, o.a, a[0])


static func list_forEach(rt, o, a: Array) -> Variant:
	each(rt, o, a[0])
	return null


static func converted(rt, a: Array, f: Variant) -> Array:
	var out := []
	for x in a:
		out.append(rt.call_fn(f, [x]))
		if rt._failed or not rt.spend():
			break
	rt.reserve(out.size())
	return out


static func list_convertAll(rt, o, a: Array) -> Variant:
	var type: Type = rt._want
	return rt.new_list(type, converted(rt, o.a, a[0]))


# ---------------------------------------------------------------- List Javy

static func jlist_new(rt, _o, a: Array) -> Variant:
	if not a.is_empty() and a[0] is int:
		if a[0] < 0:
			rt.fail("IllegalArgumentException", "Illegal Capacity: %d" % a[0], "Kapacita nemůže být záporná.", "The capacity cannot be negative.")
			return null
		return rt.new_list(null, [])
	return rt.new_list(null, copy_of(rt, a[0]) if not a.is_empty() else [])


static func jlist_clone(rt, o, _a: Array) -> Variant:
	return rt.new_list(o.t, copy_of(rt, o))


## Seznam z hodnot v závorkách; null v nich být nesmí.
static func jlist_of(rt, _o, a: Array) -> Variant:
	var data: Array = a[0].a if a.size() == 1 and a[0] is Arr and rt._want.args[0].kind != ARRAY else a
	return _fixed(rt, data)


static func _fixed(rt, data: Array) -> Variant:
	for x in data:
		if x == null:
			rt.null_error()
			return null
	return rt.new_list(null, data.duplicate(), 2) if rt.reserve(data.size()) else null


static func jlist_copyOf(rt, _o, a: Array) -> Variant:
	if a[0] is Lst and a[0].ro == 2:
		return a[0]
	return _fixed(rt, rt.all(a[0])) if not missing(rt, a[0]) else null


static func _bounds(rt, o: Variant, i: int) -> bool:
	if i >= 0 and i < o.a.size():
		return true
	var text := "Index %d out of bounds for length %d" % [i, o.a.size()]
	if o.ro == 1 or o.ro == 2 and o.a.size() > 2:
		outside(rt, "ArrayIndexOutOfBoundsException", text, i, o.a.size())
	elif o.ro == 2 and not o.a.is_empty():
		outside(rt, "IndexOutOfBoundsException", "Index: %d Size: %d" % [i, o.a.size()], i, o.a.size())
	elif o.t != null and o.t.info.name == "LinkedList":
		outside(rt, "IndexOutOfBoundsException", "Index: %d, Size: %d" % [i, o.a.size()], i, o.a.size())
	elif o.t != null and o.t.info.name in ["Stack", "Vector"]:
		outside(rt, "ArrayIndexOutOfBoundsException", ("Array index out of range: %d" % i) if i >= 0 else text, i, o.a.size())
	else:
		outside(rt, "IndexOutOfBoundsException", text, i, o.a.size())
	return false


static func jlist_get(rt, o, a: Array) -> Variant:
	return o.a[a[0]] if a[0] >= 0 and a[0] < o.a.size() or _bounds(rt, o, a[0]) else null


static func jlist_set(rt, o, a: Array) -> Variant:
	if not may_change(rt, o, false) or not _bounds(rt, o, a[0]):
		return null
	var old: Variant = o.a[a[0]]
	o.a[a[0]] = a[1]
	if o is C.Part:
		o.sync()
	return old


static func jlist_insert(rt, o, a: Array) -> Variant:
	if not may_change(rt, o):
		return null
	if a[0] < 0 or a[0] > o.a.size():
		return outside(rt, "IndexOutOfBoundsException", "Index: %d, Size: %d" % [a[0], o.a.size()], a[0], o.a.size())
	if rt.reserve(1) and rt.spend(o.a.size() >> 9):
		o.a.insert(a[0], a[1])
		changed(o)
	return null


static func jlist_removeAt(rt, o, a: Array) -> Variant:
	if not may_change(rt, o) or not _bounds(rt, o, a[0]):
		return null
	var old: Variant = o.a[a[0]]
	rt.spend(o.a.size() >> 9)
	o.a.remove_at(a[0])
	changed(o)
	return old


static func jlist_addAllAt(rt, o, a: Array) -> Variant:
	if not may_change(rt, o):
		return null
	if a[0] < 0 or a[0] > o.a.size():
		return outside(rt, "IndexOutOfBoundsException", "Index: %d, Size: %d" % [a[0], o.a.size()], a[0], o.a.size())
	var data := copy_of(rt, a[1])
	if rt._failed or not rt.spend(o.a.size() >> 6):
		return null
	o.a.assign(o.a.slice(0, a[0]) + data + o.a.slice(a[0]))
	changed(o)
	return not data.is_empty()


static func jlist_indexOf(rt, o, a: Array) -> Variant:
	return find(rt, o.a, a[0])


static func jlist_lastIndexOf(rt, o, a: Array) -> Variant:
	return find(rt, o.a, a[0], o.a.size() - 1, -1)


static func jlist_sort(rt, o, a: Array) -> Variant:
	if may_change(rt, o, false):
		rt.sort_items(o.a, a[0] if not a.is_empty() else null)
		changed(o)
	return null


static func jlist_sortOf(rt, _o, a: Array) -> Variant:
	return jlist_sort(rt, a[0], a.slice(1)) if not missing(rt, a[0]) else null


static func jlist_replaceAll(rt, o, a: Array) -> Variant:
	if may_change(rt, o, false):
		var data := converted(rt, o.a, a[0])
		if not rt._failed:
			o.a.assign(data)
			changed(o)
	return null


static func jlist_subList(rt, o, a: Array) -> Variant:
	if a[0] < 0 or a[1] > o.a.size():
		return outside(rt, "IndexOutOfBoundsException", "fromIndex = %d" % a[0] if a[0] < 0 else "toIndex = %d" % a[1], a[0] if a[0] < 0 else a[1], o.a.size())
	if a[0] > a[1]:
		rt.fail("IllegalArgumentException", "fromIndex(%d) > toIndex(%d)" % a, "Začátek je za koncem.", "The start is after the end.")
		return null
	var out := C.Part.new()
	out.t = rt._want
	out.a = o.a.slice(a[0], a[1])
	out.home = o
	out.from = a[0]
	out.count = a[1] - a[0]
	out.ro = o.ro
	rt.reserve(out.count)
	rt._heap.append(out)
	return out


## Obrácený pohled; hra vrací kopii.
static func jlist_reversed(rt, o, _a: Array) -> Variant:
	var data := copy_of(rt, o)
	data.reverse()
	return rt.new_list(null, data, 3 if o.ro > 1 else 0)


static func jlist_listIterator(rt, o, a: Array) -> Variant:
	var out = rt.iterate(o)
	if not a.is_empty():
		if a[0] < 0 or a[0] > o.a.size():
			return outside(rt, "IndexOutOfBoundsException", "Index: %d" % a[0], a[0], o.a.size())
		out.i = a[0]
	return out


static func _end(rt, o: Variant, last: bool, remove: bool) -> Variant:
	if remove and not may_change(rt, o):
		return null
	if o.a.is_empty():
		return no_items(rt, null)
	var x: Variant = o.a[-1] if last else o.a[0]
	if remove:
		if last:
			o.a.pop_back()
		else:
			rt.spend(o.a.size() >> 9)
			o.a.pop_front()
		changed(o)
	return x


static func jlist_getFirst(rt, o, _a: Array) -> Variant:
	return _end(rt, o, false, false)


static func jlist_getLast(rt, o, _a: Array) -> Variant:
	return _end(rt, o, true, false)


static func jlist_removeFirst(rt, o, _a: Array) -> Variant:
	return _end(rt, o, false, true)


static func jlist_removeLast(rt, o, _a: Array) -> Variant:
	return _end(rt, o, true, true)


static func jlist_addFirst(rt, o, a: Array) -> Variant:
	if a[0] == null and o.t != null and o.t.info.name == "ArrayDeque":
		rt.null_error()
		return null
	if may_change(rt, o) and rt.reserve(1) and rt.spend(o.a.size() >> 9):
		o.a.push_front(a[0])
		changed(o)
	return null


static func jlist_addLast(rt, o, a: Array) -> Variant:
	append(rt, o, a[0])
	return null


# ---------------------------------------------------------------- iterátory

static func iter_moveNext(rt, o, _a: Array) -> Variant:
	return o.move(rt)


static func iter_current(rt, o, _a: Array) -> Variant:
	return rt.current_of(o)


static func iter_reset(rt, _o, _a: Array) -> Variant:
	rt.fail("NotSupportedException", "Specified method is not supported.", "Průchod nejde vrátit na začátek.", "The walk cannot be reset.")
	return null


static func jiter_hasNext(rt, o, _a: Array) -> Variant:
	return o.has(rt)


static func jiter_next(rt, o, _a: Array) -> Variant:
	return o.next(rt)


static func jiter_remove(rt, o, _a: Array) -> Variant:
	o.remove(rt)
	return null


static func jiter_forEachRemaining(rt, o, a: Array) -> Variant:
	while o.has(rt):
		rt.call_fn(a[0], [o.next(rt)])
		if rt._failed:
			break
	return null


static func jiter_hasPrevious(_rt, o, _a: Array) -> Variant:
	return o.i > 0


static func jiter_previous(rt, o, _a: Array) -> Variant:
	if o.i <= 0:
		return no_items(rt, null)
	o.i -= 1
	o.last = o.i
	return o.list.a[o.i]


static func jiter_nextIndex(_rt, o, _a: Array) -> Variant:
	return o.i


static func jiter_previousIndex(_rt, o, _a: Array) -> Variant:
	return o.i - 1


static func jiter_set(rt, o, a: Array) -> Variant:
	if o.last < 0:
		rt.fail("IllegalStateException", null, "set patří až za next.", "set belongs after next.")
	elif may_change(rt, o.list, false):
		o.list.a[o.last] = a[0]
	return null


static func jiter_add(rt, o, a: Array) -> Variant:
	if may_change(rt, o.list) and rt.reserve(1):
		o.list.a.insert(o.i, a[0])
		o.i += 1
		o.last = -1
		changed(o.list)
		o.version = o.list.version
	return null


const Queues = preload("res://scripts/systems/lang/typed_lib_queues.gd")

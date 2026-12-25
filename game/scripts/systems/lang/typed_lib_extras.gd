extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: méně časté operace polí, kolekcí, proudů a náhodných čísel.

const C = preload("res://scripts/systems/lang/typed_collections.gd")
const Lists = preload("res://scripts/systems/lang/typed_lib_lists.gd")
const Arrays = preload("res://scripts/systems/lang/typed_lib_arrays.gd")
const Maps = preload("res://scripts/systems/lang/typed_lib_maps.gd")
const Sets = preload("res://scripts/systems/lang/typed_lib_sets.gd")
const Seqs = preload("res://scripts/systems/lang/typed_lib_sequences.gd")
const Streams = preload("res://scripts/systems/lang/typed_lib_streams.gd")
const Console = preload("res://scripts/systems/lang/typed_lib_console.gd")


# ---------------------------------------------------------------- pole Javy

static func _span(rt, a: Array, from: int, to: int) -> Variant:
	return a[0].a.slice(a[from], a[to]) if not Lists.missing(rt, a[0]) and Arrays._between(rt, a[0], a[from], a[to]) else null


static func arrays_deepHashCode(rt, _o, a: Array) -> Variant:
	if a[0] == null:
		return 0
	var out := 1
	for x in a[0].a:
		out = wrap32(31 * out + (arrays_deepHashCode(rt, null, [x]) if x is Arr else rt.hash_of(x)))
		if not rt.spend():
			return null
	return out


static func arrays_sortPart(rt, _o, a: Array) -> Variant:
	var part: Variant = _span(rt, a, 1, 2)
	if part == null:
		return null
	Lists.sort(rt, part, a[3], true)
	for i in part.size() if not rt._failed else 0:
		a[0].a[a[1] + i] = part[i]
	return null


static func arrays_binarySearchPart(rt, _o, a: Array) -> Variant:
	var part: Variant = _span(rt, a, 1, 2)
	if part == null:
		return null
	var at: Variant = Lists.search(rt, part, a[3])
	return null if at == null else (at + a[1] if at >= 0 else at - a[1])


static func arrays_equalsPart(rt, _o, a: Array) -> Variant:
	var x: Variant = _span(rt, a, 1, 2)
	var y: Variant = _span(rt, a.slice(3), 1, 2) if x != null else null
	return rt.same_items(x, y) if y != null else null


static func arrays_mismatch(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]) or Lists.missing(rt, a[1]):
		return null
	var n := mini(a[0].a.size(), a[1].a.size())
	for i in n:
		if not rt.equal(a[0].a[i], a[1].a[i]):
			return i
		if i & 15 == 15 and not rt.spend():
			return null
	return -1 if a[0].a.size() == a[1].a.size() else n


static func arrays_compare(rt, _o, a: Array) -> Variant:
	if a[0] == null or a[1] == null:
		return int(a[0] != null) - int(a[1] != null)
	var at: Variant = arrays_mismatch(rt, null, a)
	if at == null:
		return null
	if at < 0 or at >= mini(a[0].a.size(), a[1].a.size()):
		return a[0].a.size() - a[1].a.size()
	return rt.compare(a[0].a[at], a[1].a[at])


static func arrays_parallelPrefix(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]):
		return null
	for i in range(1, a[0].a.size()):
		var v: Variant = rt.call_fn(a[1], [a[0].a[i - 1], a[0].a[i]])
		if rt._failed:
			return null
		a[0].a[i] = v
	return null


# ---------------------------------------------------------------- Collections a Objects

static func colls_emptyIterator(rt, _o, _a: Array) -> Variant:
	return rt.iterate(rt.new_array(null, []))


static func colls_replaceAll(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]) or not Lists.may_change(rt, a[0]):
		return null
	var hit := false
	for i in a[0].a.size():
		if rt.equal(a[1], a[0].a[i]):
			a[0].a[i] = a[2]
			hit = true
		if i & 15 == 15 and not rt.spend():
			return null
	return hit


static func colls_singletonMap(rt, _o, a: Array) -> Variant:
	var out: C.MapOf = rt.new_map(null)
	out.m.put(rt, a[0], a[1])
	out.ro = true
	return out


static func colls_copy(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]) or Lists.missing(rt, a[1]):
		return null
	if a[1].a.size() > a[0].a.size():
		rt.fail("IndexOutOfBoundsException", "Source does not fit in dest", "Cílový seznam je kratší než zdroj.", "The target list is shorter than the source.")
		return null
	for i in a[1].a.size():
		a[0].a[i] = a[1].a[i]
	rt.spend(a[1].a.size() >> 4)
	return null


static func _place_of(rt, a: Array, places: Array) -> Variant:
	if Lists.missing(rt, a[0]) or Lists.missing(rt, a[1]):
		return null
	var part: Array = a[1].a
	for i in places:
		if rt.same_items(a[0].a.slice(i, i + part.size()), part):
			return i
		if not rt.spend(1 + (part.size() >> 4)):
			return null
	return -1


static func colls_indexOfSubList(rt, _o, a: Array) -> Variant:
	return _place_of(rt, a, range(a[0].a.size() - a[1].a.size() + 1)) if a[0] != null and a[1] != null else _place_of(rt, a, [])


static func colls_lastIndexOfSubList(rt, _o, a: Array) -> Variant:
	return _place_of(rt, a, range(a[0].a.size() - a[1].a.size(), -1, -1)) if a[0] != null and a[1] != null else _place_of(rt, a, [])


static func objects_requireNonNullElseGet(rt, _o, a: Array) -> Variant:
	if a[0] != null:
		return a[0]
	var v: Variant = rt.call_fn(a[1], [])
	if v == null and not rt._failed:
		rt.fail("NullPointerException", "supplier.get()", "Náhradní hodnota je také null.", "The replacement value is null as well.")
	return v


static func objects_deepEquals(rt, _o, a: Array) -> Variant:
	return Arrays.arrays_deepEquals(rt, null, a) if a[0] is Arr and a[1] is Arr else rt.equal(a[0], a[1])


# ---------------------------------------------------------------- mapy a množiny Javy

static func jmap_clone(rt, o, _a: Array) -> Variant:
	rt._want = o.t
	return [Maps.jmap_new, null, Maps.jmap_newLinked, Maps.jmap_newSorted][o.m.mode].call(rt, null, [o])


static func jset_clone(rt, o, _a: Array) -> Variant:
	rt._want = o.t
	return [Sets.jset_new, null, Sets.jset_newLinked, Sets.jset_newSorted][o.m.mode].call(rt, null, [o])


static func jmap_replacePair(rt, o, a: Array) -> Variant:
	if not Lists.may_change(rt, o):
		return null
	var e: C.Entry = o.m.find(rt, a[0])
	if e == null or not rt.equal(e.value, a[1]):
		return false
	e.value = a[2]
	return true


static func jmap_subMapBy(rt, o, a: Array) -> Variant:
	return Maps._part(rt, o, a[0], a[1], a[2], a[3])


## Mapa nebo množina podle pořadí vložení v opačném pořadí.
static func jmap_reversed(rt, o, _a: Array) -> Variant:
	if o.m.mode == C.SORTED:
		return Maps.jmap_descendingMap(rt, o, [])
	var out: C.MapOf = rt.new_map(o.t, C.INSERTED)
	var list: Array = o.m.list(rt).duplicate()
	list.reverse()
	for e: C.Entry in list:
		out.m.put(rt, e.key, e.value)
		if not rt.spend():
			break
	return out


static func jset_reversed(rt, o, _a: Array) -> Variant:
	if o.m.mode == C.SORTED:
		return Sets.jset_descendingSet(rt, o, [])
	var data := Lists.copy_of(rt, o)
	data.reverse()
	return rt.new_set(o.t, data, C.INSERTED)


static func _is_sorted(rt, o: Variant) -> bool:
	if o.m.mode == C.SORTED:
		rt.fail("UnsupportedOperationException", null, "Seřazená kolekce si místo prvku určuje sama.", "A sorted collection chooses the place of an item by itself.")
	return o.m.mode == C.SORTED


## Prvek na začátek: ostatní se vloží znovu za něj.
static func _to_front(rt, o: Variant, key: Variant, value: Variant) -> void:
	var list: Array = o.m.list(rt).duplicate()
	o.m.clear()
	o.m.put(rt, key, value)
	for e: C.Entry in list:
		if o.m.find(rt, e.key) == null:
			o.m.put(rt, e.key, e.value)
		if not rt.spend():
			return


static func jmap_putFirst(rt, o, a: Array) -> Variant:
	if _is_sorted(rt, o) or not Lists.may_change(rt, o):
		return null
	var known: C.Entry = o.m.find(rt, a[0])
	var before: Variant = known.value if known != null else null
	_to_front(rt, o, a[0], a[1])
	return before


static func jmap_putLast(rt, o, a: Array) -> Variant:
	if _is_sorted(rt, o) or not Lists.may_change(rt, o):
		return null
	var known: C.Entry = o.m.erase(rt, a[0])
	o.m.put(rt, a[0], a[1])
	return known.value if known != null else null


static func jset_addFirst(rt, o, a: Array) -> Variant:
	if not _is_sorted(rt, o) and Lists.may_change(rt, o):
		_to_front(rt, o, a[0], null)
	return null


static func jset_addLast(rt, o, a: Array) -> Variant:
	if not _is_sorted(rt, o) and Lists.may_change(rt, o):
		o.m.erase(rt, a[0])
		o.m.put(rt, a[0], null)
	return null


static func jset_removeFirst(rt, o, _a: Array) -> Variant:
	return Sets.jset_pollFirst(rt, o, []) if o.m.size() > 0 else Lists.no_items(rt, null)


static func jset_removeLast(rt, o, _a: Array) -> Variant:
	return Sets.jset_pollLast(rt, o, []) if o.m.size() > 0 else Lists.no_items(rt, null)


# ---------------------------------------------------------------- proudy a souhrny

static func jseq_builder(rt, _o, _a: Array) -> Variant:
	return rt.new_holder("", [])


static func builder_add(rt, o, a: Array) -> Variant:
	if rt.reserve(1):
		o.d.append(a[0])
	return o


static func builder_accept(rt, o, a: Array) -> Variant:
	builder_add(rt, o, a)
	return null


static func builder_build(rt, o, _a: Array) -> Variant:
	return Seqs.of_items(rt, o.d)


static func jseq_collectInto(rt, o, a: Array) -> Variant:
	if not Seqs.use(rt, o):
		return null
	var out: Variant = rt.call_fn(a[0], [])
	Seqs.walk(rt, o, func(x):
		rt.call_fn(a[1], [out, x])
		return false)
	return out if not rt._failed else null


## mapMulti: funkce dostane prvek a příjemce, kterému pošle libovolně hodnot.
static func jseq_mapMulti(rt, o, a: Array) -> Variant:
	return Seqs.seq_selectMany(rt, null, [o, rt.native_fn(func(r, x):
		var data := []
		r.call_fn(a[0], [x[0], r.native_fn(func(q, v):
			if q.reserve(1):
				data.append(v[0])
			return null, r.L.make(r.L.info("Consumer"), [r.L.object_t]))])
		return Seqs.of_items(r, data))])


static func coll_reducingFirst(rt, _o, a: Array) -> Variant:
	var type := Streams._result(rt)
	return Streams._collector(rt, func(_r): return [], func(r, state, x): state.assign([x if state.is_empty() else r.call_fn(a[0], [state[0], x])]),
		func(r, state): return Streams._maybe(r, state[0] if not state.is_empty() else null, type if type != null else r.L.make(r.L.info("Optional"), [r.L.object_t])))


static func coll_reducingBy(rt, _o, a: Array) -> Variant:
	return Streams._collector(rt, func(_r): return [a[0]], func(r, state, x): state[0] = r.call_fn(a[2], [state[0], r.call_fn(a[1], [x])]), func(_r, state): return state[0])


static func stats_new(rt, _o, _a: Array) -> Variant:
	return Streams._stats(rt, [], rt._want.info.name)


static func _more_stats(rt, o: Variant, items: Array) -> Variant:
	if rt.reserve(items.size()) and rt.spend((o.d.size() + items.size()) >> 3):
		var name: String = o.t.info.name
		o.d = o.d + items
		o.e = Streams._stats(rt, o.d, name).e
	return null


static func stats_accept(rt, o, a: Array) -> Variant:
	return _more_stats(rt, o, a)


static func stats_combine(rt, o, a: Array) -> Variant:
	return _more_stats(rt, o, a[0].d) if not Lists.missing(rt, a[0]) else null


# ---------------------------------------------------------------- náhodná čísla Javy

static func random_setSeed(rt, o, a: Array) -> Variant:
	Console._seed(rt, o, a[0])
	o.e = null
	return null


static func random_nextFloat(rt, o, a: Array) -> Variant:
	var x := Console._java_bits(o, 24) * pow(2.0, -24) if rt.java else Console._sharp_sample(o) * (1.0 / 2147483647)
	return Vector3(x * a[0].x if not a.is_empty() else x, 0, 0)


static func random_nextDoubleBy(rt, o, a: Array) -> Variant:
	var low: float = a[0] if a.size() > 1 else 0.0
	if a[-1] <= low:
		rt.fail("IllegalArgumentException", "bound must be greater than origin" if a.size() > 1 else "bound must be finite and positive", "Rozsah náhodného čísla je prázdný.", "The range of the random number is empty.")
		return null
	return Console.random_nextDouble(rt, o, []) * (a[-1] - low) + low


static func random_nextLongBy(rt, o, a: Array) -> Variant:
	var low: int = a[0] if a.size() > 1 else 0
	var n: int = a[-1] - low
	if a[-1] <= low:
		rt.fail("IllegalArgumentException", "bound must be greater than origin" if a.size() > 1 else "bound must be positive", "Rozsah náhodného čísla je prázdný.", "The range of the random number is empty.")
		return null
	var r: int = Console.random_nextLong(rt, o, [])
	if n > 0 and n & (n - 1) == 0:
		return (r & (n - 1)) + low
	if n > 0:
		var u := (r >> 1) & 9223372036854775807
		while u + (n - 1) - u % n < 0:
			u = (Console.random_nextLong(rt, o, []) >> 1) & 9223372036854775807
		return u % n + low
	while (r < low or r >= a[-1]) and rt.spend():
		r = Console.random_nextLong(rt, o, [])
	return r


static func _numbers(rt, make: Callable, count: int) -> Variant:
	var out: Variant = Streams.jseq_generate(rt, null, [rt.native_fn(make, rt.L.make(rt.L.info("Supplier"), [rt.L.object_t]))])
	return Streams.jseq_limit(rt, out, [count]) if count >= 0 else out


static func random_intsAny(rt, o, a: Array) -> Variant:
	return _numbers(rt, func(_r, _x): return Console._java_bits(o, 32), a[0] if not a.is_empty() else -1)


static func random_intsBetween(rt, o, a: Array) -> Variant:
	if a[1] <= a[0]:
		return Console.random_next(rt, o, a)
	return _numbers(rt, func(r, _x): return Console.between(r, o, a[0], a[1]), -1)


static func random_doubles(rt, o, a: Array) -> Variant:
	if a.size() > 1:
		return _numbers(rt, func(r, _x): return random_nextDoubleBy(r, o, a.slice(1)), a[0])
	return _numbers(rt, func(r, _x): return Console.random_nextDouble(r, o, []), a[0] if not a.is_empty() else -1)


static func random_nextBytes(rt, o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]) or not rt.spend(a[0].a.size() >> 3):
		return null
	var bits := 0
	for i in a[0].a.size():
		if not rt.java:
			a[0].a[i] = Console._sharp_sample(o) & 255
			continue
		bits = Console._java_bits(o, 32) if i % 4 == 0 else bits >> 8
		a[0].a[i] = narrow(bits, "byte_java") if bits is int else 0
	return null

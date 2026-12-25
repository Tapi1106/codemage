extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: slovníky. Množiny jsou v typed_lib_sets.gd.

const C = preload("res://scripts/systems/lang/typed_collections.gd")
const Lists = preload("res://scripts/systems/lang/typed_lib_lists.gd")


# ---------------------------------------------------------------- slovníky C#

static func _no_key(rt) -> Variant:
	if rt.java:
		rt.null_error()
	else:
		rt.fail("ArgumentNullException", "Value cannot be null. (Parameter 'key')", "Klíč je null.", "The key is null.")
	return null


static func _is_comparer(v: Variant) -> bool:
	return v is Fn or v is C.Comparer or v is Obj and not v.ext.has("base")


static func map_new(rt, _o, a: Array) -> Variant:
	var out: C.MapOf = rt.new_map(null)
	if a.is_empty() or a[0] is int:
		return out
	if _is_comparer(a[0]):
		out.m.same = a[0]
	elif not Lists.missing(rt, a[0], "dictionary"):
		_fill(rt, out, a[0])
	return out


static func map_newSorted(rt, _o, a: Array) -> Variant:
	var out: C.MapOf = rt.new_map(null, C.SORTED)
	if not a.is_empty():
		if _is_comparer(a[0]):
			out.m.cmp = a[0]
		elif not Lists.missing(rt, a[0], "dictionary"):
			_fill(rt, out, a[0])
	return out


static func _fill(rt, out: C.MapOf, source: Variant) -> void:
	for e in rt.all(source).duplicate():
		map_add(rt, out, [e.key, e.value])
		if not rt.spend():
			return


static func map_count(rt, o, _a: Array) -> Variant:
	return rt.size_of(o)


static func map_item(rt, o, a: Array) -> Variant:
	if a[0] == null:
		return _no_key(rt)
	var e: C.Entry = o.m.find(rt, a[0])
	if e == null and not rt._failed:
		var shown: String = rt.text(a[0])
		rt.fail("KeyNotFoundException", "The given key '%s' was not present in the dictionary." % shown, "Klíč „%s“ ve slovníku není." % shown.left(60), "The key \"%s\" is not in the dictionary." % shown.left(60),
			"Použij TryGetValue, nebo nejdřív ContainsKey.", "Use TryGetValue or check ContainsKey first.")
	return e.value if e != null else null


static func map_set_item(rt, o, a: Array) -> Variant:
	if a[0] == null:
		return _no_key(rt)
	if Lists.may_change(rt, o):
		o.m.put(rt, a[0], a[1])
	return null


static func _view(rt, o: C.MapOf, keys: bool) -> Variant:
	var out: Variant = C.Bag.new() if keys else C.View.new()
	out.t = rt._want
	out.m = o.m
	out.ro = o.ro
	if keys:
		out.keys = true
	return out


static func map_keys(rt, o, _a: Array) -> Variant:
	return _view(rt, o, true)


static func map_values(rt, o, _a: Array) -> Variant:
	return _view(rt, o, false)


static func map_keyList(rt, o, _a: Array) -> Variant:
	return rt.new_list(null, o.m.list(rt).map(func(e): return e.key), 2)


static func map_valueList(rt, o, _a: Array) -> Variant:
	return rt.new_list(null, o.m.list(rt).map(func(e): return e.value), 2)


static func map_add(rt, o, a: Array) -> Variant:
	if a[0] == null:
		return _no_key(rt)
	if o.m.find(rt, a[0]) != null:
		rt.fail("ArgumentException", "An item with the same key has already been added. Key: %s" % rt.text(a[0]), "Klíč „%s“ už ve slovníku je." % rt.text(a[0]).left(60), "The key \"%s\" is already in the dictionary." % rt.text(a[0]).left(60),
			"Zápis slovnik[klic] = hodnota ho přepíše.", "Writing dictionary[key] = value replaces it.")
	elif not rt._failed:
		o.m.put(rt, a[0], a[1])
	return null


static func map_tryAdd(rt, o, a: Array) -> Variant:
	if a[0] == null:
		return _no_key(rt)
	if o.m.find(rt, a[0]) != null or rt._failed:
		return false
	o.m.put(rt, a[0], a[1])
	return true


static func map_containsKey(rt, o, a: Array) -> Variant:
	return o.m.find(rt, a[0]) != null if a[0] != null else _no_key(rt)


static func map_containsValue(rt, o, a: Array) -> Variant:
	for e: C.Entry in o.m.list(rt):
		if rt.equal(e.value, a[0]):
			return true
		if not rt.spend():
			break
	return false


static func map_remove(rt, o, a: Array) -> Variant:
	if a[0] == null:
		return _no_key(rt)
	var e: C.Entry = o.m.erase(rt, a[0])
	if a.size() > 1:
		a[1][0] = e.value if e != null else rt.default_of(o.t.args[1])
	return e != null


static func map_tryGetValue(rt, o, a: Array) -> Variant:
	if a[0] == null:
		return _no_key(rt)
	var e: C.Entry = o.m.find(rt, a[0])
	a[1][0] = e.value if e != null else rt.default_of(o.t.args[1])
	return e != null


static func map_clear(rt, o, _a: Array) -> Variant:
	if Lists.may_change(rt, o):
		o.m.clear()
	return null


static func map_indexOfKey(rt, o, a: Array) -> Variant:
	return maxi(o.m.search(rt, a[0]), -1) if a[0] != null else _no_key(rt)


static func _at(rt, o: C.MapOf, i: int) -> C.Entry:
	if i >= 0 and i < o.m.order.size():
		return o.m.order[i]
	Lists.outside(rt, "ArgumentOutOfRangeException", Lists.NOT_IN, i, o.m.order.size())
	return null


static func map_removeAt(rt, o, a: Array) -> Variant:
	var e := _at(rt, o, a[0])
	if e != null:
		o.m.erase(rt, e.key)
	return null


static func map_getKeyAtIndex(rt, o, a: Array) -> Variant:
	var e := _at(rt, o, a[0])
	return e.key if e != null else null


static func map_getValueAtIndex(rt, o, a: Array) -> Variant:
	var e := _at(rt, o, a[0])
	return e.value if e != null else null


static func map_getValueOrDefault(rt, _o, a: Array) -> Variant:
	var e: C.Entry = a[0].m.find(rt, a[1])
	return e.value if e != null else (a[2] if a.size() > 2 else rt.default_of(a[0].t.args[1]))


# ---------------------------------------------------------------- slovníky Javy

static func jmap_new(rt, _o, a: Array) -> Variant:
	return _made(rt, rt.new_map(null, C.INSERTED if rt._want.info.name == "LinkedHashMap" else C.HASH), a)


static func _made(rt, out: C.MapOf, a: Array) -> Variant:
	if a.is_empty():
		return out
	if a[0] is int:
		if a[0] < 0:
			rt.fail("IllegalArgumentException", "Illegal initial capacity: %d" % a[0], "Kapacita nemůže být záporná.", "The capacity cannot be negative.")
		out.m.cap = rt.table_size(mini(a[0], 1 << 20))
		out.m.by_use = a.size() > 2 and a[2]
	elif not Lists.missing(rt, a[0]):
		out.m.cap = rt.table_size(int(rt.size_of(a[0]) / 0.75 + 1.0))
		jmap_putAll(rt, out, a)
	return out


static func jmap_newLinked(rt, _o, a: Array) -> Variant:
	return _made(rt, rt.new_map(null, C.INSERTED), a)


static func jmap_newSorted(rt, _o, a: Array) -> Variant:
	var out: C.MapOf = rt.new_map(null, C.SORTED)
	if a.is_empty() or a[0] == null or a[0] is Holder:
		return out
	if _is_comparer(a[0]):
		out.m.cmp = a[0]
	else:
		if a[0] is C.MapOf and a[0].m.mode == C.SORTED:
			out.m.cmp = a[0].m.cmp
		jmap_putAll(rt, out, a)
	return out


## Map.of a Set.of hodnotu null nesnesou ani při hledání.
static func _find(rt, o: C.MapOf, k: Variant) -> C.Entry:
	if k == null and o.ro and o.m.mode == C.INSERTED and o.m.owner == null and o.has_meta("strict"):
		rt.null_error()
		return null
	return o.m.find(rt, k)


static func jmap_get(rt, o, a: Array) -> Variant:
	var e := _find(rt, o, a[0])
	return e.value if e != null else null


static func jmap_getOrDefault(rt, o, a: Array) -> Variant:
	var e := _find(rt, o, a[0])
	return e.value if e != null else a[1]


static func jmap_containsKey(rt, o, a: Array) -> Variant:
	return _find(rt, o, a[0]) != null


static func jmap_containsValue(rt, o, a: Array) -> Variant:
	return map_containsValue(rt, o, a)


## Uloží dvojici a zeptá se LinkedHashMap, jestli má nejstarší zahodit.
static func _put(rt, o: C.MapOf, k: Variant, v: Variant, grow := true) -> C.Entry:
	var old: C.Entry = o.m.put(rt, k, v, grow)
	if old == null and not rt._failed and o.m.owner != null:
		var user: Variant = o.m.owner.get_ref()
		var method: Method = rt.method_named(user, "removeEldestEntry", 1) if user is Obj else null
		if method != null:
			var first: C.Entry = o.m.list(rt)[0]
			if rt.call_method(method, user, [first]) == true:
				o.m.erase(rt, first.key)
	return old


static func jmap_put(rt, o, a: Array) -> Variant:
	if not Lists.may_change(rt, o):
		return null
	var old := _put(rt, o, a[0], a[1])
	return old.value if old != null else null


static func jmap_putIfAbsent(rt, o, a: Array) -> Variant:
	if not Lists.may_change(rt, o):
		return null
	var e: C.Entry = o.m.find(rt, a[0])
	if e != null and e.value != null:
		return e.value
	_put(rt, o, a[0], a[1])
	return null


static func jmap_putAll(rt, o, a: Array) -> Variant:
	if not Lists.may_change(rt, o) or Lists.missing(rt, a[0]):
		return null
	var given: Array = a[0].m.list(rt)
	o.m.widen(given.size())
	for e: C.Entry in given:
		_put(rt, o, e.key, e.value)
		if not rt.spend():
			break
	return null


static func jmap_remove(rt, o, a: Array) -> Variant:
	if not Lists.may_change(rt, o):
		return null
	var e: C.Entry = o.m.erase(rt, a[0])
	return e.value if e != null else null


static func jmap_removePair(rt, o, a: Array) -> Variant:
	if not Lists.may_change(rt, o):
		return null
	var e: C.Entry = o.m.find(rt, a[0])
	if e == null or not rt.equal(e.value, a[1]):
		return false
	o.m.erase(rt, a[0])
	return true


static func jmap_isEmpty(_rt, o, _a: Array) -> Variant:
	return o.m.size() == 0


static func jmap_clear(rt, o, a: Array) -> Variant:
	return map_clear(rt, o, a)


static func jmap_keySet(rt, o, _a: Array) -> Variant:
	return _view(rt, o, true)


static func jmap_values(rt, o, _a: Array) -> Variant:
	return _view(rt, o, false)


static func jmap_entrySet(rt, o, _a: Array) -> Variant:
	var out: C.View = _view(rt, o, false)
	out.entries = true
	return out


static func jmap_computeIfAbsent(rt, o, a: Array) -> Variant:
	if not Lists.may_change(rt, o):
		return null
	o.m.widen()
	var e: C.Entry = o.m.find(rt, a[0])
	if e != null and e.value != null:
		return e.value
	var v: Variant = rt.call_fn(a[1], [a[0]])
	if v != null and not rt._failed:
		_put(rt, o, a[0], v, false)
	return v


static func jmap_computeIfPresent(rt, o, a: Array) -> Variant:
	if not Lists.may_change(rt, o):
		return null
	var e: C.Entry = o.m.find(rt, a[0])
	if e == null or e.value == null:
		return null
	return _stored(rt, o, a[0], rt.call_fn(a[1], [e.key, e.value]))


static func jmap_compute(rt, o, a: Array) -> Variant:
	if not Lists.may_change(rt, o):
		return null
	o.m.widen()
	var e: C.Entry = o.m.find(rt, a[0])
	return _stored(rt, o, a[0], rt.call_fn(a[1], [a[0], e.value if e != null else null]))


static func _stored(rt, o: C.MapOf, k: Variant, v: Variant) -> Variant:
	if rt._failed:
		return null
	if v == null:
		o.m.erase(rt, k)
	else:
		_put(rt, o, k, v, false)
	return v


static func jmap_merge(rt, o, a: Array) -> Variant:
	if not Lists.may_change(rt, o):
		return null
	if a[1] == null:
		rt.null_error()
		return null
	o.m.widen()
	var e: C.Entry = o.m.find(rt, a[0])
	var v: Variant = a[1] if e == null or e.value == null else rt.call_fn(a[2], [e.value, a[1]])
	return _stored(rt, o, a[0], v)


static func jmap_forEach(rt, o, a: Array) -> Variant:
	var version: int = o.m.version
	for e: C.Entry in o.m.list(rt):
		rt.call_fn(a[0], [e.key, e.value])
		if rt._failed or not rt.spend():
			break
		if o.m.version != version:
			rt.changed_inside()
			break
	return null


static func jmap_replaceAll(rt, o, a: Array) -> Variant:
	if Lists.may_change(rt, o):
		for e: C.Entry in o.m.list(rt):
			var v: Variant = rt.call_fn(a[0], [e.key, e.value])
			if rt._failed or not rt.spend():
				break
			e.value = v
	return null


static func jmap_replace(rt, o, a: Array) -> Variant:
	if not Lists.may_change(rt, o) or o.m.find(rt, a[0]) == null:
		return null
	return jmap_put(rt, o, a)


static func _strict(rt, pairs: Array) -> Variant:
	var out: C.MapOf = rt.new_map(null, C.INSERTED)
	for p in pairs:
		if p[0] == null or p[1] == null:
			rt.null_error()
			return null
		if out.m.put(rt, p[0], p[1]) != null:
			rt.fail("IllegalArgumentException", "duplicate key: %s" % rt.text(p[0]), "Klíč „%s“ je v Map.of dvakrát." % rt.text(p[0]).left(60), "The key \"%s\" is in Map.of twice." % rt.text(p[0]).left(60))
			return null
	out.ro = true
	out.set_meta("strict", true)
	return out


static func jmap_of(rt, _o, a: Array) -> Variant:
	var pairs := []
	for i in range(0, a.size(), 2):
		pairs.append([a[i], a[i + 1]])
	return _strict(rt, pairs)


static func jmap_ofEntries(rt, _o, a: Array) -> Variant:
	return _strict(rt, a[0].a.map(func(e): return [e.key, e.value]))


static func jmap_copyOf(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]):
		return null
	if a[0].has_meta("strict"):
		return a[0]
	return _strict(rt, a[0].m.list(rt).map(func(e): return [e.key, e.value]))


static func jmap_entry(rt, _o, a: Array) -> Variant:
	if a[0] == null or a[1] == null:
		rt.null_error()
		return null
	return rt.new_entry(a[0], a[1], rt._want)


static func jmap_removeEldestEntry(_rt, _o, _a: Array) -> Variant:
	return false


# ---------------------------------------------------------------- TreeMap

static func _edge(rt, o: C.MapOf, last: bool, remove := false) -> C.Entry:
	var data: Array = o.m.list(rt)
	if data.is_empty():
		return null
	var e: C.Entry = data[-1] if last else data[0]
	if remove and Lists.may_change(rt, o):
		o.m.erase(rt, e.key)
	return e


static func _key_or_error(rt, e: C.Entry) -> Variant:
	return e.key if e != null else Lists.no_items(rt, null)


static func jmap_firstKey(rt, o, _a: Array) -> Variant:
	return _key_or_error(rt, _edge(rt, o, false))


static func jmap_lastKey(rt, o, _a: Array) -> Variant:
	return _key_or_error(rt, _edge(rt, o, true))


static func jmap_firstEntry(rt, o, _a: Array) -> Variant:
	return _edge(rt, o, false)


static func jmap_lastEntry(rt, o, _a: Array) -> Variant:
	return _edge(rt, o, true)


static func jmap_pollFirstEntry(rt, o, _a: Array) -> Variant:
	return _edge(rt, o, false, true)


static func jmap_pollLastEntry(rt, o, _a: Array) -> Variant:
	return _edge(rt, o, true, true)


## Nejbližší položka: up nahoru od klíče, same smí být i klíč sám.
static func near(rt, m: C.Table, k: Variant, up: bool, same: bool) -> C.Entry:
	var at: int = m.search(rt, k)
	if rt._failed:
		return null
	if at >= 0 and not same:
		at += 1 if up else -1
	elif at < 0:
		at = -at - 1 if up else -at - 2
	return m.order[at] if at >= 0 and at < m.order.size() else null


static func _key(e: C.Entry) -> Variant:
	return e.key if e != null else null


static func jmap_floorKey(rt, o, a: Array) -> Variant:
	return _key(near(rt, o.m, a[0], false, true))


static func jmap_ceilingKey(rt, o, a: Array) -> Variant:
	return _key(near(rt, o.m, a[0], true, true))


static func jmap_lowerKey(rt, o, a: Array) -> Variant:
	return _key(near(rt, o.m, a[0], false, false))


static func jmap_higherKey(rt, o, a: Array) -> Variant:
	return _key(near(rt, o.m, a[0], true, false))


static func jmap_floorEntry(rt, o, a: Array) -> Variant:
	return near(rt, o.m, a[0], false, true)


static func jmap_ceilingEntry(rt, o, a: Array) -> Variant:
	return near(rt, o.m, a[0], true, true)


static func jmap_lowerEntry(rt, o, a: Array) -> Variant:
	return near(rt, o.m, a[0], false, false)


static func jmap_higherEntry(rt, o, a: Array) -> Variant:
	return near(rt, o.m, a[0], true, false)


## Položky od klíče from (včetně, když with_from) po klíč to. null = bez meze.
static func between(rt, m: C.Table, from: Variant, with_from: bool, to: Variant, with_to: bool) -> Array:
	var low := 0
	var high := m.order.size()
	if from != null:
		low = m.search(rt, from)
		low = -low - 1 if low < 0 else low + int(not with_from)
	if to != null:
		high = m.search(rt, to)
		high = -high - 1 if high < 0 else high + int(with_to)
	if from != null and to != null and rt.compare_by(m.cmp, from, to) > 0:
		rt.fail("IllegalArgumentException", "fromKey > toKey", "Začátek je za koncem.", "The start is after the end.")
	return m.order.slice(low, high) if high > low and rt.spend((high - low) >> 4) else []


## Naplní prázdnou tabulku už seřazenými položkami; hra místo pohledu vrací kopii.
static func fill_sorted(rt, m: C.Table, data: Array, cmp: Variant) -> void:
	m.cmp = cmp
	if not rt.reserve(data.size()) or not rt.spend(data.size() >> 2):
		return
	for e: C.Entry in data:
		var copy: C.Entry = rt.new_entry(e.key, e.value)
		rt._heap.append(copy)
		m.order.append(copy)


static func _part(rt, o: C.MapOf, from: Variant, with_from: bool, to: Variant, with_to: bool) -> Variant:
	var out: C.MapOf = rt.new_map(null, C.SORTED)
	fill_sorted(rt, out.m, between(rt, o.m, from, with_from, to, with_to), o.m.cmp)
	return out


static func jmap_headMap(rt, o, a: Array) -> Variant:
	return _part(rt, o, null, true, a[0], a.size() > 1 and a[1])


static func jmap_tailMap(rt, o, a: Array) -> Variant:
	return _part(rt, o, a[0], a.size() < 2 or a[1], null, true)


static func jmap_subMap(rt, o, a: Array) -> Variant:
	return _part(rt, o, a[0], true, a[1], false)


static func turned(rt, m: C.Table) -> Array:
	var data: Array = m.order.duplicate()
	data.reverse()
	var by: Variant = m.cmp
	return [data, rt.native_fn(func(r, x): return r.compare_by(by, x[1], x[0]), rt.L.make(rt.L.info("Comparator")))]


static func jmap_descendingMap(rt, o, _a: Array) -> Variant:
	var out: C.MapOf = rt.new_map(null, C.SORTED)
	var data := turned(rt, o.m)
	fill_sorted(rt, out.m, data[0], data[1])
	return out


static func jmap_descendingKeySet(rt, o, _a: Array) -> Variant:
	var out: C.Bag = rt.new_set(null, [], C.SORTED)
	var data := turned(rt, o.m)
	fill_sorted(rt, out.m, data[0], data[1])
	return out


static func jmap_navigableKeySet(rt, o, _a: Array) -> Variant:
	return _view(rt, o, true)


# ---------------------------------------------------------------- skupiny C# (GroupBy, ToLookup)

static func group_key(_rt, o, _a: Array) -> Variant:
	return o.key


static func lookup_count(_rt, o, _a: Array) -> Variant:
	return o.a.size()


static func _group(rt, o: Variant, k: Variant) -> Variant:
	for g: C.Group in o.a:
		if rt.equal(g.key, k):
			return g
		if not rt.spend():
			break
	return null


static func lookup_item(rt, o, a: Array) -> Variant:
	var g: Variant = _group(rt, o, a[0])
	return g if g != null else rt.new_list(null, [], 2)


static func lookup_contains(rt, o, a: Array) -> Variant:
	return _group(rt, o, a[0]) != null

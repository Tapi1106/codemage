extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: množiny.

const C = preload("res://scripts/systems/lang/typed_collections.gd")
const Lists = preload("res://scripts/systems/lang/typed_lib_lists.gd")
const Maps = preload("res://scripts/systems/lang/typed_lib_maps.gd")


# ---------------------------------------------------------------- množiny C#

static func set_new(rt, _o, a: Array) -> Variant:
	return _made(rt, a, -1)


static func set_newSorted(rt, _o, a: Array) -> Variant:
	return _made(rt, a, C.SORTED)


## Množina z argumentů konstruktoru: prvky, porovnávač, nebo obojí.
static func _made(rt, a: Array, mode: int) -> Variant:
	var by: Variant = a[-1] if not a.is_empty() and Maps._is_comparer(a[-1]) else null
	var data: Array = Lists.copy_of(rt, a[0]) if not a.is_empty() and not a[0] is int and not (a.size() == 1 and by != null) else []
	var out: C.Bag = rt.new_set(null, [] if by != null else data, mode)
	if by != null:
		if mode == C.SORTED:
			out.m.cmp = by
		else:
			out.m.same = by
		_add_all(rt, out, data)
	return out


static func _add_all(rt, o: C.Bag, data: Array) -> void:
	for x in data:
		o.m.put(rt, x, null)
		if not rt.spend():
			return


static func set_count(_rt, o, _a: Array) -> Variant:
	return o.m.size()


static func set_add(rt, o, a: Array) -> Variant:
	if o.m.find(rt, a[0]) != null or rt._failed:
		return false
	o.m.put(rt, a[0], null)
	return true


static func set_remove(rt, o, a: Array) -> Variant:
	return o.m.erase(rt, a[0]) != null


static func set_contains(rt, o, a: Array) -> Variant:
	return o.m.find(rt, a[0]) != null


static func set_clear(_rt, o, _a: Array) -> Variant:
	o.m.clear()
	return null


static func set_tryGetValue(rt, o, a: Array) -> Variant:
	var e: C.Entry = o.m.find(rt, a[0])
	a[1][0] = e.key if e != null else rt.default_of(o.t.args[0])
	return e != null


## Druhá množina se stejným porovnáváním.
static func _other(rt, o: C.Bag, source: Variant) -> C.Bag:
	if Lists.missing(rt, source, "other"):
		return null
	if source is C.Bag and source.m.same == null and o.m.same == null and source.m.mode != C.SORTED:
		return source
	var out: C.Bag = rt.new_set(o.t, [], o.m.mode)
	out.m.same = o.m.same
	out.m.cmp = o.m.cmp
	_add_all(rt, out, rt.all(source))
	return out


static func set_unionWith(rt, o, a: Array) -> Variant:
	if not Lists.missing(rt, a[0], "other"):
		for x in rt.all(a[0]).duplicate():
			if not rt.spend():
				break
			set_add(rt, o, [x])
	return null


static func _keep(rt, o: C.Bag, other: C.Bag, inside: bool) -> void:
	for e: C.Entry in o.m.list(rt):
		if other == null or not rt.spend():
			return
		if (other.m.find(rt, e.key) != null) != inside:
			o.m.erase(rt, e.key)


static func set_intersectWith(rt, o, a: Array) -> Variant:
	_keep(rt, o, _other(rt, o, a[0]), true)
	return null


static func set_exceptWith(rt, o, a: Array) -> Variant:
	_keep(rt, o, _other(rt, o, a[0]), false)
	return null


static func set_symmetricExceptWith(rt, o, a: Array) -> Variant:
	var other := _other(rt, o, a[0])
	if other != null:
		for e: C.Entry in other.m.list(rt).duplicate():
			if not rt.spend():
				break
			if o.m.erase(rt, e.key) == null:
				o.m.put(rt, e.key, null)
	return null


## Je každý prvek x i v y?
static func _inside(rt, x: C.Bag, y: C.Bag) -> bool:
	if x == null or y == null:
		return false
	for e: C.Entry in x.m.list(rt):
		if y.m.find(rt, e.key) == null or not rt.spend():
			return false
	return true


static func set_isSubsetOf(rt, o, a: Array) -> Variant:
	return _inside(rt, o, _other(rt, o, a[0]))


static func set_isSupersetOf(rt, o, a: Array) -> Variant:
	return _inside(rt, _other(rt, o, a[0]), o)


static func set_isProperSubsetOf(rt, o, a: Array) -> Variant:
	var other := _other(rt, o, a[0])
	return _inside(rt, o, other) and other.m.size() > o.m.size()


static func set_isProperSupersetOf(rt, o, a: Array) -> Variant:
	var other := _other(rt, o, a[0])
	return _inside(rt, other, o) and other.m.size() < o.m.size()


static func set_overlaps(rt, o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "other"):
		return null
	for x in rt.all(a[0]):
		if o.m.find(rt, x) != null:
			return true
		if not rt.spend():
			break
	return false


static func set_setEquals(rt, o, a: Array) -> Variant:
	var other := _other(rt, o, a[0])
	return _inside(rt, o, other) and other.m.size() == o.m.size()


static func set_removeWhere(rt, o, a: Array) -> Variant:
	var before: int = o.m.size()
	Lists.keep_only(rt, o, func(x): return rt.call_fn(a[0], [x]) != true)
	return before - o.m.size()


static func set_min(rt, o, _a: Array) -> Variant:
	return o.m.order[0].key if not o.m.order.is_empty() else rt.default_of(o.t.args[0])


static func set_max(rt, o, _a: Array) -> Variant:
	return o.m.order[-1].key if not o.m.order.is_empty() else rt.default_of(o.t.args[0])


static func set_getViewBetween(rt, o, a: Array) -> Variant:
	if rt.compare_by(o.m.cmp, a[0], a[1]) > 0:
		rt.fail("ArgumentException", "Must be less than or equal to upperValue. (Parameter 'lowerValue')", "Dolní mez je větší než horní.", "The lower limit is greater than the upper one.")
		return null
	return _part(rt, o, a[0], true, a[1], true)


static func set_reverse(rt, o, _a: Array) -> Variant:
	var data: Array = rt.all(o)
	data.reverse()
	return rt.new_seq(func(r): return r.iterate(r.new_array(null, data)))


# ---------------------------------------------------------------- množiny Javy

static func jset_new(rt, _o, a: Array) -> Variant:
	return _made(rt, a, C.INSERTED if rt._want.info.name == "LinkedHashSet" else -1)


static func jset_newLinked(rt, _o, a: Array) -> Variant:
	return _made(rt, a, C.INSERTED)


static func jset_newSorted(rt, _o, a: Array) -> Variant:
	var out: Variant = _made(rt, a, C.SORTED)
	if not a.is_empty() and a[0] is C.Bag and a[0].m.mode == C.SORTED and a[0].m.cmp != null:
		out = rt.new_set(null, [], C.SORTED)
		Maps.fill_sorted(rt, out.m, a[0].m.order, a[0].m.cmp)
	return out


static func jset_of(rt, _o, a: Array) -> Variant:
	var data: Array = a[0].a if a.size() == 1 and a[0] is Arr else a
	return _strict(rt, data, false)


static func jset_copyOf(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0]):
		return null
	return a[0] if a[0].has_meta("strict") else _strict(rt, rt.all(a[0]), true)


static func _strict(rt, data: Array, twice: bool) -> Variant:
	var out: C.Bag = rt.new_set(null, [], C.INSERTED)
	for x in data:
		if x == null:
			rt.null_error()
			return null
		if out.m.put(rt, x, null) != null and not twice:
			rt.fail("IllegalArgumentException", "duplicate element: %s" % rt.text(x), "„%s“ je v Set.of dvakrát." % rt.text(x).left(60), "\"%s\" is in Set.of twice." % rt.text(x).left(60))
			return null
	out.ro = true
	out.set_meta("strict", true)
	return out


static func _edge(rt, o: Variant, last: bool, remove := false) -> Variant:
	var data: Array = o.m.list(rt)
	if data.is_empty():
		return null
	var e: C.Entry = data[-1] if last else data[0]
	if remove and Lists.may_change(rt, o):
		o.m.erase(rt, e.key)
	return e.key


static func jset_first(rt, o, _a: Array) -> Variant:
	return _edge(rt, o, false) if o.m.size() > 0 else Lists.no_items(rt, null)


static func jset_last(rt, o, _a: Array) -> Variant:
	return _edge(rt, o, true) if o.m.size() > 0 else Lists.no_items(rt, null)


static func jset_pollFirst(rt, o, _a: Array) -> Variant:
	return _edge(rt, o, false, true)


static func jset_pollLast(rt, o, _a: Array) -> Variant:
	return _edge(rt, o, true, true)


static func jset_floor(rt, o, a: Array) -> Variant:
	return Maps.jmap_floorKey(rt, o, a)


static func jset_ceiling(rt, o, a: Array) -> Variant:
	return Maps.jmap_ceilingKey(rt, o, a)


static func jset_lower(rt, o, a: Array) -> Variant:
	return Maps.jmap_lowerKey(rt, o, a)


static func jset_higher(rt, o, a: Array) -> Variant:
	return Maps.jmap_higherKey(rt, o, a)


static func _part(rt, o: C.Bag, from: Variant, with_from: bool, to: Variant, with_to: bool) -> Variant:
	var out: C.Bag = rt.new_set(null, [], C.SORTED)
	Maps.fill_sorted(rt, out.m, Maps.between(rt, o.m, from, with_from, to, with_to), o.m.cmp)
	return out


static func jset_headSet(rt, o, a: Array) -> Variant:
	return _part(rt, o, null, true, a[0], a.size() > 1 and a[1])


static func jset_tailSet(rt, o, a: Array) -> Variant:
	return _part(rt, o, a[0], a.size() < 2 or a[1], null, true)


static func jset_subSet(rt, o, a: Array) -> Variant:
	return _part(rt, o, a[0], true, a[1], false) if a.size() == 2 else _part(rt, o, a[0], a[1], a[2], a[3])


static func jset_descendingSet(rt, o, _a: Array) -> Variant:
	return Maps.jmap_descendingKeySet(rt, o, [])


static func jset_descendingIterator(rt, o, _a: Array) -> Variant:
	return rt.iterate(rt.new_array(null, Maps.turned(rt, o.m)[0].map(func(e): return e.key)))


static func jset_noneOf(rt, _o, _a: Array) -> Variant:
	return rt.new_set(null, [], C.SORTED)


static func jset_allOf(rt, _o, a: Array) -> Variant:
	var type: Type = rt._want
	return rt.new_set(type, rt.enum_all(a[0].d.info), C.SORTED)


static func jset_enumCopy(rt, _o, a: Array) -> Variant:
	return rt.new_set(null, rt.all(a[0]), C.SORTED) if not Lists.missing(rt, a[0]) else null


static func jset_enumRange(rt, _o, a: Array) -> Variant:
	if a[0].v > a[1].v:
		rt.fail("IllegalArgumentException", "%s > %s" % [rt.text(a[0]), rt.text(a[1])], "Začátek je za koncem.", "The start is after the end.")
		return null
	return rt.new_set(null, rt.enum_all(a[0].t.info).filter(func(e): return e.v >= a[0].v and e.v <= a[1].v), C.SORTED)


static func jset_enumRest(rt, _o, a: Array) -> Variant:
	var type: Type = rt._want
	return rt.new_set(type, rt.enum_all(type.args[0].info).filter(func(e): return a[0].m.find(rt, e) == null), C.SORTED)


static func jset_enumOf(rt, _o, a: Array) -> Variant:
	return rt.new_set(null, [a[0]] + a[1].a, C.SORTED)

extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce Javy: proudy (Stream), sběrače (Collectors) a souhrny.
## Sběrač je Holder, jehož d má tři funkce: start(rt) -> stav, add(rt, stav, prvek), finish(rt, stav) -> výsledek. Stav je pole.

const C = preload("res://scripts/systems/lang/typed_collections.gd")
const Lists = preload("res://scripts/systems/lang/typed_lib_lists.gd")
const Seqs = preload("res://scripts/systems/lang/typed_lib_sequences.gd")
const Maps = preload("res://scripts/systems/lang/typed_lib_maps.gd")


static func _maybe(rt, v: Variant, type: Type) -> Variant:
	var out: Holder = rt.new_holder("Optional", v)
	out.t = type
	return out


# ---------------------------------------------------------------- zdroje

static func jseq_of(rt, _o, a: Array) -> Variant:
	var many: bool = a.size() == 1 and a[0] is Arr and not (rt._want.args.size() > 0 and rt._want.args[0].kind == ARRAY)
	return Seqs.of_items(rt, a[0].a if many else a)


static func jseq_ofNullable(rt, _o, a: Array) -> Variant:
	return Seqs.of_items(rt, a if a[0] != null else [])


static func jseq_empty(rt, _o, _a: Array) -> Variant:
	return Seqs.of_items(rt, [])


static func jseq_range(rt, _o, a: Array) -> Variant:
	return Seqs.counting(rt, a[0], a[1] - a[0])


static func jseq_rangeClosed(rt, _o, a: Array) -> Variant:
	return Seqs.counting(rt, a[0], a[1] - a[0] + 1)


static func _endless(rt, x: Variant, f: Variant, limit: Variant, made: bool) -> Variant:
	return rt.new_seq(func(_r):
		var out := C.Endless.new()
		out.x = x
		out.f = f
		out.limit = limit
		out.made = made
		return out)


static func jseq_iterate(rt, _o, a: Array) -> Variant:
	return _endless(rt, a[0], a[1], null, false)


static func jseq_iterateWhile(rt, _o, a: Array) -> Variant:
	return _endless(rt, a[0], a[2], a[1], false)


static func jseq_generate(rt, _o, a: Array) -> Variant:
	return _endless(rt, null, a[0], null, true)


static func jseq_concatOf(rt, _o, a: Array) -> Variant:
	return Seqs.joined(rt, [a[0], a[1]]) if Seqs.use(rt, a[0]) and Seqs.use(rt, a[1]) else null


# ---------------------------------------------------------------- mezikroky

static func jseq_itself(_rt, o, _a: Array) -> Variant:
	return o


static func jseq_boxed(rt, o, _a: Array) -> Variant:
	return rt.lazy(o, func(src): return src) if Seqs.use(rt, o) else null


static func jseq_asDoubleStream(rt, o, _a: Array) -> Variant:
	return Seqs.seq_select(rt, o, [rt.native_fn(func(_r, x): return float(x[0]), rt.L.object_t)])


static func jseq_distinct(rt, o, _a: Array) -> Variant:
	return Seqs.fresh(rt, o) if Seqs.use(rt, o) else null


static func jseq_sorted(rt, o, a: Array) -> Variant:
	if not Seqs.use(rt, o):
		return null
	return rt.later(o, func(r):
		var data := Lists.copy_of(r, o)
		if not r._failed:
			r.sort_items(data, a[0] if not a.is_empty() else null)
		return data)


static func _natural(rt, n: int) -> bool:
	if n < 0:
		rt.fail("IllegalArgumentException", str(n), "Počet nesmí být záporný.", "The count must not be negative.")
	return n >= 0


static func jseq_limit(rt, o, a: Array) -> Variant:
	return Seqs.seq_take(rt, o, a) if _natural(rt, a[0]) else null


static func jseq_skip(rt, o, a: Array) -> Variant:
	return Seqs.seq_skip(rt, o, a) if _natural(rt, a[0]) else null


static func jseq_takeWhile(rt, o, a: Array) -> Variant:
	return Seqs.seq_takeWhile(rt, o, a)


static func jseq_peek(rt, o, a: Array) -> Variant:
	if not Seqs.use(rt, o):
		return null
	return rt.lazy(o, func(src):
		var out := C.Peek.new()
		out.src = src
		out.f = a[0]
		return out)


static func jseq_iterator(rt, o, _a: Array) -> Variant:
	return rt.iterate(o) if Seqs.use(rt, o) else null


# ---------------------------------------------------------------- výsledky

static func jseq_forEach(rt, o, a: Array) -> Variant:
	if Seqs.use(rt, o):
		Seqs.walk(rt, o, func(x):
			rt.call_fn(a[0], [x])
			return false)
	return null


static func jseq_noneMatch(rt, o, a: Array) -> Variant:
	var any: Variant = Seqs.seq_any(rt, o, a)
	return not any if any != null else null


static func jseq_count(rt, o, _a: Array) -> Variant:
	return Seqs.seq_count(rt, null, [o]) if Seqs.use(rt, o) else null


static func jseq_toList(rt, o, _a: Array) -> Variant:
	var type: Type = rt._want
	return rt.new_list(type, Lists.copy_of(rt, o), 2) if Seqs.use(rt, o) else null


static func jseq_toArray(rt, o, a: Array) -> Variant:
	var type: Type = rt._want
	if not Seqs.use(rt, o):
		return null
	var data := Lists.copy_of(rt, o)
	if not a.is_empty() and not rt._failed:
		var made: Variant = rt.call_fn(a[0], [data.size()])
		if made == null:
			return null
		type = made.t
	return rt.new_array(type if type != null and type.kind == ARRAY else rt.L.array(rt.L.object_t), data)


static func jseq_reduce(rt, o, a: Array) -> Variant:
	var type: Type = rt._want
	if not Seqs.use(rt, o):
		return null
	if a.size() > 1:
		return Seqs.seq_fold(rt, null, [o, a[0], a[1]])
	return _maybe(rt, _reduced(rt, o, a[0]), type)


## Spojí prvky po dvou. null = proud byl prázdný.
static func _reduced(rt, source: Variant, f: Variant) -> Variant:
	var state := []
	Seqs.walk(rt, source, func(x):
		state.assign([x if state.is_empty() else rt.call_fn(f, [state[0], x])])
		return false)
	return state[0] if not state.is_empty() and not rt._failed else null


static func _best(rt, o: Variant, a: Array, side: int) -> Variant:
	var type: Type = rt._want
	if not Seqs.use(rt, o):
		return null
	return _maybe(rt, _best_of(rt, o, a[0] if not a.is_empty() else null, side), type)


static func _best_of(rt, source: Variant, by: Variant, side: int) -> Variant:
	var state := []
	Seqs.walk(rt, source, func(x):
		if state.is_empty() or _better(rt, by, x, state[0], side):
			state.assign([x])
		return false)
	if not state.is_empty() and state[0] == null:
		rt.null_error()
	return state[0] if not state.is_empty() and not rt._failed else null


static func _better(rt, by: Variant, x: Variant, best: Variant, side: int) -> bool:
	var c: int = rt.compare_by(by, best, x)
	return c > 0 if side < 0 else c < 0


static func jseq_min(rt, o, a: Array) -> Variant:
	return _best(rt, o, a, -1)


static func jseq_max(rt, o, a: Array) -> Variant:
	return _best(rt, o, a, 1)


static func jseq_findFirst(rt, o, _a: Array) -> Variant:
	var type: Type = rt._want
	if not Seqs.use(rt, o):
		return null
	var hit := [false, null]
	Seqs.walk(rt, o, func(x):
		hit.assign([true, x])
		return true)
	if hit[0] and hit[1] == null:
		rt.null_error()
	return _maybe(rt, hit[1], type)


static func jseq_sumInt(rt, o, _a: Array) -> Variant:
	var sum: Variant = jseq_sumLong(rt, o, [])
	return wrap32(sum) if sum != null else null


static func jseq_sumLong(rt, o, _a: Array) -> Variant:
	if not Seqs.use(rt, o):
		return null
	var sum := [0]
	Seqs.walk(rt, o, func(x):
		sum[0] += x
		return false)
	return sum[0]


## Součet s opravou zaokrouhlovací chyby, stejný jako v Javě. state: [součet, oprava, prostý součet, počet]
static func _add_exactly(state: Array, x: float) -> void:
	var y: float = x - state[1]
	var sum: float = state[0] + y
	state[1] = (sum - state[0]) - y
	state[0] = sum
	state[2] += x
	state[3] += 1


static func _final_sum(state: Array) -> float:
	var out: float = state[0] - state[1]
	return state[2] if is_nan(out) and is_inf(state[2]) else out


static func _double_sum(rt, source: Variant) -> Array:
	var state := [0.0, 0.0, 0.0, 0]
	Seqs.walk(rt, source, func(x):
		_add_exactly(state, float(x))
		return false)
	return state


static func jseq_sumDouble(rt, o, _a: Array) -> Variant:
	return _final_sum(_double_sum(rt, o)) if Seqs.use(rt, o) else null


static func jseq_average(rt, o, _a: Array) -> Variant:
	var type: Type = rt._want
	if not Seqs.use(rt, o):
		return null
	var whole := [0, 0, true]
	var state := [0.0, 0.0, 0.0, 0]
	Seqs.walk(rt, o, func(x):
		if x is int:
			whole[0] += x
			whole[1] += 1
		else:
			_add_exactly(state, x)
		return false)
	if whole[1] > 0:
		return _maybe(rt, float(whole[0]) / whole[1], type)
	return _maybe(rt, _final_sum(state) / state[3] if state[3] > 0 else null, type)


# ---------------------------------------------------------------- souhrny

static func _stats(rt, data: Array, name: String) -> Variant:
	var out: Holder = rt.new_holder(name, data)
	if name != "DoubleSummaryStatistics":
		var sum := 0
		for x in data:
			sum += x
		var top := 2147483647 if name == "IntSummaryStatistics" else 9223372036854775807
		out.e = [sum, data.min() if not data.is_empty() else top, data.max() if not data.is_empty() else -top - 1, float(sum) / data.size() if not data.is_empty() else 0.0]
		return out
	var state := [0.0, 0.0, 0.0, 0]
	for x in data:
		_add_exactly(state, x)
	var total := _final_sum(state)
	out.e = [total, data.min() if not data.is_empty() else INF, data.max() if not data.is_empty() else -INF, total / data.size() if not data.is_empty() else 0.0]
	return out


static func jseq_summaryStatistics(rt, o, _a: Array) -> Variant:
	var name: String = rt._want.info.name
	return _stats(rt, Lists.copy_of(rt, o), name) if Seqs.use(rt, o) else null


static func stats_getSum(_rt, o, _a: Array) -> Variant:
	return o.e[0]


static func stats_getMin(_rt, o, _a: Array) -> Variant:
	return o.e[1]


static func stats_getMax(_rt, o, _a: Array) -> Variant:
	return o.e[2]


static func stats_getAverage(_rt, o, _a: Array) -> Variant:
	return o.e[3]


static func stats_getCount(_rt, o, _a: Array) -> Variant:
	return o.d.size()


# ---------------------------------------------------------------- sběrače

static func _collector(rt, start: Callable, add: Callable, finish: Callable) -> Variant:
	return rt.new_holder("", [start, add, finish])


## Typ výsledku sběrače, když ho překladač zná.
static func _result(rt) -> Type:
	return rt._want.args[2] if rt._want != null and rt._want.args.size() > 2 and rt._want.args[2].kind == CLASS else null


static func jseq_collect(rt, o, a: Array) -> Variant:
	if not Seqs.use(rt, o):
		return null
	var work: Array = a[0].d
	var state: Array = work[0].call(rt)
	Seqs.walk(rt, o, func(x):
		work[1].call(rt, state, x)
		return false)
	return work[2].call(rt, state) if not rt._failed else null


## Sběrač do pole, které finish změní ve výsledek.
static func _gathering(rt, f: Variant, finish: Callable) -> Variant:
	return _collector(rt, func(_r): return [], func(r, state, x):
		state.append(x if f == null else r.call_fn(f, [x]))
		r.reserve(1), finish)


static func _list_of(rt, type: Type, ro: int) -> Variant:
	return _gathering(rt, null, func(r, state): return r.new_list(type if type != null else r.L.make(r.L.info("List"), [r.L.object_t]), state, ro))


static func coll_toList(rt, _o, _a: Array) -> Variant:
	return _list_of(rt, _result(rt), 0)


static func coll_toUnmodifiableList(rt, _o, _a: Array) -> Variant:
	return _list_of(rt, _result(rt), 2)


static func coll_toSet(rt, _o, _a: Array) -> Variant:
	var type := _result(rt)
	return _collector(rt, func(r): return [r.new_set(type if type != null else r.L.make(r.L.info("Set"), [r.L.object_t]))],
		func(r, state, x): state[0].m.put(r, x, null), func(_r, state): return state[0])


static func coll_toCollection(rt, _o, a: Array) -> Variant:
	return _collector(rt, func(r): return [r.call_fn(a[0], [])], func(r, state, x): Lists.append(r, state[0].ext.base if state[0] is Obj else state[0], x), func(_r, state): return state[0])


static func coll_joining(rt, _o, a: Array) -> Variant:
	var separator: String = rt.text(a[0]) if not a.is_empty() else ""
	return _collector(rt, func(_r): return [PackedStringArray(), 0], func(r, state, x):
		state[0].append(r.text(x))
		state[1] += state[0][-1].length() + separator.length()
		if state[1] > r.MAX_TEXT:
			r.too_long(), func(_r, state): return JStr.new((a[1] if a.size() > 1 else "") + separator.join(state[0]) + (a[2] if a.size() > 1 else "")))


static func coll_counting(rt, _o, _a: Array) -> Variant:
	return _collector(rt, func(_r): return [0], func(_r, state, _x): state[0] += 1, func(_r, state): return state[0])


static func _summing(rt, f: Variant, short: bool) -> Variant:
	return _collector(rt, func(_r): return [0], func(r, state, x):
		var v: Variant = r.call_fn(f, [x])
		if v != null:
			state[0] += v, func(_r, state): return wrap32(state[0]) if short else state[0])


static func coll_summingInt(rt, _o, a: Array) -> Variant:
	return _summing(rt, a[0], true)


static func coll_summingLong(rt, _o, a: Array) -> Variant:
	return _summing(rt, a[0], false)


static func _exact(rt, f: Variant, finish: Callable) -> Variant:
	return _collector(rt, func(_r): return [0.0, 0.0, 0.0, 0], func(r, state, x):
		var v: Variant = r.call_fn(f, [x])
		if v != null:
			_add_exactly(state, float(v)), finish)


static func coll_summingDouble(rt, _o, a: Array) -> Variant:
	return _exact(rt, a[0], func(_r, state): return _final_sum(state))


static func coll_averaging(rt, _o, a: Array) -> Variant:
	return _exact(rt, a[0], func(_r, state): return _final_sum(state) / state[3] if state[3] > 0 else 0.0)


static func _extreme(rt, by: Variant, side: int) -> Variant:
	var type := _result(rt)
	return _collector(rt, func(_r): return [], func(r, state, x):
		if state.is_empty() or _better(r, by, x, state[0], side):
			state.assign([x]), func(r, state): return _maybe(r, state[0] if not state.is_empty() else null, type if type != null else r.L.make(r.L.info("Optional"), [r.L.object_t])))


static func coll_minBy(rt, _o, a: Array) -> Variant:
	return _extreme(rt, a[0], -1)


static func coll_maxBy(rt, _o, a: Array) -> Variant:
	return _extreme(rt, a[0], 1)


static func coll_mapping(rt, _o, a: Array) -> Variant:
	var next: Array = a[1].d
	return _collector(rt, next[0], func(r, state, x):
		var v: Variant = r.call_fn(a[0], [x])
		if not r._failed:
			next[1].call(r, state, v), next[2])


static func coll_filtering(rt, _o, a: Array) -> Variant:
	var next: Array = a[1].d
	return _collector(rt, next[0], func(r, state, x):
		if r.call_fn(a[0], [x]) == true:
			next[1].call(r, state, x), next[2])


static func coll_flatMapping(rt, _o, a: Array) -> Variant:
	var next: Array = a[1].d
	return _collector(rt, next[0], func(r, state, x):
		var made: Variant = r.call_fn(a[0], [x])
		if made != null and Seqs.use(r, made):
			Seqs.walk(r, made, func(y):
				next[1].call(r, state, y)
				return false), next[2])


static func coll_reducing(rt, _o, a: Array) -> Variant:
	return _collector(rt, func(_r): return [a[0]], func(r, state, x): state[0] = r.call_fn(a[1], [state[0], x]), func(_r, state): return state[0])


static func coll_collectingAndThen(rt, _o, a: Array) -> Variant:
	var next: Array = a[0].d
	return _collector(rt, next[0], next[1], func(r, state): return r.call_fn(a[1], [next[2].call(r, state)]))


static func coll_teeing(rt, _o, a: Array) -> Variant:
	var x: Array = a[0].d
	var y: Array = a[1].d
	return _collector(rt, func(r): return [x[0].call(r), y[0].call(r)], func(r, state, v):
		x[1].call(r, state[0], v)
		y[1].call(r, state[1], v), func(r, state): return r.call_fn(a[2], [x[2].call(r, state[0]), y[2].call(r, state[1])]))


static func coll_summarizing(rt, _o, a: Array) -> Variant:
	var type := _result(rt)
	var name: String = type.info.name if type != null else "IntSummaryStatistics"
	return _gathering(rt, a[0], func(r, state): return _stats(r, state, name))


# ---------------------------------------------------------------- sběrače do mapy

static func _new_map(rt, type: Type, mode := -1) -> Variant:
	return rt.new_map(type if type != null else rt.L.make(rt.L.info("Map"), [rt.L.object_t, rt.L.object_t]), mode)


static func _grouping(rt, f: Variant, next: Array, start: Callable) -> Variant:
	return _collector(rt, start, func(r, state, x):
		var k: Variant = r.call_fn(f, [x])
		if r._failed:
			return
		if k == null:
			r.fail("NullPointerException", "element cannot be mapped to a null key", "Klíč skupiny je null.", "The key of the group is null.")
			return
		var m: C.Table = _table(state[0])
		m.widen()
		var e: C.Entry = m.find(r, k)
		if e == null:
			m.put(r, k, next[0].call(r), false)
			e = m.find(r, k)
		if e != null:
			next[1].call(r, e.value, x), func(r, state):
		for e: C.Entry in _table(state[0]).list(r):
			e.value = next[2].call(r, e.value)
		return state[0])


static func _table(map: Variant) -> C.Table:
	return map.ext.base.m if map is Obj else map.m


static func coll_groupingBy(rt, o, a: Array) -> Variant:
	var type := _result(rt)
	return _grouping(rt, a[0], a[1].d if a.size() > 1 else _default_list(rt, o, type), func(r): return [_new_map(r, type)])


## groupingBy bez dalšího sběrače dělá seznamy.
static func _default_list(rt, _o, type: Type) -> Array:
	var item: Type = type.args[1] if type != null and type.args.size() > 1 and type.args[1].kind == CLASS else null
	return _list_of(rt, item, 0).d


static func coll_groupingInto(rt, _o, a: Array) -> Variant:
	return _grouping(rt, a[0], a[2].d, func(r): return [r.call_fn(a[1], [])])


static func coll_partitioningBy(rt, o, a: Array) -> Variant:
	var type := _result(rt)
	var next: Array = a[1].d if a.size() > 1 else _default_list(rt, o, type)
	return _grouping(rt, a[0], next, func(r):
		var map: C.MapOf = _new_map(r, type, C.INSERTED)
		map.m.put(r, false, next[0].call(r))
		map.m.put(r, true, next[0].call(r))
		return [map])


static func coll_toMap(rt, _o, a: Array) -> Variant:
	var type := _result(rt)
	return _collector(rt, func(r): return [r.call_fn(a[3], []) if a.size() > 3 else _new_map(r, type)], func(r, state, x):
		var k: Variant = r.call_fn(a[0], [x])
		var v: Variant = r.call_fn(a[1], [x])
		if r._failed or state[0] == null:
			return
		if v == null:
			r.null_error()
			return
		var map: Variant = state[0].ext.base if state[0] is Obj else state[0]
		if a.size() > 2:
			Maps.jmap_merge(r, map, [k, v, a[2]])
			return
		var e: C.Entry = map.m.find(r, k)
		if e == null:
			map.m.put(r, k, v)
		else:
			r.fail("IllegalStateException", "Duplicate key %s (attempted merging values %s and %s)" % [r.text(k), r.text(e.value), r.text(v)], "Klíč „%s“ je v proudu dvakrát." % r.text(k).left(60), "The key \"%s\" is in the stream twice." % r.text(k).left(60),
				"Přidej třetí argument, který hodnoty spojí: (a, b) -> a + b.", "Add a third argument that merges the values: (a, b) -> a + b."), func(_r, state): return state[0])

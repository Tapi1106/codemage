extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: LINQ a společné mezikroky proudů.
## V C# je zdroj první argument, v Javě objekt před tečkou, _all_of obojí srovná.

const C = preload("res://scripts/systems/lang/typed_collections.gd")
const Lists = preload("res://scripts/systems/lang/typed_lib_lists.gd")
const Maps = preload("res://scripts/systems/lang/typed_lib_maps.gd")
const Decimal = preload("res://scripts/systems/lang/typed_decimal.gd")
const Big = Decimal.Big


## Argumenty se zdrojem na začátku. Prázdné pole = chyba. Proud Javy se tím spotřebuje.
static func _all_of(rt, o: Variant, a: Array) -> Array:
	if o == null:
		return a if not Lists.missing(rt, a[0], "source") else []
	return [o] + a if use(rt, o) else []


static func use(rt, stream: Variant) -> bool:
	if stream.used:
		rt.fail("IllegalStateException", "stream has already been operated upon or closed", "Proud už byl jednou použitý.", "The stream was already used.", "Vytvoř nový proud, znovu projít nejde.", "Create a new stream, it cannot be walked twice.")
		return false
	stream.used = true
	return true


static func _nothing(rt, message := "Sequence contains no elements") -> Variant:
	rt.fail("InvalidOperationException", message, "Posloupnost je prázdná, nebo nic podmínce neodpovídá.", "The sequence is empty or nothing fits the condition.", "Použij variantu s OrDefault, nebo nejdřív Any().", "Use the OrDefault version or check Any() first.")
	return null


# ---------------------------------------------------------------- zdroje

static func seq_range(rt, _o, a: Array) -> Variant:
	if a[1] < 0 or a[0] + a[1] - 1 > 2147483647:
		rt.fail("ArgumentOutOfRangeException", "Specified argument was out of the range of valid values. (Parameter 'count')", "Počet je mimo rozsah.", "The count is out of range.")
		return null
	return counting(rt, a[0], a[1])


static func counting(rt, from: int, count: int) -> Variant:
	return rt.new_seq(func(_r):
		var out := C.Counting.new()
		out.i = from
		out.left = count
		return out)


static func seq_repeat(rt, _o, a: Array) -> Variant:
	if a[1] < 0:
		rt.fail("ArgumentOutOfRangeException", "Specified argument was out of the range of valid values. (Parameter 'count')", "Počet nesmí být záporný.", "The count must not be negative.")
		return null
	return rt.new_seq(func(_r):
		var out := C.Repeat.new()
		out.x = a[0]
		out.left = a[1]
		return out)


static func of_items(rt, data: Array) -> Variant:
	return rt.new_seq(func(r): return r.iterate(r.new_array(null, data)))


static func seq_empty(rt, _o, _a: Array) -> Variant:
	return of_items(rt, [])


static func seq_stream(rt, o, a: Array) -> Variant:
	var source: Variant = o if o != null else a[0]
	if Lists.missing(rt, source):
		return null
	return rt.new_seq(func(r): return r.iterate(source))


static func seq_streamPart(rt, _o, a: Array) -> Variant:
	if a[1] < 0 or a[2] > a[0].a.size() or a[1] > a[2]:
		rt.fail("ArrayIndexOutOfBoundsException", "Array index out of range: %d" % a[2], "Část sahá mimo pole.", "The part reaches outside the array.")
		return null
	return of_items(rt, a[0].a.slice(a[1], a[2]))


static func seq_asEnumerable(_rt, _o, a: Array) -> Variant:
	return a[0]


# ---------------------------------------------------------------- mezikroky

## Mezikrok s jednou funkcí.
static func _step(rt, x: Array, out_class: GDScript, i := 0) -> Variant:
	if x.is_empty():
		return null
	var f: Variant = x[1] if x.size() > 1 and not x[1] is int else null
	return rt.lazy(x[0], func(src):
		var out = out_class.new()
		out.src = src
		out.f = f
		out.i = i
		return out)


static func seq_where(rt, o, a: Array) -> Variant:
	return _step(rt, _all_of(rt, o, a), C.Where)


static func seq_select(rt, o, a: Array) -> Variant:
	return _step(rt, _all_of(rt, o, a), C.Select)


static func _numbered(rt, a: Array, out_class: GDScript) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	return rt.lazy(a[0], func(src):
		var out = out_class.new()
		out.src = src
		out.f = a[1]
		out.numbered = true
		return out)


static func seq_whereIndex(rt, _o, a: Array) -> Variant:
	return _numbered(rt, a, C.Where)


static func seq_selectIndex(rt, _o, a: Array) -> Variant:
	return _numbered(rt, a, C.Select)


static func seq_selectMany(rt, o, a: Array) -> Variant:
	return _step(rt, _all_of(rt, o, a), C.SelectMany)


static func seq_selectManyWith(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	return rt.lazy(a[0], func(src):
		var out := C.SelectMany.new()
		out.src = src
		out.f = a[1]
		out.with = a[2]
		return out)


static func seq_take(rt, o, a: Array) -> Variant:
	return _step(rt, _all_of(rt, o, a), C.Take, a[-1])


static func seq_skip(rt, o, a: Array) -> Variant:
	return _step(rt, _all_of(rt, o, a), C.Skip, a[-1])


static func seq_takeRange(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	return rt.later(a[0], func(r):
		var data: Array = r.all(a[0])
		var d: Array = a[1].d
		var from: int = clampi(data.size() - d[0] if d[1] else d[0], 0, data.size())
		var to: int = clampi(data.size() - d[2] if d[3] else d[2], 0, data.size())
		return data.slice(from, maxi(from, to)))


static func seq_takeLast(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	return rt.later(a[0], func(r):
		var data: Array = r.all(a[0])
		return data.slice(maxi(data.size() - maxi(a[1], 0), 0)))


static func seq_skipLast(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	return rt.later(a[0], func(r):
		var data: Array = r.all(a[0])
		return data.slice(0, maxi(data.size() - maxi(a[1], 0), 0)))


static func seq_takeWhile(rt, o, a: Array) -> Variant:
	return _step(rt, _all_of(rt, o, a), C.While)


static func seq_skipWhile(rt, o, a: Array) -> Variant:
	var x := _all_of(rt, o, a)
	if x.is_empty():
		return null
	return rt.lazy(x[0], func(src):
		var out := C.While.new()
		out.src = src
		out.f = x[1]
		out.skip = true
		return out)


## Prvky bez opakování. key je funkce klíče, same porovnávač C#.
static func fresh(rt, source: Variant, key: Variant = null, same: Variant = null) -> Variant:
	return rt.lazy(source, func(src):
		var out := C.Fresh.new()
		out.src = src
		out.f = key
		out.seen = rt.new_table(C.INSERTED)
		out.seen.same = same
		return out)


static func seq_distinct(rt, o, a: Array) -> Variant:
	var x := _all_of(rt, o, a)
	return fresh(rt, x[0], null, x[1] if x.size() > 1 else null) if not x.is_empty() else null


static func seq_distinctBy(rt, _o, a: Array) -> Variant:
	return fresh(rt, a[0], a[1]) if not Lists.missing(rt, a[0], "source") else null


static func joined(rt, sources: Array) -> Variant:
	var deepest: Variant = sources[0]
	for s in sources:
		if s is C.Seq and (not deepest is C.Seq or s.depth > deepest.depth):
			deepest = s
	return rt.layered(deepest, rt.new_seq(func(_r):
		var out := C.Joined.new()
		out.from = sources
		return out))


static func _two(rt, a: Array) -> bool:
	return not Lists.missing(rt, a[0], "first") and not Lists.missing(rt, a[1], "second")


static func seq_concat(rt, _o, a: Array) -> Variant:
	return joined(rt, [a[0], a[1]]) if _two(rt, a) else null


static func seq_append(rt, _o, a: Array) -> Variant:
	return joined(rt, [a[0], rt.new_array(null, [a[1]])]) if not Lists.missing(rt, a[0], "source") else null


static func seq_prepend(rt, _o, a: Array) -> Variant:
	return joined(rt, [rt.new_array(null, [a[1]]), a[0]]) if not Lists.missing(rt, a[0], "source") else null


static func seq_union(rt, _o, a: Array) -> Variant:
	return fresh(rt, joined(rt, [a[0], a[1]]), null, a[2] if a.size() > 2 else null) if _two(rt, a) else null


static func seq_unionBy(rt, _o, a: Array) -> Variant:
	return fresh(rt, joined(rt, [a[0], a[1]]), a[2]) if _two(rt, a) else null


static func _table_of(rt, source: Variant, same: Variant = null) -> C.Table:
	var out: C.Table = rt.new_table(C.INSERTED)
	out.same = same
	for x in rt.all(source):
		out.put(rt, x, null)
		if not rt.spend():
			break
	return out


static func seq_intersect(rt, _o, a: Array) -> Variant:
	return _common(rt, a, null, a[2] if a.size() > 2 else null)


static func seq_intersectBy(rt, _o, a: Array) -> Variant:
	return _common(rt, a, a[2], null)


static func _common(rt, a: Array, key: Variant, same: Variant) -> Variant:
	if not _two(rt, a):
		return null
	return rt.lazy(a[0], func(src):
		var out := C.Common.new()
		out.src = src
		out.f = key
		out.other = _table_of(rt, a[1], same)
		return out)


static func seq_except(rt, _o, a: Array) -> Variant:
	return _without(rt, a, null, a[2] if a.size() > 2 else null)


static func seq_exceptBy(rt, _o, a: Array) -> Variant:
	return _without(rt, a, a[2], null)


static func _without(rt, a: Array, key: Variant, same: Variant) -> Variant:
	if not _two(rt, a):
		return null
	return rt.lazy(a[0], func(src):
		var out := C.Fresh.new()
		out.src = src
		out.f = key
		out.seen = _table_of(rt, a[1], same)
		return out)


static func seq_zip(rt, _o, a: Array) -> Variant:
	if not _two(rt, a):
		return null
	var pair: Type = rt._want.args[0]
	return rt.lazy(a[0], func(src):
		var out := C.Zipped.new()
		out.src = src
		out.other = rt.opened(a[1])
		out.f = a[2] if a.size() > 2 else null
		out.pair = pair
		return out)


static func seq_index(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var pair: Type = rt._want.args[0]
	return rt.lazy(a[0], func(src):
		var out := C.Numbered.new()
		out.src = src
		out.pair = pair
		return out)


static func seq_chunk(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	if a[1] < 1:
		rt.fail("ArgumentOutOfRangeException", "Specified argument was out of the range of valid values. (Parameter 'size')", "Velikost části musí být aspoň 1.", "The size of a part must be at least 1.")
		return null
	var pair: Type = rt._want.args[0]
	return rt.lazy(a[0], func(src):
		var out := C.Chunks.new()
		out.src = src
		out.i = a[1]
		out.pair = pair
		return out)


static func seq_defaultIfEmpty(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var other: Variant = a[1] if a.size() > 1 else rt.default_of(rt._want.args[0])
	return rt.lazy(a[0], func(src):
		var out := C.OrDefault.new()
		out.src = src
		out.f = other
		return out)


static func seq_cast(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var type: Type = rt._want.args[0]
	return _step(rt, [a[0], rt.native_fn(func(r, x):
		if x[0] != null and not r.is_type(x[0], type):
			r.bad_cast(x[0], type)
		return x[0])], C.Select)


static func seq_ofType(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var type: Type = rt._want.args[0]
	return _step(rt, [a[0], rt.native_fn(func(r, x): return r.is_type(x[0], type))], C.Where)


static func seq_reverse(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	return rt.later(a[0], func(r):
		var data := Lists.copy_of(r, a[0])
		data.reverse()
		return data)


# ---------------------------------------------------------------- řazení

## levels jsou úrovně řazení [klíč, porovnávač, směr], klíč null = prvek sám.
static func ordered(rt, source: Variant, levels: Array) -> Variant:
	var out = rt.later(source, func(r): return sorted_by(r, Lists.copy_of(r, source), levels))
	out.order = [source, levels]
	return out


static func sorted_by(rt, data: Array, levels: Array) -> Array:
	var rows := []
	for x in data:
		var row := [x]
		for level in levels:
			row.append(x if level[0] == null else rt.call_fn(level[0], [x]))
		rows.append(row)
		if rt._failed or not rt.spend():
			return []
	if levels.size() == 1 and levels[0][1] == null and _numbers(rows):
		return _fast(rt, rows, levels[0][2])
	Lists.sort(rt, rows, rt.native_fn(func(r, x): return _compare_rows(r, x[0], x[1], levels), rt.L.object_t), true)
	return rows.map(func(row): return row[0])


static func _compare_rows(r, x: Array, y: Array, levels: Array) -> int:
	for i in levels.size():
		var c: int = r.compare_by(levels[i][1], x[i + 1], y[i + 1])
		if r._failed:
			return 0
		if c != 0:
			return c if levels[i][2] > 0 else -signi(c)
	return 0


static func _numbers(rows: Array) -> bool:
	for row in rows:
		if not row[1] is int or absi(row[1]) > 1 << 60:
			return false
	return true


## Celá čísla seřadí Godot sám, stejná rozliší pořadí.
static func _fast(rt, rows: Array, side: int) -> Array:
	var keys := []
	for i in rows.size():
		keys.append([rows[i][1] * side, i])
	keys.sort()
	rt.spend(rows.size())
	return keys.map(func(k): return rows[k[1]][0])


static func _order(rt, a: Array, side: int) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	return ordered(rt, a[0], [[a[1], a[2] if a.size() > 2 else null, side]])


static func seq_orderBy(rt, _o, a: Array) -> Variant:
	return _order(rt, a, 1)


static func seq_orderByDescending(rt, _o, a: Array) -> Variant:
	return _order(rt, a, -1)


static func seq_order(rt, _o, a: Array) -> Variant:
	return _order(rt, [a[0], null], 1)


static func seq_orderDescending(rt, _o, a: Array) -> Variant:
	return _order(rt, [a[0], null], -1)


static func _then(rt, a: Array, side: int) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	return ordered(rt, a[0].order[0], a[0].order[1] + [[a[1], a[2] if a.size() > 2 else null, side]])


static func seq_thenBy(rt, _o, a: Array) -> Variant:
	return _then(rt, a, 1)


static func seq_thenByDescending(rt, _o, a: Array) -> Variant:
	return _then(rt, a, -1)


# ---------------------------------------------------------------- seskupení a spojení

## Skupiny v pořadí, v jakém se klíče objevily.
static func grouped(rt, source: Variant, key: Variant, item: Variant, type: Type) -> Array:
	var table: C.Table = rt.new_table(C.INSERTED)
	var out := []
	var it = rt.opened(source)
	while it != null and it.move(rt):
		var k: Variant = rt.call_fn(key, [it.cur])
		var v: Variant = it.cur if item == null else rt.call_fn(item, [it.cur])
		if rt._failed:
			break
		var e: C.Entry = table.find(rt, k)
		if e == null:
			var g := C.Group.new()
			g.key = k
			g.t = type
			g.ro = 2
			rt._heap.append(g)
			table.put(rt, k, g)
			out.append(g)
			g.a.append(v)
		else:
			e.value.a.append(v)
		if not rt.reserve(1):
			break
	return out


static func seq_groupBy(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var type: Type = rt._want.args[0]
	return rt.later(a[0], func(r): return grouped(r, a[0], a[1], a[2] if a.size() > 2 else null, type))


static func seq_groupByResult(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	return rt.later(a[0], func(r):
		return grouped(r, a[0], a[1], null, r.L.object_t).map(func(g): return r.call_fn(a[2], [g.key, g])))


static func seq_countBy(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var type: Type = rt._want.args[0]
	return rt.later(a[0], func(r):
		return grouped(r, a[0], a[1], null, r.L.object_t).map(func(g): return r.new_entry(g.key, g.a.size(), type)))


static func seq_toLookup(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var type: Type = rt._want
	return rt.new_list(type, grouped(rt, a[0], a[1], null, rt.L.make(rt.L.info("IGrouping`2"), type.args)), 2)


static func _matches(rt, a: Array) -> C.Table:
	var table: C.Table = rt.new_table(C.INSERTED)
	for g in grouped(rt, a[1], a[3], null, rt.L.object_t):
		if g.key != null:
			table.put(rt, g.key, g)
	return table


static func seq_join(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "outer") or Lists.missing(rt, a[1], "inner"):
		return null
	return rt.later(a[0], func(r):
		var table := _matches(r, a)
		var out := []
		for x in r.all(a[0]):
			var e: C.Entry = table.find(r, r.call_fn(a[2], [x]))
			if e != null:
				for y in e.value.a:
					out.append(r.call_fn(a[4], [x, y]))
					if not r.reserve(1):
						return out
			if not r.spend():
				break
		return out)


static func seq_groupJoin(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "outer") or Lists.missing(rt, a[1], "inner"):
		return null
	return rt.later(a[0], func(r):
		var table := _matches(r, a)
		var out := []
		for x in r.all(a[0]):
			var e: C.Entry = table.find(r, r.call_fn(a[2], [x]))
			out.append(r.call_fn(a[4], [x, e.value if e != null else r.new_list(r.L.object_t, [], 2)]))
			if not r.reserve(1):
				break
		return out)


# ---------------------------------------------------------------- výsledky

## Projde zdroj a na každý prvek zavolá work(prvek). Vrátí-li true, skončí.
static func walk(rt, source: Variant, work: Callable) -> void:
	var it = rt.iterate(source)
	while it != null and it.move(rt):
		if work.call(it.cur) or rt._failed:
			break
	if it != null:
		rt.dispose_iterator(it)


static func _picked(rt, a: Array, i: int, x: Variant) -> Variant:
	return x if a.size() <= i else rt.call_fn(a[i], [x])


static func _whole_sum(rt, a: Array, wide: bool) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var sum := [0]
	walk(rt, a[0], func(x):
		var v: Variant = _picked(rt, a, 1, x)
		if v == null:
			return false
		var next: int = sum[0] + v
		if Decimal.long_overflow("+", sum[0], v, next) or not wide and not Decimal.in_range(next, "int"):
			rt.overflow()
		sum[0] = next
		return false)
	return sum[0] if not rt._failed else null


static func seq_sumInt(rt, _o, a: Array) -> Variant:
	return _whole_sum(rt, a, false)


static func seq_sumLong(rt, _o, a: Array) -> Variant:
	return _whole_sum(rt, a, true)


## Součet double, float a decimal a počet sečtených hodnot.
static func _sum(rt, a: Array) -> Array:
	var state := [null, 0]
	walk(rt, a[0], func(x):
		var v: Variant = _picked(rt, a, 1, x)
		if v == null or rt._failed:
			return false
		if v is Big:
			state[0] = v if state[0] == null else rt.decimal_op("+", state[0], v)
		else:
			state[0] = (0.0 if state[0] == null else state[0]) + float(v.x if v is Vector3 else v)
		state[1] += 1
		return false)
	return state


static func _as_wanted(rt, v: Variant) -> Variant:
	var name: String = rt._want.name if rt._want.kind != NULLABLE else rt._want.args[0].name
	if v == null:
		return Decimal.of_int(0) if name == "decimal" else (Vector3.ZERO if name == "float" else 0.0)
	return Vector3(v, 0, 0) if name == "float" else v


static func seq_sum(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var type: Type = rt._want
	var state := _sum(rt, a)
	rt._want = type
	return _as_wanted(rt, state[0]) if not rt._failed else null


static func seq_average(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var type: Type = rt._want
	var state := _sum(rt, a)
	if rt._failed:
		return null
	if state[1] == 0:
		return _nothing(rt) if type == null or type.kind != NULLABLE else null
	rt._want = type
	if state[0] is Big:
		return rt.decimal_op("/", state[0], Decimal.of_int(state[1]))
	return _as_wanted(rt, state[0] / state[1])


static func seq_count(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	if a.size() == 1 and not a[0] is C.Seq:
		return rt.size_of(a[0])
	var n := [0]
	walk(rt, a[0], func(x):
		if a.size() == 1 or rt.call_fn(a[1], [x]) == true:
			n[0] += 1
		return false)
	return n[0]


static func seq_any(rt, o, a: Array) -> Variant:
	var x := _all_of(rt, o, a)
	if x.is_empty():
		return null
	var hit := [false]
	walk(rt, x[0], func(v):
		hit[0] = x.size() == 1 or rt.call_fn(x[1], [v]) == true
		return hit[0])
	return hit[0]


static func seq_all(rt, o, a: Array) -> Variant:
	var x := _all_of(rt, o, a)
	if x.is_empty():
		return null
	var ok := [true]
	walk(rt, x[0], func(v):
		ok[0] = rt.call_fn(x[1], [v]) == true
		return not ok[0])
	return ok[0]


## Největší (side 1) nebo nejmenší prvek. by_key vrátí prvek, jinak hodnotu klíče.
static func _best(rt, a: Array, side: int, by_key: bool) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var type: Type = rt._want
	var best := []
	walk(rt, a[0], func(x):
		var k: Variant = _picked(rt, a, 1, x)
		if rt._failed or k == null and not by_key:
			return false
		if best.is_empty() or best[0] == null and k != null or k != null and _wins(rt, k, best[0], side):
			best.assign([k, x])
		return false)
	if rt._failed:
		return null
	if best.is_empty():
		return null if type == null or type.kind == NULLABLE or rt.L.is_ref(type) else _nothing(rt)
	return best[1] if by_key else best[0]


static func _wins(rt, x: Variant, best: Variant, side: int) -> bool:
	if x is float and (is_nan(x) or is_nan(best)):
		return is_nan(x) if side < 0 else is_nan(best) and not is_nan(x)
	return rt.compare(x, best) * side > 0


static func seq_min(rt, _o, a: Array) -> Variant:
	return _best(rt, a, -1, false)


static func seq_max(rt, _o, a: Array) -> Variant:
	return _best(rt, a, 1, false)


static func seq_minBy(rt, _o, a: Array) -> Variant:
	return _best(rt, a, -1, true)


static func seq_maxBy(rt, _o, a: Array) -> Variant:
	return _best(rt, a, 1, true)


## Najde prvek: [našel se?, prvek, bylo jich víc?]
static func _search(rt, a: Array, last: bool, only: bool) -> Array:
	var state := [false, null, false]
	if Lists.missing(rt, a[0], "source"):
		return state
	var f: Variant = a[1] if a.size() > 1 and a[1] is Fn else null
	walk(rt, a[0], func(x):
		if f != null and rt.call_fn(f, [x]) != true:
			return false
		if only and state[0]:
			state[2] = true
			return true
		state[0] = true
		state[1] = x
		return not last and not only)
	return state


static func _or_error(rt, a: Array, s: Array) -> Variant:
	if rt._failed:
		return null
	if s[2]:
		return _nothing(rt, "Sequence contains more than one %selement" % ("matching " if a.size() > 1 else ""))
	return s[1] if s[0] else _nothing(rt, "Sequence contains no %s" % ("matching element" if a.size() > 1 else "elements"))


static func _or_default(rt, a: Array, s: Array, type: Type) -> Variant:
	if s[2]:
		return _or_error(rt, a, s)
	return s[1] if s[0] or rt._failed else rt.default_of(type)


static func seq_first(rt, _o, a: Array) -> Variant:
	return _or_error(rt, a, _search(rt, a, false, false))


static func seq_last(rt, _o, a: Array) -> Variant:
	return _or_error(rt, a, _search(rt, a, true, false))


static func seq_single(rt, _o, a: Array) -> Variant:
	return _or_error(rt, a, _search(rt, a, false, true))


static func seq_firstOrDefault(rt, _o, a: Array) -> Variant:
	var type: Type = rt._want
	return _or_default(rt, a, _search(rt, a, false, false), type)


static func seq_firstOr(rt, _o, a: Array) -> Variant:
	var s := _search(rt, a.slice(0, -1), false, false)
	return s[1] if s[0] else a[-1]


static func seq_lastOr(rt, _o, a: Array) -> Variant:
	var s := _search(rt, a.slice(0, -1), true, false)
	return s[1] if s[0] else a[-1]


static func seq_singleOr(rt, _o, a: Array) -> Variant:
	var s := _search(rt, a.slice(0, -1), false, true)
	return _or_error(rt, a.slice(0, -1), s) if s[2] else (s[1] if s[0] else a[-1])


static func seq_lastOrDefault(rt, _o, a: Array) -> Variant:
	var type: Type = rt._want
	return _or_default(rt, a, _search(rt, a, true, false), type)


static func seq_singleOrDefault(rt, _o, a: Array) -> Variant:
	var type: Type = rt._want
	return _or_default(rt, a, _search(rt, a, false, true), type)


static func _at(rt, a: Array) -> Array:
	var state := [false, null, a[1]]
	if Lists.missing(rt, a[0], "source") or a[1] < 0:
		return state
	if a[0] is Arr or a[0] is Lst and not a[0] is C.Pile:
		return [a[1] < a[0].a.size(), a[0].a[a[1]] if a[1] < a[0].a.size() else null]
	walk(rt, a[0], func(x):
		state[0] = state[2] == 0
		state[1] = x
		state[2] -= 1
		return state[0])
	return state


static func seq_elementAt(rt, _o, a: Array) -> Variant:
	var s := _at(rt, a)
	return s[1] if s[0] or rt._failed else Lists.outside(rt, "ArgumentOutOfRangeException", Lists.NOT_IN, a[1], rt.size_of(a[0]))


static func seq_elementAtIndex(rt, o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	if not a[1].d[1]:
		return seq_elementAt(rt, o, [a[0], a[1].d[0]])
	var data: Array = rt.all(a[0])
	var at: int = data.size() - a[1].d[0]
	if rt._failed:
		return null
	return data[at] if at >= 0 and at < data.size() else Lists.outside(rt, "ArgumentOutOfRangeException", "Specified argument was out of the range of valid values. (Parameter 'index')", at, data.size())


static func seq_elementAtOrDefault(rt, _o, a: Array) -> Variant:
	var type: Type = rt._want
	var s := _at(rt, a)
	return s[1] if s[0] else rt.default_of(type)


static func seq_aggregate(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var state := []
	walk(rt, a[0], func(x):
		state.assign([x if state.is_empty() else rt.call_fn(a[1], [state[0], x])])
		return false)
	return state[0] if not state.is_empty() or rt._failed else _nothing(rt)


static func seq_fold(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	var state := [a[1]]
	walk(rt, a[0], func(x):
		state[0] = rt.call_fn(a[2], [state[0], x])
		return false)
	return state[0] if a.size() < 4 or rt._failed else rt.call_fn(a[3], [state[0]])


static func seq_contains(rt, _o, a: Array) -> Variant:
	if Lists.missing(rt, a[0], "source"):
		return null
	if not a[0] is C.Seq:
		return Lists.col_contains(rt, a[0], [a[1]])
	var hit := [false]
	walk(rt, a[0], func(x):
		hit[0] = rt.equal(x, a[1])
		return hit[0])
	return hit[0]


static func seq_sequenceEqual(rt, _o, a: Array) -> Variant:
	return rt.same_items(rt.all(a[0]), rt.all(a[1])) if _two(rt, a) else null


static func seq_toList(rt, _o, a: Array) -> Variant:
	var type: Type = rt._want
	return rt.new_list(type, Lists.copy_of(rt, a[0])) if not Lists.missing(rt, a[0], "source") else null


static func seq_toArray(rt, _o, a: Array) -> Variant:
	var type: Type = rt._want
	return rt.new_array(type if type.kind == ARRAY else rt.L.array(type), Lists.copy_of(rt, a[0])) if not Lists.missing(rt, a[0], "source") else null


static func seq_toHashSet(rt, _o, a: Array) -> Variant:
	var type: Type = rt._want
	return rt.new_set(type, rt.all(a[0]).duplicate()) if not Lists.missing(rt, a[0], "source") else null


static func seq_toDictionary(rt, _o, a: Array) -> Variant:
	var out: C.MapOf = rt.new_map(null)
	if Lists.missing(rt, a[0], "source"):
		return null
	walk(rt, a[0], func(x):
		var k: Variant = rt.call_fn(a[1], [x])
		var v: Variant = _picked(rt, a, 2, x)
		if not rt._failed:
			Maps.map_add(rt, out, [k, v])
		return false)
	return out


static func seq_toDictionaryPairs(rt, _o, a: Array) -> Variant:
	var out: C.MapOf = rt.new_map(null)
	if Lists.missing(rt, a[0], "source"):
		return null
	walk(rt, a[0], func(x):
		Maps.map_add(rt, out, x.a if x is Tup else [x.key, x.value])
		return false)
	return out

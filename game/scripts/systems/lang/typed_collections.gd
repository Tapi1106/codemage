extends "res://scripts/systems/lang/typed_steps.gd"
## Práce s kolekcemi C# a Javy: procházení, klíče slovníků, řazení, text a rovnost.


## Knihovní metoda rozhraní, kterou provádí hráčova třída.
func call_library_named(owner: String, name: String, o: Variant, args: Array = []) -> Variant:
	var known: Dictionary = _found.get_or_add(owner, {})
	if not known.has(name):
		known[name] = L.members(L.info(owner)).methods[name][0]
	return call_method(known[name], o, args)


func current_of(o: Variant) -> Variant:
	if o is Iter:
		return o.cur
	var info: V.Info = o.t.info
	while info != null:
		var f: V.Field = info.fields.get("Current")
		if f != null:
			return o.f[f.slot] if f.slot >= 0 else call_method(f.getter, o, [])
		info = info.base.info if info.base != null else null
	return call_method(L.members(L.info("IEnumerator")).fields.Current.getter, o, [])


func changed_inside() -> void:
	if java:
		fail("ConcurrentModificationException", null, "Kolekce se během procházení změnila.", "The collection was changed while it was being walked.",
			"Mazání udělej přes removeIf, iterátor, nebo až po cyklu.", "Use removeIf, an iterator, or change it after the loop.")
	else:
		fail("InvalidOperationException", "Collection was modified; enumeration operation may not execute.", "Kolekce se během foreach změnila.",
			"The collection was changed during foreach.", "Změny udělej až po cyklu, nebo procházej kopii (ToList()).", "Change it after the loop or walk a copy (ToList()).")


func read_only_error() -> void:
	if java:
		fail("UnsupportedOperationException", null, "Tahle kolekce se nedá měnit.", "This collection cannot be changed.", "Vytvoř kopii: new ArrayList<>(…).", "Make a copy: new ArrayList<>(…).")
	else:
		fail("NotSupportedException", "Collection is read-only.", "Tahle kolekce se nedá měnit.", "This collection cannot be changed.", "Vytvoř kopii: new List<…>(…).", "Make a copy: new List<…>(…).")


## Připraví procházení čehokoli, co procházet jde.
func iterate(source: Variant) -> Iter:
	var out: Iter = null
	if source is V.Arr:
		out = ArrayIter.new()
		out.a = source.a
	elif source is V.Lst:
		out = ListIter.new()
		out.list = source
		out.version = source.version
	elif source is Seq:
		out = guarded(source)
	elif source is Iter:
		return source
	elif source is MapOf or source is Bag or source is View:
		out = walk_table(source.m, 2 if source is MapOf else (0 if source is Bag else (2 if source.entries else 1)))
	elif source is String or source is V.JStr:
		out = ArrayIter.new()
		out.a = letters(source if source is String else source.s)
	elif source is Links:
		out = LinkIter.new()
		out.list = source
		out.at = source.first
		out.version = source.version
	elif source is V.Obj or source is V.Fn:
		if source is V.Obj and source.ext.has("base"):
			return iterate(source.ext.base)
		var made: Variant = call_fn(source, []) if source is V.Fn else (call_library_named("Iterable", "iterator", source) if java else user_enumerator(source))
		return as_iterator(made)
	elif source == null:
		null_error()
		return null
	else:
		abort("Tohle procházet nejde.", "This cannot be walked through.")
		return null
	if out != null:
		_heap.append(out)
	return out


func as_iterator(made: Variant) -> Iter:
	if _failed:
		return null
	if made is Iter:
		return made
	if made == null:
		null_error()
		return null
	var out := ObjIter.new()
	out.o = made
	_heap.append(out)
	return out


func user_enumerator(o: V.Obj) -> Variant:
	var name := "IEnumerable`1" if L.as_super(o.t, L.info("IEnumerable`1")) != null else "IEnumerable"
	if L.as_super(o.t, L.info(name)) == null:
		return call_method(method_named(o, "GetEnumerator", 0), o, [])
	return call_library_named(name, "GetEnumerator", o)


func walk_table(m: Table, what: int) -> TableIter:
	var out := TableIter.new()
	out.m = m
	out.a = m.list(self)
	out.what = what
	out.version = m.version
	return out


func dispose_iterator(it: Iter) -> void:
	if not _failed:
		it.close(self)
		return
	var saved := take_error()
	it.close(self)
	if not _failed:
		give_error(saved)


func dispose(resource: Variant) -> void:
	if resource is Iter:
		resource.close(self)
	elif resource is V.Obj or resource is V.Fn:
		call_library_named("AutoCloseable" if java else "IDisposable", "close" if java else "Dispose", resource)


## Všechny prvky najednou. Výsledek může být přímo pole kolekce, proto se nesmí měnit.
func all(source: Variant) -> Array:
	if source is Pile:
		var out: Array = source.a.duplicate()
		out.reverse()
		return out if spend(source.a.size() >> 2) else []
	if source is V.Arr or source is V.Lst:
		spend(source.a.size() >> 2)
		return source.a
	if source is MapOf or source is View and source.entries:
		return source.m.list(self)
	if source is Bag:
		return source.m.list(self).map(func(e): return e.key)
	if source is View:
		return source.m.list(self).map(func(e): return e.value)
	var out := []
	var it := iterate(source)
	while it != null and it.move(self):
		out.append(it.cur)
		if not reserve(1):
			break
	return out


func size_of(source: Variant) -> int:
	if source is V.Lst or source is V.Arr:
		return source.a.size()
	if source is MapOf or source is Bag or source is View:
		return source.m.size()
	if source is Links:
		return source.count
	if source is String:
		return source.length()
	if source is V.Obj and source.ext.has("base"):
		return size_of(source.ext.base)
	if source is V.Obj:
		var name := "size" if java else "Count"
		var m := method_named(source, name, 0)
		if m != null:
			return call_method(m, source, [])
	return all(source).size()


func letters(s: String) -> Array:
	var out := []
	if not spend(s.length() >> 6):
		return out
	for i in s.length():
		out.append(Vector2i(s.unicode_at(i), 1))
	return out


# ---------------------------------------------------------------- klíče

func new_table(mode := -1) -> Table:
	var m := Table.new()
	m.mode = mode if mode >= 0 else (HASH if java else SLOTS)
	return m


func new_map(type: V.Type, mode := -1) -> MapOf:
	var out := MapOf.new()
	out.t = type if type != null else _want
	out.m = new_table(mode)
	_heap.append(out)
	return out


func new_set(type: V.Type, items: Array = [], mode := -1) -> Bag:
	var out := Bag.new()
	out.t = type if type != null else _want
	out.m = new_table(mode)
	_heap.append(out)
	if not items.is_empty():
		out.m.cap = table_size(maxi(int(items.size() / 0.75) + 1, 16))
	for x in items:
		if not spend():
			break
		out.m.put(self, x, null)
	return out


static func table_size(n: int) -> int:
	var cap := 1
	while cap < n:
		cap *= 2
	return cap


func new_entry(k: Variant, v: Variant, type: V.Type = null) -> Entry:
	var e := Entry.new()
	e.key = k
	e.value = v
	e.t = type
	return e


## Hodnota, podle které se ve slovníku hledá: stejná pro všechny klíče, které jsou si rovné.
func key_of(k: Variant) -> Variant:
	if k is V.JStr:
		return k.s
	if k == null or not k is Object:
		return k + 0.0 if k is float else k
	if k is V.Boxed:
		return ["box", k.t.key, k.v]
	if k is V.EnumVal or k is V.Fn:
		return k
	if k is Big:
		return ["big", Decimal.big_text(k if k.kind != 0 else Decimal.stripped(k))]
	if k is V.Tup:
		return ["tuple"] + k.a.map(key_of)
	if k is V.Obj and k.t != null:
		var info: V.Info = k.t.info
		var own := equals_method(k, k)
		if own == null:
			if info.kind in ["record", "struct", "record struct", "anonymous"] and method_named(k, "hashCode" if java else "GetHashCode", 0) == null:
				return [info] + k.f.map(key_of)
			if not (java and k.ext.has("base")):
				return k
		elif method_named(k, "hashCode" if java else "GetHashCode", 0) == null and not info.kind in ["record", "record struct"]:
			return k
		return _twin(_found.get_or_add("twins", {}), hash_of(k), k, null)
	if java and (k is V.Lst or k is Bag or k is MapOf or k is Entry or k is V.Holder and k.t != null and k.t.info.prefix == "optional"):
		return _twin(_found.get_or_add("twins", {}), hash_of(k), k, null)
	if k is Entry:
		return ["entry", key_of(k.key), key_of(k.value)]
	return k


## Zástupce hodnot, které mají stejný hash a jsou si podle equals rovné.
func _twin(twins: Dictionary, h: int, k: Variant, by: Variant) -> Variant:
	var list: Array = twins.get_or_add(h, [])
	for x in list:
		if is_same(x, k) or (equal(k, x) if by == null else equal_by(by, k, x)):
			return x
	list.append(k)
	return k


func key_by(table: Table, k: Variant) -> Variant:
	if table.same is Comparer and table.same.f == null:
		return text(k).to_lower() if table.same.kind == "ignore" else key_of(k)
	return _twin(table.twins, hash_by(table.same, k), k, table.same)


func equal_by(by: Variant, x: Variant, y: Variant) -> bool:
	if by == null:
		return equal(x, y)
	if by is Comparer:
		if by.kind == "ignore":
			return x == y or x != null and y != null and text(x).to_lower() == text(y).to_lower()
		return equal(x, y)
	return call_library_named("IEqualityComparer`1", "Equals", by, [x, y]) == true


func hash_by(by: Variant, x: Variant) -> int:
	if by is Comparer:
		return hash_of(text(x).to_lower() if by.kind == "ignore" else x)
	var h: Variant = call_library_named("IEqualityComparer`1", "GetHashCode", by, [x])
	return h if h is int else 0


func has_loose_hash(k: Variant) -> bool:
	if k is V.EnumVal:
		return true
	if k is V.Obj and k.t != null:
		return not k.t.info.kind == "record" and method_named(k, "hashCode", 0) == null
	return k is V.Fn or k is V.Holder


# ---------------------------------------------------------------- řazení

func compare_by(by: Variant, x: Variant, y: Variant) -> int:
	if by == null:
		return compare(x, y)
	if by is Comparer:
		if by.f != null:
			by = by.f
		elif x == null or y == null:
			return int(x != null) - int(y != null)
		elif by.kind == "ignore":
			if java:
				return compare_code(text(x).to_upper().to_lower(), text(y).to_upper().to_lower())
			return compare_code(text(x).to_upper(), text(y).to_upper())
		elif by.kind == "ordinal":
			return compare_code(text(x), text(y))
		else:
			return compare(x, y)
	spend()
	var c: Variant = call_fn(by, [x, y])
	return c if c is int else 0


static func _is_plain(a: Array) -> bool:
	if a.is_empty():
		return true
	var kind := typeof(a[0])
	if kind not in [TYPE_INT, TYPE_VECTOR2I, TYPE_FLOAT]:
		return false
	for x in a:
		if typeof(x) != kind or kind == TYPE_FLOAT and (is_nan(x) or x == 0.0):
			return false
	return true


## Seřadí pole na místě. Java a LINQ drží pořadí stejných prvků, Array.Sort a List.Sort v C# ne.
func sort_items(a: Array, by: Variant = null, stable := true) -> void:
	if a.size() < 2:
		return
	if by == null and _is_plain(a):
		spend(a.size())
		a.sort()
		return
	if stable or java:
		a.assign(merge_sorted(a, by))
	else:
		_intro_sort(a, 0, a.size(), 64, by)


func merge_sorted(a: Array, by: Variant) -> Array:
	var n := a.size()
	var from := a.duplicate()
	for start in range(0, n, 8):                      # krátké úseky vkládáním
		for i in range(start + 1, mini(start + 8, n)):
			var x: Variant = from[i]
			var j := i - 1
			while j >= start and compare_by(by, from[j], x) > 0:
				from[j + 1] = from[j]
				j -= 1
			from[j + 1] = x
			if not spend():
				return a
	var width := 8
	while width < n:
		var to := []
		for start in range(0, n, width * 2):
			var i := start
			var j := mini(start + width, n)
			var middle := j
			var end := mini(start + width * 2, n)
			while i < middle and j < end:
				if compare_by(by, from[j], from[i]) < 0:
					to.append(from[j])
					j += 1
				else:
					to.append(from[i])
					i += 1
				if not spend():
					return a
			to.append_array(from.slice(i, middle))
			to.append_array(from.slice(j, end))
		from = to
		width *= 2
	return from if not _failed else a


func _swap_if_greater(a: Array, i: int, j: int, by: Variant) -> void:
	if i != j and compare_by(by, a[i], a[j]) > 0:
		var x: Variant = a[i]
		a[i] = a[j]
		a[j] = x


## Stejný postup jako v .NET, aby stejně velké prvky skončily ve stejném pořadí.
func _intro_sort(a: Array, low: int, count: int, depth: int, by: Variant) -> void:
	while count > 1 and not _failed:
		if count == 2:
			_swap_if_greater(a, low, low + 1, by)
			return
		if count == 3:
			_swap_if_greater(a, low, low + 1, by)
			_swap_if_greater(a, low, low + 2, by)
			_swap_if_greater(a, low + 1, low + 2, by)
			return
		if count <= 16 or depth == 0:
			for i in range(low + 1, low + count):
				var x: Variant = a[i]
				var j := i - 1
				while j >= low and compare_by(by, x, a[j]) < 0 and spend():
					a[j + 1] = a[j]
					j -= 1
				a[j + 1] = x
			return
		depth -= 1
		var p := _partition(a, low, count, by) - low
		_intro_sort(a, low + p + 1, count - p - 1, depth, by)
		count = p


func _partition(a: Array, low: int, count: int, by: Variant) -> int:
	var high := low + count - 1
	var middle := low + ((count - 1) >> 1)
	_swap_if_greater(a, low, middle, by)
	_swap_if_greater(a, low, high, by)
	_swap_if_greater(a, middle, high, by)
	var pivot: Variant = a[middle]
	a[middle] = a[high - 1]
	a[high - 1] = pivot
	var left := low
	var right := high - 1
	while left < right and spend():
		left += 1
		while left < high - 1 and compare_by(by, a[left], pivot) < 0:
			left += 1
		right -= 1
		while right > low and compare_by(by, pivot, a[right]) < 0:
			right -= 1
		if left >= right:
			break
		var x: Variant = a[left]
		a[left] = a[right]
		a[right] = x
	if left != high - 1:
		var x: Variant = a[left]
		a[left] = a[high - 1]
		a[high - 1] = x
	return left


# ---------------------------------------------------------------- text, rovnost a hash kolekcí

func thing_text(v: Variant, quiet: bool) -> String:
	if v is Entry:
		if java or quiet:
			return text(v.key, quiet) + ("=" if java else ": ") + text(v.value, quiet)
		return "[%s, %s]" % [text(v.key), text(v.value)]
	if v is V.Holder:
		return holder_text(v, quiet)
	if v is Comparer or v is Link or v is Iter or v is Heap and not java and not quiet:
		return type_name(v.t) if not quiet else L.show(v.t)
	if v is V.Lst or v is Bag or v is View or v is MapOf or v is Links:
		if not java and not quiet:
			return type_name(v.t) if v.t != null else "System.Object"
		var is_map: bool = v is MapOf or v is View and v.entries and quiet
		if is_map and java:
			return "{" + _joined_items(v, all(v), quiet) + "}"
		return ("{" if is_map else "[") + _joined_items(v, all(v), quiet) + ("}" if is_map else "]")
	if v is Seq:
		if java and not quiet:
			return "java.util.stream.ReferencePipeline$3@%x" % identity_of(v)
		return type_name(v.t) if not quiet else "…"
	return super.thing_text(v, quiet)


func _joined_items(home: Variant, items: Array, quiet: bool) -> String:
	var out := ""
	for i in items.size():
		if i > 0:
			out += ", "
		if quiet and i >= 40:
			return out + "…"
		out += ("(this %s)" % ("Map" if home is MapOf else "Collection")) if is_same(items[i], home) else text(items[i], quiet)
		if not quiet and i & 3 == 3:
			spend()
		if out.length() > MAX_TEXT:
			too_long()
		if _failed:
			break
	return out


## Knihovní objekt s vlastními daty.
func holder_text(v: V.Holder, quiet: bool) -> String:
	var name: String = v.t.info.name if v.t != null else ""
	match name:
		"StringBuilder", "StringBuffer":
			return v.d
		"Optional", "OptionalInt", "OptionalDouble", "OptionalLong":
			return name + ".empty" if v.d == null else "%s[%s]" % [name, text(v.d, quiet)]
		"AtomicInteger", "AtomicLong":
			return str(v.n)
		"StringJoiner":
			return joiner_text(v)
		"Class":
			return ("interface " if v.d.kind == V.CLASS and v.d.info.kind == "interface" else ("" if v.d.kind == V.PRIM else "class ")) + type_name(v.d)
		"Type":
			return type_name(v.d)
		"Index":
			return ("^" if v.d[1] else "") + str(v.d[0])
		"Range":
			return ("^" if v.d[1] else "") + str(v.d[0]) + ".." + ("^" if v.d[3] else "") + str(v.d[2])
		"Tuple":
			return "(" + ", ".join(v.d.map(func(x): return text(x, quiet))) + ")"
		"Damage", "Spell", "Stats":
			if quiet:
				return "%s {%s}" % [name, ", ".join(v.d.map(func(x): return text(x, true)))]
		"IntSummaryStatistics", "LongSummaryStatistics":
			return v.t.info.name + "{count=%d, sum=%s, min=%s, average=%.6f, max=%s}" % [v.d.size(), text(v.e[0]), text(v.e[1]), v.e[3], text(v.e[2])]
		"DoubleSummaryStatistics":
			return "DoubleSummaryStatistics{count=%d, sum=%.6f, min=%.6f, average=%.6f, max=%.6f}" % [v.d.size(), v.e[0], v.e[1], v.e[3], v.e[2]]
	return name if quiet else type_name(v.t) + ("@%x" % identity_of(v) if java else "")


func joiner_text(v: V.Holder) -> String:
	if v.d.is_empty() and v.e.size() > 3:
		return v.e[3]
	return v.e[1] + v.e[0].join(v.d) + v.e[2]


func _is_list(v: Variant) -> bool:
	return v is V.Lst and not v is Heap and (v.t == null or L.as_super(v.t, L.info("List")) != null)


func same_library(x: Variant, y: Variant) -> bool:
	if y is V.Obj and y.ext.has("base"):
		y = y.ext.base
	if x is Entry:
		return y is Entry and equal(x.key, y.key) and equal(x.value, y.value)
	if x is V.Holder and y is V.Holder and x.t != null and y.t != null and x.t.info == y.t.info:
		match x.t.info.name:
			"Optional", "OptionalInt", "OptionalDouble", "OptionalLong":
				return equal(x.d, y.d)
			"Tuple":
				return same_items(x.d, y.d)
			"Class", "Type":
				return x.d.key == y.d.key
			"Target":
				return true
	if not java:
		return false
	if _is_list(x):
		return _is_list(y) and same_items(x.a, y.a)
	if x is MapOf:
		if not y is MapOf or x.m.size() != y.m.size():
			return false
		for e: Entry in x.m.list(self):
			var other: Entry = y.m.find(self, e.key)
			if other == null or not equal(e.value, other.value) or not spend():
				return false
		return true
	if x is Bag:
		if not y is Bag or x.m.size() != y.m.size():
			return false
		for e: Entry in x.m.list(self):
			if y.m.find(self, e.key) == null or not spend():
				return false
		return true
	return false


func library_hash(v: Variant) -> int:
	if v is Entry:
		return hash_of(v.key) ^ hash_of(v.value)
	if java:
		if _is_list(v):
			return list_hash(v.a)
		if v is MapOf or v is Bag:
			var h := 0
			for e: Entry in v.m.list(self):
				if not spend():
					break
				h = V.wrap32(h + (hash_of(e.key) if v is Bag else hash_of(e.key) ^ hash_of(e.value)))
			return h
		if v is V.Holder and v.t != null and v.t.info.name.begins_with("Optional"):
			return hash_of(v.d)
	elif v is V.Holder and v.t != null and v.t.info.name == "Tuple":
		return list_hash(v.d)
	return identity_of(v)


func default_library(type: V.Type) -> Variant:
	match type.info.name:
		"KeyValuePair":
			return new_entry(default_of(type.args[0]), default_of(type.args[1]), type)
		"Index", "Range":
			var out := V.Holder.new()
			out.t = type
			out.d = [0, false, 0, false]
			return out
	return null


# ---------------------------------------------------------------- objekty Class a Type

func type_object(type: V.Type) -> V.Holder:
	var known: Dictionary = _found.get_or_add("types", {})
	if not known.has(type.key):
		var out := V.Holder.new()
		out.t = L.make(L.info("Class"), [L.boxed(type) if type.kind == V.PRIM else type]) if java else L.make(L.info("Type"))
		out.d = type
		known[type.key] = out
		_heap.append(out)
	return known[type.key]


## Objekt s vlastními daty.
func new_holder(name: String, data: Variant = null) -> V.Holder:
	var out := V.Holder.new()
	out.t = _want if name == "" else L.make(L.info(name))
	out.d = data
	_heap.append(out)
	return out

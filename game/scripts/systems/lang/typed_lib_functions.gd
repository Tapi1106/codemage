extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: porovnávače a skládání funkcí.

const C = preload("res://scripts/systems/lang/typed_collections.gd")


# ---------------------------------------------------------------- porovnávače C#

static func _comparer(rt, kind: String, f: Variant = null, type := "StringComparer") -> Variant:
	var out := C.Comparer.new()
	out.kind = kind
	out.f = f
	out.t = rt.L.make(rt.L.info(type)) if kind != "" else rt._want
	rt._heap.append(out)
	return out


static func comparer_default(rt, _o, _a: Array) -> Variant:
	return _comparer(rt, "")


static func comparer_create(rt, _o, a: Array) -> Variant:
	return _comparer(rt, "", a[0])


static func comparer_ordinal(rt, _o, _a: Array) -> Variant:
	return _comparer(rt, "ordinal")


static func comparer_culture(rt, _o, _a: Array) -> Variant:
	return _comparer(rt, "culture")


static func comparer_ordinalIgnoreCase(rt, _o, _a: Array) -> Variant:
	return _comparer(rt, "ignore", null, "StringComparer" if not rt.java else "Comparator")


# ---------------------------------------------------------------- Comparator Javy

static func jcomparator_reversed(rt, o, _a: Array) -> Variant:
	return rt.native_fn(func(r, x): return r.compare_by(o, x[1], x[0]))


static func jcomparator_thenComparing(rt, o, a: Array) -> Variant:
	return rt.native_fn(func(r, x):
		var c: int = r.compare_by(o, x[0], x[1])
		return c if c != 0 or r._failed else r.compare_by(a[0], x[0], x[1]))


static func _by_key(r, key: Variant, by: Variant, x: Array) -> int:
	var p: Variant = r.call_fn(key, [x[0]])
	var q: Variant = r.call_fn(key, [x[1]])
	return 0 if r._failed else r.compare_by(by, p, q)


static func jcomparator_thenBy(rt, o, a: Array) -> Variant:
	var by: Variant = a[1] if a.size() > 1 else null
	return rt.native_fn(func(r, x):
		var c: int = r.compare_by(o, x[0], x[1])
		return c if c != 0 or r._failed else _by_key(r, a[0], by, x))


static func jcomparator_comparing(rt, _o, a: Array) -> Variant:
	var by: Variant = a[1] if a.size() > 1 else null
	return rt.native_fn(func(r, x): return _by_key(r, a[0], by, x))


static func jcomparator_naturalOrder(rt, _o, _a: Array) -> Variant:
	return rt.native_fn(func(r, x): return r.compare(x[0], x[1]))


static func jcomparator_reverseOrder(rt, _o, _a: Array) -> Variant:
	return rt.native_fn(func(r, x): return r.compare(x[1], x[0]))


static func _nulls(r, by: Variant, x: Array, side: int) -> int:
	if x[0] == null or x[1] == null:
		return (int(x[0] != null) - int(x[1] != null)) * side
	return r.compare_by(by, x[0], x[1])


static func jcomparator_nullsFirst(rt, _o, a: Array) -> Variant:
	return rt.native_fn(func(r, x): return _nulls(r, a[0], x, 1))


static func jcomparator_nullsLast(rt, _o, a: Array) -> Variant:
	return rt.native_fn(func(r, x): return _nulls(r, a[0], x, -1))


# ---------------------------------------------------------------- skládání funkcí Javy

static func fun_andThen(rt, o, a: Array) -> Variant:
	return rt.native_fn(func(r, x): return r.call_fn(a[0], [r.call_fn(o, x)]))


static func fun_compose(rt, o, a: Array) -> Variant:
	return rt.native_fn(func(r, x): return r.call_fn(o, [r.call_fn(a[0], x)]))


static func fun_both(rt, o, a: Array) -> Variant:
	return rt.native_fn(func(r, x):
		r.call_fn(o, x)
		return r.call_fn(a[0], x))


static func fun_identity(rt, _o, _a: Array) -> Variant:
	return rt.native_fn(func(_r, x): return x[0])


static func fun_minBy(rt, _o, a: Array) -> Variant:
	return rt.native_fn(func(r, x): return x[0] if r.compare_by(a[0], x[0], x[1]) <= 0 else x[1])


static func fun_maxBy(rt, _o, a: Array) -> Variant:
	return rt.native_fn(func(r, x): return x[0] if r.compare_by(a[0], x[0], x[1]) >= 0 else x[1])


static func fun_and(rt, o, a: Array) -> Variant:
	return rt.native_fn(func(r, x): return r.call_fn(o, x) and r.call_fn(a[0], x))


static func fun_or(rt, o, a: Array) -> Variant:
	return rt.native_fn(func(r, x): return r.call_fn(o, x) or r.call_fn(a[0], x))


static func fun_negate(rt, o, _a: Array) -> Variant:
	return rt.native_fn(func(r, x): return not r.call_fn(o, x))


static func fun_negateOf(rt, _o, a: Array) -> Variant:
	return rt.native_fn(func(r, x): return not r.call_fn(a[0], x))


static func fun_isEqual(rt, _o, a: Array) -> Variant:
	return rt.native_fn(func(r, x): return r.equal(a[0], x[0]))

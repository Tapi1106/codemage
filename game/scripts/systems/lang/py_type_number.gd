extends RefCounted
## Typy int, bool a float: převody a metody. Počítání samo je v py_numbers.gd.

const O := preload("res://scripts/systems/lang/py_objects.gd")
const N := preload("res://scripts/systems/lang/py_numbers.gd")
const Base := preload("res://scripts/systems/lang/py_type_object.gd")
const FAIL := O.FAIL
const ARITHMETIC: Array[String] = ["add", "sub", "mul", "mod", "floordiv", "truediv", "pow"]
const BITWISE: Array[String] = ["lshift", "rshift", "and", "or", "xor"]


static func install() -> void:
	O.INT.make = to_int
	O.FLOAT.make = to_float
	O.BOOL.make = func(rt, args, _kw):
		if args.size() > 1:
			return rt.fail("TypeError", "bool expected at most 1 argument, got %d" % args.size())
		return rt.truth(args[0]) if args.size() == 1 else false
	O.BOOL.final = true
	Base.operators(O.INT, ARITHMETIC + BITWISE, ARITHMETIC + BITWISE)
	Base.operators(O.FLOAT, ARITHMETIC, ARITHMETIC)
	var same := func(rt, a, _k): return _whole(rt.plain(a[0]))
	for type: O.Type in [O.INT, O.FLOAT]:
		O.methods(type, {
			"__neg__": [func(rt, a, _k): return rt.unary(0, rt.plain(a[0]))],
			"__pos__": [func(rt, a, _k): return rt.plain(a[0])],
			"__abs__": [func(rt, a, _k): return absolute(rt, a[0])],
			"__bool__": [func(rt, a, _k): return rt.truth(rt.plain(a[0]))],
			"__int__": [func(rt, a, _k): return to_int(rt, [rt.plain(a[0])], null)],
			"__trunc__": [func(rt, a, _k): return to_int(rt, [rt.plain(a[0])], null)],
			"__float__": [func(rt, a, _k): return to_float(rt, [rt.plain(a[0])], null)],
			"__round__": [func(rt, a, _k): return rounded(rt, rt.plain(a[0]), a[1] if a.size() > 1 else null), 0, 1],
			"__floor__": [func(rt, a, _k): return whole_part(rt, a[0], floorf)],
			"__ceil__": [func(rt, a, _k): return whole_part(rt, a[0], ceilf)],
			"__divmod__": [func(rt, a, _k): return divide(rt, a[0], a[1]), 1],
			"__rdivmod__": [func(rt, a, _k): return divide(rt, a[1], a[0]), 1],
			"conjugate": [func(rt, a, _k): return rt.plain(a[0])],
			"as_integer_ratio": [_ratio],
		})
		O.slots(type, {
			"real": func(rt, x): return _whole(rt.plain(x)),
			"imag": func(rt, x): return 0.0 if rt.plain(x) is float else 0,
		})
	O.methods(O.INT, {
		"__index__": [same],
		"__invert__": [func(rt, a, _k): return rt.unary(2, rt.plain(a[0]))],
		"bit_length": [func(rt, a, _k): return N.bit_length(_whole(rt.plain(a[0])))],
		"bit_count": [func(rt, a, _k): return N.based(_whole(rt.plain(a[0])), 2).count("1")],
		"is_integer": [func(_rt, _a, _k): return true],
	})
	O.slots(O.INT, {
		"numerator": func(rt, x): return _whole(rt.plain(x)),
		"denominator": func(_rt, _x): return 1,
	})
	O.methods(O.FLOAT, {
		"is_integer": [func(rt, a, _k):
			var x: float = rt.plain(a[0])
			return is_finite(x) and x == floorf(x)],
	})
	O.seal(O.BOOL)


static func _whole(value: Variant) -> Variant:
	return int(value) if value is bool else value


static func to_int(rt: Object, args: Array, kw: Variant) -> Variant:
	if args.is_empty():
		return 0 if kw == null or kw.is_empty() else rt.fail("TypeError", "int() missing string argument")
	if args.size() > 2:
		return rt.fail("TypeError", "int() takes at most 2 arguments (%d given)" % args.size())
	var value: Variant = args[0]
	var base: Variant = Base.option(args, 1, kw, "base")
	if kw != null:
		for key: String in kw:
			if key != "base":
				return rt.fail("TypeError", "'%s' is an invalid keyword argument for int()" % key)
	if base != null:
		base = rt.index_of(base)
		if base is Vector2i:
			return base
		if not rt.plain(value) is String:
			return rt.fail("TypeError", "int() can't convert non-string with explicit base")
		if not base is int or base != 0 and (base < 2 or base > 36):
			return rt.fail("ValueError", "int() base must be >= 2 and <= 36, or 0")
	if value is int or value is PackedInt32Array:
		return value
	var fn: Variant = rt.hook(value, "__int__")
	if fn == null:
		fn = rt.hook(value, "__index__")
	if fn != null:
		return rt.defer(fn, [value], null, func(out):
			return _whole(rt.plain(out)) if rt.is_int(rt.plain(out)) else rt.fail("TypeError", "__int__ returned non-int (type %s)" % rt.type_name(out)))
	value = rt.plain(value)
	if value is bool:
		return int(value)
	if value is int or value is PackedInt32Array:
		return value
	if value is float:
		if is_nan(value):
			return rt.fail("ValueError", "cannot convert float NaN to integer")
		if is_inf(value):
			return rt.fail("OverflowError", "cannot convert float infinity to integer")
		return N.from_float(value)
	if value is String:
		if value.length() > 40 and not rt.work(value.length() * value.length() >> 6):
			return FAIL
		if value.length() > N.MAX_TEXT_DIGITS and (base == null or base == 10):
			return rt.fail("ValueError", "Exceeds the limit (4300 digits) for integer string conversion: value has %d digits; use sys.set_int_max_str_digits() to increase the limit" % value.length())
		var out: Variant = N.parse_int(value, 10 if base == null else base)
		if out is Vector2i:
			return rt.fail("ValueError", "invalid literal for int() with base %d: %s" % [10 if base == null else base, rt.repr_of(value)], value)
		return out
	return rt.fail("TypeError", "int() argument must be a string, a bytes-like object or a real number, not '%s'" % rt.type_name(value), value)


static func to_float(rt: Object, args: Array, kw: Variant) -> Variant:
	if kw != null and not kw.is_empty():
		return rt.fail("TypeError", "float() takes no keyword arguments")
	if args.is_empty():
		return 0.0
	if args.size() > 1:
		return rt.fail("TypeError", "float expected at most 1 argument, got %d" % args.size())
	var value: Variant = args[0]
	if value is float:
		return value
	var fn: Variant = rt.hook(value, "__float__")
	if fn == null:
		fn = rt.hook(value, "__index__")
	if fn != null:
		return rt.defer(fn, [value], null, func(out):
			out = rt.plain(out)
			return float(out) if out is float or out is int else rt.fail("TypeError", "%s.__float__ returned non-float (type %s)" % [rt.type_name(value), rt.type_name(out)]))
	value = rt.plain(value)
	if value is float:
		return value
	if value is bool:
		return float(value)
	if value is int or value is PackedInt32Array:
		return N.to_float(rt, value)
	if value is String:
		var out: Variant = N.parse_float(value) if value.length() < 400 or rt.work(value.length()) else FAIL
		if out is Vector2i:
			return rt.fail("ValueError", "could not convert string to float: %s" % rt.repr_of(value), value)
		return out
	return rt.fail("TypeError", "float() argument must be a string or a real number, not '%s'" % rt.type_name(value), value)


static func absolute(rt: Object, value: Variant) -> Variant:
	value = _whole(rt.plain(value))
	if value is float:
		return absf(value)
	return N.negate(value) if N.compare(value, 0) < 0 else value


## round(x), round(x, n)
static func rounded(rt: Object, value: Variant, places: Variant) -> Variant:
	value = _whole(value)
	if places != null:
		places = rt.small_index(places)
		if places is Vector2i:
			return places
	if value is float:
		if not rt.work(8):
			return FAIL
		if places != null:
			return N.round_places(value, places)
		if not is_finite(value):
			return to_int(rt, [value], null)
		return N.round_whole(value)
	return value if places == null else N.round_int(rt, value, places)


static func whole_part(rt: Object, value: Variant, how: Callable) -> Variant:
	value = _whole(rt.plain(value))
	return to_int(rt, [how.call(value)], null) if value is float else value


## divmod(a, b) čísel
static func divide(rt: Object, a: Variant, b: Variant) -> Variant:
	a = _whole(rt.plain(a))
	b = _whole(rt.plain(b))
	if not (a is float or rt.is_int(a)) or not (b is float or rt.is_int(b)):
		return O.NOT_HANDLED
	if a is float or b is float:
		var x: Variant = N.to_float(rt, a) if not a is float else a
		var y: Variant = N.to_float(rt, b) if not b is float else b
		if x is Vector2i or y is Vector2i:
			return FAIL
		var parts: Variant = N.float_divide(rt, x, y, "float divmod()")
		return parts if parts is Vector2i else O.tuple(parts)
	var parts: Variant = N.divide(rt, a, b)
	return parts if parts is Vector2i else O.tuple([parts[0], parts[1]])


static func _ratio(rt: Object, args: Array, _kw: Variant) -> Variant:
	var value: Variant = _whole(rt.plain(args[0]))
	if not value is float:
		return O.tuple([value, 1])
	if not is_finite(value):
		return rt.fail("OverflowError" if is_inf(value) else "ValueError", "cannot convert %s to integer ratio" % ("Infinity" if is_inf(value) else "NaN"))
	var below: Variant = 1
	while value != floorf(value):
		value *= 2.0
		below = N.mul(rt, below, 2)
	return O.tuple([N.from_float(value), below])

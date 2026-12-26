extends RefCounted
## Knihovna, část napsaná v GDScriptu: math, základ random, re, json, sys, os, time a části functools. Modul se skládá
## z těchto funkcí a ze zdroje v Pythonu (py_stdlib.gd). Seznam modulů je pevný, na disk ani k procesům žádný nevede.

const O := preload("res://scripts/systems/lang/py_objects.gd")
const N := preload("res://scripts/systems/lang/py_numbers.gd")
const Base := preload("res://scripts/systems/lang/py_type_object.gd")
const Files := preload("res://scripts/systems/lang/py_type_file.gd")
const Regex := preload("res://scripts/systems/lang/py_regex.gd")
const Json := preload("res://scripts/systems/lang/py_json.gd")
const Lexer := preload("res://scripts/systems/lang/py_lexer.gd")
const Stdlib := preload("res://scripts/systems/lang/py_stdlib.gd")
const FAIL := O.FAIL
const FREE_CLASSES := 60
const UNARY := ["sin", "cos", "tan", "asin", "acos", "atan", "sinh", "cosh", "tanh", "asinh", "acosh", "atanh", "exp", "sqrt", "fabs", "degrees", "radians"]


static func known(name: String) -> bool:
	return Stdlib.SOURCES.has(name)


static func source(name: String) -> String:
	return Stdlib.SOURCES.get(name, "")


## Hotové funkce modulu jako slovník, null pro neznámý modul.
static func content(rt: Object, name: String) -> Variant:
	if not known(name):
		return null
	match name:
		"math":
			return _math()
		"random":
			return _random()
		"re":
			return Regex.content(rt)
		"json":
			return Json.content()
		"sys":
			return _sys(rt)
		"os", "os.path":
			return {"_exists": O.native("exists", func(inner, a, _k):
				var path: Variant = Files.path_of(inner, a[0])
				inner.save_files()
				return path if path is Vector2i else inner.files.has(path), 1, 1),
				"_files": O.native("files", func(inner, _a, _k): return O.list(inner.files.keys()))}
		"pathlib":
			return {"_remove": O.native("remove", func(inner, a, _k):
				inner.save_files()
				inner.files.erase(a[0])
				return null, 1, 1)}
		"io":
			return {"StringIO": Files.STRING_IO, "TextIOBase": Files.FILE}
		"time":
			return {
				"_now": O.native("now", func(inner, _a, _k): return inner.clock_time + inner._steps * 0.000001),
				"sleep": O.native("sleep", _sleep, 1, 1),
			}
		"functools":
			return {"partial": O.PARTIAL, "_cached": O.native("cached", _cached, 3, 3)}
		"collections":
			return {"_count": O.native("count", _count, 2, 2), "_define": O.native("define", _define, 3, 3), "_keywords": O.tuple(Lexer.KEYWORDS.keys()), "_declare": O.native("declare", _declare, 1, -1, ["*"])}
		"dataclasses":
			return {"_define": O.native("define", _define, 3, 3), "_declare": O.native("declare", _declare, 1, -1, ["*"])}
		"enum":
			return {"_declare": O.native("declare", _declare, 1, -1, ["*"])}
		"copy":
			return {"_parts": O.native("parts", _parts, 1, 1), "_put": O.native("put", _put, 2, 2)}
		"abc":
			if not rt.ABC_META.data.has("__dict__"):   # metatřída zdědí datové atributy typu (__dict__, __mro__…)
				O.seal(rt.ABC_META)
			return {"ABCMeta": rt.ABC_META}
		"types":
			return {"FunctionType": O.FUNCTION, "LambdaType": O.FUNCTION, "MethodType": O.METHOD, "BuiltinFunctionType": O.NATIVE, "GeneratorType": O.GENERATOR,
				"ModuleType": O.MODULE, "NoneType": O.NONE, "GenericAlias": O.ALIAS, "UnionType": O.UNION, "CodeType": O.CODE, "EllipsisType": O.ELLIPSIS}
	return {}


# ---------------------------------------------------------------- math

static func _math() -> Dictionary:
	var out := {"pi": PI, "tau": TAU, "e": 2.718281828459045, "inf": INF, "nan": NAN}
	for name: String in UNARY:
		out[name] = O.native(name, func(rt, a, _k):
			var x: Variant = real(rt, a[0])
			return x if x is Vector2i else _unary(rt, name, x), 1, 1)
	for name: String in ["isfinite", "isinf", "isnan"]:
		out[name] = O.native(name, func(rt, a, _k):
			var x: Variant = real(rt, a[0])
			return x if x is Vector2i else (is_finite(x) if name == "isfinite" else (is_inf(x) if name == "isinf" else is_nan(x))), 1, 1)
	for row: Array in [["floor", "__floor__", floorf], ["ceil", "__ceil__", ceilf], ["trunc", "__trunc__", func(x): return x]]:
		out[row[0]] = O.native(row[0], func(rt, a, _k):
			var fn: Variant = rt.hook(a[0], row[1])
			if fn != null:
				return rt.enter(fn, a)
			var x: Variant = rt.plain(a[0])
			if rt.is_int(x):
				return int(x) if x is bool else x
			x = real(rt, a[0])
			return x if x is Vector2i else O.INT.make.call(rt, [row[2].call(x)], null), 1, 1)
	for name: String in ["atan2", "copysign", "fmod", "pow", "ldexp", "remainder"]:
		out[name] = O.native(name, func(rt, a, _k):
			var x: Variant = real(rt, a[0])
			var y: Variant = real(rt, a[1]) if not x is Vector2i else x
			return y if y is Vector2i else _binary(rt, name, x, y), 2, 2)
	for row: Array in [["log", 0.0], ["log2", 2.0], ["log10", 10.0]]:
		out[row[0]] = O.native(row[0], func(rt, a, _k):
			var x: Variant = _logarithm(rt, a[0], row[1])
			if x is Vector2i or a.size() == 1:
				return x
			var y: Variant = _logarithm(rt, a[1], 0.0)
			if y is Vector2i:
				return y
			return x / y if y != 0.0 else rt.fail("ZeroDivisionError", "float division by zero"), 1, 2 if row[0] == "log" else 1)
	out["gcd"] = O.native("gcd", _gcd)
	out["factorial"] = O.native("factorial", _factorial, 1, 1)
	out["isqrt"] = O.native("isqrt", _isqrt, 1, 1)
	out["modf"] = O.native("modf", func(rt, a, _k):
		var x: Variant = real(rt, a[0])
		if x is Vector2i:
			return x
		var whole: float = floorf(absf(x)) * signf(x)
		return O.tuple([x - whole, whole]), 1, 1)
	return out


## Argument matematické funkce jako float, nebo FAIL.
static func real(rt: Object, value: Variant) -> Variant:
	if value is float:
		return value
	if rt.hook(value, "__float__") == null and rt.hook(value, "__index__") == null:
		value = rt.plain(value)
		if not value is float and not rt.is_int(value):
			return rt.fail("TypeError", "must be real number, not %s" % rt.type_name(value))
	return rt.settle(O.FLOAT.make.call(rt, [value], null))


static func _domain(rt: Object) -> Variant:
	return rt.fail("ValueError", "math domain error")


static func _unary(rt: Object, name: String, x: float) -> Variant:
	if is_nan(x):
		return x
	if is_inf(x) and name in ["sin", "cos", "tan"] or name == "sqrt" and x < 0.0 or name in ["asin", "acos"] and absf(x) > 1.0 \
			or name == "acosh" and x < 1.0 or name == "atanh" and absf(x) >= 1.0:
		return _domain(rt)
	var out: float
	match name:
		"sin": out = sin(x)
		"cos": out = cos(x)
		"tan": out = tan(x)
		"asin": out = asin(x)
		"acos": out = acos(x)
		"atan": out = atan(x)
		"sinh": out = sinh(x)
		"cosh": out = cosh(x)
		"tanh": out = tanh(x)
		"asinh": out = asinh(x)
		"acosh": out = acosh(x)
		"atanh": out = atanh(x)
		"exp": out = exp(x)
		"sqrt": out = sqrt(x)
		"fabs": out = absf(x)
		"degrees": out = x * (180.0 / PI)
		"radians": out = x * (PI / 180.0)
	return rt.fail("OverflowError", "math range error") if is_inf(out) and is_finite(x) else out


static func _binary(rt: Object, name: String, x: float, y: float) -> Variant:
	match name:
		"atan2":
			return atan2(x, y)
		"copysign":
			return absf(x) * (-1.0 if y < 0.0 or y == 0.0 and 1.0 / y < 0.0 else 1.0)
		"fmod":
			if y == 0.0 or is_inf(x):
				return _domain(rt)
			return x if is_inf(y) else fmod(x, y)
		"ldexp":
			var out := x
			for i in mini(absi(int(y)), 2200):
				out = out * 2.0 if y > 0 else out / 2.0
			return rt.fail("OverflowError", "math range error") if is_inf(out) and is_finite(x) else out
		"remainder":
			if y == 0.0 or is_inf(x):
				return _domain(rt)
			var rest := fmod(absf(x), absf(y))
			var other := absf(y) - rest
			if rest > other or rest == other and fmod((absf(x) - rest) / absf(y), 2.0) == 1.0:
				rest = -other
			return rest * (-1.0 if x < 0.0 else 1.0)
	if x < 0.0 and is_finite(y) and y != floorf(y) or x == 0.0 and y < 0.0:
		return _domain(rt)
	return N.float_power(rt, x, y) if not is_nan(x) or y == 0.0 else x


static func _logarithm(rt: Object, value: Variant, base: float) -> Variant:
	value = rt.plain(value)
	var extra := 0
	if value is PackedInt32Array and value.size() > 40:
		extra = (value.size() - 20) * N.Big.DIGITS   # velké číslo se do float nevejde, ořízne se o násobek deseti
		value = PackedInt32Array([value[0]]) + value.slice(value.size() - 19)
		extra -= N.Big.DIGITS
	var x: Variant = real(rt, value)
	if x is Vector2i:
		return x
	if x <= 0.0:
		return _domain(rt)
	if base == 10.0:
		var out := log(x) / log(10.0)
		var near := roundf(out)
		return (near if absf(near) < 300.0 and absf(out - near) < 1e-9 and N.float_power(rt, 10.0, near) == x else out) + extra
	if base == 2.0:
		var out := log(x) / log(2.0)
		var near := roundf(out)
		return (near if absf(near) < 1000.0 and absf(out - near) < 1e-9 and pow(2.0, near) == x else out) + extra * 3.321928094887362
	return log(x) + extra * 2.302585092994046


static func _gcd(rt: Object, args: Array, _kw: Variant) -> Variant:
	var out: Variant = 0
	for one: Variant in args:
		var b: Variant = rt.index_of(one)
		while not (b is int and b == 0):
			if b is Vector2i or not rt.work(2):
				return FAIL
			var rest: Variant = N.modulo(rt, out, b)
			out = b
			b = rest
	return N.negate(out) if N.compare(out, 0) < 0 else out


static func _factorial(rt: Object, args: Array, _kw: Variant) -> Variant:
	if rt.plain(args[0]) is float:
		return rt.fail("TypeError", "'float' object cannot be interpreted as an integer")
	var count: Variant = rt.small_index(args[0])
	if count is Vector2i:
		return count
	if count < 0:
		return rt.fail("ValueError", "factorial() not defined for negative values")
	var out: Variant = 1
	for i in range(2, count + 1):
		out = N.mul(rt, out, i)
		if out is Vector2i or not rt.work(1):
			return FAIL
	return out


static func _isqrt(rt: Object, args: Array, _kw: Variant) -> Variant:
	var value: Variant = rt.index_of(args[0])
	if value is Vector2i:
		return value
	if N.compare(value, 0) < 0:
		return rt.fail("ValueError", "isqrt() argument must be nonnegative")
	if value is int and value < 1 << 52:
		return int(sqrt(float(value)))
	var x: Variant = N.power(rt, 2, (N.bit_length(value) + 1) / 2)
	while true:
		var next: Variant = N.floor_div(rt, N.add(rt, x, N.floor_div(rt, value, x)), 2)
		if next is Vector2i or not rt.work(8):
			return FAIL
		if N.compare(next, x) >= 0:
			return x
		x = next
	return FAIL


# ---------------------------------------------------------------- random

## Zdroj náhody: [číslo od 0 do 1, celé číslo menší než n, nové semínko]. Bez argumentu je to náhoda běhu.
static func _random() -> Dictionary:
	return {"_source": O.native("source", func(rt, a, _k):
		var rng: RandomNumberGenerator = rt._rng if a.is_empty() else RandomNumberGenerator.new()
		var unit := func() -> float: return float((rng.randi() >> 5) * 67108864 + (rng.randi() >> 6)) / 9007199254740992.0
		return O.tuple([
			O.native("random", func(_rt, _a, _k): return unit.call()),
			O.native("below", func(inner, b, _k):
				if b[0] is int and b[0] <= 4294967296:
					return rng.randi_range(0, b[0] - 1) if b[0] <= 2147483647 else (rng.randi() % b[0])
				var out: Variant = 0
				var size: int = N.bit_length(b[0])
				for i in size / 30 + 2:
					out = N.add(inner, N.shift_left(inner, out, 30), rng.randi() >> 2)
				return N.modulo(inner, out, b[0]) if not out is Vector2i else out, 1, 1),
			O.native("seed", func(inner, b, _k):
				if b[0] is int:
					rng.seed = b[0]
				else:
					var text: Variant = inner.repr_of(b[0])
					if text is Vector2i:
						return text
					rng.seed = hash(text)
				return null, 1, 1),
		]), 0, 1)}


# ---------------------------------------------------------------- sys, time

static func _sys(rt: Object) -> Dictionary:
	var loaded := O.dict()
	for name: String in rt.modules:
		loaded.m[name] = rt.modules[name]
	var error := Files.console("<stderr>", "w")
	error.console = false
	return {
		"argv": O.list(["main.py"]), "stdin": Files.console("<stdin>", "r"), "stdout": Files.console("<stdout>", "w"), "stderr": error,
		"maxsize": N.MAX_INT, "platform": "win32", "version": "3.12 (CodeMage)", "byteorder": "little", "path": O.list([""]), "modules": loaded,
		"exit": O.native("exit", func(inner, a, _k): return inner.fail_with("SystemExit", a), 0, 1),
		"exc_info": O.native("exc_info", func(inner, _a, _k):
			var error_now: Variant = inner.handled(inner._frame)
			return O.tuple([error_now.cls, error_now, null] if error_now != null else [null, null, null])),
		"getrecursionlimit": O.native("getrecursionlimit", func(inner, _a, _k): return inner.MAX_FRAMES),
		"setrecursionlimit": O.native("setrecursionlimit", func(_inner, _a, _k): return null, 1, 1),
		"getsizeof": O.native("getsizeof", func(inner, a, _k):
			var value: Variant = inner.plain(a[0])
			return 49 + value.length() if value is String else (56 + 8 * value.a.size() if value is O.List else (40 + 8 * value.a.size() if value is O.Tuple else 28)), 1, 1),
		"intern": O.native("intern", func(_inner, a, _k): return a[0], 1, 1),
	}


static func _sleep(rt: Object, args: Array, _kw: Variant) -> Variant:
	var seconds: Variant = real(rt, args[0])
	if seconds is Vector2i:
		return seconds
	if seconds < 0.0:
		return rt.fail("ValueError", "sleep length must be non-negative")
	rt.clock_time += seconds
	return null


# ---------------------------------------------------------------- functools

## _cached(funkce, velikost, typed): obal, který si pamatuje výsledky. Nepřidává vlastní volání Pythonu, takže
## neubírá z hloubky rekurze.
static func _cached(_rt: Object, args: Array, _kw: Variant) -> Variant:
	var fn: Variant = args[0]
	var most: Variant = args[1]
	var memory := O.dict()
	var counts := [0, 0]
	var out := O.native("wrapper", func(inner, a, k):
		var parts: Array = a.duplicate()
		if k != null:
			for name: String in k:
				parts.append(name)
				parts.append(k[name])
		if args[2] == true:
			for one: Variant in a:
				parts.append(inner.type_of(one))
		var key: Variant = parts[0] if parts.size() == 1 and (parts[0] is int or parts[0] is String) else inner.key_of(O.tuple(parts))
		if key is Vector2i:
			return key
		if memory.m.has(key):
			counts[0] += 1
			var known_value: Variant = memory.m[key]
			if most != null:
				memory.m.erase(key)
				memory.m[key] = known_value
			return known_value
		counts[1] += 1
		return inner.defer(fn, a, k, func(value: Variant) -> Variant:
			if most == null or most > 0:
				memory.m[key] = value
				if most != null and memory.m.size() > most:
					memory.m.erase(memory.m.keys()[0])
			return value), 0, -1, ["*"])
	out.binds = true
	out.d = {
		"_counts": O.native("counts", func(_inner, _a, _k): return O.tuple([counts[0], counts[1], most, memory.m.size()])),
		"cache_clear": O.native("cache_clear", func(_inner, _a, _k):
			memory.m.clear()
			counts[0] = 0
			counts[1] = 0
			return null),
	}
	_rt.keep(memory)
	return out


# ---------------------------------------------------------------- collections, copy

## _declare(funkce, ...): založení třídy knihovnou (dataclass, namedtuple, Enum) je pro program jeden příkaz. Zlevní se
## jen prvních FREE_CLASSES, aby je program nemohl zakládat zadarmo v nekonečném cyklu.
static func _declare(rt: Object, args: Array, kw: Variant) -> Variant:
	if rt.declared >= FREE_CLASSES:
		return rt.enter(args[0], args.slice(1), kw)
	rt.declared += 1
	return rt.unpaid(func() -> Variant: return rt.call_now(args[0], args.slice(1), kw), 20000)


## _define(text, jména, jméno): přeloží funkci zapsanou textem. Dostane ji jen knihovna, ne program hráče.
static func _define(rt: Object, args: Array, _kw: Variant) -> Variant:
	return rt.define(args[0], args[1].m.duplicate(), args[2])


## Přičte výskyty prvků do slovníku. Rychlejší než cyklus v Pythonu.
static func _count(rt: Object, args: Array, _kw: Variant) -> Variant:
	var items: Variant = rt.collect(args[1])
	if items is Vector2i or not rt.work(items.size()):
		return FAIL
	for item: Variant in items:
		var before: Variant = rt.dict_get(args[0], item)
		if before is Vector2i and before == FAIL:
			return FAIL
		if not rt.dict_set(args[0], item, rt.binary(0, before if not before is Vector2i else 0, 1)):
			return FAIL
	return null


## Obsah vestavěné části objektu pro copy: seznam prvků nebo slovník, None když žádnou nemá.
static func _parts(_rt: Object, args: Array, _kw: Variant) -> Variant:
	return Base.bare(args[0]) if args[0] is O.Obj and args[0].cls.user and args[0].cls.layout != O.OBJECT else null


## Prázdná instance stejné třídy se stejným vestavěným obsahem.
static func _put(rt: Object, args: Array, _kw: Variant) -> Variant:
	var type: O.Type = args[0]
	var out: Variant = rt.allocate(type, [args[1]] if args[1] != null and not type.layout in [O.LIST, O.DICT, O.SET] else [], null)
	if out is O.List:
		out.a.assign(args[1].a)
	elif out is O.Dict:
		out.m.merge(args[1].m)
		out.odd.merge(args[1].odd)
	elif out is O.SetObj:
		out.m.merge(args[1].m, true)
	return out

extends "res://scripts/systems/lang/py_modules.gd"
## Vestavěné typy, průchod iterátory a metody kolekcí.

const PARENTS = {
	"Exception": "BaseException",
	"SystemExit": "BaseException",
	"ArithmeticError": "Exception",
	"ZeroDivisionError": "ArithmeticError",
	"OverflowError": "ArithmeticError",
	"ValueError": "Exception",
	"TypeError": "Exception",
	"NameError": "Exception",
	"LookupError": "Exception",
	"IndexError": "LookupError",
	"KeyError": "LookupError",
	"AttributeError": "Exception",
	"FrozenInstanceError": "AttributeError",
	"RuntimeError": "Exception",
	"RecursionError": "RuntimeError",
	"NotImplementedError": "RuntimeError",
	"StopIteration": "Exception",
	"AssertionError": "Exception",
	"OSError": "Exception",
	"FileNotFoundError": "OSError",
	"PermissionError": "OSError",
	"ImportError": "Exception",
	"ModuleNotFoundError": "ImportError",
	"EOFError": "Exception",
	"SyntaxError": "Exception",
	"JSONDecodeError": "ValueError",
	"UnboundLocalError": "NameError",
	"TimeoutError": "OSError"
}
const METHODS_BY_TYPE = {
	"str":
	[
		"join",
		"format",
		"format_map",
		"replace",
		"split",
		"rsplit",
		"splitlines",
		"strip",
		"rstrip",
		"lstrip",
		"upper",
		"lower",
		"casefold",
		"capitalize",
		"title",
		"swapcase",
		"find",
		"index",
		"rfind",
		"rindex",
		"startswith",
		"endswith",
		"count",
		"removeprefix",
		"removesuffix",
		"center",
		"ljust",
		"rjust",
		"zfill",
		"partition",
		"rpartition",
		"isdigit",
		"isdecimal",
		"isnumeric",
		"isalpha",
		"isalnum",
		"isspace",
		"islower",
		"isupper",
		"isidentifier",
		"isascii",
		"istitle",
		"isprintable",
		"expandtabs"
	],
	"list": ["append", "extend", "pop", "remove", "insert", "clear", "reverse", "sort", "copy", "index", "count"],
	"tuple": ["index", "count"],
	"dict": ["get", "update", "items", "values", "keys", "pop", "popitem", "setdefault", "clear", "copy", "fromkeys"],
	"set":
	[
		"add",
		"remove",
		"discard",
		"pop",
		"clear",
		"copy",
		"union",
		"intersection",
		"difference",
		"symmetric_difference",
		"issubset",
		"issuperset",
		"isdisjoint",
		"update",
		"intersection_update",
		"difference_update",
		"symmetric_difference_update"
	],
	"Counter": ["most_common", "elements", "subtract", "total"],
	"deque":
	["append", "appendleft", "extend", "extendleft", "pop", "popleft", "rotate", "reverse", "clear", "count", "remove", "index"],
	"file": ["__enter__", "__exit__", "write", "read", "readlines", "readline", "close", "writelines", "seek", "tell", "flush"],
	"path": ["exists", "read_text", "write_text"],
	"match": ["group", "groups", "start", "end", "span", "groupdict"],
	"writer": ["writerow", "writerows", "writeheader"],
	"date": ["isoformat", "weekday", "year", "month", "day"],
	"vec2": ["length", "dot", "normalized"]
}
var builtins = {}


func init_builtins():
	for key in (
		[
			"int",
			"str",
			"float",
			"list",
			"tuple",
			"bool",
			"dict",
			"set",
			"frozenset",
			"range",
			"type",
			"object",
			"BaseException",
			"NoneType"
		]
		+ PARENTS.keys()
	):
		builtins[key] = box("type", key)
	for key in (
		("len print input sum min max abs round sorted enumerate zip map filter any all reversed isinstance issubclass repr ord chr divmod pow iter next getattr setattr hasattr id callable hash bin hex oct format open super property staticmethod classmethod wait level rand vec2 slice")
		. split(" ")
	):
		builtins[key] = box("builtin", key)
	var elements = {}
	for i in ELEMENTS.size():
		elements[ELEMENTS[i]] = i
	builtins.Element = box("module", "Element", elements)
	builtins.Event = box("module", "Event", Equipment.RingEvent.duplicate())


func type_of(x):
	if tagged(x, "object"):
		return x.v
	if tagged(x, "exception") and x.d.cls != null:
		return x.d.cls
	var key = x.v if tagged(x, "exception") else kind(x)
	return builtins[key] if key in builtins else box("type", key)


func instance_of(x, cls, sub = false):
	if tagged(cls, "tuple"):
		for c in cls.v:
			if instance_of(x, c, sub):
				return true
		return false
	if not tagged(cls, "type") and not tagged(cls, "class"):
		fail("TypeError")
		return false
	var t = x if sub else type_of(x)
	if not tagged(t, "class") and not tagged(t, "type"):
		return false
	if t == cls or cls.v == "object":
		return true
	if tagged(t, "class"):
		for base in t.d.lineage:
			if base == cls or tagged(base, "type") and instance_of(base, cls, true):
				return true
	var key = t.v
	while key != null:
		if key == cls.v and tagged(cls, "type"):
			return true
		key = PARENTS.get(key, "int" if key == "bool" else null)
	return false


func iterator(x):
	if _failed:
		return end_marker
	if x is Box and x.k in ["iterator", "generator", "comprehension", "lazy", "file"]:
		return x
	if vm.has_special(x, "__iter__"):
		return vm.special(x, "__iter__", [])
	if vm.has_special(x, "__next__"):
		return x
	if tagged(x, "range"):
		return box("iterator", x, {"i": x.v})
	if tagged(x, "class") and "enum" in x.d:
		x = x.d.enum
	if mapping(x) or is_set(x):
		if not charge(data(x).size()):
			return end_marker
		x = data(x).keys()
	if tagged(x, "object") and x.v.d.get("named", false):
		x = x.d.values()
	if tagged(x, "tuple") or tagged(x, "deque"):
		x = x.v
	if not x is Array and not x is String and not vm.has_special(x, "__getitem__"):
		return fail("TypeError", "Hodnotu nelze procházet.", "Value is not iterable.")
	return box("iterator", x, {"i": 0})


func advance(it):
	if not charge():
		return end_marker
	if depth >= 95:
		too_deep()
		return end_marker
	depth += 1
	var x = next_item(it)
	depth -= 1
	if _failed and _exception == "StopIteration":
		catch_error()
		raised = null
		return end_marker
	return x if not _failed else end_marker


func next_item(it):
	if not it is Box:
		return fail("TypeError")
	match it.k:
		"generator":
			return vm.run_frame(it.v) if it.v.todo else end_marker
		"comprehension":
			return vm.next_comp(it)
		"lazy":
			return lazy_next(it)
		"file":
			var line = file_method(it, "readline", [])
			return end_marker if is_same(line, "") else line
		"object":
			return vm.special(it, "__next__", [])
		"iterator":
			var x = it.v
			var i = it.d.i
			if tagged(x, "range"):
				var step = x.d.step
				if (step > 0 and i >= x.d.stop) or (step < 0 and i <= x.d.stop):
					return end_marker
				it.d.i = x.d.stop if (step > 0 and i > MAX_INT - step) or (step < 0 and i < MIN_INT - step) else i + step
				return i
			it.d.i += 1
			if tagged(x, "object"):
				var value = vm.special(x, "__getitem__", [i])
				if _exception == "IndexError":
					catch_error()
					raised = null
					return end_marker
				return value
			return x[i] if i < (x.length() if x is String else x.size()) else end_marker
	return fail("TypeError")


func collect(x):
	var out = []
	if x is Array or tagged(x, "tuple"):
		return data(x).duplicate() if charge(data(x).size()) else []
	var it = iterator(x)
	while not _failed:
		var v = advance(it)
		if is_same(v, end_marker):
			break
		out.append(v)
	return out


func length(x):
	if x is String:
		return x.length()
	if x is Array or mapping(x) or is_set(x) or tagged(x, "tuple") or tagged(x, "deque"):
		return data(x).size()
	if tagged(x, "object") and x.v.d.get("named", false):
		return x.d.size()
	if tagged(x, "range"):
		var count = ceilf((float(x.d.stop) - float(x.v)) / x.d.step)
		if count >= 9223372036854775808.0:
			return overflow()
		return maxi(0, int(count))
	if vm.has_special(x, "__len__"):
		var count = vm.special(x, "__len__", [])
		if not count is int:
			return fail("TypeError")
		return count if count >= 0 else fail("ValueError")
	return fail("TypeError")


func slice_bounds(key, size):
	var step = key.v[2] if key.v[2] != null else 1
	if not step is int or step == 0:
		fail("ValueError")
		return [0, 0, 1]
	step = clampi(step, -size - 1, size + 1)
	var out = []
	for i in 2:
		var val = key.v[i]
		if val == null:
			val = [0, size][i] if step > 0 else [size - 1, -1][i]
		elif not val is int:
			fail("TypeError")
			return [0, 0, 1]
		else:
			if val < 0:
				val += size
			val = clampi(val, 0, size) if step > 0 else clampi(val, -1, size - 1)
		out.append(val)
	return [out[0], out[1], step]


func item_at(x, key):
	if _failed:
		return null
	if vm.has_special(x, "__getitem__"):
		return vm.special(x, "__getitem__", [key])
	if mapping(x):
		var d = data(x)
		key = key_for(d, key)
		if key in d:
			return d[key]
		if tagged(x, "Counter"):
			return 0
		if tagged(x, "defaultdict") and x.d.factory != null:
			d[key] = vm.invoke(x.d.factory, [], {})
			return d[key]
		var label = show(key, true)
		return fail("KeyError", label, label)
	if tagged(x, "type"):
		return x
	if tagged(x, "class") and x.d.has("enum") and key is String:
		return vm.attribute(x, key)
	if tagged(x, "object") and x.v.d.get("named", false):
		x = x.d.values()
	if tagged(x, "range"):
		var count = length(x)
		if _failed:
			return null
		if tagged(key, "slice"):
			var s = slice_bounds(key, count)
			var start = binary("+", x.v, binary("*", s[0], x.d.step))
			var stop = binary("+", x.v, binary("*", s[1], x.d.step))
			var step = binary("*", x.d.step, s[2])
			return box("range", start, {"stop": stop, "step": step})
		if not key is int:
			return fail("TypeError")
		if key < 0:
			key += count
		if key < 0 or key >= count:
			return fail("IndexError")
		return binary("+", x.v, binary("*", key, x.d.step))
	if not (x is String or x is Array or tagged(x, "tuple") or tagged(x, "deque")):
		return fail("TypeError")
	var size = length(x)
	if tagged(key, "slice"):
		var s = slice_bounds(key, size)
		var out = []
		for i in range(s[0], s[1], s[2]):
			if not charge():
				return null
			out.append(data(x)[i])
		if x is String:
			return "".join(out)
		return box("tuple", out) if tagged(x, "tuple") else out
	if not key is int:
		return fail("TypeError")
	if key < -size or key >= size:
		return fail("IndexError", "Index mimo rozsah.", "Index out of range.", "Indexy začínají nulou.", "Indices start at zero.")
	return data(x)[key]


func put_item(x, key, value, erase = false):
	if _failed:
		return
	if vm.has_special(x, "__setitem__"):
		return vm.special(x, "__setitem__", [key, value])
	if mapping(x):
		var d = data(x)
		key = key_for(d, key)
		if _failed:
			return
		mutated.append(d)
		if erase:
			if not d.erase(key):
				fail("KeyError")
		else:
			d[key] = value
	elif x is Array or tagged(x, "deque"):
		var a = data(x)
		mutated.append(a)
		if tagged(key, "slice"):
			var s = slice_bounds(key, a.size())
			var vals = [] if erase else collect(value)
			if not charge(a.size()):
				return
			if s[2] == 1:
				a.assign(a.slice(0, s[0]) + vals + a.slice(max(s[1], s[0])))
			else:
				var indices = range(s[0], s[1], s[2])
				if erase:
					if s[2] > 0:
						indices.reverse()
					for i in indices:
						if not charge(a.size() - i):
							return
						a.remove_at(i)
				elif vals.size() != indices.size():
					fail("ValueError")
				else:
					for i in indices.size():
						a[indices[i]] = vals[i]
		elif not key is int or key < -a.size() or key >= a.size():
			fail("IndexError")
		elif erase:
			if charge(a.size()):
				a.remove_at(key)
		else:
			a[key] = value
	else:
		fail("TypeError")


func ordered(seq, key = null, reverse = false):
	# Stabilní slučování. Klíč se spočítá právě jednou pro každý prvek.
	var rows = []
	for x in seq:
		if not charge():
			return []
		rows.append([x, x if key == null else vm.invoke(key, [x], {})])
	var width = 1
	while width < rows.size() and charge(rows.size()):
		var out = []
		for start in range(0, rows.size(), width * 2):
			var i = start
			var mid = min(i + width, rows.size())
			var j = mid
			var end = min(mid + width, rows.size())
			while i < mid or j < end:
				if _failed:
					return []
				if (
					i >= mid
					or (j < end and truth(binary("<", rows[i][1], rows[j][1]) if reverse else binary("<", rows[j][1], rows[i][1])))
				):
					out.append(rows[j])
					j += 1
				else:
					out.append(rows[i])
					i += 1
		rows = out
		width *= 2
	return rows.map(func(row): return row[0])


func builtin(key, args, kw):
	var n = args.size()
	var a = args[0] if n else null
	var b = args[1] if n > 1 else null
	var c = args[2] if n > 2 else null
	if key in PARENTS or key == "BaseException":
		return vm.exception(key, show(a) if n else "")
	match key:
		"wait", "rand", "level":
			return api_call(key, null, args)
		"vec2":
			if n == 2 and number(a) and number(b):
				return Vector2(a, b)
		"print":
			var sep = kw.get("sep", " ")
			var end = kw.get("end", "\n")
			if not sep is String or not end is String or not charge(n * sep.length() + end.length()):
				return fail("TypeError")
			var parts = []
			for x in args:
				parts.append(show(x))
				if _failed:
					return null
			var text = sep.join(parts) + end
			if kw.has("file"):
				file_method(kw.file, "write", [text])
			else:
				write(text)
			return null
		"input":
			if n:
				write(show(a))
			var line = read_line()
			if line == null:
				return fail("EOFError", "Konec vstupu.", "End of input.")
			charge(line.length())
			return line
		"len":
			return length(a)
		"int":
			return integer(a, kw.get("base", b if n > 1 else 10)) if n else 0
		"float":
			if not n:
				return 0.0
			if number(a):
				return float(a)
			if a is String and charge(a.length()):
				if a.strip_edges().is_valid_float():
					return parse_float(a)
				return fail("ValueError")
		"str", "repr":
			return show(a, key == "repr") if n else ""
		"bool":
			return truth(a)
		"tuple", "list":
			var out = collect(a) if n else []
			return out if key == "list" else box("tuple", out)
		"set", "frozenset":
			var d = {}
			if n:
				for x in collect(a):
					d[key_for(d, x)] = true
					if _failed:
						break
			return box(key, d)
		"dict":
			var d = {}
			if n and mapping(a):
				if charge(data(a).size()):
					d = data(a).duplicate()
			elif n:
				for x in collect(a):
					var pair = collect(x)
					if pair.size() != 2:
						return fail("ValueError")
					d[key_for(d, pair[0])] = pair[1]
			d.merge(kw, true)
			return d
		"range":
			if n < 1 or n > 3 or not args.all(func(x): return x is int):
				return fail("TypeError")
			if n == 3 and c == 0:
				return fail("ValueError")
			return box("range", 0 if n == 1 else a, {"stop": a if n == 1 else b, "step": c if n == 3 else 1})
		"slice":
			return box("slice", [null, a, null] if n == 1 else [a, b, c])
		"abs":
			if vm.has_special(a, "__abs__"):
				return vm.special(a, "__abs__", [])
			if number(a):
				return overflow() if a is int and a == MIN_INT else abs(int(a) if a is bool else a)
		"round":
			b = kw.get("ndigits", b)
			if not number(a) or not (b == null or b is int):
				return fail("TypeError")
			if a is int and (b == null or b >= 0):
				return a
			if a is bool:
				a = int(a)
			var rounded = fixed(a, clampi(b if b != null else 0, -310, 325))
			if _failed:
				return null
			return integer(rounded) if b == null or a is int else parse_float(rounded)
		"divmod":
			return box("tuple", [binary("//", a, b), binary("%", a, b)])
		"pow":
			var value = binary("**", a, b)
			return value if c == null else binary("%", value, c)
		"chr":
			if a is int and a > 0 and a <= 0x10ffff and (a < 0xd800 or a > 0xdfff):
				return String.chr(a)
			return fail("ValueError")
		"ord":
			if a is String and a.length() == 1:
				return a.unicode_at(0)
		"bin", "hex", "oct":
			if a is int:
				return radix(a, {"bin": 2, "hex": 16, "oct": 8}[key], {"bin": "0b", "hex": "0x", "oct": "0o"}[key])
		"format":
			return format_value(a, ":" + b if b is String else "")
		"sorted":
			return ordered(collect(a), kw.get("key"), truth(kw.get("reverse")))
		"sum", "min", "max", "any", "all":
			var it = iterator(args if key in ["min", "max"] and n > 1 else a)
			var acc = kw.get("start", b if n > 1 else 0)
			var best
			var first = true
			while not _failed:
				var x = advance(it)
				if is_same(x, end_marker):
					break
				match key:
					"sum":
						acc = binary("+", acc, x)
					"any", "all":
						if truth(x) == (key == "any"):
							return key == "any"
					_:
						var val = vm.invoke(kw.key, [x], {}) if kw.get("key") != null else x
						if first or truth(binary("<", val, best) if key == "min" else binary("<", best, val)):
							best = val
							acc = x
				first = false
			if key in ["any", "all"]:
				return key == "all"
			if first and key != "sum":
				return kw.default if kw.has("default") else fail("ValueError")
			return acc
		"reversed":
			var out = collect(a)
			out.reverse()
			return iterator(out)
		"enumerate", "zip", "map", "filter":
			return lazy(key, args, kw)
		"iter":
			return iterator(a)
		"next":
			var v = advance(a)
			if is_same(v, end_marker):
				return b if n > 1 else fail("StopIteration")
			return v
		"type":
			return type_of(a)
		"isinstance", "issubclass":
			return instance_of(a, b, key == "issubclass")
		"getattr", "hasattr":
			if not b is String:
				return fail("TypeError")
			var v = vm.attribute(a, b, key == "hasattr" or n == 3)
			if key == "hasattr":
				return not is_same(v, end_marker)
			return c if is_same(v, end_marker) else v
		"setattr":
			if b is String and n == 3:
				return vm.put_attr(a, b, c)
		"id":
			if a is Box:
				return a.get_instance_id()
			if not charge(ids.size()):
				return null
			for i in ids.size():
				if is_same(a, ids[i]):
					return i + 1
			ids.append(a)
			return ids.size()
		"hash":
			if vm.has_special(a, "__hash__"):
				return vm.special(a, "__hash__", [])
			if a is int:
				return a if a != -1 else -2
			if a is Array or mapping(a) or tagged(a, "set"):
				return fail("TypeError")
			return hash(show(a, true))
		"callable":
			return (
				(a is Box and a.k in ["function", "type", "builtin", "native", "bound", "method", "class", "partial", "cached"])
				or vm.has_special(a, "__call__")
			)
		"super":
			var owner = vm.env.d.get("owner")
			if owner != null:
				return box("super", owner, {"receiver": vm.env.d.receiver})
		"staticmethod", "classmethod", "property":
			return box("static" if key == "staticmethod" else key, a)
		"open":
			return open_file(a, kw.get("mode", b if n > 1 else "r"))
		"date":
			return native("datetime.date", args, kw)
		"Counter", "defaultdict", "OrderedDict", "deque":
			return native("collections." + key, args, kw)
		"TestCase", "ABC", "Enum", "object":
			return box("object", box("class", key, {"attrs": {}, "lineage": []}))
	return fail("TypeError")


func method(x, key, args, kw):
	var n = args.size()
	var a = args[0] if n else null
	var b = args[1] if n > 1 else null
	if x is Handle:
		return api_call(x.kind + "." + key, x, args)
	if x is Vector2:
		if key == "length":
			return x.length()
		if key == "normalized":
			return x.normalized()
		if key == "dot" and a is Vector2:
			return x.dot(a)
	if x is String:
		return string_method(x, key, args, kw)
	if tagged(x, "file"):
		return file_method(x, key, args)
	if x is Box and x.k in ["writer", "match", "date", "path"]:
		return native(x.k + "." + key, args, kw, x)
	if x is Array or tagged(x, "tuple") or tagged(x, "deque"):
		var arr = data(x)
		if key in ["count", "index", "remove"]:
			var count = 0
			for i in arr.size():
				if _failed:
					return null
				if equal(arr[i], a):
					if key == "index":
						return i
					if key == "remove":
						if charge(arr.size()):
							arr.remove_at(i)
						return null
					count += 1
			return count if key == "count" else fail("ValueError")
		if tagged(x, "tuple"):
			return fail("AttributeError")
		mutated.append(arr)
		match key:
			"append", "appendleft":
				if n != 1:
					return fail("TypeError")
				if key == "append":
					arr.append(a)
				elif charge(arr.size()):
					arr.push_front(a)
			"extend", "extendleft":
				var extra = collect(a)
				if key == "extend":
					arr.append_array(extra)
				elif charge(arr.size()):
					extra.reverse()
					arr.assign(extra + arr)
			"insert":
				if not a is int or n != 2:
					return fail("TypeError")
				if charge(arr.size()):
					arr.insert(clampi(a if a >= 0 else arr.size() + a, 0, arr.size()), b)
			"pop", "popleft":
				var i = a if n else (0 if key == "popleft" else -1)
				if not i is int or i >= arr.size() or i < -arr.size():
					return fail("IndexError")
				if i < 0:
					i += arr.size()
				if charge(arr.size() - i):
					return arr.pop_at(i)
			"clear":
				arr.clear()
			"reverse":
				if charge(arr.size()):
					arr.reverse()
			"sort":
				var out = ordered(arr, kw.get("key"), truth(kw.get("reverse")))
				if not _failed:
					arr.assign(out)
			"copy":
				return collect(arr)
			"rotate":
				if arr and charge(arr.size()):
					if n and not a is int:
						return fail("TypeError")
					var amount = posmod(a if n else 1, arr.size())
					if amount:
						arr.assign(arr.slice(-amount) + arr.slice(0, -amount))
		if tagged(x, "deque") and x.d.maxlen != null and arr.size() > x.d.maxlen:
			arr.assign(arr.slice(0, x.d.maxlen) if key.ends_with("left") else arr.slice(arr.size() - x.d.maxlen))
		return null
	if mapping(x):
		var d = data(x)
		mutated.append(d)
		match key:
			"get", "pop", "setdefault":
				var k = key_for(d, a)
				if _failed:
					return null
				if key == "pop" and not d.has(k) and n < 2:
					return fail("KeyError")
				if key == "setdefault" and not d.has(k):
					d[k] = b
				var v = d.get(k, b)
				if key == "pop":
					d.erase(k)
				return v
			"items", "keys", "values", "copy", "popitem":
				if not charge(d.size()):
					return null
				if key == "items":
					var out = []
					for k in d:
						out.append(box("tuple", [k, d[k]]))
					return out
				if key == "keys":
					return d.keys()
				if key == "values":
					return d.values()
				if key == "copy":
					return d.duplicate()
				if not d:
					return fail("KeyError")
				var k = d.keys().back()
				var val = d[k]
				d.erase(k)
				return box("tuple", [k, val])
			"fromkeys":
				var out = {}
				for k in collect(a):
					out[key_for(out, k)] = b
				return out
			"clear":
				d.clear()
			"update", "subtract":
				if tagged(x, "Counter"):
					counter_update(d, a, key == "subtract")
				else:
					var more = builtin("dict", args, kw)
					if not _failed:
						d.merge(more, true)
			"most_common":
				var keys = ordered(d.keys(), box("native", "counter_key", {"obj": d}), true)
				var out = []
				for k in keys.slice(0, max(0, a) if a is int else keys.size()):
					out.append(box("tuple", [k, d[k]]))
				return out
			"total":
				return builtin("sum", [d.values()], {})
			"elements":
				var out = []
				for k in d:
					if not d[k] is int or not charge(d[k]):
						return fail("TypeError")
					for i in max(0, d[k]):
						out.append(k)
				return iterator(out)
		return null
	if is_set(x):
		var d = x.v
		if x.k == "frozenset" and (key in ["add", "remove", "discard", "clear", "pop"] or key.ends_with("update")):
			return fail("AttributeError")
		match key:
			"add":
				d[key_for(d, a)] = true
			"remove", "discard":
				if not d.erase(key_for(d, a)) and key == "remove":
					return fail("KeyError")
			"pop":
				if not d:
					return fail("KeyError")
				if not charge(d.size()):
					return null
				var k = d.keys()[0]
				d.erase(k)
				return k
			"clear":
				d.clear()
			"copy":
				return box(x.k, d.duplicate()) if charge(d.size()) else null
			_:
				var op = (
					{
						"union": "|",
						"update": "|",
						"intersection": "&",
						"difference": "-",
						"symmetric_difference": "^",
						"issubset": "<=",
						"issuperset": ">=",
						"isdisjoint": "!"
					}
					. get(key.trim_suffix("_update"), "")
				)
				var value = x
				for arg in args:
					var other = builtin("set", [arg], {})
					if _failed or not is_set(value):
						return fail("TypeError")
					value = set_op(op, value, other)
				if key.ends_with("update") and is_set(value):
					x.v = value.v
				else:
					return value
		return null
	return fail("TypeError")


func set_op(op, a, b):
	if not charge(a.v.size() + b.v.size()):
		return null
	if op in [">", ">="]:
		return set_op("<" if op == ">" else "<=", b, a)
	var out = {}
	if op == "<" and a.v.size() >= b.v.size():
		return false
	for k in a.v:
		var found = b.v.has(key_for(b.v, k))
		if _failed:
			return null
		if op in ["<", "<="] and not found:
			return false
		if op == "!" and found:
			return false
		if op == "|" or (op == "&" and found) or (op in ["-", "^"] and not found):
			out[k] = true
	if op in ["<", "<=", "!"]:
		return true
	if op in ["|", "^"]:
		for k in b.v:
			if not a.v.has(key_for(a.v, k)):
				out[k] = true
			if _failed:
				return null
	return box(a.k, out)

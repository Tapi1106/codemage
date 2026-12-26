extends "res://scripts/systems/lang/py_text.gd"
## Výslovný seznam povolených modulů. Žádné cesty ani jména nevedou na disk.
const Source = preload("res://scripts/systems/lang/py_stdlib.gd")
const ModuleParser = preload("res://scripts/systems/lang/py_parser.gd")
const EXPORTS = {
	"__future__": "annotations",
	"math":
	"ceil floor sqrt isqrt exp sin cos tan asin acos atan atan2 log log10 log2 degrees radians trunc fabs pow isfinite isinf isnan copysign fmod",
	"random": "seed random randint randrange choice choices uniform shuffle sample",
	"collections": "namedtuple",
	"functools": "lru_cache cache partial",
	"dataclasses": "dataclass field asdict astuple replace is_dataclass",
	"enum": "auto",
	"abc": "abstractmethod",
	"json": "dumps loads",
	"copy": "copy deepcopy",
	"statistics": "",
	"string": "",
	"itertools": "",
	"typing": "",
	"csv": "reader writer DictReader DictWriter",
	"re": "match search fullmatch findall finditer sub split",
	"pathlib": "Path",
	"sys": "exit",
	"os": "",
	"os.path": "exists join",
	"datetime": "",
	"time": "perf_counter sleep",
	"unittest": "main"
}
var ids = []
var files = {}
var clock_time = 0.0
var parsed = {}


func library(key):
	if not key in EXPORTS:
		return null
	var mod = box("module", key, {"__name__": key})
	for label in EXPORTS[key].split(" ", false):
		mod.d[label] = box("native", key + "." + label)
	match key:
		"math":
			mod.d.merge({"pi": PI, "tau": TAU, "e": exp(1.0), "inf": INF, "nan": NAN})
		"sys":
			mod.d.argv = ["main.py"]
		"re":
			mod.d.merge({"I": 2, "IGNORECASE": 2, "M": 8, "MULTILINE": 8, "S": 16, "DOTALL": 16})
		"os":
			mod.d.path = vm.load_module("os.path")
		"enum":
			mod.d.Enum = box("type", "Enum")
		"json":
			mod.d.JSONDecodeError = vm.builtins.JSONDecodeError
		"datetime":
			mod.d.date = box("type", "date")
		"dataclasses":
			mod.d.FrozenInstanceError = vm.builtins.FrozenInstanceError
		"collections":
			for label in ["Counter", "defaultdict", "OrderedDict", "deque"]:
				mod.d[label] = box("type", label)
		"string":
			var letters = "abcdefghijklmnopqrstuvwxyz"
			mod.d.merge(
				{
					"ascii_lowercase": letters,
					"ascii_uppercase": letters.to_upper(),
					"ascii_letters": letters + letters.to_upper(),
					"digits": "0123456789",
					"hexdigits": "0123456789abcdefABCDEF",
					"whitespace": " \t\n\r\u000b\f",
					"punctuation": "!\"#$%&'()*+,-./:;<=>?@[\\]^_" + String.chr(96) + "{|}~"
				}
			)
	if key in Source.SOURCES:
		if not parsed.has(key):
			var parser = ModuleParser.new(self, key)
			parsed[key] = parser.parse(Source.SOURCES[key])
			if parser.failed:
				return fail("ImportError", _diagnostics.back().message, _diagnostics.back().message)
		var prev = vm.env
		var path = file
		file = key
		vm.env = vm.scope(null, mod.d)
		vm.execute(parsed[key])
		vm.env = prev
		file = path
	return mod


func lazy(key, args, kw):
	if (key == "map" and args.size() < 2) or (key == "filter" and args.size() != 2) or (key == "enumerate" and not args):
		return fail("TypeError")
	var seqs = args if key == "zip" else ([args[0]] if key == "enumerate" else args.slice(1))
	var its = []
	for x in seqs:
		its.append(vm.iterator(x))
	return box(
		"lazy",
		key,
		{"its": its, "fn": args[0] if args else null, "i": kw.get("start", args[1] if key == "enumerate" and args.size() > 1 else 0)}
	)


func lazy_next(it):
	while it.d.its and charge():
		var vals = []
		for stream in it.d.its:
			var x = vm.advance(stream)
			if is_same(x, end_marker):
				return end_marker
			vals.append(x)
		match it.v:
			"map":
				return vm.invoke(it.d.fn, vals, {})
			"filter":
				if truth(vm.invoke(it.d.fn, vals, {}) if it.d.fn != null else vals[0]):
					return vals[0]
			"enumerate":
				var i = it.d.i
				it.d.i = binary("+", i, 1)
				return box("tuple", [i, vals[0]])
			"zip":
				return box("tuple", vals)
	return end_marker


func counter_update(d, seq, subtract = false):
	var sign = -1 if subtract else 1
	for key in vm.collect(seq):
		if not charge():
			break
		var k = key_for(d, key)
		var delta = binary("*", sign, data(seq)[key]) if mapping(seq) else sign
		d[k] = binary("+", d.get(k, 0), delta)


func native(key, args, kw, obj = null):
	var n = args.size()
	var a = args[0] if n else null
	var b = args[1] if n > 1 else null
	var c = args[2] if n > 2 else null
	if key.begins_with("unbound.") and n:
		return vm.method(a, key.substr(8), args.slice(1), kw)
	if key.begins_with("math."):
		return math_call(key.substr(5), a, b)
	if key.begins_with("random."):
		return random_call(key.substr(7), args, kw)
	if key.begins_with("re."):
		return regex_call(key.substr(3), args, kw)
	if key.begins_with("csv."):
		return csv_call(key.substr(4), args, kw)
	if key.begins_with("writer."):
		return csv_write(obj, key.substr(7), a)
	if key.begins_with("match."):
		var m = obj.v
		if not n:
			a = 0
		if not (a is int and a >= 0 and a <= m.get_group_count() or a is String and a in m.names):
			return fail("IndexError")
		match key:
			"match.group":
				if n <= 1:
					return m.get_string(a) if m.get_start(a) >= 0 else null
				var parts = []
				for group in args:
					parts.append(native(key, [group], {}, obj))
				return box("tuple", parts)
			"match.groups":
				return box("tuple", Array(m.strings).slice(1))
			"match.start":
				return m.get_start(a)
			"match.end":
				return m.get_end(a)
			"match.span":
				return box("tuple", [m.get_start(a), m.get_end(a)])
			"match.groupdict":
				var out = {}
				for name in m.names:
					out[name] = m.get_string(name)
				return out
	match key:
		"setter":
			obj.d.setter = a
			return obj
		"abc.abstractmethod":
			if tagged(a, "function"):
				a.d.abstract = true
				return a
		"enum.auto":
			return box("auto")
		"dataclasses.field":
			return box("field", null, kw)
		"dataclasses.dataclass":
			if not n:
				return box("partial", box("native", key), {"args": [], "kw": kw})
			if not tagged(a, "class"):
				return fail("TypeError")
			a.d.fields = a.d.annotations.duplicate()
			a.d.options = kw
			return a
		"dataclasses.is_dataclass":
			return (tagged(a, "object") and a.v.d.has("fields")) or (tagged(a, "class") and a.d.has("fields"))
		"dataclasses.asdict", "dataclasses.astuple", "dataclasses.replace":
			if not tagged(a, "object"):
				return fail("TypeError")
			if key == "dataclasses.replace":
				return vm.invoke(a.v, [], a.d.merged(kw, true))
			return a.d.duplicate() if key == "dataclasses.asdict" else box("tuple", a.d.values())
		"collections.namedtuple":
			if not a is String or b is String and not charge(b.length()):
				return fail("TypeError")
			var fields = Array(b.replace(",", " ").split(" ", false)) if b is String else vm.collect(b)
			for field in fields:
				if not field is String:
					return fail("TypeError")
			var attr = {}
			var defs = vm.collect(kw.defaults) if kw.get("defaults") != null else []
			if defs.size() > fields.size():
				return fail("TypeError")
			for i in defs.size():
				attr[fields[fields.size() - defs.size() + i]] = defs[i]
			return box(
				"class", a, {"attrs": attr, "lineage": [], "fields": fields, "named": true, "options": {"order": true, "frozen": true}}
			)
		"collections.Counter":
			var out = {}
			if n:
				counter_update(out, a)
			counter_update(out, kw)
			return box("Counter", out)
		"counter_key":
			return obj.get(a, 0)
		"collections.defaultdict":
			return box("defaultdict", vm.builtin("dict", args.slice(1), kw), {"factory": a})
		"collections.OrderedDict":
			return box("OrderedDict", vm.builtin("dict", args, kw))
		"collections.deque":
			var cap = kw.get("maxlen", b)
			if cap != null and (not cap is int or cap < 0):
				return fail("ValueError")
			var out = vm.collect(a) if n else []
			if cap != null and out.size() > cap:
				out = out.slice(out.size() - cap)
			return box("deque", out, {"maxlen": cap})
		"functools.lru_cache", "functools.cache":
			if not n or a == null or a is int:
				if n:
					kw.maxsize = a
				return box("partial", box("native", key), {"args": [], "kw": kw})
			var cap = kw.get("maxsize", 128 if key != "functools.cache" else null)
			if cap != null and not cap is int:
				return fail("TypeError")
			return box("cached", a, {"cache": {}, "maxsize": _limit if cap == null else cap})
		"functools.partial":
			return box("partial", a, {"args": args.slice(1), "kw": kw})
		"copy.copy", "copy.deepcopy":
			return clone(a, key == "copy.deepcopy")
		"json.dumps":
			return json_text(a, kw, 0)
		"json.loads":
			if not a is String or not charge(a.length()):
				return fail("TypeError")
			var json = JSON.new()
			if json.parse(a) != OK:
				return fail("JSONDecodeError")
			return vm.to_game_value(json.data, true)
		"pathlib.Path", "os.path.join":
			var parts = []
			for x in args:
				if tagged(x, "path"):
					x = x.v
				if not x is String or not charge(x.length()):
					return fail("TypeError")
				if x.begins_with("/"):
					parts.clear()
				parts.append(x.trim_suffix("/"))
			var path = "/".join(parts)
			return box("path", path) if key == "pathlib.Path" else path
		"os.path.exists", "path.exists":
			return files.has(obj.v if obj != null else data(a))
		"path.read_text":
			var f = open_file(obj.v, "r")
			return file_method(f, "read", []) if not _failed else null
		"path.write_text":
			var f = open_file(obj.v, "w")
			return file_method(f, "write", [a]) if not _failed else null
		"sys.exit":
			vm.raise_value(vm.exception("SystemExit", show(a) if n else ""))
			return null
		"time.perf_counter":
			return clock_time + _steps * 0.000001
		"time.sleep":
			if not number(a) or a < 0:
				return fail("ValueError")
			clock_time += a
			return null
		"datetime.today":
			return native("datetime.date", [2000, 1, 1], {})
		"datetime.date":
			if a is int and b is int and c is int and a >= 1 and a <= 9999 and b >= 1 and b <= 12 and c >= 1 and c <= 31:
				return box("date", "%04d-%02d-%02d" % [a, b, c], {"year": a, "month": b, "day": c})
			return fail("ValueError")
		"date.isoformat":
			return obj.v
		"date.weekday":
			return (Time.get_datetime_dict_from_datetime_string(obj.v, true).weekday + 6) % 7
		"unittest.main":
			var attrs = vm.modules["__main__"].d
			for name in attrs.keys():
				var cls = attrs[name]
				if name.begins_with("test_") and tagged(cls, "function"):
					vm.invoke(cls, [], {})
				if not tagged(cls, "class") or not cls.d.lineage.has(vm.modules.unittest.d.TestCase):
					continue
				for test in cls.d.attrs.keys():
					if not test.begins_with("test"):
						continue
					var instance = vm.invoke(cls, [], {})
					for step in ["setUp", test, "tearDown"]:
						if vm.has_special(instance, step):
							vm.special(instance, step, [])
						if _failed:
							return null
			return null
	return fail("TypeError")


func clone(x, deep, level = 0):
	if level > 40:
		return too_deep()
	if not charge():
		return null
	if x is Array:
		if not charge(x.size()):
			return null
		var out = x.duplicate()
		if deep:
			for i in x.size():
				out[i] = clone(x[i], deep, level + 1)
				if _failed:
					break
		return out
	if mapping(x) or tagged(x, "object") or is_set(x):
		var d = x.d if tagged(x, "object") else data(x)
		if not charge(d.size()):
			return null
		var out = d.duplicate()
		if deep:
			for k in d:
				out[k] = clone(d[k], deep, level + 1)
				if _failed:
					break
		if x is Dictionary:
			return out
		return box("object", x.v, out) if tagged(x, "object") else box(x.k, out, x.d)
	return x


func math_call(key, a, b):
	if not number(a) or (b != null and not number(b)):
		return fail("TypeError")
	match key:
		"ceil":
			return integer(ceilf(a))
		"floor":
			return integer(floorf(a))
		"trunc":
			return integer(a)
		"fabs":
			return absf(a)
		"sqrt", "isqrt":
			if a < 0:
				return fail("ValueError")
			return sqrt(a) if key == "sqrt" else int(sqrt(a))
		"exp":
			return exp(a)
		"sin":
			return sin(a)
		"cos":
			return cos(a)
		"tan":
			return tan(a)
		"asin":
			return asin(a)
		"acos":
			return acos(a)
		"atan":
			return atan(a)
		"degrees":
			return rad_to_deg(a)
		"radians":
			return deg_to_rad(a)
		"isfinite":
			return is_finite(a)
		"isinf":
			return is_inf(a)
		"isnan":
			return is_nan(a)
		"log", "log2", "log10":
			if a <= 0:
				return fail("ValueError")
			if key == "log2":
				b = 2
			if key == "log10":
				b = 10
			if b != null and (b <= 0 or b == 1):
				return fail("ValueError")
			return log(a) if b == null else log(a) / log(b)
	if b == null:
		return fail("TypeError")
	match key:
		"atan2":
			return atan2(a, b)
		"pow":
			return pow(a, b)
		"copysign":
			return absf(a) * (-1 if b < 0 else 1)
		"fmod":
			return fmod(a, b) if b != 0 else fail("ValueError")
	return fail("ValueError")


func random_call(key, args, kw):
	var a = args[0] if args else null
	var b = args[1] if args.size() > 1 else null
	match key:
		"seed":
			_rng.seed = a if a is int else hash(show(a))
			return null
		"random":
			return float(_rng.randi()) / 4294967296.0
		"uniform":
			if number(a) and number(b):
				return _rng.randf_range(a, b)
		"randint":
			if a is int and b is int and a <= b and a >= -2147483647 and b <= 2147483647:
				return _rng.randi_range(a, b)
		"randrange":
			return random_call("choice", [vm.builtin("range", args, {})], {})
		"shuffle", "choice", "sample", "choices":
			var vals = vm.collect(a)
			if key == "choice":
				return vals[_rng.randi_range(0, vals.size() - 1)] if vals else fail("IndexError")
			var k = kw.get("k", 1 if key == "choices" else b)
			if key == "choices":
				if not k is int or not vals or not charge(k):
					return fail("ValueError")
				var out = []
				for i in max(0, k):
					out.append(vals[_rng.randi_range(0, vals.size() - 1)])
				return out
			for i in vals.size():
				var j = _rng.randi_range(i, vals.size() - 1)
				var tmp = vals[i]
				vals[i] = vals[j]
				vals[j] = tmp
			if key == "shuffle" and a is Array:
				a.assign(vals)
				return null
			if k is int and k >= 0 and k <= vals.size():
				return vals.slice(0, k)
	return fail("ValueError")


func open_file(path, mode):
	if tagged(path, "path"):
		path = path.v
	if not path is String or not mode is String:
		return fail("TypeError")
	if not charge(path.length() + mode.length()):
		return null
	mode = mode.replace("t", "")
	if mode not in ["r", "w", "a"]:
		return fail("ValueError")
	if mode == "r" and not files.has(path):
		return fail(
			"FileNotFoundError",
			"Soubor " + path + " neexistuje.",
			"File not found: " + path,
			"Zkontroluj název virtuálního souboru.",
			"Check the virtual filename."
		)
	if mode == "w" or not files.has(path):
		files[path] = ""
	if not files[path] is String:
		return fail("TypeError")
	return box("file", path, {"pos": files[path].length() if mode == "a" else 0, "mode": mode, "closed": false})


func file_method(f, key, args):
	if not tagged(f, "file"):
		return fail("TypeError")
	if key in ["__exit__", "close"]:
		f.d.closed = true
		return null
	if f.d.closed:
		return fail("ValueError")
	if key == "__enter__":
		return f
	var a = args[0] if args else null
	var s = files[f.v]
	if key == "tell":
		return f.d.pos
	if key == "flush":
		return null
	if key == "seek" and a is int and a >= 0 and a <= s.length():
		f.d.pos = a
		return a
	if key == "writelines":
		for line in vm.collect(a):
			file_method(f, "write", [line])
			if _failed:
				break
		return null
	if key == "write":
		if f.d.mode == "r" or not a is String:
			return fail("TypeError")
		if not charge(a.length() + s.length() / 32):
			return null
		if f.d.mode == "a":
			f.d.pos = s.length()
		files[f.v] = s.left(f.d.pos) + a + s.substr(f.d.pos + a.length())
		f.d.pos += a.length()
		return a.length()
	if f.d.mode != "r":
		return fail("OSError")
	if key == "readlines":
		return vm.collect(f)
	if a != null and not a is int:
		return fail("TypeError")
	var end = s.length()
	if key == "readline":
		var newline = s.find("\n", f.d.pos)
		if newline >= 0:
			end = newline + 1
	if a != null and a >= 0:
		end = min(end, f.d.pos + min(a, s.length()))
	if not charge(end - f.d.pos):
		return null
	var value = s.substr(f.d.pos, end - f.d.pos)
	f.d.pos = end
	return value


func csv_call(key, args, kw):
	if not args:
		return fail("TypeError")
	var names = kw.get("fieldnames", args[1] if args.size() > 1 else null)
	if names != null:
		names = vm.collect(names)
	var sep = kw.get("delimiter", ",")
	if not sep is String or sep.length() != 1:
		return fail("TypeError")
	if key in ["writer", "DictWriter"]:
		return box("writer", args[0], {"names": names, "sep": sep, "end": kw.get("lineterminator", "\r\n")})
	var out = []
	var row = []
	var field = ""
	var quoted = false
	for line in vm.collect(args[0]):
		if not line is String or not charge(line.length()):
			return fail("TypeError")
		var i = 0
		while i < line.length():
			var ch = line[i]
			if ch == '"':
				if quoted and line.substr(i, 2) == '""':
					field += '"'
					i += 1
				else:
					quoted = not quoted
			elif ch == sep and not quoted:
				row.append(field)
				field = ""
			elif quoted or ch not in "\r\n":
				field += ch
			i += 1
		if quoted:
			continue
		if field or row or line.strip_edges() != "":
			row.append(field)
		field = ""
		if key == "DictReader":
			if names == null:
				names = row
			elif row:
				var record = {}
				if not charge(names.size()):
					return null
				for j in names.size():
					record[key_for(record, names[j])] = row[j] if j < row.size() else null
				out.append(record)
		else:
			out.append(row)
		row = []
	return vm.iterator(out)


func csv_write(obj, key, row):
	if key == "writerows":
		for part in vm.collect(row):
			csv_write(obj, "writerow", part)
			if _failed:
				break
		return null
	var vals = []
	if key == "writeheader":
		vals = obj.d.names
	elif obj.d.names != null:
		if not mapping(row):
			return fail("TypeError")
		for name in obj.d.names:
			vals.append(data(row).get(name, ""))
	else:
		vals = vm.collect(row)
	if vals == null or not obj.d.end is String or not charge(obj.d.end.length()):
		return fail("TypeError")
	var parts = []
	for value in vals:
		var s = show(value) if value != null else ""
		if obj.d.sep in s or '"' in s or "\n" in s or "\r" in s:
			s = '"' + s.replace('"', '""') + '"'
		parts.append(s)
		if _failed:
			return null
	return file_method(obj.v, "write", [obj.d.sep.join(parts) + obj.d.end])


func regex_call(key, args, kw):
	if args.size() < (3 if key == "sub" else 2):
		return fail("TypeError")
	var pattern = args[0]
	var s = args[2] if key == "sub" else args[1]
	if not s is String or not pattern is String:
		return fail("TypeError")
	if pattern.length() > 1024 or not charge((s.length() + 1) * (pattern.length() + 1)):
		return fail("ValueError")
	var flags = kw.get("flags", args[2] if args.size() > 2 and key not in ["sub", "split"] else 0)
	if not flags is int:
		return fail("TypeError")
	if key == "match":
		pattern = "\\A(?:" + pattern + ")"
	if key == "fullmatch":
		pattern = "\\A(?:" + pattern + ")\\z"
	if flags & 2:
		pattern = "(?i)" + pattern
	if flags & 8:
		pattern = "(?m)" + pattern
	if flags & 16:
		pattern = "(?s)" + pattern
	var re = RegEx.new()
	if re.compile("(*LIMIT_MATCH=2500)(*LIMIT_DEPTH=128)(*UCP)" + pattern, false) != OK:
		return fail("ValueError", "Chybný regulární výraz.", "Invalid regular expression.")
	if key in ["match", "fullmatch", "search"]:
		var m = re.search(s)
		return box("match", m) if m != null else null
	var out = []
	var pos = 0
	var count = kw.get("count", args[3] if key == "sub" and args.size() > 3 else 0)
	if key == "split":
		count = kw.get("maxsplit", args[2] if args.size() > 2 else 0)
	if not count is int or count < 0:
		return fail("ValueError")
	for m in re.search_all(s):
		if not charge(m.get_group_count() + 1):
			return null
		var groups = Array(m.strings).slice(1)
		match key:
			"findall":
				out.append(m.get_string() if not groups else (groups[0] if groups.size() == 1 else box("tuple", groups)))
			"finditer":
				out.append(box("match", m))
			"sub", "split":
				out.append(s.substr(pos, m.get_start() - pos))
				pos = m.get_end()
				if key == "split":
					out.append_array(groups)
				else:
					var repl = args[1]
					if not repl is String:
						repl = vm.invoke(repl, [box("match", m)], {})
					if not repl is String or not charge(repl.length()):
						return fail("TypeError")
					for i in min(groups.size(), 9):
						var tag = "\\" + str(i + 1)
						if not charge(repl.length() + repl.count(tag) * groups[i].length()):
							return null
						repl = repl.replace(tag, groups[i])
					out.append(repl)
				count -= 1
				if count == 0:
					break
	if key == "finditer":
		return vm.iterator(out)
	if key == "findall":
		return out
	out.append(s.substr(pos))
	return "".join(out) if key == "sub" else out


func json_text(x, kw, level):
	if not charge():
		return ""
	if level > 40:
		too_deep()
		return ""
	if x is String:
		if not charge(x.length()):
			return ""
		var encoded = JSON.stringify(x)
		if not truth(kw.get("ensure_ascii", true)):
			return encoded
		var out = ""
		for ch in encoded:
			var code = ch.unicode_at(0)
			if code < 128:
				out += ch
			elif code <= 65535:
				out += "\\u%04x" % code
			else:
				code -= 65536
				out += "\\u%04x\\u%04x" % [55296 + (code >> 10), 56320 + (code & 1023)]
		return out
	if x is int or x is float:
		return show(x)
	if x is bool or x == null:
		return JSON.stringify(x)
	if not mapping(x) and not x is Array and not tagged(x, "tuple"):
		fail("TypeError")
		return ""
	var indent = kw.get("indent")
	var pretty = indent != null
	if indent is int:
		if not charge(indent):
			return ""
		indent = " ".repeat(max(0, indent))
	if not pretty:
		indent = ""
	if not indent is String:
		fail("TypeError")
		return ""
	var d = data(x)
	var items = d.keys() if mapping(x) else d
	if not charge(items.size() * (level + 1) * indent.length() + items.size()):
		return ""
	if mapping(x) and truth(kw.get("sort_keys")):
		items = vm.ordered(items)
	var parts = []
	for k in items:
		var prefix = ("\n" + indent.repeat(level + 1)) if pretty else ""
		if mapping(x):
			prefix += json_text(show(k), kw, level + 1) + ": "
		parts.append(prefix + json_text(d[k] if mapping(x) else k, kw, level + 1))
		if _failed:
			return ""
	var body = ("," if pretty else ", ").join(parts)
	if pretty and parts:
		body += "\n" + indent.repeat(level)
	return "{" + body + "}" if mapping(x) else "[" + body + "]"

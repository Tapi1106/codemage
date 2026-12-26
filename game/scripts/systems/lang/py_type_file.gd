extends RefCounted
## Soubory. Existují jen v paměti běhu (rt.files), na disk nevede žádná cesta. Stejné metody má io.StringIO a sys.stdin/stdout.

const O := preload("res://scripts/systems/lang/py_objects.gd")
const Base := preload("res://scripts/systems/lang/py_type_object.gd")
const FAIL := O.FAIL

static var FILE := O.builtin("TextIOWrapper", O.ITERATOR, "_io")
static var STRING_IO := O.builtin("StringIO", FILE, "_io")


## Otevřený soubor. Zápisy na konec se sbírají v parts a do textu se přidají, až když je někdo potřebuje.
class File extends O.Iter:
	var name: Variant = ""
	var mode := "r"
	var text := ""
	var parts := PackedStringArray()
	var size := 0                   ## délka textu i s parts
	var at := 0
	var closed := false
	var stored := false             ## text patří do rt.files
	var console := false            ## sys.stdin, sys.stdout

	func next(rt: Object) -> Variant:
		var line: Variant = read(rt, -1, true)
		return O.DONE if line is String and line == "" else line

	func whole() -> String:
		if not parts.is_empty():
			text += "".join(parts)
			parts.clear()
		return text

	func save(rt: Object) -> void:
		if stored and not parts.is_empty():
			rt.files[name] = whole()

	## Přečte count znaků, nebo do konce řádku.
	func read(rt: Object, count: int, line: bool) -> Variant:
		if closed:
			return rt.fail("ValueError", "I/O operation on closed file.")
		if not mode.contains("r") and not mode.contains("+"):
			return rt.fail_with("OSError", ["not readable"])
		if console:
			text = rt._input
			at = mini(rt._input_at, text.length())
		else:
			whole()
		var end := text.length()
		if line:
			var stop := text.find("\n", at)
			end = stop + 1 if stop >= 0 else end
		if count >= 0:
			end = mini(end, at + count)
		if not rt.roomy_text(end - at):
			return FAIL
		var out := text.substr(at, end - at)
		at = end
		if console:
			rt._input_at = at
		return out

	func write(rt: Object, more: String) -> Variant:
		if closed:
			return rt.fail("ValueError", "I/O operation on closed file.")
		if mode == "r":
			return rt.fail_with("OSError", ["not writable"])
		if console:
			rt.write(more)
			return FAIL if rt._failed else more.length()
		if not rt.work(1 + (more.length() >> 4)):
			return FAIL
		if size + more.length() > rt.MAX_TEXT:
			return rt.fail_with("OSError", [28, "No space left on device"])
		if mode.contains("a"):
			at = size
		if at == size:
			parts.append(more)
			size += more.length()
			at = size
		else:
			whole()
			text = text.left(at) + more + text.substr(at + more.length())
			size = text.length()
			at += more.length()
			if stored:
				rt.files[name] = text
		return more.length()


static func install() -> void:
	O.methods(FILE, {
		"__enter__": [func(rt, a, _k): return rt.fail("ValueError", "I/O operation on closed file.") if a[0].closed else a[0]],
		"__exit__": [_close, 3],
		"__iter__": [func(_rt, a, _k): return a[0]],
		"close": [_close],
		"read": [func(rt, a, _k): return _read(rt, a, false), 0, 1],
		"readline": [func(rt, a, _k): return _read(rt, a, true), 0, 1],
		"readlines": [func(rt, a, _k):
			var out: Variant = rt.collect(a[0])
			return out if out is Vector2i else rt.new_list(out), 0, 1],
		"write": [func(rt, a, _k):
			var text: Variant = rt.plain(a[1])
			return a[0].write(rt, text) if text is String else rt.fail("TypeError", "write() argument must be str, not %s" % rt.type_name(text)), 1],
		"writelines": [func(rt, a, _k):
			var lines: Variant = rt.collect(a[1])
			if lines is Vector2i:
				return lines
			for line: Variant in lines:
				if not line is String:
					return rt.fail("TypeError", "write() argument must be str, not %s" % rt.type_name(line))
				if a[0].write(rt, line) is Vector2i:
					return FAIL
			return null, 1],
		"flush": [func(rt, a, _k):
			a[0].save(rt)
			return null],
		"seek": [_seek, 1, 2],
		"tell": [func(_rt, a, _k): return a[0].at],
		"truncate": [func(rt, a, _k):
			var end: Variant = a[0].at if a.size() == 1 else rt.small_index(a[1])
			if end is Vector2i:
				return end
			a[0].text = a[0].whole().left(end)
			a[0].size = a[0].text.length()
			if a[0].stored:
				rt.files[a[0].name] = a[0].text
			return end, 0, 1],
		"readable": [func(_rt, a, _k): return a[0].mode.contains("r") or a[0].mode.contains("+")],
		"writable": [func(_rt, a, _k): return a[0].mode != "r"],
		"isatty": [func(_rt, _a, _k): return false],
	})
	O.slots(FILE, {
		"closed": func(_rt, x): return x.closed,
		"name": func(_rt, x): return x.name,
		"mode": func(_rt, x): return x.mode,
		"encoding": func(_rt, _x): return "utf-8",
	})
	STRING_IO.make = func(rt, args, kw):
		var out := File.new()
		out.cls = STRING_IO
		out.mode = "r+"
		var text: Variant = Base.option(args, 0, kw, "initial_value")
		if text != null and not text is String:
			return rt.fail("TypeError", "initial_value must be str or None, not %s" % rt.type_name(text))
		out.text = text if text != null else ""
		out.size = out.text.length()
		return out
	O.methods(STRING_IO, {"getvalue": [func(_rt, a, _k): return a[0].whole()]})


static func console(name: String, mode: String) -> File:
	var out := File.new()
	out.cls = FILE
	out.name = name
	out.mode = mode
	out.console = true
	return out


static func _close(rt: Object, args: Array, _kw: Variant) -> Variant:
	args[0].save(rt)
	args[0].closed = true
	return null


static func _read(rt: Object, args: Array, line: bool) -> Variant:
	var count: Variant = -1 if args.size() == 1 or args[1] == null else rt.small_index(args[1])
	return count if count is Vector2i else args[0].read(rt, count, line)


static func _seek(rt: Object, args: Array, _kw: Variant) -> Variant:
	var to: Variant = rt.small_index(args[1])
	var whence: int = args[2] if args.size() > 2 and args[2] is int else 0
	if to is Vector2i:
		return to
	if args[0].closed:
		return rt.fail("ValueError", "I/O operation on closed file.")
	if whence == 2:
		to += args[0].size
	elif whence == 1:
		to += args[0].at
	if to < 0:
		return rt.fail("ValueError", "negative seek position %d" % to)
	args[0].at = mini(to, args[0].size)
	return args[0].at


## Výjimka OSError s číslem a jménem souboru.
static func os_error(rt: Object, type: String, number: int, text: String, path: String) -> Variant:
	rt.fail_with(type, [number, text])
	if rt.exc != null:
		rt.exc.d = {"errno": number, "strerror": text, "filename": path}
	return FAIL


## Cesta z textu nebo pathlib.Path.
static func path_of(rt: Object, value: Variant) -> Variant:
	var fn: Variant = rt.hook(value, "__fspath__")
	if fn != null:
		value = rt.call_now(fn, [value])
		if value is Vector2i:
			return value
	value = rt.plain(value)
	if not value is String:
		return rt.fail("TypeError", "expected str, bytes or os.PathLike object, not %s" % rt.type_name(value))
	return value.trim_prefix("./")


static func open(rt: Object, args: Array, kw: Variant) -> Variant:
	var path: Variant = path_of(rt, args[0])
	if path is Vector2i:
		return path
	var mode: Variant = Base.option(args, 1, kw, "mode", "r")
	if not mode is String:
		return rt.fail("TypeError", "open() argument 'mode' must be str, not %s" % rt.type_name(mode))
	var kind: String = mode.replace("t", "").replace("+", "")
	if mode.contains("b"):
		return rt.fail("ValueError", "binary mode is not available in the game")
	if not kind in ["r", "w", "a", "x"]:
		return rt.fail("ValueError", "invalid mode: '%s'" % mode)
	rt.save_files()
	var known: bool = rt.files.has(path)
	if kind == "r" and not known:
		return os_error(rt, "FileNotFoundError", 2, "No such file or directory", path)
	if kind == "x" and known:
		return os_error(rt, "FileExistsError", 17, "File exists", path)
	if kind == "w" or not known:
		rt.files[path] = ""
	var out := File.new()
	out.cls = FILE
	out.name = path
	out.mode = mode
	out.stored = true
	out.text = str(rt.files[path])
	# Čtení bez newline= převádí konce řádků na \n jako Python (soubor zapsaný přes csv s newline="" má \r\n).
	if kind == "r" and (kw == null or kw.get("newline") == null) and out.text.contains("\r"):
		out.text = out.text.replace("\r\n", "\n").replace("\r", "\n")
	out.size = out.text.length()
	out.at = out.size if kind == "a" else 0
	rt.open_files.append(out)
	return out

extends RefCounted
## Vestavěné funkce: print, len, sorted, map… a funkce hry (level, rand, wait, vec2).

const O := preload("res://scripts/systems/lang/py_objects.gd")
const N := preload("res://scripts/systems/lang/py_numbers.gd")
const Base := preload("res://scripts/systems/lang/py_type_object.gd")
const Number := preload("res://scripts/systems/lang/py_type_number.gd")
const Text := preload("res://scripts/systems/lang/py_type_str.gd")
const Items := preload("res://scripts/systems/lang/py_type_list.gd")
const Mapping := preload("res://scripts/systems/lang/py_type_dict.gd")
const Files := preload("res://scripts/systems/lang/py_type_file.gd")
const Host := preload("res://scripts/systems/lang/lang_runtime.gd")
const FAIL := O.FAIL
const DONE := O.DONE
const UNSET := O.UNSET
const HIDDEN: Array[String] = ["NoneType", "function", "method", "builtin_function_or_method", "getset_descriptor", "module", "cell", "code",
	"partial", "iterator", "generator", "ellipsis", "NotImplementedType", "GenericAlias", "UnionType", "dict_keys", "dict_values", "dict_items",
	"Vector2", "ABCMeta", "TextIOWrapper"]

static var _shared := _build()      ## vestavěná jména společná všem běhům


## Vestavěná jména pro nový běh.
static func names() -> Dictionary:
	var out := _shared.duplicate()
	var elements := {"__name__": "Element"}
	for i in Host.ELEMENTS.size():
		elements[Host.ELEMENTS[i]] = i
	out["Element"] = O.module("Element", elements)
	var events := {"__name__": "Event"}
	events.merge(Equipment.RingEvent)
	out["Event"] = O.module("Event", events)
	return out


static func _build() -> Dictionary:
	for part: GDScript in [Base, Number, Text, Items, Mapping, Files]:
		part.install()
	_lazy_types()
	var table := {
		"print": [_print, 0, -1, ["sep", "end", "file", "flush"]],
		"input": [_input, 0, 1],
		"len": [func(rt, a, _k): return rt.length(a[0]), 1],
		"abs": [_abs, 1],
		"round": [_round, 1, 2, ["ndigits"]],
		"divmod": [_divmod, 2],
		"pow": [_pow, 2, 3, ["mod"]],
		"sum": [_sum, 1, 2, ["start"]],
		"min": [_extreme.bind("min", 0), 0, -1, ["key", "default"]],
		"max": [_extreme.bind("max", 2), 0, -1, ["key", "default"]],
		"sorted": [func(rt, a, k):
			var items: Variant = rt.collect(a[0])
			items = Items.sorted(rt, items, k) if not items is Vector2i else FAIL
			return items if items is Vector2i else rt.new_list(items), 1, 1, ["key", "reverse"]],
		"any": [_any.bind(true), 1],
		"all": [_any.bind(false), 1],
		"iter": [_iter, 1, 2],
		"next": [_next, 1, 2],
		"isinstance": [func(rt, a, _k): return rt.is_instance(a[0], a[1]), 2],
		"issubclass": [func(rt, a, _k): return rt.is_subclass(a[0], a[1]), 2],
		"callable": [func(rt, a, _k):
			return a[0] is O.Func or a[0] is O.Type or a[0] is O.Native or a[0] is O.Bound or a[0] is O.Partial \
				or not rt.type_of(a[0]).find("__call__") is Vector2i, 1],
		"repr": [func(rt, a, _k): return rt.enter_text(a[0], true), 1],
		"ascii": [func(rt, a, _k): return rt.after(rt.enter_text(a[0], true), func(text): return rt.ascii(text)), 1],
		"format": [_format, 1, 2],
		"chr": [_chr, 1],
		"ord": [_ord, 1],
		"bin": [_based.bind(2, "0b"), 1],
		"oct": [_based.bind(8, "0o"), 1],
		"hex": [_based.bind(16, "0x"), 1],
		"hash": [func(rt, a, _k): return rt.hash_of(a[0]), 1],
		"id": [func(rt, a, _k): return rt.identity(a[0]), 1],
		"getattr": [_getattr, 2, 3],
		"hasattr": [func(rt, a, _k):
			return rt.after(rt.attribute(a[0], a[1]), func(_out): return true, func(): return false if rt.caught("AttributeError") else FAIL) \
				if a[1] is String else rt.fail("TypeError", "attribute name must be string, not '%s'" % rt.type_name(a[1])), 2],
		"setattr": [func(rt, a, _k):
			return rt.after(rt.set_attribute(a[0], a[1], a[2]), func(_out): return null) if a[1] is String \
				else rt.fail("TypeError", "attribute name must be string, not '%s'" % rt.type_name(a[1])), 3],
		"delattr": [func(rt, a, _k): return rt.after(rt.delete_attribute(a[0], a[1]), func(_out): return null), 2],
		"dir": [_dir, 0, 1],
		"vars": [func(rt, a, _k): return rt.attribute(a[0], "__dict__") if not a.is_empty() else _locals(rt, [], null), 0, 1],
		"globals": [func(rt, _a, _k): return O.dict(rt._frame.globals)],
		"locals": [_locals],
		"open": [Files.open, 1, 4, ["mode", "encoding", "newline", "errors", "buffering"]],
		"exit": [func(rt, a, _k): return rt.fail_with("SystemExit", a), 0, 1],
		"__import__": [_import, 1, 5],
		"wait": [func(rt, a, _k): return rt.game_call("wait", null, a), 0, -1],
		"rand": [func(rt, a, _k): return rt.game_call("rand", null, a), 0, -1],
		"level": [func(rt, a, _k): return rt.game_call("level", null, a), 0, -1],
		"vec2": [_vec2, 2],
	}
	var out := {}
	for name: String in table:
		var row: Array = table[name]
		var least: int = row[1] if row.size() > 1 else 0
		out[name] = O.native(name, row[0], least, row[2] if row.size() > 2 else least, row[3] if row.size() > 3 else null)
	out["quit"] = out["exit"]
	for name: String in O.types:
		if not name in HIDDEN and O.types[name].module in ["builtins", "game"]:
			out[name] = O.types[name]
	out["EnvironmentError"] = O.types.OSError
	out["IOError"] = O.types.OSError
	out["NotImplemented"] = O.NOT_HANDLED
	out["Ellipsis"] = O.DOTS
	out["__debug__"] = true
	return out


# ---------------------------------------------------------------- vstup a výstup

## __import__("a.b") vrátí a, s vyjmenovanými jmény (4. argument) přímo a.b.
static func _import(rt: Object, args: Array, _kw: Variant) -> Variant:
	if not args[0] is String:
		return rt.fail("TypeError", "__import__() argument 1 must be str, not %s" % rt.type_name(args[0]))
	var out: Variant = rt.settle(rt.import_module(args[0]))
	var listed: bool = args.size() > 3 and args[3] != null and not (args[3] is O.List and args[3].a.is_empty())
	return out if out is Vector2i or listed or not args[0].contains(".") else rt.settle(rt.import_module(args[0].get_slice(".", 0)))


static func _print(rt: Object, args: Array, kw: Variant) -> Variant:
	var separator: Variant = " "
	var end: Variant = "\n"
	var file: Variant = null
	if kw != null:
		separator = rt.plain(kw.get("sep", " "))
		end = rt.plain(kw.get("end", "\n"))
		file = kw.get("file")
		if separator == null:
			separator = " "
		if end == null:
			end = "\n"
		for pair: Array in [["sep", separator], ["end", end]]:
			if not pair[1] is String:
				return rt.fail("TypeError", "%s must be None or a string, not %s" % [pair[0], rt.type_name(pair[1])])
	var parts := PackedStringArray()
	for item: Variant in args:
		var text: Variant = item if item is String else rt.text_of(item)
		if text is Vector2i:
			return text
		parts.append(text)
	var out: String = separator.join(parts) + end
	if file != null:
		return rt.after(rt.call_method(file, "write", [out]), func(_n): return null)
	if not rt.work(out.length() >> 3):
		return FAIL
	rt.write(out)
	return FAIL if rt._failed else null


static func _input(rt: Object, args: Array, _kw: Variant) -> Variant:
	if not args.is_empty():
		var text: Variant = rt.text_of(args[0])
		if text is Vector2i:
			return text
		rt.write(text)
	var line: Variant = rt.read_line()
	return rt.fail("EOFError", "EOF when reading a line") if line == null else line


# ---------------------------------------------------------------- čísla

static func _abs(rt: Object, args: Array, _kw: Variant) -> Variant:
	var fn: Variant = rt.hook(args[0], "__abs__")
	if fn != null:
		return rt.enter(fn, args)
	var value: Variant = rt.plain(args[0])
	if not (value is float or rt.is_int(value)):
		return rt.fail("TypeError", "bad operand type for abs(): '%s'" % rt.type_name(value))
	return Number.absolute(rt, value)


static func _round(rt: Object, args: Array, kw: Variant) -> Variant:
	var places: Variant = Base.option(args, 1, kw, "ndigits")
	var fn: Variant = rt.hook(args[0], "__round__")
	if fn != null:
		return rt.enter(fn, [args[0]] if places == null else [args[0], places])
	var value: Variant = rt.plain(args[0])
	if not (value is float or rt.is_int(value)):
		return rt.fail("TypeError", "type %s doesn't define __round__ method" % rt.type_name(value))
	return Number.rounded(rt, value, places)


static func _divmod(rt: Object, args: Array, _kw: Variant) -> Variant:
	for i in 2:
		var fn: Variant = rt.hook(args[i], ["__divmod__", "__rdivmod__"][i])
		if fn != null:
			return rt.enter(fn, [args[i], args[1 - i]])
	var out: Variant = Number.divide(rt, args[0], args[1])
	if is_same(out, O.NOT_HANDLED):
		return rt.fail("TypeError", "unsupported operand type(s) for divmod(): '%s' and '%s'" % [rt.type_name(args[0]), rt.type_name(args[1])])
	return out


static func _pow(rt: Object, args: Array, kw: Variant) -> Variant:
	var by: Variant = rt.plain(Base.option(args, 2, kw, "mod"))
	if by == null:
		return rt.binary(6, args[0], args[1])
	var a: Variant = rt.plain(args[0])
	var b: Variant = rt.plain(args[1])
	if not rt.is_int(a) or not rt.is_int(b) or not rt.is_int(by):
		return rt.fail("TypeError", "pow() 3rd argument not allowed unless all arguments are integers")
	return N.power_mod(rt, Number._whole(a), Number._whole(b), Number._whole(by))


## Součet. Desetinná čísla se sčítají s opravou zaokrouhlení jako v CPythonu 3.12.
static func _sum(rt: Object, args: Array, kw: Variant) -> Variant:
	var total: Variant = Base.option(args, 1, kw, "start", 0)
	if total is String:
		return rt.fail("TypeError", "sum() can't sum strings [use ''.join(seq) instead]")
	if args[0] is O.RangeObj and total is int:
		var of: O.RangeObj = args[0]
		if not rt.work(of.count):
			return FAIL
		var steps: Variant = N.mul(rt, of.count, of.count - 1)
		steps = N.mul(rt, N.floor_div(rt, steps, 2), of.step) if not steps is Vector2i else FAIL
		return N.add(rt, total, N.add(rt, N.mul(rt, of.count, of.start), steps)) if not steps is Vector2i else FAIL
	var iterator: Variant = rt.settle(rt.iterate(args[0]))
	if iterator is Vector2i:
		return iterator
	var correction := 0.0
	while true:
		var item: Variant = iterator.next(rt) if iterator is O.Iter and not iterator.cls.user else rt.step(iterator)
		if item is Vector2i:
			item = rt.settle(item)
			if item is Vector2i:
				if item == FAIL:
					return item
				break
		if not rt.work(2):
			return FAIL
		if total is int and item is int:
			var next: int = total + item
			total = next if ((total ^ next) & (item ^ next)) >= 0 else N.add(rt, total, item)
		elif total is float and item is float:
			var next: float = total + item
			correction += (total - next) + item if absf(total) >= absf(item) else (item - next) + total
			total = next
		elif total is float and item is int:
			total += float(item)
		else:
			if correction != 0.0 and is_finite(correction):
				total += correction
			correction = 0.0
			total = rt.settle(rt.binary(0, total, item))
			if total is Vector2i:
				return total
	return total + correction if total is float and is_finite(correction) else total


static func _based(rt: Object, args: Array, _kw: Variant, base: int, prefix: String) -> Variant:
	var value: Variant = rt.index_of(args[0])
	if value is Vector2i or not rt.work(value.size() * value.size() if value is PackedInt32Array else 1):
		return FAIL
	var text := N.based(value, base)
	return "-" + prefix + text.substr(1) if text.begins_with("-") else prefix + text


static func _chr(rt: Object, args: Array, _kw: Variant) -> Variant:
	var code: Variant = rt.small_index(args[0])
	if code is Vector2i:
		return code
	if code < 0 or code > 0x10ffff:
		return rt.fail("ValueError", "chr() arg not in range(0x110000)")
	return String.chr(code)


static func _ord(rt: Object, args: Array, _kw: Variant) -> Variant:
	var text: Variant = rt.plain(args[0])
	if not text is String:
		return rt.fail("TypeError", "ord() expected string of length 1, but %s found" % rt.type_name(text))
	if text.length() != 1:
		return rt.fail("TypeError", "ord() expected a character, but string of length %d found" % text.length())
	return text.unicode_at(0)


# ---------------------------------------------------------------- procházení

static func _extreme(rt: Object, args: Array, kw: Variant, name: String, which: int) -> Variant:
	var key: Variant = kw.get("key") if kw != null else null
	var backup: bool = kw != null and kw.has("default")
	var items: Variant = args
	if args.is_empty():
		return rt.fail("TypeError", "%s expected at least 1 argument, got 0" % name)
	if args.size() == 1:
		items = rt.collect(args[0])
		if items is Vector2i:
			return items
	elif backup:
		return rt.fail("TypeError", "Cannot specify a default for %s() with multiple positional arguments" % name)
	if items.is_empty():
		return kw["default"] if backup else rt.fail("ValueError", "%s() iterable argument is empty" % name)
	if not rt.work(items.size() * 2):
		return FAIL
	var best: Variant = items[0]
	var best_key: Variant = best if key == null else rt.call_now(key, [best])
	if best_key is Vector2i:
		return best_key
	for i in range(1, items.size()):
		var item: Variant = items[i]
		var value: Variant = item if key == null else rt.call_now(key, [item])
		if value is Vector2i:
			return value
		var better: Variant
		if typeof(value) == typeof(best_key) and (value is int or value is float or value is String):
			better = value < best_key if which == 0 else value > best_key
		else:
			better = rt.ordered(which, value, best_key)
			if better is Vector2i:
				return better
		if better:
			best = item
			best_key = value
	return best


static func _any(rt: Object, args: Array, _kw: Variant, wanted: bool) -> Variant:
	var iterator: Variant = rt.settle(rt.iterate(args[0]))
	if iterator is Vector2i:
		return iterator
	while true:
		var item: Variant = rt.step(iterator)
		if item is Vector2i:
			return not wanted if item == DONE else FAIL
		var fits: Variant = rt.truth(item)
		if fits is Vector2i:
			return fits
		if fits == wanted:
			return wanted
		if not rt.work(2):
			return FAIL
	return null


## iter(funkce, konec)
class CallIter extends O.Iter:
	var fn: Variant
	var end: Variant

	func next(rt: Object) -> Variant:
		if fn == null:
			return DONE
		return rt.defer(fn, [], null, func(out: Variant) -> Variant:
			var same: Variant = rt.equal(out, end)
			if same is Vector2i:
				return same
			if same:
				fn = null
			return DONE if same else out)


static func _iter(rt: Object, args: Array, _kw: Variant) -> Variant:
	if args.size() == 1:
		return rt.iterate(args[0])
	var out := CallIter.new()
	out.fn = args[0]
	out.end = args[1]
	return out


static func _next(rt: Object, args: Array, _kw: Variant) -> Variant:
	var iterator: Variant = args[0]
	if iterator is O.Iter and not iterator.cls.user:
		if args.size() == 1:
			return Base._stopped(rt, iterator, iterator.next(rt))
		return rt.after(iterator.next(rt), func(out: Variant) -> Variant: return args[1] if out is Vector2i and out == DONE else out)
	var fn: Variant = rt.special(iterator, "__next__")
	if fn is Vector2i:
		return rt.fail("TypeError", "'%s' object is not an iterator" % rt.type_name(iterator), iterator)
	if args.size() == 1:
		return rt.enter(fn, [])
	return rt.defer(fn, [], null, Callable(), func() -> Variant: return args[1] if rt.caught("StopIteration") else FAIL)


class MapIter extends O.Iter:
	var fn: Variant
	var sources: Array

	func next(rt: Object) -> Variant:
		if sources.size() == 1:
			return rt.after(rt.advance(sources[0]), func(item: Variant) -> Variant: return item if item is Vector2i else rt.enter(fn, [item]))
		var items: Array = []
		for source: Variant in sources:
			var item: Variant = rt.step(source)
			if item is Vector2i:
				return item
			items.append(item)
		return rt.enter(fn, items)


class FilterIter extends O.Iter:
	var fn: Variant
	var source: Variant

	func next(rt: Object) -> Variant:
		while true:
			var item: Variant = rt.step(source)
			if item is Vector2i:
				return item
			var fits: Variant = item if fn == null else rt.call_now(fn, [item])
			fits = fits if fits is Vector2i else rt.truth(fits)
			if fits is Vector2i:
				return fits
			if fits:
				return item
			if not rt.work(4):
				return FAIL
		return DONE


class ZipIter extends O.Iter:
	var sources: Array
	var strict := false

	func next(rt: Object) -> Variant:
		var items: Array = []
		if sources.is_empty():
			return DONE
		for i in sources.size():
			var item: Variant = rt.step(sources[i])
			if item is Vector2i:
				if item == FAIL or not strict:
					return item
				if i > 0:
					return _uneven(rt, i, "shorter")
				for j in range(1, sources.size()):
					item = rt.step(sources[j])
					if not item is Vector2i:
						return _uneven(rt, j, "longer")
					if item == FAIL:
						return item
				return DONE
			items.append(item)
		return O.tuple(items)

	func _uneven(rt: Object, i: int, how: String) -> Variant:
		return rt.fail("ValueError", "zip() argument %d is %s than argument%s" % [i + 1, how, " 1" if i == 1 else "s 1-%d" % i])


class EnumerateIter extends O.Iter:
	var source: Variant
	var at: Variant = 0

	func next(rt: Object) -> Variant:
		return rt.after(rt.advance(source), func(item: Variant) -> Variant:
			if item is Vector2i:
				return item
			var i: Variant = at
			at = i + 1 if i is int and i < N.MAX_INT else N.add(rt, i, 1)
			return O.tuple([i, item]))


static func _lazy_types() -> void:
	var sources := func(rt: Object, values: Array) -> Variant:
		var out: Array = []
		for value: Variant in values:
			var iterator: Variant = rt.settle(rt.iterate(value))
			if iterator is Vector2i:
				return iterator
			out.append(iterator)
		return out
	_lazy("map", func(rt, args, _kw):
		if args.size() < 2:
			return rt.fail("TypeError", "map() must have at least two arguments.")
		var out := MapIter.new()
		var from: Variant = sources.call(rt, args.slice(1))
		if from is Vector2i:
			return from
		out.fn = args[0]
		out.sources = from
		return out)
	_lazy("filter", func(rt, args, _kw):
		if args.size() != 2:
			return rt.fail("TypeError", "filter expected 2 arguments, got %d" % args.size())
		var out := FilterIter.new()
		var from: Variant = sources.call(rt, [args[1]])
		if from is Vector2i:
			return from
		out.fn = args[0]
		out.source = from[0]
		return out)
	_lazy("zip", func(rt, args, kw):
		var out := ZipIter.new()
		var from: Variant = sources.call(rt, args)
		if from is Vector2i:
			return from
		out.sources = from
		if kw != null:
			for key: String in kw:
				if key != "strict":
					return rt.fail("TypeError", "zip() got an unexpected keyword argument '%s'" % key)
			var strict: Variant = rt.truth(kw.strict)
			if strict is Vector2i:
				return strict
			out.strict = strict
		return out)
	_lazy("enumerate", func(rt, args, kw):
		if args.is_empty() and (kw == null or not kw.has("iterable")):
			return rt.fail("TypeError", "enumerate() missing required argument 'iterable' (pos 1)")
		var out := EnumerateIter.new()
		var from: Variant = sources.call(rt, [args[0] if not args.is_empty() else kw.iterable])
		if from is Vector2i:
			return from
		out.source = from[0]
		out.at = rt.index_of(Base.option(args, 1, kw, "start", 0))
		return FAIL if out.at is Vector2i else out)
	_lazy("reversed", _reversed)


static func _lazy(name: String, make: Callable) -> void:
	var type := O.builtin(name, O.ITERATOR)
	type.make = func(rt, args, kw):
		var out: Variant = make.call(rt, args, kw)
		if out is O.Iter and out.cls == O.ITERATOR:
			out.cls = type
		return out
	O.seal(type)


static func _reversed(rt: Object, args: Array, _kw: Variant) -> Variant:
	if args.size() != 1:
		return rt.fail("TypeError", "reversed expected 1 argument, got %d" % args.size())
	var value: Variant = args[0]
	var fn: Variant = rt.hook(value, "__reversed__")
	if fn != null:
		return rt.enter(fn, [value])
	if (value is O.List or value is O.Tuple) and rt.hook(value, "__getitem__") == null:
		return Items.backwards(rt, value.a)
	if rt.plain(value) is String:
		return Items.backwards(rt, Array(rt.plain(value).split(""))) if value != "" else Items.backwards(rt, [])
	var found: Variant = rt.type_of(value).find("__reversed__")
	if found is O.Native:
		return rt.enter(found, [value])
	if rt.hook(value, "__getitem__") == null or rt.hook(value, "__len__") == null:
		return rt.fail("TypeError", "'%s' object is not reversible" % rt.type_name(value))
	var size: Variant = rt.length(value)
	if size is Vector2i:
		return size
	var out := MapIter.new()
	out.fn = O.native("item", func(inner, a, _k): return inner.get_item(value, a[0]), 1, 1)
	out.sources = [rt.iterate(O.range_of(size - 1, -1, size))]
	return out


# ---------------------------------------------------------------- objekty

static func _format(rt: Object, args: Array, _kw: Variant) -> Variant:
	var spec: Variant = args[1] if args.size() > 1 else ""
	return rt.formatted(args[0], spec) if spec is String else rt.fail("TypeError", "format() argument 2 must be str, not %s" % rt.type_name(spec))


static func _getattr(rt: Object, args: Array, _kw: Variant) -> Variant:
	if not args[1] is String:
		return rt.fail("TypeError", "attribute name must be string, not '%s'" % rt.type_name(args[1]))
	var out: Variant = rt.attribute(args[0], args[1])
	if args.size() < 3:
		return out
	return rt.after(out, Callable(), func() -> Variant: return args[2] if rt.caught("AttributeError") else FAIL)


static func _dir(rt: Object, args: Array, _kw: Variant) -> Variant:
	var names: Array
	if args.is_empty():
		var here: Variant = _locals(rt, [], null)
		names = here.m.keys()
	else:
		var fn: Variant = rt.hook(args[0], "__dir__")
		var own: Variant = rt.names_of(args[0]) if fn == null else rt.collect(rt.call_now(fn, [args[0]]))
		if own is Vector2i:
			return own
		names = own
	names.sort()
	return rt.new_list(names)


static func _locals(rt: Object, _args: Array, _kw: Variant) -> Variant:
	var frame: O.Frame = rt._frame
	if frame.space != null:
		return O.dict(frame.space)
	var out := O.dict()
	for name: String in frame.code.names:
		var value: Variant = frame.r[frame.code.names[name]]
		if value is O.Cell:
			value = value.v
		if not value is Vector2i and not name.begins_with("."):
			out.m[name] = value
	return out


static func _vec2(rt: Object, args: Array, _kw: Variant) -> Variant:
	var x: Variant = Number._whole(rt.plain(args[0]))
	var y: Variant = Number._whole(rt.plain(args[1]))
	if not (x is int or x is float) or not (y is int or y is float):
		return rt.fail("TypeError", "vec2() arguments must be numbers")
	return Vector2(x, y)

extends "res://scripts/systems/lang/typed_values.gd"
## Knihovní funkce C# a Javy: výpis, vstup, náhoda a věci kolem běhu programu.

const Text = preload("res://scripts/systems/lang/typed_lib_text.gd")
const Num = preload("res://scripts/systems/lang/js_number.gd")


## Pole znaků se vypíše jako text.
static func _shown(rt, v: Variant) -> String:
	if v is Arr and v.t != null and v.t.args[0].name == "char":
		return "".join(v.a.map(func(c): return rt.char_text(c.x)))
	return rt.text(v)


static func _print(rt, a: Array, end: String) -> void:
	var s := _shown(rt, a[0]) if not a.is_empty() else ""
	if not rt._failed:
		rt.write(s + end)


# ---------------------------------------------------------------- C#

static func console_nothing(_rt, _o, _a: Array) -> Variant:
	return null


static func console_writeLine(rt, _o, a: Array) -> Variant:
	_print(rt, a, "\n")
	return null


static func console_write(rt, _o, a: Array) -> Variant:
	_print(rt, a, "")
	return null


static func console_writeLineFormat(rt, _o, a: Array) -> Variant:
	var s: String = Text.composite(rt, a[0], a[1].a)
	if not rt._failed:
		rt.write(s + "\n")
	return null


static func console_writeFormat(rt, _o, a: Array) -> Variant:
	var s: String = Text.composite(rt, a[0], a[1].a)
	if not rt._failed:
		rt.write(s)
	return null


static func console_readLine(rt, _o, _a: Array) -> Variant:
	return rt.read_line()


static func console_read(rt, _o, _a: Array) -> Variant:
	if rt._input_at >= rt._input.length():
		return -1
	rt._input_at += 1
	return rt._input.unicode_at(rt._input_at - 1)


static func console_out(rt, _o, _a: Array) -> Variant:
	return rt.new_holder("TextWriter", "out")


static func console_error(rt, _o, _a: Array) -> Variant:
	return rt.new_holder("TextWriter", "err")


static func console_color(rt, _o, _a: Array) -> Variant:
	return rt.enum_value(rt.L.info("ConsoleColor"), 7)


static func set_console_color(_rt, _o, _a: Array) -> Variant:
	return null


static func console_encoding(rt, _o, _a: Array) -> Variant:
	return rt.new_holder("Encoding")


static func set_console_encoding(_rt, _o, _a: Array) -> Variant:
	return null


static func console_title(_rt, _o, _a: Array) -> Variant:
	return ""


static func set_console_title(_rt, _o, _a: Array) -> Variant:
	return null


static func console_flag(_rt, _o, _a: Array) -> Variant:
	return true


static func set_console_flag(_rt, _o, _a: Array) -> Variant:
	return null


static func writer_writeLine(rt, o, a: Array) -> Variant:
	return console_writeLine(rt, o, a) if o.d == "out" else null


static func writer_write(rt, o, a: Array) -> Variant:
	return console_write(rt, o, a) if o.d == "out" else null


static func writer_writeLineFormat(rt, o, a: Array) -> Variant:
	return console_writeLineFormat(rt, o, a) if o.d == "out" else null


static func writer_writeFormat(rt, o, a: Array) -> Variant:
	return console_writeFormat(rt, o, a) if o.d == "out" else null


static func env_newLine(_rt, _o, _a: Array) -> Variant:
	return "\n"


static func env_exit(rt, _o, _a: Array) -> Variant:
	rt.exit_program()
	return null


static func env_tickCount(_rt, _o, _a: Array) -> Variant:
	return Time.get_ticks_msec()


static func debug_assert(_rt, _o, _a: Array) -> Variant:
	return null                        # v sestavení Release se kontrola přeskakuje


static func watch_new(rt, _o, _a: Array) -> Variant:
	return rt.new_holder("Stopwatch", Time.get_ticks_msec())


static func watch_startNew(rt, o, a: Array) -> Variant:
	return watch_new(rt, o, a)


static func watch_elapsedMilliseconds(_rt, o, _a: Array) -> Variant:
	return Time.get_ticks_msec() - o.d


# ---------------------------------------------------------------- Java

static func sys_out(rt, _o, _a: Array) -> Variant:
	return rt.new_holder("PrintStream", "out")


static func sys_err(rt, _o, _a: Array) -> Variant:
	return rt.new_holder("PrintStream", "err")


static func sys_in(rt, _o, _a: Array) -> Variant:
	return rt.new_holder("InputStream", "in")


static func sys_currentTimeMillis(_rt, _o, _a: Array) -> Variant:
	return int(Time.get_unix_time_from_system() * 1000.0)


static func sys_nanoTime(_rt, _o, _a: Array) -> Variant:
	return Time.get_ticks_usec() * 1000


static func sys_exit(rt, _o, _a: Array) -> Variant:
	rt.exit_program()
	return null


static func sys_lineSeparator(_rt, _o, _a: Array) -> Variant:
	return "\n"


static func sys_identityHashCode(rt, _o, a: Array) -> Variant:
	return rt.identity_of(a[0]) if a[0] != null else 0


static func sys_arraycopy(rt, _o, a: Array) -> Variant:
	var from: Variant = a[0]
	var to: Variant = a[2]
	if from == null or to == null:
		rt.null_error()
		return null
	if not from is Arr or not to is Arr:
		rt.fail("ArrayStoreException", "arraycopy: source type %s is not an array" % rt.type_name(rt.type_of_value(from if not from is Arr else to)), "Kopírovat jde jen pole.", "Only arrays can be copied.")
		return null
	var at: int = a[1]
	var into: int = a[3]
	var count: int = a[4]
	var problem := ""
	if count < 0:
		problem = "length %d is negative" % count
	elif at < 0 or at + count > from.a.size():
		problem = "%s source index %d out of bounds for %s[%d]" % ["last" if at >= 0 else "", at + count if at >= 0 else at, _element_name(rt, from), from.a.size()]
	elif into < 0 or into + count > to.a.size():
		problem = "%s destination index %d out of bounds for %s[%d]" % ["last" if into >= 0 else "", into + count if into >= 0 else into, _element_name(rt, to), to.a.size()]
	if problem != "":
		rt.fail("ArrayIndexOutOfBoundsException", "arraycopy: " + problem.strip_edges(), "Kopírovaná část se do polí nevejde.", "The copied part does not fit in the arrays.")
		return null
	var part: Array = from.a.slice(at, at + count)
	for i in count:
		to.a[into + i] = part[i]
	rt.spend(count >> 2)
	return null


static func _element_name(rt, a: Arr) -> String:
	return rt.short_name(a.t.args[0]) if a.t.args[0].kind == PRIM else "object array"


static func out_println(rt, o, a: Array) -> Variant:
	if o == null or o.d == "out":
		_print(rt, a, "\n")
	return null


static func out_print(rt, o, a: Array) -> Variant:
	if o == null or o.d == "out":
		_print(rt, a, "")
	return null


static func out_printf(rt, o, a: Array) -> Variant:
	var s: Variant = Text.formatter(rt, a[0], a[1].a)
	if not rt._failed and o.d == "out":
		rt.write(s)
	return o


static func out_printfBy(rt, o, a: Array) -> Variant:
	return out_printf(rt, o, a.slice(1))


static func io_readln(rt, _o, a: Array) -> Variant:
	if not a.is_empty():
		rt.write(a[0])
	return rt.read_line()


# ---------------------------------------------------------------- Scanner

static func scanner_new(rt, _o, a: Array) -> Variant:
	var out: Holder = rt.new_holder("", a[0] if a[0] is String else null)
	return out


static func _source(rt, o: Holder) -> Array:
	return [rt._input, rt._input_at] if o.d == null else [o.d, o.n]


static func _move(rt, o: Holder, at: int) -> void:
	if o.d == null:
		rt._input_at = at
	else:
		o.n = at


## Další slovo a místo za ním.
static func _token(rt, o: Holder) -> Array:
	var s := _source(rt, o)
	var text: String = s[0]
	var at: int = s[1]
	while at < text.length() and text[at] in " \n\t\r":
		at += 1
	var start := at
	while at < text.length() and not text[at] in " \n\t\r":
		at += 1
	return [text.substr(start, at - start), at]


static func scanner_next(rt, o, _a: Array) -> Variant:
	var t := _token(rt, o)
	if t[0] == "":
		rt.fail("NoSuchElementException", null, "Vstup už skončil.", "The input has ended.", "Nejdřív ověř hasNext().", "Check hasNext() first.")
		return null
	_move(rt, o, t[1])
	return t[0]


static func _scan(rt, o: Holder, fits: Callable) -> Variant:
	var t := _token(rt, o)
	if t[0] != "" and not fits.call(t[0]):
		rt.fail("InputMismatchException", "For input string: \"%s\"" % t[0] if t[0].is_valid_int() else null, "„%s“ není číslo, které program čeká." % t[0], "\"%s\" is not the number the program expects." % t[0],
			"Nejdřív ověř hasNextInt().", "Check hasNextInt() first.")
		return null
	return scanner_next(rt, o, [])


static func _is_whole(s: String, low: int, high: int) -> bool:
	return s.is_valid_int() and s.length() < 20 and s.to_int() >= low and s.to_int() <= high


static func scanner_nextInt(rt, o, _a: Array) -> Variant:
	var s: Variant = _scan(rt, o, func(t): return _is_whole(t, -2147483648, 2147483647))
	return s.to_int() if s != null else null


static func scanner_nextLong(rt, o, _a: Array) -> Variant:
	var s: Variant = _scan(rt, o, func(t): return _is_whole(t, -9223372036854775807, 9223372036854775807))
	return s.to_int() if s != null else null


static func scanner_nextDouble(rt, o, _a: Array) -> Variant:
	var s: Variant = _scan(rt, o, func(t): return t.is_valid_float())
	return Num.parse(s) if s != null else null


static func scanner_nextBoolean(rt, o, _a: Array) -> Variant:
	var s: Variant = _scan(rt, o, func(t): return t.to_lower() in ["true", "false"])
	return s.to_lower() == "true" if s != null else null


static func scanner_nextLine(rt, o, _a: Array) -> Variant:
	var s := _source(rt, o)
	if s[1] >= s[0].length():
		rt.fail("NoSuchElementException", "No line found", "Vstup už skončil.", "The input has ended.", "Nejdřív ověř hasNextLine().", "Check hasNextLine() first.")
		return null
	var end: int = s[0].find("\n", s[1])
	if end < 0:
		end = s[0].length()
	_move(rt, o, end + 1)
	return s[0].substr(s[1], end - s[1])


static func scanner_hasNext(rt, o, _a: Array) -> Variant:
	return _token(rt, o)[0] != ""


static func scanner_hasNextInt(rt, o, _a: Array) -> Variant:
	return _is_whole(_token(rt, o)[0], -2147483648, 2147483647)


static func scanner_hasNextLong(rt, o, _a: Array) -> Variant:
	var t: String = _token(rt, o)[0]
	return t.is_valid_int() and str(t.to_int()) == t.trim_prefix("+")


static func scanner_hasNextBoolean(rt, o, _a: Array) -> Variant:
	return _token(rt, o)[0].to_lower() in ["true", "false"]


static func scanner_nextFloat(rt, o, a: Array) -> Variant:
	var v: Variant = scanner_nextDouble(rt, o, a)
	return Vector3(v, 0, 0) if v != null else null


static func scanner_nextShort(rt, o, _a: Array) -> Variant:
	var s: Variant = _scan(rt, o, func(t): return _is_whole(t, -32768, 32767))
	return s.to_int() if s != null else null


static func scanner_nextByte(rt, o, _a: Array) -> Variant:
	var s: Variant = _scan(rt, o, func(t): return _is_whole(t, -128, 127))
	return s.to_int() if s != null else null


static func scanner_hasNextDouble(rt, o, _a: Array) -> Variant:
	return _token(rt, o)[0].is_valid_float()


static func scanner_hasNextLine(rt, o, _a: Array) -> Variant:
	var s := _source(rt, o)
	return s[1] < s[0].length()


# ---------------------------------------------------------------- náhoda

## Se zadaným semínkem vychází stejná čísla jako v .NET a v Javě.
const JAVA_MASK := (1 << 48) - 1
const INT_MAX := 2147483647


static func random_new(rt, _o, a: Array) -> Variant:
	var out: Holder = rt.new_holder("")
	_seed(rt, out, a[0] if a.size() > 0 else rt._rng.randi() & INT_MAX)
	return out


static func _seed(rt, o: Holder, seed_value: int) -> void:
	if rt.java:
		o.n = (seed_value ^ 0x5DEECE66D) & JAVA_MASK
		return
	var table := PackedInt64Array()
	table.resize(56)
	var mj := 161803398 - (INT_MAX if seed_value == -2147483648 else absi(seed_value))
	table[55] = mj
	var mk := 1
	var at := 0
	for i in range(1, 55):
		at = (at + 21) % 55
		table[at] = mk
		mk = mj - mk
		if mk < 0:
			mk += INT_MAX
		mj = table[at]
	for k in 4:
		for i in range(1, 56):
			var n := i + 30
			if n >= 55:
				n -= 55
			table[i] = wrap32(table[i] - table[1 + n])
			if table[i] < 0:
				table[i] += INT_MAX
	o.d = table
	o.e = [0, 21]


static func _sharp_sample(o: Holder) -> int:
	for i in 2:
		o.e[i] = o.e[i] + 1 if o.e[i] < 55 else 1
	var v: int = o.d[o.e[0]] - o.d[o.e[1]]
	if v == INT_MAX:
		v -= 1
	if v < 0:
		v += INT_MAX
	o.d[o.e[0]] = v
	return v


static func _java_bits(o: Holder, bits: int) -> int:
	o.n = (o.n * 0x5DEECE66D + 0xB) & JAVA_MASK
	return wrap32(o.n >> (48 - bits))


static func random_shared(rt, _o, _a: Array) -> Variant:
	var known: Dictionary = rt._found.get_or_add("random", {})
	if known.is_empty():
		known.shared = rt.new_holder("ThreadLocalRandom" if rt.java else "Random")
		_seed(rt, known.shared, rt._rng.randi() & INT_MAX)
	return known.shared


## Celé číslo od low včetně do high mimo.
static func between(rt, o: Holder, low: int, high: int) -> int:
	if not rt.java:
		return int(_sharp_sample(o) * (1.0 / INT_MAX) * (high - low)) + low
	var n := high - low
	var r := _java_bits(o, 32)
	if n <= 0 or n > INT_MAX:
		while r < low or r >= high:
			r = _java_bits(o, 32)
		return r
	if n & (n - 1) == 0:
		return (r & (n - 1)) + low
	var u := (r & 4294967295) >> 1
	while u + (n - 1) - u % n > INT_MAX:
		u = (_java_bits(o, 32) & 4294967295) >> 1
	return u % n + low


static func below(rt, o: Holder, bound: int) -> int:
	if not rt.java:
		return between(rt, o, 0, bound)
	var r := _java_bits(o, 31)
	if bound & (bound - 1) == 0:
		return (bound * r) >> 31
	while r - r % bound + bound - 1 > INT_MAX:
		r = _java_bits(o, 31)
	return r % bound


static func random_next(rt, o, a: Array) -> Variant:
	if a.is_empty():
		return _sharp_sample(o)
	var low: int = a[0] if a.size() > 1 else 0
	var high: int = a[-1]
	if rt.java:
		if high <= low:
			rt.fail("IllegalArgumentException", "bound must be positive" if a.size() == 1 else "bound must be greater than origin", "Rozsah náhodného čísla je prázdný.", "The range of the random number is empty.")
			return null
		return below(rt, o, high) if a.size() == 1 else between(rt, o, low, high)
	if high < low:
		rt.fail("ArgumentOutOfRangeException", "'maxValue' must be greater than zero. (Parameter 'maxValue')\nActual value was %d." % high if a.size() == 1 else "'minValue' cannot be greater than maxValue. (Parameter 'minValue')",
			"Rozsah náhodného čísla je obráceně.", "The range of the random number is the wrong way round.")
		return null
	return between(rt, o, low, high)


static func random_nextAny(_rt, o, _a: Array) -> Variant:
	return _java_bits(o, 32)


static func random_nextInt64(rt, o, a: Array) -> Variant:
	if a[1] <= a[0]:
		return between(rt, o, a[0], a[1]) if a[1] < a[0] else a[0]
	var size: int = a[1] - a[0]
	if size == 1:
		return a[0]
	var bits := 64
	while bits > 1 and size > 0 and (size - 1) >> (bits - 1) == 0:
		bits -= 1
	while rt.spend():
		var v := sharp_wide(rt, o)
		v = (v >> (64 - bits)) & ((1 << bits) - 1) if bits < 64 else v
		if (v ^ (1 << 63)) < (size ^ (1 << 63)):
			return v + a[0]
	return null


## 64 náhodných bitů složených ze tří čísel, jako v .NET.
static func sharp_wide(rt, o) -> int:
	return between(rt, o, 0, 1 << 22) | between(rt, o, 0, 1 << 22) << 22 | between(rt, o, 0, 1 << 20) << 44


static func random_nextDouble(rt, o, _a: Array) -> Variant:
	if not rt.java:
		return _sharp_sample(o) * (1.0 / INT_MAX)
	return ((_java_bits(o, 26) << 27) + _java_bits(o, 27)) * pow(2.0, -53)


static func random_nextBoolean(_rt, o, _a: Array) -> Variant:
	return _java_bits(o, 1) != 0


static func random_nextGaussian(rt, o, _a: Array) -> Variant:
	if o.e != null:
		var ready: float = o.e
		o.e = null
		return ready
	while true:
		var x: float = 2.0 * random_nextDouble(rt, o, []) - 1.0
		var y: float = 2.0 * random_nextDouble(rt, o, []) - 1.0
		var s := x * x + y * y
		if s < 1.0 and s != 0.0:
			var k := sqrt(-2.0 * log(s) / s)
			o.e = y * k
			return x * k
	return 0.0


static func random_nextLong(_rt, o, _a: Array) -> Variant:
	return (_java_bits(o, 32) << 32) + _java_bits(o, 32)


static func random_ints(rt, o, a: Array) -> Variant:
	var data := []
	for i in mini(a[0], rt.MAX_ROOM):
		if not rt.reserve(1):
			return null
		data.append(between(rt, o, a[1], a[2]))
	return rt.new_seq(func(r): return r.iterate(r.new_array(null, data)))


static func random_shuffle(rt, o, a: Array) -> Variant:
	var list: Array = a[0].a
	for i in list.size() - 1:
		var j := between(rt, o, i, list.size())
		var x: Variant = list[i]
		list[i] = list[j]
		list[j] = x
	rt.spend(list.size())
	return null


static func random_getItems(rt, o, a: Array) -> Variant:
	var out := []
	for i in a[1]:
		if not rt.reserve(1):
			return null
		out.append(a[0].a[between(rt, o, 0, a[0].a.size())])
	return rt.new_array(a[0].t, out)

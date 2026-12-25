extends "res://scripts/systems/lang/lang_runtime.gd"
## Stroj, který provádí přeložený program C# a Javy: volání, objekty, typy za běhu a výjimky.
## Uzly z typed_nodes.gd a typed_statements.gd volají jeho metody, knihovní funkce také. Rámce metod jsou obyčejná pole.

const V = preload("res://scripts/systems/lang/typed_values.gd")
const N = preload("res://scripts/systems/lang/typed_statements.gd")
const Decimal = preload("res://scripts/systems/lang/typed_decimal.gd")
const Big = Decimal.Big
const MAX_TEXT := 65536
const MAX_ROOM := 400000       ## kolik prvků smí program za běhu založit
const FRAMES := 740            ## od kolika vnořených volání GDScriptu se pokračuje na prázdném zásobníku
const LIB_LIMIT := 760
const LIB_FRAMES := 14


## Prochází posloupnost: move() připraví další prvek do cur.
class Iter extends V.Thing:
	var cur: Variant = null
	var ready := false              ## prvek už je načtený dopředu (Java hasNext)
	var done := false

	func move(_rt) -> bool:
		return false

	func close(_rt) -> void:
		pass

	func has(rt) -> bool:
		if not ready and not done:
			ready = move(rt)
			done = not ready
		return ready

	func next(rt) -> Variant:
		if not has(rt):
			rt.no_element()
			return null
		ready = false
		return cur

	func remove(rt) -> void:
		rt.fail("UnsupportedOperationException", "remove", "Tady se mazat nedá.", "Removing is not possible here.")


## Líná posloupnost: každý průchod začne znovu tím, že zavolá start(rt).
class Seq extends V.Thing:
	var start: Callable
	var depth := 0                  ## kolik mezikroků je za sebou
	var used := false               ## proud Javy jde projít jen jednou
	var order: Array = []           ## klíče řazení, aby na ně mohlo navázat ThenBy

	func drop() -> void:
		start = Callable()
		order = []


## Metoda C# s yield return.
class Steps extends Iter:
	var code: V.Code
	var f: Array = []

	func move(rt) -> bool:
		if done or rt._failed:
			return false
		if not rt.enter_code(code):
			return false
		var end: int = code.body.exec(rt, f)
		rt.leave_code(code)
		if end == N.PAUSE and not rt._failed:
			cur = rt._value
			return true
		done = true
		return false

	func close(rt) -> void:
		if done:
			return
		done = true
		var value: Variant = rt._value
		rt._closing = true
		code.body.exec(rt, f)
		rt._closing = false
		rt._value = value

	func drop() -> void:
		f = []
		code = null


var dialect := ""
var java := false
var L: RefCounted               ## knihovna a vztahy typů
var program: RefCounted
var _value: Variant = null      ## výsledek return a yield
var _label := ""
var _frames := 0
var _heap: Array = []           ## vše, co se po běhu rozpojí
var _want: V.Type = null        ## typ, který má vrátit knihovní funkce
var _thrown: Variant = null     ## letící výjimka
var _closing := false           ## iterátor se zavírá, provedou se jen bloky finally
var _room := 0
var _statics := {}
var _constants := {}
var _templates := {}
var _maps := {}
var _found := {}
var _exited := false


func begin_program() -> void:
	L.own = program.own
	_value = null
	_label = ""
	_frames = 0
	_want = null
	_thrown = null
	_closing = false
	_exited = false
	_room = MAX_ROOM


## Rozpojí vše, co program za běhu založil, aby v paměti nezůstaly kruhy.
func end_program() -> void:
	for x in _heap:
		if x is Array:
			x.clear()
		else:
			x.drop()
	_heap = []
	_statics = {}
	_constants = {}
	_templates = {}
	_maps = {}
	_found = {}
	_value = null
	_thrown = null
	_want = null


# ---------------------------------------------------------------- kroky a záznam

func step(line: int) -> bool:
	_steps += 1
	_line = line
	if _trace_statements:
		trace_statement(line)
	if _steps >= _limit:
		out_of_steps()
	return not _failed


func out_of_steps() -> void:
	if not _failed:
		_steps = _limit - 1
		tick()


## Dlouhá práce knihovny (procházení, řazení) stojí kroky také.
func spend(n := 1) -> bool:
	_steps += n
	if _steps >= _limit:
		out_of_steps()
	return not _failed


## Přesný zápis a čtení čísel s velkým exponentem je dlouhá aritmetika: 1e-300 stojí stokrát víc než 1.5.
func spend_exponent(x: float) -> bool:
	if x == 0.0 or not is_finite(x) or absf(x) < 1e40 and absf(x) > 1e-40:
		return true
	var e := log(absf(x)) / log(10.0)
	return spend(int(e * e / 1000.0) + 1)


## Hledání textu délky m v textu délky n: nejhůř porovná každý znak s každým.
func search(n: int, m: int) -> bool:
	return spend((n >> 10) + (n * m >> 15)) if n > 500 else not _failed


func is_mine(label: String) -> bool:
	if _label == "" or _label == label:
		_label = ""
		return true
	return false


func note(name: String, type: V.Type, value: Variant, declaration := false) -> void:
	if name == "" or _failed or _trace.size() >= _trace_limit:
		return
	trace_variable(name, L.show(type), peek(value).left(200), declaration)


## VIRTUAL (typed_printer.gd): text hodnoty bez volání hráčova kódu.
func peek(_v: Variant) -> String:
	return ""


# ---------------------------------------------------------------- volání

func on_empty_stack(work: Callable) -> Variant:
	var saved := _frames
	_frames = 0
	var out: Variant = on_fresh_stack(work)
	_frames = saved
	return out


func enter_code(code: V.Code) -> bool:
	if _stack.size() >= MAX_DEPTH:
		too_deep(code.name)
		return false
	if _steps >= _limit:
		out_of_steps()
		return false
	_stack.append(code.name)
	_stats.recursion_depth = maxi(_stats.recursion_depth, _stack.count(code.name))
	_frames += code.height + 4
	return true


func leave_code(code: V.Code) -> void:
	_stack.pop_back()
	_frames -= code.height + 4


func too_deep(name: String) -> void:
	if java:
		fail("StackOverflowError", null, "Příliš hluboké volání funkce %s." % name, "Function %s calls itself too deeply." % name,
			"Doplň podmínku, která rekurzi ukončí.", "Add a condition that ends the recursion.")
		return
	enter_function(name)
	_error.message = "StackOverflowException: " + str(_error.get("message", ""))


## Provede přeloženou metodu nebo lambdu. link je rámec okolní metody u místní funkce C#.
func invoke(code: V.Code, self_value: Variant, args: Array, link: Variant = null, fn: V.Fn = null) -> Variant:
	if _failed:
		return null
	if _frames + code.height > FRAMES and _frames > 0:
		return on_empty_stack(func() -> Variant: return invoke(code, self_value, args, link, fn))
	var f := []
	f.resize(code.slots)
	f[0] = self_value
	if link != null:
		f[1] = link
	var at := code.first
	for v in args:
		f[at] = v
		at += 1
	if fn != null:
		for i in fn.slots.size():
			f[fn.slots[i]] = fn.caps[i]
	if code.iterator:
		return _new_steps(code, f)
	for c in code.cells:
		f[c] = [f[c]]
		_heap.append(f[c])
	if not enter_code(code):
		return null
	var out: Variant = null
	for x in code.before:
		x.eval(self, f)
		if _failed:
			break
	if not _failed:
		if code.value != null:
			out = code.value.eval(self, f)
		elif code.body != null and code.body.exec(self, f) == N.RETURN:
			out = _value
	leave_code(code)
	return null if _failed else out


## Volání iterátoru C# nic neprovede, jen připraví posloupnost.
func _new_steps(code: V.Code, f: Array) -> Variant:
	var one: bool = code.result.info.name == "IEnumerator"
	var start := func(rt) -> Iter:
		var it := Steps.new()
		it.code = code
		it.f = f if one else f.duplicate()
		for c in code.cells:
			it.f[c] = [it.f[c]]
			rt._heap.append(it.f[c])
		rt._heap.append(it)
		return it
	if one:
		var it: Iter = start.call(self)
		it.t = code.result
		return it
	return new_seq(start, code.result)


func new_seq(start: Callable, type: V.Type = null) -> Seq:
	var s := Seq.new()
	s.start = start
	s.t = type if type != null else _want
	_heap.append(s)
	return s


## Zavolá metodu objektu. Najde tu, která ji u jeho třídy opravdu provádí.
func call_method(method: V.Method, o: Variant, args: Array, direct := false) -> Variant:
	if o is V.Fn:
		if method.is_abstract or method.owner != null and method.owner.kind == "delegate":
			return call_fn(o, args)
		if method.code != null:
			return invoke(method.code, o, args)
		return call_library(method, o, args)
	var impl := method
	if o is V.Obj and o.t != null and not direct:
		impl = o.t.info.table.get(method, method)
	if impl.code != null:
		if impl.is_static:
			statics_of(impl.owner, o)
		return invoke(impl.code, o, args)
	if impl.fn.is_valid():
		return call_library(impl, o, args)
	if impl.field != null and impl.field.slot >= 0:
		var home: Array = statics_of(impl.owner, o) if impl.field.is_static else o.f
		if impl == impl.field.setter:
			home[impl.field.slot] = args[0]
			return null
		return home[impl.field.slot]
	var found: V.Method = method_named(o, method.name, args.size()) if o is V.Obj and o.t != null else null
	if found != null and found != impl:
		return call_method(found, o, args, true)
	abort("Metodu %s nejde zavolat." % method.name, "The method %s cannot be called." % method.name)
	return null


## Knihovní metoda nad objektem hráčovy třídy: kolekce a posluchače drží její předek stranou.
func call_library(method: V.Method, o: Variant, args: Array) -> Variant:
	for i in method.unwrap:
		if i < args.size() and args[i] is V.JStr:
			args[i] = args[i].s
	if o is V.JStr:
		o = o.s
	elif o is V.Obj and o.ext.has("base"):
		o = o.ext.base
	if _frames > LIB_LIMIT:
		return on_empty_stack(func() -> Variant: return method.fn.call(self, o, args))
	_frames += LIB_FRAMES
	var out: Variant = method.fn.call(self, o, args)
	_frames -= LIB_FRAMES
	return out


## Zavolá lambdu, delegáta nebo objekt s jedinou metodou.
func call_fn(fn: Variant, args: Array) -> Variant:
	if _failed:
		return null
	if fn == null:
		null_error()
		return null
	if not fn is V.Fn:
		return call_single(fn, args)
	if not fn.many.is_empty():
		var last: Variant = null
		for one in fn.many:
			last = call_fn(one, args)
			if not spend():
				return null
		return last
	if fn.native.is_valid():
		if _frames > LIB_LIMIT:
			return on_empty_stack(func() -> Variant: return fn.native.call(self, args))
		_frames += LIB_FRAMES
		var out: Variant = fn.native.call(self, args)
		_frames -= LIB_FRAMES
		return out
	return invoke(fn.code, fn.self_value, args, fn.link, fn)


## Objekt, který provádí rozhraní s jednou metodou (Comparator, IComparer, Runnable).
func call_single(o: Variant, args: Array) -> Variant:
	if o is V.Holder and o.d is V.Fn:
		return call_fn(o.d, args)
	if not o is V.Obj or o.t == null:
		abort("Tuhle hodnotu nejde zavolat.", "This value cannot be called.")
		return null
	var key := "single%d" % args.size()
	var known: Dictionary = _found.get_or_add(o.t.info, {})
	if not known.has(key):
		known[key] = _single_of(o.t.info, args.size())
	if known[key] == null:
		abort("Tuhle hodnotu nejde zavolat.", "This value cannot be called.")
		return null
	return call_method(known[key], o, args)


func _single_of(info: V.Info, count: int) -> V.Method:
	var seen := {}
	var queue := [info]
	while not queue.is_empty():
		var i: V.Info = queue.pop_front()
		if seen.has(i):
			continue
		seen[i] = true
		L.members(i)
		if i.lib and i.kind == "interface" and not i.name in ["Comparable", "Iterable", "IComparable", "IEquatable", "IDisposable", "AutoCloseable", "Closeable"]:
			for list in i.methods.values():
				for m: V.Method in list:
					if m.is_abstract and m.params.size() == count:
						return m
		if i.base != null:
			queue.append(i.base.info)
		for p: V.Type in i.ifaces:
			queue.append(p.info)
	return null


## Hráčova metoda podle jména a počtu parametrů, i zděděná. null = třída ji nemá.
func method_named(o: V.Obj, name: String, count: int) -> V.Method:
	if o.t == null:
		return null
	var known: Dictionary = _found.get_or_add(o.t.info, {})
	var key := name + str(count)
	if known.has(key):
		return known[key]
	var out: V.Method = null
	var info: V.Info = o.t.info
	while info != null and out == null:
		for m: V.Method in info.methods.get(name, []):
			if not java and count == 0 and name in ["ToString", "GetHashCode"] and not "override" in m.mods:
				continue                             # metoda s new se přes předka nevolá
			if m.params.size() == count and not m.is_static and (m.code != null or m.field != null):
				out = m
				if m.tparams.is_empty():
					break
		if out == null and info.fields.has(name) and count == 0 and info.fields[name].getter != null and info.fields[name].getter.code != null:
			out = info.fields[name].getter
		info = info.base.info if info.base != null and not info.base.info.lib else null
	if out == null:
		out = _default_named(o.t.info, name, count, {})
	known[key] = out
	return out


## Metoda s tělem z rozhraní, které třída provádí.
func _default_named(info: V.Info, name: String, count: int, seen: Dictionary) -> V.Method:
	while info != null and not info.lib:
		for i: V.Type in info.ifaces:
			if i.info.lib or seen.has(i.info):
				continue
			seen[i.info] = true
			for m: V.Method in i.info.methods.get(name, []):
				if m.params.size() == count and m.code != null and not m.is_static:
					return m
			var deeper := _default_named(i.info, name, count, seen)
			if deeper != null:
				return deeper
		info = info.base.info if info.base != null else null
	return null


func call_named(o: V.Obj, name: String, args: Array) -> Variant:
	var m := method_named(o, name, args.size())
	return invoke(m.code, o, args) if m.code != null else call_method(m, o, args, true)


# ---------------------------------------------------------------- objekty

func reserve(n: int) -> bool:
	_room -= n + 1
	if _room < 0 and not _failed:
		var hint_cs := "Vytvoř méně objektů, nebo menší pole."
		var hint_en := "Create fewer objects or smaller arrays."
		if java:
			fail("OutOfMemoryError", "Java heap space", "Program potřebuje moc paměti.", "The program needs too much memory.", hint_cs, hint_en)
		else:
			abort("OutOfMemoryException: Program potřebuje moc paměti.", "OutOfMemoryException: The program needs too much memory.", hint_cs, hint_en)
	return not _failed


func new_object(type: V.Type) -> V.Obj:
	if not reserve(1):
		return null
	var info := type.info
	if info.wakes and (not _statics.has(info) or not java and not info.tparams.is_empty()):
		statics_of(info, type if not java and not info.tparams.is_empty() else null)
		if _failed:
			return null
	var o := V.Obj.new()
	o.t = type
	_heap.append(o)
	_fill_object(o)
	return o


func _fill_object(o: V.Obj) -> void:
	var info := o.t.info
	if _templates.has(info):
		o.f = _templates[info].duplicate()
		return
	var plain := true
	var map := {}
	for entry in info.layout:
		var ft: V.Type = entry[0].type
		if ft.open:
			plain = false
			if map.is_empty():
				map = type_map(o.t)
			ft = L.subst(ft, map)
		var v: Variant = default_of(ft)
		if v is V.Thing and not v is V.EnumVal:
			plain = false
		o.f.append(v)
	if plain:
		_templates[info] = o.f.duplicate()


## Spustí konstruktor nad hotovým objektem.
func construct(info: V.Info, method: V.Method, o: V.Obj, args: Array) -> void:
	if not info.lib:
		if method != null and method.code != null:
			invoke(method.code, o, args)
		return
	if method == null or not method.fn.is_valid():
		return
	if info.prefix == "exc":
		for i in args.size():
			if args[i] is V.JStr:
				args[i] = args[i].s
		method.fn.call(self, o, args)
		return
	var made: Variant = call_library(method, null, args)
	if made is V.Thing and not made is V.Obj and not _failed:
		o.ext.base = made
		if made.has_method("belong"):
			made.belong(weakref(o))


## Konstruktor bez parametrů, který volá new T().
func plain_constructor(info: V.Info) -> V.Method:
	for m: V.Method in L.members(info).ctors:
		if m.params.is_empty():
			return m
	return info.get_meta("plain") if info.has_meta("plain") else null


## Kopie struktury nebo n-tice.
func copied(v: Variant) -> Variant:
	if v is V.Tup:
		var out := V.Tup.new()
		out.t = v.t
		for x in v.a:
			out.a.append(copied(x) if _is_struct(x) else x)
		return out
	if v is V.EnumVal or not v is V.Obj or v.t.info.kind == "class":
		return v
	var out := V.Obj.new()
	out.t = v.t
	out.outer = v.outer
	out.cap = v.cap
	for x in v.f:
		out.f.append(copied(x) if _is_struct(x) else x)
	_heap.append(out)
	return out


func _is_struct(x: Variant) -> bool:
	return x is V.Tup or x is V.Obj and not x is V.EnumVal and x.t != null and L.is_struct(x.t)


## Hodnoty záznamu v pořadí jeho hlavičky.
func components(o: Variant, info: V.Info) -> Array:
	var out := []
	if o is V.Obj:
		for p: V.Param in info.primary:
			var m: V.Method = method_named(o, p.name, 0) if java else null
			var from := info
			while not from.fields.has(p.name):
				from = from.base.info
			out.append(o.f[from.fields[p.name].slot] if m == null or m.code == null else invoke(m.code, o, []))
			if _failed:
				break
	elif "key" in o:
		out = [o.key, o.value]
	return out


## Statická pole třídy. Při prvním použití se spustí jejich počáteční hodnoty.
## C#: generická třída je má zvlášť pro každý sestavený typ, ten je v type.
func statics_of(info: V.Info, type: V.Type = null) -> Array:
	var key: Variant = info if type == null else type.key
	if _statics.has(key):
		return _statics[key]
	var out := []
	_statics[key] = out
	for entry in info.static_layout:
		var kind: V.Type = entry[0].type
		if kind.open and type != null:
			kind = L.subst(kind, L.mapping(type))
		out.append(default_of(kind if not kind.open else L.erase(kind)))
	if type != null:
		reserve(out.size())
	if java and info.base != null and not info.base.info.lib:
		statics_of(info.base.info)
	if info.start != null and not _failed:
		invoke(info.start, type, [])
	return out


func enum_constant(info: V.Info, name: String) -> Variant:
	if java and not info.lib:
		if not _statics.has(info):
			statics_of(info)
		return _constants.get(info, {}).get(name)
	return enum_value(info, info.values[name])


## Konstanta výčtu C# nebo knihovny podle čísla. Číslo beze jména je u C# také platná hodnota.
func enum_value(info: V.Info, n: int) -> V.EnumVal:
	var known: Dictionary = _constants.get_or_add(info, {})
	if known.has(n):
		return known[n]
	var out := V.EnumVal.new()
	out.t = info.self_type
	out.v = n
	for name in info.constants:
		if info.values[name] == n:
			out.name = name
			break
	known[n] = out
	_heap.append(out)
	return out


func new_constant(info: V.Info, sub: V.Info, name: String, number: int, method: V.Method, args: Array) -> void:
	var o := V.EnumVal.new()
	o.t = (sub if sub != null else info).self_type
	o.name = name
	o.v = number
	_heap.append(o)
	_fill_object(o)
	_constants.get_or_add(info, {})[name] = o
	construct(o.t.info, method, o, args)


## Všechny konstanty výčtu v pořadí zápisu.
func enum_all(info: V.Info) -> Array:
	return info.constants.map(func(name): return enum_constant(info, name))


# ---------------------------------------------------------------- pole a seznamy

func new_array(type: V.Type, data: Array) -> V.Arr:
	var out := V.Arr.new()
	out.t = type
	out.a = data
	_heap.append(out)
	return out


func new_list(type: V.Type, data: Array, ro := 0) -> V.Lst:
	var out := V.Lst.new()
	out.t = type if type != null else _want
	out.a = data
	out.ro = ro
	_heap.append(out)
	return out


## Pole dané velikosti s výchozími hodnotami. type je typ celého pole, sizes délky od vnějšího rozměru.
func make_array(type: V.Type, sizes: Array, rank: int) -> V.Arr:
	var count: int = sizes[0]
	if rank > 1:
		for i in range(1, sizes.size()):
			count = count * sizes[i] if count < MAX_ROOM and sizes[i] < MAX_ROOM else MAX_ROOM + 1
	if not reserve(mini(count, MAX_ROOM + 1)):
		return null
	var element: V.Type = type.args[0]
	var data := []
	data.resize(count)
	if rank == 1 and sizes.size() > 1:
		for i in count:
			data[i] = make_array(element, sizes.slice(1), 1)
			if _failed:
				return null
	else:
		var v: Variant = default_of(element)
		if v is V.Thing and not v is V.EnumVal:
			for i in count:
				data[i] = default_of(element)
		elif v != null:
			data.fill(v)
	var out := new_array(type, data)
	if rank > 1:
		out.dims = sizes
	return out


## ^1 a Index: [číslo, od konce]
func end_index(n: int, from_end: bool, type: V.Type) -> V.Holder:
	if n < 0:
		fail("ArgumentOutOfRangeException", "value ('%d') must be a non-negative value. (Parameter 'value')\nActual value was %d." % [n, n], "Index nesmí být záporný.", "The index must not be negative.")
		return null
	var out := V.Holder.new()
	out.t = type
	out.d = [n, from_end]
	return out


func sliced(o: Variant, x: int, y: int, size: int) -> Variant:
	if x < 0 or y < x or y > size:
		var message := "Specified argument was out of the range of valid values. (Parameter '%s')" % ("start" if x < 0 or x > size else "length")
		if o is String:
			message = "startIndex cannot be larger than length of string. (Parameter 'startIndex')" if x < 0 or x > size else "Index and length must refer to a location within the string. (Parameter 'length')"
		fail("ArgumentOutOfRangeException", message, "Rozsah je mimo délku %d." % size, "The range is outside the length %d." % size)
		return null
	if o is String:
		return o.substr(x, y - x)
	if not reserve(y - x):
		return null
	return new_array(o.t, o.a.slice(x, y)) if o is V.Arr else new_list(o.t, o.a.slice(x, y))


# ---------------------------------------------------------------- typy za běhu

func default_of(type: V.Type) -> Variant:
	match type.kind:
		V.PRIM:
			match type.name:
				"double":
					return 0.0
				"float":
					return Vector3.ZERO
				"bool":
					return false
				"char":
					return Vector2i(0, 1)
				"decimal":
					return Decimal.of_int(0)
			return 0
		V.TUPLE:
			var out := V.Tup.new()
			out.t = type
			out.a = type.args.map(default_of)
			return out
		V.CLASS:
			if java or not L.is_value_info(type.info):
				return null
			if type.info.kind == "enum":
				return enum_value(type.info, 0)
			if type.info.lib:
				return Vector2.ZERO if type.info.name == "Vec2" else default_library(type)
			var o := V.Obj.new()
			o.t = type
			_heap.append(o)
			_fill_object(o)
			return o
	return null


## VIRTUAL (typed_collections.gd): prázdná hodnota knihovní struktury.
func default_library(_type: V.Type) -> Variant:
	return null


## Dosazení typových proměnných podle skutečného typu objektu, i pro jeho předky.
func type_map(type: V.Type) -> Dictionary:
	if type == null or type.info == null:
		return {}
	if _maps.has(type.key):
		return _maps[type.key]
	var out := {}
	_maps[type.key] = out
	var queue := [type]
	while not queue.is_empty():
		var t: V.Type = queue.pop_back()
		out.merge(L.mapping(t))
		if t.info != null and t.kind == V.CLASS and (not t.info.lib or t == type):
			queue.append_array(L.parents(t))
	return out


## Typ hodnoty v ruce programu. U textů a čísel ho pozná podle zápisu.
func type_of_value(v: Variant) -> V.Type:
	if v is V.Thing:
		return v.t if v.t != null else L.object_t
	if v is String or v is V.JStr:
		return L.string_t
	if v is V.Boxed:
		return v.t
	if v is Big:
		return L.decimal_t if v.kind == 0 else L.make(L.info("BigInteger" if v.kind == 1 else "BigDecimal"))
	if v is Handle:
		return L.make(L.info(v.kind))
	var out: V.Type = L.object_t
	match typeof(v):
		TYPE_INT:
			out = L.int_t
		TYPE_FLOAT:
			out = L.double_t
		TYPE_BOOL:
			out = L.bool_t
		TYPE_VECTOR2I:
			out = L.char_t
		TYPE_VECTOR3:
			out = L.float_t
		TYPE_VECTOR2:
			return L.make(L.info("Vec2"))
	return L.boxed(out) if java else out


func is_type(v: Variant, type: V.Type) -> bool:
	if v == null:
		return false
	if v is V.Thing and v.t != null and (v.t == type or v.t.key == type.key):
		return true
	match type.kind:
		V.NULLABLE:
			return is_type(v, type.args[0])
		V.VAR, V.WILD, V.ERR, V.HOLE:
			return true
		V.TUPLE:
			if not v is V.Tup or v.a.size() != type.args.size():
				return false
			for i in v.a.size():
				if v.a[i] != null and not is_type(v.a[i], type.args[i]):
					return false
			return true
		V.CLASS:
			if type.info == L.object_t.info:
				return true
			if v is V.Fn:
				return v.t == null or v.t.info == type.info or v.t.kind == V.CLASS and L.as_super(v.t, type.info) != null
			if v is V.Obj and v.ext.has("base") and is_type(v.ext.base, type):
				return true
	var own := type_of_value(v)
	if own.key == type.key:
		return true
	if own.kind == V.PRIM and type.kind == V.CLASS:
		var s: V.Type = L.as_super(own, type.info)
		return s != null and L.same_args(s, type)
	if java and type.kind == V.CLASS:
		return own.kind == V.CLASS and L.as_super(own, type.info) != null
	return L.sub(own, type)


func cast_number(v: Variant, from: String, to: String, checked: bool) -> Variant:
	if checked and to in Decimal.LIMITS and not Decimal.in_range(v, to):
		overflow()
		return null
	var out: Variant = Decimal.number(v, from, to, java)
	if out == null and not _failed:
		_big_overflow()
	return out


func _big_overflow() -> void:
	fail("OverflowException", "Value was either too large or too small for a Decimal.", "Číslo se do typu decimal nevejde.", "The number does not fit in a decimal.")


func outside(v: int, kind: String) -> bool:
	return kind != "ulong" and not Decimal.in_range(v, kind)


func long_overflow(op: String, x: int, y: int, v: int) -> bool:
	return Decimal.long_overflow(op, x, y, v)


func negated(v: Variant) -> Variant:
	return Decimal.negated(v)


func decimal_op(op: String, x: Variant, y: Variant) -> Variant:
	if op in ["/", "%"] and y.m.is_empty():
		divided_by_zero()
		return null
	var out: Variant = Decimal.calculate(op, x, y)
	if out == null:
		_big_overflow()
	return out


# ---------------------------------------------------------------- delegáti

## Sečte a odečte posluchače události nebo delegáta.
func combine(x: Variant, y: Variant, remove: bool) -> Variant:
	if y == null:
		return x
	var list: Array = [] if x == null else (x.many if not x.many.is_empty() else [x])
	var other: Array = y.many if not y.many.is_empty() else [y]
	if not spend(list.size() * other.size() >> 3 if remove else 0) or not reserve(list.size() + other.size()):
		return null
	if remove:
		for at in range(list.size() - other.size(), -1, -1):
			var hit := true
			for i in other.size():
				hit = hit and same_function(list[at + i], other[i])
			if hit:
				list = list.slice(0, at) + list.slice(at + other.size())
				break
	else:
		list = list + other
	if list.size() < 2:
		return null if list.is_empty() else list[0]
	var out := V.Fn.new()
	out.t = y.t
	out.many = list
	_heap.append(out)
	return out


func same_function(x: V.Fn, y: V.Fn) -> bool:
	if x == y or not x.many.is_empty() and x.many == y.many:
		return true
	return x.key != null and y.key != null and x.key[0] == y.key[0] and is_same(x.key[1], y.key[1])


## Funkce z knihovny: work(rt, args).
func native_fn(work: Callable, type: V.Type = null) -> V.Fn:
	var out := V.Fn.new()
	out.t = type if type != null else _want
	out.native = work
	_heap.append(out)
	return out


# ---------------------------------------------------------------- výjimky

## Vyhodí knihovní výjimku. message je její skutečný text, cs a en vysvětlení pro hráče.
func fail(name: String, message: Variant, cs := "", en := "", hint_cs := "", hint_en := "") -> void:
	if _failed:
		return
	var o := V.Obj.new()
	o.t = L.make(L.info(name))
	o.ext = {"message": message, "cause": null, "said": [cs, en, hint_cs, hint_en]}
	_heap.append(o)
	throw_value(o)


func throw_value(v: Variant) -> void:
	if _failed:
		return
	if v == null:
		null_error()
		return
	_thrown = v
	var said: Array = v.ext.get("said", [])
	if not said.is_empty() and said[0] != "":
		throw_error(v.t.info.name, said[0], said[1], said[2], said[3])
	else:
		var shown := exception_text(v)
		throw_error(v.t.info.name, shown, shown, "Zachyť ji příkazem try a catch, nebo odstraň příčinu.", "Catch it with try and catch, or remove the cause.")


## VIRTUAL (typed_printer.gd): text výjimky, jak ho vrací Message.
func exception_text(_o: V.Obj) -> String:
	return ""


func take_error() -> Array:
	var out := [_thrown, _error, _exception]
	_failed = false
	_error = {}
	_exception = ""
	_thrown = null
	return out


func give_error(saved: Array) -> void:
	_failed = true
	_thrown = saved[0]
	_error = saved[1]
	_exception = saved[2]


func suppress(a: V.Obj, b: Variant) -> void:
	if b != null and b != a:
		a.ext.get_or_add("suppressed", []).append(b)


func null_error() -> void:
	fail("NullPointerException" if java else "NullReferenceException", null if java else "Object reference not set to an instance of an object.",
		"Hodnota je null, nic z ní přečíst nejde.", "The value is null, nothing can be read from it.", "Nejdřív ověř, že není null.", "Check that it is not null first.")


func no_element(message: Variant = null) -> void:
	fail("NoSuchElementException", message, "Další prvek už není.", "There is no next element.", "Nejdřív ověř hasNext() nebo isEmpty().", "Check hasNext() or isEmpty() first.")


## System.exit a Environment.Exit: program skončí bez chyby.
func exit_program() -> void:
	abort("", "")
	_exited = true


func no_value() -> void:
	fail("InvalidOperationException", "Nullable object must have a value.", "Hodnota chybí (je null).", "The value is missing (null).", "Nejdřív ověř HasValue, nebo použij ??.", "Check HasValue first or use ??.")


func array_bounds(i: int, size: int) -> void:
	fail("ArrayIndexOutOfBoundsException" if java else "IndexOutOfRangeException",
		"Index %d out of bounds for length %d" % [i, size] if java else "Index was outside the bounds of the array.",
		"Index %d je mimo pole o délce %d." % [i, size], "Index %d is outside an array of length %d." % [i, size],
		"Platné indexy jsou 0 až %d." % (size - 1) if size > 0 else "Pole je prázdné.", "Valid indexes are 0 to %d." % (size - 1) if size > 0 else "The array is empty.")


func wrong_element(v: Variant) -> void:
	fail("ArrayStoreException" if java else "ArrayTypeMismatchException",
		type_name(type_of_value(v)) if java else "Attempted to access an element as a type incompatible with the array.",
		"Do pole tahle hodnota nepatří.", "This value does not belong in the array.")


func overflow() -> void:
	fail("OverflowException", "Arithmetic operation resulted in an overflow.", "Výsledek se do typu nevejde.", "The result does not fit in the type.", "Použij větší typ, například long.", "Use a larger type, for example long.")


func divided_by_zero() -> void:
	fail("ArithmeticException" if java else "DivideByZeroException", "/ by zero" if java else "Attempted to divide by zero.",
		"Dělení nulou.", "Division by zero.", "Nejdřív ověř, že dělitel není nula.", "Check that the divisor is not zero first.")


func bad_size(n: int) -> void:
	fail("NegativeArraySizeException" if java else "OverflowException", str(n) if java else "Arithmetic operation resulted in an overflow.",
		"Pole nemůže mít délku %d." % n, "An array cannot have the length %d." % n)


func too_long() -> void:
	abort("Text je příliš dlouhý.", "The text is too long.", "Nepřidává se do něj v cyklu, který neskončí?", "Does an endless loop keep adding to it?")


func no_arm(v: Variant) -> void:
	var cs := "Žádná větev switch hodnotě neodpovídá."
	var en := "No switch arm matches the value."
	if java:
		fail("MatchException", null, cs, en, "Doplň větev default.", "Add a default arm.")
	else:
		fail("SwitchExpressionException", "Non-exhaustive switch expression failed to match its input." + ("" if v == null else "\nUnmatched value was %s." % peek(v)),
			cs, en, "Doplň větev _ => ….", "Add an arm _ => ….")


func bad_cast(v: Variant, to: V.Type) -> void:
	var from := type_of_value(v)
	var cs := "Hodnota má typ %s, na %s ji přetypovat nejde." % [L.show(from), L.show(to)]
	var en := "The value has the type %s and cannot be cast to %s." % [L.show(from), L.show(to)]
	if not java:
		fail("InvalidCastException", "Unable to cast object of type '%s' to type '%s'." % [type_name(from), type_name(to)], cs, en, "Typ nejdřív ověř přes is.", "Check the type with is first.")
		return
	var a := type_name(from)
	var b := type_name(L.erase(to))
	var homes := [a, b].map(func(n): return "module java.base of loader 'bootstrap'" if n.begins_with("java.") else "unnamed module of loader 'app'")
	var place := "%s and %s are in %s" % [a, b, homes[0]] if homes[0] == homes[1] else "%s is in %s; %s is in %s" % [a, homes[0], b, homes[1]]
	fail("ClassCastException", "class %s cannot be cast to class %s (%s)" % [a, b, place], cs, en, "Typ nejdřív ověř přes instanceof.", "Check the type with instanceof first.")


## VIRTUAL (typed_printer.gd): celé jméno typu, jak ho vypíše getClass().getName() a GetType().
func type_name(_t: V.Type) -> String:
	return ""


# ---------------------------------------------------------------- hra

func game_call(api: String, o: Variant, args: Array, type: V.Type) -> Variant:
	if o != null and not o is Handle:
		abort("Tenhle objekt do hry nepatří.", "This object does not belong to the game.")
		return null
	var v: Variant = api_call(api, o, args.map(func(x): return x.v if x is V.EnumVal else x))
	if v == null or _failed:
		return null
	if v is Array:
		return new_list(type, v)
	if type.kind == V.CLASS and type.info.kind == "enum":
		return enum_value(type.info, int(v))
	if type.key == "double":
		return float(v)
	return int(v) if type.key == "int" else v

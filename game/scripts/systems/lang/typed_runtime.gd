extends "res://scripts/systems/lang/typed_collections.gd"
## C# a Java pro hru: překlad, spuštění a převod hodnot mezi hrou a programem.

const Parser = preload("res://scripts/systems/lang/typed_parser.gd")
const Checker = preload("res://scripts/systems/lang/typed_checker.gd")
const Library = preload("res://scripts/systems/lang/typed_library.gd")
const DEEP_CODE := 14           ## od jakého vnoření výrazů potřebuje překlad vlastní zásobník
const MAX_DATA_DEPTH := 24
## Vlastnosti objektů hry v pořadí polí data_0, data_1…
const GAME_DATA := {"Damage": ["amount", "element", "critical", "pierce"], "Spell": ["hit", "damage", "element", "target", "speed", "count"],
	"Stats": ["hp", "speed", "magic", "mana", "regen"]}


func _compile(code: String) -> void:
	java = dialect == "java"
	program = null
	var parser := Parser.new()
	parser.parse(self, code)
	_statements = parser.statements
	if parser.bad:
		return
	if parser.deepest > DEEP_CODE:
		on_fresh_stack(func() -> void: program = Checker.new().check(self, parser))
	else:
		program = Checker.new().check(self, parser)


func _copy_program(from: RefCounted) -> void:
	program = from.program
	java = from.java
	_statements = from._statements


func _entry_name(entry: String) -> String:
	if entry == "on_finish":
		entry = "onFinish"
	if dialect == "csharp" and entry != "":
		var upper := entry[0].to_upper() + entry.substr(1)
		if entry in ["main", "cast", "build", "update", "onFinish"] or entry in GEAR_MAGE_ARGUMENT or program != null and program.entries.has(upper):
			return upper
	return entry


func _api_label(api: String) -> String:
	if dialect == "java":
		return api
	var at := api.find(".") + 1
	return api.left(at) + api[at].to_upper() + api.substr(at + 1)


func _arity(name: String) -> int:
	if program == null:
		return -1
	if name == "Main" and program.top != null:
		return 0
	return program.entries[name].params.size() if program.entries.has(name) else -1


func count_statements(name := "") -> int:
	if name == "" or program == null:
		return _statements
	var m: V.Method = program.entries.get(_entry_name(name))
	return m.code.statements if m != null and m.code != null else (_statements if name == "main" else 0)


# ---------------------------------------------------------------- spuštění

func _call(name: String, args: Array, _opts: Dictionary) -> Variant:
	L = Library.of(java)
	begin_program()
	var result: Variant = null
	var top_frame: Variant = null
	if program.top != null:
		top_frame = []
		result = _run_top(top_frame)
	if not _failed and not (name == "Main" and program.top != null):
		result = _run_entry(program.entries[name], name, args, top_frame)
	if _exited:
		_failed = false
		_error = {}
		result = null
	result = null if _failed else to_game(result)
	end_program()
	return result


## Příkazy mimo funkce. Rámec zůstává, místní funkce z něj čtou proměnné.
func _run_top(f: Array) -> Variant:
	var code: V.Code = program.top
	f.resize(code.slots)
	for c in code.cells:
		f[c] = [null]
	_heap.append(f)
	if not enter_code(code):
		return null
	var out: Variant = null
	if code.body.exec(self, f) == N.RETURN:
		out = _value
	leave_code(code)
	return out


func _run_entry(m: V.Method, name: String, args: Array, top_frame: Variant) -> Variant:
	if name in ["main", "Main"] and args.is_empty() and m.params.size() == 1 and m.params[0].type.kind == V.ARRAY:
		args = [[]]
	if args.size() != m.params.size():
		abort("Zkontroluj počet parametrů funkce %s." % name, "Check the parameter count of %s." % name)
		return null
	var values := []
	for i in args.size():
		var v: Variant = from_game(args[i], m.params[i].type)
		if _failed:
			return null
		values.append(v if m.params[i].mode == "" else [v])
	var home: Variant = null
	if not m.is_static and m.local == null:
		home = _main_object(m.owner)
		if _failed:
			return null
	elif m.owner != null and m.owner.start != null:
		statics_of(m.owner)
	var out: Variant = null if _failed else invoke(m.code, home, values, top_frame if m.local != null else null)
	for i in values.size():
		if _failed:
			break
		var v: Variant = to_game(values[i][0] if m.params[i].mode != "" else values[i])
		_ref_args.append(v)
		if _familiar_state is Dictionary and is_same(args[i], _familiar_state) and v is Dictionary:
			_familiar_state.assign(v)
	return out


## Metody Javy bez static patří objektu hlavní třídy.
func _main_object(info: V.Info) -> V.Obj:
	var o := new_object(info.self_type)
	if o == null:
		return null
	if info.has_meta("plain"):
		construct(info, info.get_meta("plain"), o, [])
	else:
		for c: V.Method in info.ctors:
			if c.params.is_empty():
				construct(info, c, o, [])
				return o
	return o


# ---------------------------------------------------------------- hodnoty hry

func from_game(v: Variant, type: V.Type, depth := 0) -> Variant:
	if depth > MAX_DATA_DEPTH:
		abort("Příliš hluboké vnoření dat.", "Input nested too deeply.")
		return null
	if type.kind == V.NULLABLE:
		return null if v == null else from_game(v, type.args[0], depth)
	if v == null:
		return default_of(type) if type.kind == V.PRIM else null
	if type.kind == V.PRIM:
		return _simple_from_game(v, type.name)
	if v is Array and type.kind == V.TUPLE and v.size() == type.args.size():
		var out := V.Tup.new()
		out.t = type
		for i in v.size():
			out.a.append(from_game(v[i], type.args[i], depth + 1))
		return out
	if (v is Array or v is Dictionary) and v.size() > 64 and not spend(v.size() >> 2):
		return null
	if v is Array and (type.kind == V.ARRAY or type.kind == V.CLASS and type.args.size() == 1):
		if type.kind == V.ARRAY and type.rank > 1:
			return _table_from_game(v, type, depth)
		var items := []
		for x in v:
			items.append(from_game(x, type.args[0], depth + 1))
			if _failed or not reserve(1):
				return null
		return new_array(type, items) if type.kind == V.ARRAY else _collection(type, items)
	if type.kind != V.CLASS:
		return _wrong_argument()
	var info := type.info
	if info == L.object_t.info or type.kind == V.VAR:
		return _untyped(v, depth)
	if info == L.string_t.info:
		if not v is String:
			return _wrong_argument()
		return V.JStr.new(v) if java else v          # řetězec zvenku není v Javě totožný s literálem
	if java and L.unboxed(type) != null and L.unboxed(type).kind == V.PRIM:
		return _simple_from_game(v, L.unboxed(type).name)
	if info.kind == "enum":
		return enum_value(info, int(v)) if info.lib else enum_all(info)[int(v)]
	if info.lib and GAME_DATA.has(info.name) and v is Dictionary:
		return _data_from_game(v, type)
	if info.name == "Target" and info.lib:
		return new_holder("Target", v)
	if v is Dictionary and type.args.size() == 2:
		var kinds := {"SortedDictionary": SORTED, "TreeMap": SORTED, "SortedList": SORTED, "LinkedHashMap": INSERTED}
		var out := new_map(type, kinds.get(info.name, -1))
		for key in v:
			out.m.put(self, from_game(key, type.args[0], depth + 1), from_game(v[key], type.args[1], depth + 1))
			if _failed:
				return null
		return out
	if v is Dictionary and not info.lib:
		var o := new_object(type)
		for f: V.Field in info.fields.values():
			if o != null and f.slot >= 0 and not f.is_static:
				o.f[f.slot] = from_game(v.get(f.name), f.type, depth + 1)
		return o
	if v is Handle and v.kind == info.name or v is Vector2 and info.name == "Vec2":
		return v
	return _wrong_argument()


## Vnořená pole hry jako pole C# [,]. Řádky musí být stejně dlouhé.
func _table_from_game(v: Array, type: V.Type, depth: int) -> Variant:
	var dims := [v.size()]
	var rows := v
	while dims.size() < type.rank:
		var inner := []
		for row in rows:
			if not row is Array or not rows[0] is Array or row.size() != rows[0].size():
				return _wrong_argument()
			inner.append_array(row)
		dims.append(rows[0].size() if not rows.is_empty() else 0)
		rows = inner
	if not reserve(rows.size()):
		return null
	var out: V.Arr = new_array(type, rows.map(func(x): return from_game(x, type.args[0], depth + 1)))
	out.dims = dims
	return null if _failed else out


## Hodnota hry pro proměnnou typu Object.
func _untyped(v: Variant, depth: int) -> Variant:
	if v is String:
		return V.JStr.new(v) if java else v
	if v is Array:
		return from_game(v, L.make(L.info("ArrayList" if java else "List`1"), [L.object_t]), depth)
	if v is Dictionary:
		return from_game(v, L.make(L.info("HashMap" if java else "Dictionary`2"), [L.string_t, L.object_t]), depth)
	return v


func _wrong_argument() -> Variant:
	abort("Nesprávný typ argumentu.", "Wrong argument type.")
	return null


func _simple_from_game(v: Variant, name: String) -> Variant:
	if name == "char" and v is String and v.length() == 1:
		return Vector2i(v.unicode_at(0), 1)
	if name == "bool":
		return v if v is bool else _wrong_argument()
	if not (v is int or v is float) or v is float and not is_finite(v) and not name in ["double", "float"]:
		return _wrong_argument()
	return Decimal.number(v, "double" if v is float else "long", name, java)


func _collection(type: V.Type, items: Array) -> Variant:
	var name := type.info.name
	if name.ends_with("Set"):
		return new_set(type, items, {"SortedSet": SORTED, "TreeSet": SORTED, "LinkedHashSet": INSERTED}.get(name, -1))
	if name == "Stack" and not java:
		var out := Pile.new()
		out.t = type
		out.a = items
		_heap.append(out)
		return out
	return new_list(type, items)


func _data_from_game(v: Dictionary, type: V.Type) -> V.Holder:
	var out := new_holder(type.info.name, [])
	L.members(type.info)
	for key: String in GAME_DATA[type.info.name]:
		var f: V.Field = type.info.fields[key if java else key[0].to_upper() + key.substr(1)]
		out.d.append(from_game(v.get(key), f.type) if v.get(key) != null else default_of(f.type))
	return out


func to_game(v: Variant, depth := 0) -> Variant:
	if _failed or v == null:
		return null
	if v is V.JStr:
		return v.s
	if v is Vector2i:
		return String.chr(v.x)
	if v is Vector3:
		return float(v.x)
	if not v is Object or v is Handle:
		return v
	if v is V.Boxed:
		return v.v
	if v is Big:
		return Decimal.to_float(v)
	if v is V.EnumVal:
		return v.v
	if v is V.Fn:
		abort("Funkci nelze předat hře.", "Cannot return a function to the game.")
		return null
	if depth > MAX_DATA_DEPTH or not reserve(1):
		abort("Výsledek se odkazuje sám na sebe.", "The result refers to itself.")
		return null
	return _data_to_game(v, depth)


func _data_to_game(v: Variant, depth: int) -> Variant:
	if v is MapOf:
		var out := {}
		for e: Entry in v.m.list(self):
			out[to_game(e.key, depth + 1)] = to_game(e.value, depth + 1)
		return out
	if v is V.Holder and v.t != null:
		var name: String = v.t.info.name
		if GAME_DATA.has(name):
			var out := {}
			for i in GAME_DATA[name].size():
				var x: Variant = to_game(v.d[i], depth + 1)
				out[GAME_DATA[name][i]] = 0 if x == null and GAME_DATA[name][i] == "element" else x
			return out
		return v.d if name == "Target" else text(v)
	if v is V.Tup:
		return v.a.map(func(x): return to_game(x, depth + 1))
	if v is V.Obj and v.t != null and not v.ext.has("base"):
		var out := {}
		for f: V.Field in _shown_fields(v.t.info):
			if f.slot >= 0:
				out[f.name] = to_game(v.f[f.slot], depth + 1)
		return out
	if v is Entry:
		return [to_game(v.key, depth + 1), to_game(v.value, depth + 1)]
	var out := []
	for x in all(v):
		out.append(to_game(x, depth + 1))
		if _failed or not reserve(1):
			return null
	return _rows_of(out, v.dims) if v is V.Arr else out


## Pole C# [,] uložené za sebou jako vnořená pole.
func _rows_of(items: Array, dims: Array) -> Array:
	if dims.size() < 2:
		return items
	var out := []
	var step := items.size() / maxi(dims[0], 1)
	for i: int in dims[0]:
		out.append(_rows_of(items.slice(i * step, (i + 1) * step), dims.slice(1)))
	return out

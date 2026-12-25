extends "res://scripts/systems/lang/typed_types.gd"
## Knihovna jazyka: čte popisy tříd z typed_library_csharp.gd a typed_library_java.gd a přidává k nim funkce, které je provádějí.
## Řádek bez odsazení začíná třídu ("class List<T> : IList<T> = list"), odsazené řádky jsou členy oddělené středníkem:
##   Add(T): bool               metoda, provádí ji list_add
##   .Of<T>(T...): List<T> = x  statická metoda s typovým parametrem a proměnným počtem argumentů, provádí ji x
##   !Run()                     abstraktní metoda rozhraní
##   Count: int                 vlastnost nebo pole; "rw" jde i zapsat, ".Max: int = 5" je konstanta
##   new(int)                   konstruktor
##   this[int]: T rw            indexer
## Zástupce Javy: +T je ? extends T, -T je ? super T, * je ?.

const TEXTS := {true: preload("res://scripts/systems/lang/typed_library_java.gd"), false: preload("res://scripts/systems/lang/typed_library_csharp.gd")}
const FUNCTIONS := [preload("res://scripts/systems/lang/typed_lib_text.gd"), preload("res://scripts/systems/lang/typed_lib_strings.gd"),
	preload("res://scripts/systems/lang/typed_lib_numbers.gd"), preload("res://scripts/systems/lang/typed_lib_bigs.gd"), preload("res://scripts/systems/lang/typed_lib_bits.gd"), preload("res://scripts/systems/lang/typed_lib_math.gd"),
	preload("res://scripts/systems/lang/typed_lib_lists.gd"), preload("res://scripts/systems/lang/typed_lib_queues.gd"),
	preload("res://scripts/systems/lang/typed_lib_arrays.gd"),
	preload("res://scripts/systems/lang/typed_lib_maps.gd"), preload("res://scripts/systems/lang/typed_lib_sets.gd"),
	preload("res://scripts/systems/lang/typed_lib_sequences.gd"),
	preload("res://scripts/systems/lang/typed_lib_streams.gd"), preload("res://scripts/systems/lang/typed_lib_functions.gd"),
	preload("res://scripts/systems/lang/typed_lib_console.gd"), preload("res://scripts/systems/lang/typed_lib_objects.gd"),
	preload("res://scripts/systems/lang/typed_lib_extras.gd"), preload("res://scripts/systems/lang/typed_lib_net.gd"), preload("res://scripts/systems/lang/typed_lib_game.gd")]
const Num = preload("res://scripts/systems/lang/js_number.gd")
const KINDS := ["class", "interface", "struct", "delegate", "enum", "exception", "static"]

const Shared = preload("res://scripts/systems/lang/typed_shared.gd")

var infos := {}                 ## jméno -> Info
var aliases := {}
var _texts := {}                ## jméno -> [druh, hlavička, členy]
var _s := ""                    ## právě čtený popis
var _p := 0
var _scope := {}                ## typové proměnné, které popis smí použít


## Knihovna jazyka se čte jednou a sdílejí ji všechny programy.
static func of(is_java: bool) -> RefCounted:
	if Shared.functions.is_empty():
		for script: GDScript in FUNCTIONS:
			for m in script.get_script_method_list():
				Shared.functions[m.name] = Callable(script, m.name)
	if not Shared.libraries.has(is_java):
		var made_library = load("res://scripts/systems/lang/typed_library.gd").new()
		Shared.libraries[is_java] = made_library
		made_library.java = is_java
		made_library._index(TEXTS[is_java].TEXT)
		made_library.aliases = TEXTS[is_java].ALIASES
		made_library.setup(is_java)
	return Shared.libraries[is_java]


## Třídy a typy na sebe navzájem ukazují, samy by se neuvolnily.
func _notification(what: int) -> void:
	if what != NOTIFICATION_PREDELETE:
		return
	for info: Info in infos.values():
		for x in info.fields.values() + info.ctors + ([info.single] if info.single is Method else []) + ([info.get_meta("plain")] if info.has_meta("plain") else []):
			x.wipe()
		for list in info.methods.values():
			for m: Method in list:
				m.wipe()
		info.wipe()
	for t: Type in made.values() + own.values() + prims.values():
		t.wipe()


func _index(text: String) -> void:
	var body: PackedStringArray = []
	var head: PackedStringArray = []
	for line in text.split("\n"):
		if line.strip_edges() == "" or line.begins_with("#"):
			continue
		if line[0] == "\t":
			body.append(line.strip_edges())
			continue
		if not head.is_empty():
			_texts[head[1]][2] = "; ".join(body)
		body.clear()
		head = line.split(" ", false, 1)
		var name := head[1]
		for stop in ["<", " "]:
			name = name.get_slice(stop, 0)
		var rest := head[1].substr(name.length())
		if not java and rest.begins_with("<"):       # C# rozlišuje třídy i podle počtu typových parametrů
			name += "`%d" % (rest.get_slice(">", 0).count(",") + 1)
		head[1] = name
		_texts[name] = [head[0], rest, ""]
	_texts[head[1]][2] = "; ".join(body)


func known(name: String) -> bool:
	return infos.has(name) or _texts.has(name) or aliases.has(name)


## Třída podle jména a počtu typových argumentů: Func<int, bool> je Func`2.
func generic(name: String, count: int) -> Info:
	if not java:
		var full := "%s`%d" % [name, count]
		if count > 0 and known(full):
			return info(full)
		if count == 0 and not known(name):
			for i in range(1, 4):
				if known("%s`%d" % [name, i]):
					return info("%s`%d" % [name, i])
	return info(name)


func info(name: String) -> Info:
	if infos.has(name):
		return infos[name]
	if aliases.has(name):
		return info(aliases[name])
	if not _texts.has(name):
		return null
	var entry: Array = _texts[name]
	var out := Info.new()
	infos[name] = out
	out.name = name.get_slice(".", name.get_slice_count(".") - 1).get_slice("`", 0)
	out.key = name
	out.lib = true
	out.kind = entry[0]
	out.text = entry[2]
	out.full = name if java else "System." + name.get_slice("`", 0)
	var saved := [_s, _p, _scope]
	reading += 1
	_s = entry[1]
	_p = 0
	_scope = {}
	if _s.begins_with("<"):
		out.tparams = _type_parameters(name)
	if out.kind in ["static", "exception"]:
		if out.kind == "static":
			out.mods = ["static"]
		else:
			out.prefix = "exc"
			out.full = ("java.lang." if java else "System.") + name
		out.kind = "class"
	if _eat(":"):
		while true:
			var t := _type()
			if t.info.kind == "interface" and out.kind != "interface":
				out.ifaces.append(t)
			elif out.kind == "interface":
				out.ifaces.append(t)
			else:
				out.base = t
			if not _eat(","):
				break
	if _eat("="):
		out.prefix = _word()
	if out.kind == "enum":
		if _eat("@"):
			out.full = _word() + "." + out.name
		_enum_constants(out)
	elif _eat("@"):
		out.full = _s.substr(_p).strip_edges() + "." + out.name
	if out.base == null and name != "Object" and out.kind != "interface":
		out.base = make(info("Delegate")) if out.kind == "delegate" else object_t
	if "." in name:
		out.outer = info(name.get_slice(".", 0))
	_s = saved[0]
	_p = saved[1]
	_scope = saved[2]
	out.self_type = make(out, out.tparams)
	reading -= 1
	return out


func _enum_constants(out: Info) -> void:
	var next := 0
	for part in _s.substr(_p).split(","):
		var name := part.get_slice("=", 0).strip_edges()
		if "=" in part:
			next = part.get_slice("=", 1).to_int()
		out.constants.append(name)
		out.values[name] = next
		next += 1
		var f := Field.new()
		f.name = name
		f.owner = out
		f.is_static = true
		f.read_only = true
		f.type = make(out)
		out.fields[name] = f


## Doplní členy třídy. Dělá se až při prvním použití, aby start jazyka nečetl celou knihovnu.
func members(which: Info) -> Info:
	if which.needed or not which.lib:
		return which
	which.needed = true
	reading += 1
	var saved := [_s, _p, _scope]
	var shown: Dictionary = {}
	for t: Type in which.tparams:
		shown[t.name] = t
	if which.prefix == "exc":
		_exception_constructors(which)
	for part in which.text.split(";", false):
		_s = part
		_p = 0
		_scope = shown.duplicate()
		_member(which)
	which.text = ""
	_s = saved[0]
	_p = saved[1]
	_scope = saved[2]
	reading -= 1
	return which


func _exception_constructors(which: Info) -> void:
	var root := make(info("Throwable" if java else "Exception"))
	for types in [[], [string_t], [string_t, root]] + ([[root]] if java else []):
		var m := Method.new()
		m.ctor = true
		m.name = which.name
		m.owner = which
		m.ret = void_t
		m.least = types.size()
		for t in types:
			var p := Param.new()
			p.type = t
			m.params.append(p)
		m.fn = Shared.functions.exc_new
		which.ctors.append(m)


func _member(which: Info) -> void:
	var is_static := _eat(".")
	var is_abstract := _eat("!")
	var is_protected := _eat("#")
	var name := _word()
	if name == "operator":                  # operator +(…) i operator implicit(…)
		var end := _s.find("(", _p)
		name = "op_" + _s.substr(_p, end - _p).strip_edges()
		_p = end
	var m := Method.new()
	m.owner = which
	m.name = name
	m.is_static = is_static or "static" in which.mods
	m.is_abstract = is_abstract
	if is_protected:
		m.access = "protected"
	if _peek() == "<":
		m.tparams = _type_parameters(name + fresh())
	if name == "this" or _peek() != "(":
		_field(which, m)
		return
	_p += 1
	m.params = _parameters(")")
	m.least = m.params.reduce(func(n, p): return n + int(not p.optional and not p.variadic), 0)
	m.ret = _type() if _eat(":") else void_t
	var made_by := _word() if _eat("=") else ""
	if _peek() == "t":
		_word()
		m.throws = [_type()]
	if java:
		m.unwrap = range(m.params.size()).filter(func(i): return m.params[i].type.key in ["String", "CharSequence"])
	m.fn = _function(made_by, which, name)
	if name == "new":
		m.ctor = true
		m.name = which.name
		m.ret = void_t
		which.ctors.append(m)
	else:
		if not which.methods.has(name):
			which.methods[name] = []
		which.methods[name].append(m)
	if m.params.size() > 0 and m.params[0].ast.has("this"):
		m.extension = true
	if made_by == "api":
		m.api = name if which.name == "Functions" else which.name + "." + _lower(name)
		if which.name == "Functions":
			m.api = _lower(name)
	elif not m.fn.is_valid() and not is_abstract:
		push_error("Knihovna nemá funkci pro %s.%s." % [which.name, name])


func function(name: String) -> Callable:
	if not Shared.functions.has(name):
		push_error("Knihovna nemá funkci %s." % name)
	return Shared.functions.get(name, Callable())


## Funkce, která člen provádí: zapsaná za rovnítkem, jinak podle předpony třídy.
func _function(made_by: String, which: Info, name: String) -> Callable:
	if made_by != "":
		return Shared.functions.get(made_by, Callable())
	for prefix in which.prefix.split("|"):
		if Shared.functions.has(prefix + "_" + name):
			return Shared.functions[prefix + "_" + name]
		if Shared.functions.has(prefix + "_" + _lower(name)):
			return Shared.functions[prefix + "_" + _lower(name)]
	return Callable()


func _field(which: Info, m: Method) -> void:
	var f := Field.new()
	f.owner = which
	f.name = m.name
	f.is_static = m.is_static
	if m.name == "this":
		_eat("[")
		f.parameters = _parameters("]")
	_eat(":")
	f.type = _type()
	f.property = true
	var writable := _s.substr(_p).strip_edges().begins_with("rw")
	f.read_only = not writable
	if writable:
		_word()
	which.fields[f.name] = f
	var made_by := ""
	if _eat("="):
		var text := _s.substr(_p).strip_edges()
		if text[0] in "-0123456789'\"":
			f.is_const = true
			f.property = false
			f.value = _constant(text, f.type)
			return
		made_by = _word()
	f.getter = Method.new()
	f.getter.name = f.name
	f.getter.owner = which
	f.getter.is_static = f.is_static
	f.getter.is_abstract = which.kind == "interface"
	f.getter.ret = f.type
	f.getter.params = f.parameters
	f.getter.field = f
	var shown := "item" if f.name == "this" else f.name
	f.getter.fn = _function(made_by, which, shown)
	if not f.getter.fn.is_valid():
		push_error("Knihovna nemá funkci pro %s.%s." % [which.name, f.name])
	if writable:
		f.setter = Method.new()
		f.setter.name = f.name
		f.setter.owner = which
		f.setter.is_static = f.is_static
		f.setter.is_abstract = which.kind == "interface"
		f.setter.ret = void_t
		f.setter.fn = _function("set_" + made_by if made_by != "" else "", which, "set_" + _lower(shown))
		if not f.setter.fn.is_valid():
			push_error("Knihovna nemá funkci pro zápis %s.%s." % [which.name, f.name])
		f.setter.field = f


static func _constant(text: String, t: Type) -> Variant:
	if t.name == "String":
		return text.trim_prefix("\"").trim_suffix("\"")
	if t.name == "char":
		return Vector2i(text.to_int(), 1)
	if t.name == "float":
		return Vector3(text.to_float(), 0, 0)
	if t.name == "double":
		return -Num.parse(text.substr(1)) if text[0] == "-" else Num.parse(text)
	return text.to_int()


static func _lower(name: String) -> String:
	return name[0].to_lower() + name.substr(1)


# ---------------------------------------------------------------- čtení popisu

func _peek() -> String:
	while _p < _s.length() and _s[_p] == " ":
		_p += 1
	return _s[_p] if _p < _s.length() else ""


func _eat(s: String) -> bool:
	if _peek() == s:
		_p += 1
		return true
	return false


func _word() -> String:
	_peek()
	var start := _p
	while _p < _s.length() and (_s[_p] in "_.|`" or _s.unicode_at(_p) > 47 and _s.unicode_at(_p) < 58 or _s[_p].to_lower() != _s[_p].to_upper()):
		if _s[_p] == "." and _s.substr(_p, 3) == "...":
			break
		_p += 1
	return _s.substr(start, _p - start)


func _type_parameters(owner: String) -> Array:
	var out := []
	_eat("<")
	while true:
		var variance := "+" if _eat("+") else ("-" if _eat("-") else "")
		var t := variable(_word(), owner)
		t.variance = variance
		_scope[t.name] = t
		made[t.id] = t
		out.append(t)
		if _eat(":"):
			t.bounds = [_type()]
		if not _eat(","):
			break
	_eat(">")
	return out


func _parameters(stop: String) -> Array:
	var out := []
	while _peek() != stop and _peek() != "":
		var p := Param.new()
		if _s.substr(_p, 5) == "this ":
			_p += 5
			p.ast = {"this": true}
		if _s.substr(_p, 4) in ["out ", "ref "]:
			p.mode = _s.substr(_p, 3)
			_p += 4
		p.type = _type()
		if _s.substr(_p, 3) == "...":
			_p += 3
			p.variadic = true
			p.type = array(p.type)
		if _peek() not in [",", stop, "="]:
			p.name = _word()
		if _eat("="):
			p.optional = true
			_word()
		out.append(p)
		_eat(",")
	_eat(stop)
	return out


func _type() -> Type:
	if _eat("*"):
		return any_t
	if _eat("+"):
		return wild("+", _type())
	if _peek() == "-":
		_p += 1
		return wild("-", _type())
	var t: Type
	if _eat("("):
		var items := []
		var names := []
		while not _eat(")"):
			items.append(_type())
			names.append(_word() if _peek() not in [",", ")"] else "")
			_eat(",")
		t = tuple(items, names)
	else:
		var name := _word()
		if _scope.has(name):
			t = _scope[name]
		elif prims.has(name):
			t = prims[name]
		elif name == "void":
			return void_t
		else:
			var args := []
			if _peek() == "<":
				_p += 1
				while not _eat(">"):
					args.append(_type())
					_eat(",")
			var which := info(name) if args.is_empty() else generic(name, args.size())
			if which == null:
				push_error("Knihovna nezná typ %s v popisu %s" % [name, _s])
				return object_t
			t = make(which, args)
	while true:
		if _s.substr(_p, 1) == "[" and _s.substr(_p, 2) == "[]":
			_p += 2
			t = array(t)
		elif _s.substr(_p, 1) == "?":
			_p += 1
			t = nullable(t)
		else:
			return t
	return t

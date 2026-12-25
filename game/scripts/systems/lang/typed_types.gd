extends "res://scripts/systems/lang/typed_model.gd"
## Vztahy mezi typy C# a Javy: dědičnost, implicitní převody, dosazení a odvození typových argumentů.

const MAX_MADE := 8000           ## víc typů složených jen z knihovny si hra mezi programy nepamatuje
const JAVA_BOXES := {"int": "Integer", "long": "Long", "double": "Double", "float": "Float", "short": "Short", "byte": "Byte",
	"char": "Character", "bool": "Boolean"}
const JAVA_WIDER := {"byte": ["short", "int", "long", "float", "double"], "short": ["int", "long", "float", "double"],
	"char": ["int", "long", "float", "double"], "int": ["long", "float", "double"], "long": ["float", "double"], "float": ["double"]}
const CSHARP_WIDER := {"sbyte": ["short", "int", "long", "float", "double", "decimal"],
	"byte": ["short", "ushort", "int", "uint", "long", "ulong", "float", "double", "decimal"],
	"short": ["int", "long", "float", "double", "decimal"],
	"ushort": ["int", "uint", "long", "ulong", "float", "double", "decimal"],
	"int": ["long", "float", "double", "decimal"], "uint": ["long", "ulong", "float", "double", "decimal"],
	"long": ["float", "double", "decimal"], "ulong": ["float", "double", "decimal"],
	"char": ["ushort", "int", "uint", "long", "ulong", "float", "double", "decimal"], "float": ["double"]}
const RANGES := {"sbyte": [-128, 127], "byte": [0, 255], "short": [-32768, 32767], "ushort": [0, 65535], "char": [0, 65535],
	"int": [-2147483648, 2147483647], "uint": [0, 4294967295], "long": [-9223372036854775807 - 1, 9223372036854775807],
	"ulong": [0, 9223372036854775807]}
const INTEGERS := ["sbyte", "byte", "short", "ushort", "int", "uint", "long", "ulong"]
const NUMBERS := ["sbyte", "byte", "short", "ushort", "int", "uint", "long", "ulong", "float", "double", "decimal", "char"]

var java := false
var reading := 0                ## čte se popis knihovny
var prims := {}
var wider := {}
var made := {}                  ## typy složené jen z knihovních tříd, platí pro všechny programy
var own := {}                   ## typy s třídami hráče, platí pro jeden překlad
var void_t: Type
var null_t: Type
var err_t: Type
var hole_t: Type
var any_t: Type                 ## zástupce ? bez meze
var object_t: Type
var string_t: Type
var int_t: Type
var long_t: Type
var double_t: Type
var float_t: Type
var bool_t: Type
var char_t: Type
var decimal_t: Type
var _count := 0


func setup(is_java: bool) -> void:
	java = is_java
	wider = JAVA_WIDER if java else CSHARP_WIDER
	for name in (["int", "long", "double", "float", "short", "byte", "char", "bool"] if java else NUMBERS + ["bool"]):
		prims[name] = _new(PRIM, name, name)
	void_t = _new(VOID, "void", "void")
	null_t = _new(NULL, "null", "null")
	err_t = _new(ERR, "?", "!")
	hole_t = _new(HOLE, "?", "?")
	any_t = _new(WILD, "?", "*")
	int_t = prims.int
	long_t = prims.long
	double_t = prims.double
	float_t = prims.float
	bool_t = prims.bool
	char_t = prims.char
	decimal_t = prims.get("decimal")
	object_t = make(info("Object"))
	string_t = make(info("String"))


## VIRTUAL: knihovní třída podle jména, nebo null.
func info(_name: String) -> Info:
	return null


## VIRTUAL: doplní členy knihovní třídy.
func members(which: Info) -> Info:
	return which


func _new(kind: int, name: String, key: String) -> Type:
	var t := Type.new()
	t.kind = kind
	t.name = name
	t.key = key
	t.id = key
	return t


# ---------------------------------------------------------------- skládání typů

func _keep(id: String, lib: bool) -> Type:
	var found: Variant = made.get(id)
	if found == null:
		found = own.get(id)
	if found != null:
		return found
	lib = lib and (reading > 0 or made.size() < MAX_MADE)
	var t := Type.new()
	t.id = id
	t.key = id
	if lib:
		made[id] = t
	else:
		own[id] = t
	return t


func _is_lib(t: Type) -> bool:
	return made.has(t.id) or prims.has(t.id) or t.kind in [NULL, ERR, HOLE, VOID] or t == any_t


func make(which: Info, args: Array = []) -> Type:
	var id := which.key
	var lib := which.lib
	if not args.is_empty():
		id += "<"
		for a: Type in args:
			id += a.id + ","
			lib = lib and _is_lib(a)
		id += ">"
	var t := _keep(id, lib)
	if t.info == null:
		t.kind = CLASS
		t.name = which.name
		t.info = which
		_fill(t, args, which.key + "<", ">")
	return t


func _fill(t: Type, args: Array, start: String, end: String) -> void:
	t.args = args
	if args.is_empty():
		return
	t.key = start
	for a: Type in args:
		t.key += a.key + ","
		t.open = t.open or a.open
	t.key += end


func array(element: Type, rank := 1) -> Type:
	var t := _keep("%s[%d]" % [element.id, rank], _is_lib(element))
	if t.args.is_empty():
		t.kind = ARRAY
		t.rank = rank
		_fill(t, [element], "", "[%d]" % rank)
	return t


func nullable(value: Type) -> Type:
	if value.kind == NULLABLE or is_ref(value) or value.kind == ERR or value.kind == VAR and not "struct" in value.rules:
		return value
	var t := _keep(value.id + "?", _is_lib(value))
	if t.args.is_empty():
		t.kind = NULLABLE
		_fill(t, [value], "", "?")
	return t


func wild(variance: String, bound: Type) -> Type:
	var t := _keep(variance + bound.id, _is_lib(bound))
	if t.args.is_empty():
		t.kind = WILD
		t.variance = variance
		_fill(t, [bound], variance, "")
	return t


func tuple(items: Array, names: Array = []) -> Type:
	var id := "("
	var named := names.any(func(n): return n != "")
	for i in items.size():
		id += items[i].id + (" " + names[i] if named else "") + ","
	var t := _keep(id + ")", items.all(_is_lib))
	if t.args.is_empty():
		t.kind = TUPLE
		t.names = names if named else []
		_fill(t, items, "(", ")")
	return t


func variable(name: String, owner: String) -> Type:
	var t := _new(VAR, name, name + "@" + owner)
	t.open = true
	return t


func fresh() -> String:
	_count += 1
	return str(_count)


# ---------------------------------------------------------------- vlastnosti typu

func is_number(t: Type) -> bool:
	return t.kind == PRIM and t.name != "bool"


func is_integer(t: Type) -> bool:
	return t.kind == PRIM and t.name in INTEGERS


func is_value_info(which: Info) -> bool:
	return not java and which.kind in ["struct", "record struct", "enum"]


## Odkazový typ: může být null.
func is_ref(t: Type) -> bool:
	match t.kind:
		CLASS:
			return java or not is_value_info(t.info)
		ARRAY, NULL, ERR:
			return true
		VAR:
			return java or "class" in t.rules or t.bounds.any(func(b): return b.info != null and b.info.kind == "class")
	return false


## Struktura, kterou je při přiřazení potřeba zkopírovat.
func is_struct(t: Type) -> bool:
	return t.kind == TUPLE or (t.kind == CLASS and not java and t.info.kind in ["struct", "record struct"] and not t.info.lib)


func boxed(t: Type) -> Type:
	return make(info(JAVA_BOXES[t.name])) if java and t.kind == PRIM else t


## Číslo, znak nebo bool uvnitř obalu Javy; jinak null.
func unboxed(t: Type) -> Type:
	if t.kind == PRIM:
		return t
	if java and t.kind == CLASS and t.info.lib:
		var name: Variant = JAVA_BOXES.find_key(t.info.name)
		return prims[name] if name != null else null
	if java and t.kind == VAR:
		for b in t.bounds:
			var inner := unboxed(b)
			if inner != null:
				return inner
	return null


## Info s členy typu: u čísel C# knihovní struktura, u pole Array.
func info_of(t: Type) -> Info:
	match t.kind:
		CLASS:
			return t.info
		PRIM:
			return info(t.name if not java else JAVA_BOXES[t.name])
		ARRAY:
			return info("Array`1") if not java else object_t.info
		TUPLE:
			return info("ValueTuple")
		NULLABLE:
			return info("Nullable")
	return null


func show(t: Type) -> String:
	if t == null:
		return "?"
	match t.kind:
		PRIM:
			return "boolean" if java and t.name == "bool" else t.name
		ARRAY:
			return show(t.args[0]) + "[" + ",".repeat(t.rank - 1) + "]"
		NULLABLE:
			return show(t.args[0]) + "?"
		TUPLE:
			var parts := []
			for i in t.args.size():
				parts.append(show(t.args[i]) + (" " + t.names[i] if i < t.names.size() and t.names[i] != "" else ""))
			return "(" + ", ".join(parts) + ")"
		WILD:
			if t.args.is_empty():
				return "?"
			return ("? extends " if t.variance == "+" else "? super ") + show(t.args[0])
		CLASS:
			var name := t.info.name
			if name == "" and t.info.base != null:
				return show(t.info.ifaces[0] if not t.info.ifaces.is_empty() else t.info.base)      # anonymní třída
			if not java and t.info.lib and name in ["String", "Object"]:
				name = name.to_lower()
			if t.info.outer != null and t.info.outer.lib:
				name = t.info.outer.name + "." + name
			var own := t.args.slice(t.info.borrowed)
			return name if own.is_empty() else name + "<" + ", ".join(own.map(show)) + ">"
	return t.name


# ---------------------------------------------------------------- dosazení

func mapping(t: Type) -> Dictionary:
	var out := {}
	if t.info != null:
		for i in mini(t.args.size(), t.info.tparams.size()):
			out[t.info.tparams[i].key] = t.args[i]
	return out


func subst(t: Type, map: Dictionary) -> Type:
	if t == null or not t.open or map.is_empty():
		return t
	match t.kind:
		VAR:
			return map.get(t.key, t)
		ARRAY:
			var inner := subst(t.args[0], map)
			return array(boxed(upper(inner)) if inner.kind == WILD else inner, t.rank)
		NULLABLE:
			return nullable(subst(t.args[0], map))
		WILD:
			var bound := subst(t.args[0], map)
			if bound.kind == WILD:
				if bound == any_t:
					return bound
				return bound if bound.variance == t.variance else any_t
			return bound if bound.kind == HOLE else wild(t.variance, bound)
		TUPLE:
			return tuple(t.args.map(func(a): return subst(a, map)), t.names)
		CLASS:
			return make(t.info, t.args.map(func(a): return subst(a, map)))
	return t


## Horní mez zástupce (co z kolekce vypadne) a dolní mez (co do ní smí).
func upper(t: Type) -> Type:
	if t.kind == WILD:
		return t.args[0] if t.variance == "+" else object_t
	return t


func lower(t: Type) -> Type:
	if t.kind == WILD:
		return t.args[0] if t.variance == "-" else null_t
	return t


func erase(t: Type) -> Type:
	if t.kind == VAR:
		return erase(t.bounds[0]) if not t.bounds.is_empty() else object_t
	if t.kind == ARRAY:
		return array(erase(t.args[0]), t.rank)
	if t.kind == CLASS and not t.args.is_empty():
		return make(t.info)
	return t


# ---------------------------------------------------------------- dědičnost

func parents(t: Type) -> Array:
	if t.kind == VAR:
		return t.bounds
	var which := info_of(t)
	if which == null:
		return []
	var out := []
	var map := mapping(t)
	if t.kind == ARRAY and not which.tparams.is_empty():
		map = {which.tparams[0].key: t.args[0]}
	if which.base != null:
		out.append(subst(which.base, map))
	for i in which.ifaces:
		out.append(subst(i, map))
	if not java and t.kind == CLASS and which.kind == "enum" and not which.lib:
		out.append(make(info("Enum")))
	return out


## Typ t viděný jako třída nebo rozhraní target, nebo null.
func as_super(t: Type, target: Info) -> Type:
	if t.info == target and t.kind == CLASS:
		return t
	if target == object_t.info:
		return object_t
	if t.supers.has(target):
		return t.supers[target]
	var found: Type = null
	for p: Type in parents(t):
		found = as_super(p, target)
		if found != null:
			if t.args.is_empty() and t.info != null and not t.info.tparams.is_empty() and not found.args.is_empty():
				found = make(found.info)         # surový typ Javy
			break
	if not made.has(t.id) or (target.lib if found == null else _is_lib(found)):
		t.supers[target] = found                 # knihovní typ přežije program, typ hráče si pamatovat nesmí
	return found


## a je b nebo jeho potomek (bez převodu hodnoty).
func sub(a: Type, b: Type) -> bool:
	if a.key == b.key or a.kind == ERR or b.kind == ERR or b.kind == HOLE or a.kind == HOLE:
		return true
	if a.kind == VOID or b.kind == VOID:
		return false
	if a.kind == NULL:
		return is_ref(b) or b.kind == NULLABLE
	if a.kind == PRIM or b.kind == PRIM:
		return false
	if b.kind == VAR:
		return a.kind == VAR and a.bounds.any(func(x): return sub(x, b))
	if b.kind == WILD:
		return sub(a, lower(b))
	if a.kind == WILD:
		return sub(upper(a), b)
	if b.kind == CLASS and b.info == object_t.info:
		return java or is_ref(a)
	if a.kind == ARRAY and b.kind == ARRAY:
		return a.rank == b.rank and is_ref(a.args[0]) and is_ref(b.args[0]) and sub(a.args[0], b.args[0])
	if b.kind != CLASS or (not java and not is_ref(a) and a.kind != VAR):
		return false
	var s := as_super(a, b.info)
	return s != null and same_args(s, b)


func same_args(s: Type, b: Type) -> bool:
	if s.args.is_empty() or b.args.is_empty():
		return java or s.args.size() == b.args.size()
	for i in b.args.size():
		var want: Type = b.args[i]
		var have: Type = s.args[i]
		if want.key == have.key or want.kind in [HOLE, ERR] or have.kind in [HOLE, ERR]:
			continue
		if java:
			if want.kind != WILD:
				if _same_type(have, want):
					continue
				return false
			if want == any_t:
				continue
			if want.variance == "+":
				if not sub(upper(have), want.args[0]):
					return false
			elif have.kind == WILD and have.variance != "-" or not sub(want.args[0], lower(have)):
				return false
			continue
		var variance: String = b.info.tparams[i].variance
		if variance == "" or not is_ref(have) or not is_ref(want):
			if have.kind == TUPLE and want.kind == TUPLE and have.key == want.key:
				continue
			return false
		if not (sub(have, want) if variance == "+" else sub(want, have)):
			return false
	return true


# ---------------------------------------------------------------- implicitní převody

## Stejný typ v <>, neznámá místa se hodí k čemukoli. Jeden průchod, jinak by hluboko vnořené typy trvaly věčnost.
func _same_type(a: Type, b: Type) -> bool:
	if a.key == b.key or a.kind in [HOLE, ERR] or b.kind in [HOLE, ERR]:
		return true
	if a.kind != b.kind or a.kind not in [CLASS, WILD] or a.info != b.info or a.variance != b.variance:
		return false
	if a.args.is_empty() or b.args.is_empty():
		return a.kind == CLASS
	for i in a.args.size():
		if not _same_type(a.args[i], b.args[i]):
			return false
	return true


func conversion(a: Type, b: Type) -> int:
	if a == b or a.key == b.key or a.kind in [ERR, HOLE] or b.kind in [ERR, HOLE]:
		return SAME
	if a.kind == VOID or b.kind == VOID:
		return NO
	if a.kind == PRIM and b.kind == PRIM:
		return NUM if b.name in wider.get(a.name, []) else NO
	if java:
		if a.kind == PRIM:
			return BOX if sub(boxed(a), b) else NO
		if b.kind == PRIM:
			var inner := unboxed(a)
			return UNBOX if inner != null and conversion(inner, b) != NO else NO
		return SUB if sub(a, b) else NO
	if a.kind == NULL:
		return SUB if is_ref(b) or b.kind == NULLABLE else NO
	if b.kind == NULLABLE:
		var inner: Type = b.args[0]
		if a.kind == NULLABLE:
			return LIFT if conversion(a.args[0], inner) in [SAME, NUM] else NO
		return WRAP if conversion(a, inner) in [SAME, NUM, PAIRS] else NO
	if a.kind == TUPLE and b.kind == TUPLE:
		if a.args.size() != b.args.size():
			return NO
		for i in a.args.size():
			if conversion(a.args[i], b.args[i]) == NO:
				return NO
		return PAIRS
	if is_ref(a) or a.kind == VAR:
		if sub(a, b):
			return SUB
		return BOX if a.kind == VAR and b.key == object_t.key else NO
	if b.key == object_t.key:
		return BOX
	if b.kind == CLASS and is_ref(b):
		var s := as_super(a.args[0] if a.kind == NULLABLE else a, b.info)
		return BOX if s != null and same_args(s, b) else NO
	return NO


## Vejde se celočíselná konstanta do typu?
func fits(value: Variant, t: Type) -> bool:
	if t == null or not RANGES.has(t.name) or t.kind != PRIM:
		return false
	var n: int = value.x if value is Vector2i else value
	return n >= RANGES[t.name][0] and n <= RANGES[t.name][1]


## Jde a přetypovat na b? (Předpokládá, že implicitní převod už nevyšel.)
func castable(a: Type, b: Type) -> bool:
	if a.kind == VOID or b.kind == VOID:
		return false
	if not java:
		if a.kind == NULLABLE or b.kind == NULLABLE:
			var x: Type = a.args[0] if a.kind == NULLABLE else a
			var y: Type = b.args[0] if b.kind == NULLABLE else b
			return conversion(x, y) != NO or castable(x, y)
		var from_enum: bool = a.kind == CLASS and a.info.kind == "enum"
		var to_enum: bool = b.kind == CLASS and b.info.kind == "enum"
		if from_enum or to_enum:
			if (is_number(a) or from_enum) and (is_number(b) or to_enum):
				return true
	if is_number(a) and is_number(b):
		return true
	if java:
		if a.kind == PRIM:
			return conversion(a, b) != NO
		if b.kind == PRIM:
			var inner := unboxed(a)
			return inner.key == b.key if inner != null else sub(boxed(b), a)
	elif not is_ref(b) and b.kind != VAR:
		return sub(b, a) or conversion(b, a) != NO
	if a.kind == PRIM or b.kind == PRIM or a.kind == TUPLE or b.kind == TUPLE:
		return false
	if a.kind == VAR or b.kind == VAR or sub(b, a) or sub(a, b):
		return true
	if a.kind == ARRAY and b.kind == ARRAY:
		return castable(a.args[0], b.args[0])
	if a.kind != CLASS or b.kind != CLASS:
		return sub(b, a)
	var up := as_super(b, a.info)
	if up != null:
		return _args_may_match(up, a) if java else a.info.kind == "interface" or a.open or b.open
	var down := as_super(a, b.info)
	if down != null:
		return _args_may_match(down, b) if java else b.info.kind == "interface" and not _is_closed(a.info) or a.open or b.open
	if a.info.kind == "interface":
		return b.info.kind == "interface" or not _is_closed(b.info)
	if b.info.kind == "interface":
		return not _is_closed(a.info)
	return false


func _args_may_match(a: Type, b: Type) -> bool:
	for i in mini(a.args.size(), b.args.size()):
		var x: Type = a.args[i]
		var y: Type = b.args[i]
		if x.kind == CLASS and y.kind == CLASS and x.key != y.key and x.args.is_empty() and y.args.is_empty():
			return false
	return true


func _is_closed(which: Info) -> bool:
	return "final" in which.mods or "sealed" in which.mods and not java or which.kind in ["record", "enum", "struct", "record struct"] \
		and (java or which.kind != "record")


# ---------------------------------------------------------------- společný typ

## Typ, na který se převedou všechny. null = žádný není.
func common(types: Array) -> Type:
	var out: Type = null
	for t: Type in types:
		if t.kind == ERR:
			return t
		if out == null or out.kind == NULL:
			out = t
			continue
		if t.kind == NULL or out.key == t.key:
			continue
		if conversion(t, out) != NO:
			continue
		if conversion(out, t) != NO:
			out = t
		elif java:
			out = lub(boxed(out), boxed(t))
		else:
			return null
	if out != null and out.kind == NULL:
		return null if not java else out
	return out


func lub(a: Type, b: Type) -> Type:
	if sub(a, b):
		return b
	if sub(b, a):
		return a
	var base := a
	var weak: Type = null           # záznamy se společným rozhraním jsou spíš to rozhraní než Record
	while base != null and base.kind == CLASS and base.info.kind != "interface" and base.key != object_t.key:
		var other := as_super(b, base.info)
		if other != null and base.info.lib and base.info.name in ["Record", "Enum"]:
			weak = base
		elif other != null:
			return base if other.key == base.key else make(base.info, base.args.map(func(_x): return any_t))
		base = subst(base.info.base, mapping(base)) if base.info.base != null else null
	var queue := [a]
	while not queue.is_empty():
		var t: Type = queue.pop_front()
		if t.kind == CLASS and t.info.kind == "interface" and not t.info.name in ["Comparable", "Serializable", "Constable"]:
			var other := as_super(b, t.info)
			if other != null:
				return t if other.key == t.key else make(t.info, t.args.map(func(_x): return any_t))
		queue.append_array(parents(t))
	return weak if weak != null else object_t


# ---------------------------------------------------------------- odvození typových argumentů

## bounds: klíč proměnné -> {eq, lo, up}. p smí obsahovat hledané proměnné, a je skutečný typ.
## way: 0 stejný typ, 1 a se převádí na p, -1 p se převádí na a.
func infer(p: Type, a: Type, way: int, bounds: Dictionary) -> void:
	if a == null or a.kind in [ERR, HOLE, VOID] or not p.open:
		return
	if java and a.kind == CLASS and a.info.name == "" and a.info.base != null:
		a = a.info.ifaces[0] if not a.info.ifaces.is_empty() else a.info.base       # anonymní třída se ven ukáže jako svůj předek
	if p.kind == VAR and bounds.has(p.key):
		if has_hole(a):
			bounds[p.key].get_or_add("open", a)
			return
		if a.kind == WILD and java and way == 0:
			bounds[p.key].eq.append(a)           # zástupce ? se chová jako jeden neznámý typ
			return
		if a.kind == WILD:
			if a == any_t:
				bounds[p.key].up.append(object_t)
			else:
				bounds[p.key]["up" if a.variance == "+" else "lo"].append(a.args[0])
			return
		if a.kind == NULL:
			return
		bounds[p.key][["up", "eq", "lo"][way + 1]].append(boxed(a) if java else a)
		return
	match p.kind:
		ARRAY:
			if a.kind == ARRAY and a.rank == p.rank:
				if java and a.args[0].kind == PRIM:
					return
				infer(p.args[0], a.args[0], way if is_ref(a.args[0]) else 0, bounds)
		NULLABLE:
			infer(p.args[0], a.args[0] if a.kind == NULLABLE else a, 0, bounds)
		TUPLE:
			if a.kind == TUPLE and a.args.size() == p.args.size():
				for i in p.args.size():
					infer(p.args[i], a.args[i], way, bounds)
		WILD:
			if a.kind == WILD:
				if a != any_t:
					infer(p.args[0], a.args[0], way, bounds)
			else:
				infer(p.args[0], a, 0 if way == 0 else (1 if p.variance == "+" else -1), bounds)
		CLASS:
			var from := boxed(a) if java else a
			var p_side := p
			if way >= 0:
				if from.kind == NULL:
					return
				from = as_super(from, p.info)
			else:
				if from.kind != CLASS:
					return
				p_side = as_super(p, from.info)
			if from == null or p_side == null or from.args.size() != p_side.args.size():
				return
			for i in from.args.size():
				_infer_argument(p_side.args[i], from.args[i], way, bounds, from.info.tparams[i].variance if not java else "")


func _infer_argument(p: Type, a: Type, way: int, bounds: Dictionary, variance: String) -> void:
	if java:
		if p.kind == WILD and way == 1:
			if p == any_t:
				return
			if p.variance == "+":
				infer(p.args[0], upper(a), 1, bounds)
			elif a.kind != WILD or a.variance == "-":
				infer(p.args[0], lower(a), -1, bounds)
		elif a.kind == WILD and way == -1:
			if a != any_t:
				infer(p, a.args[0], -1 if a.variance == "+" else 1, bounds)
		else:
			infer(p, a, 0, bounds)
		return
	infer(p, a, way if variance == "+" and is_ref(a) else (-way if variance == "-" and is_ref(a) else 0), bounds)


## Výsledek odvození jedné proměnné, nebo null, když nejde určit.
func solve(v: Type, bounds: Dictionary) -> Type:
	var b: Dictionary = bounds[v.key]
	if not b.eq.is_empty():
		return b.eq[0]
	if not b.lo.is_empty():
		var best := common(b.lo)
		if best == null:
			return b.lo[0]
		if best.kind != NULL:
			return best
	if not b.up.is_empty():
		var best: Type = b.up[0]
		for t in b.up:
			if sub(t, best):
				best = t
		return best
	return null


func has_hole(t: Type) -> bool:
	return t.kind == HOLE or t.args.any(has_hole)


## Splňuje dosazený typ omezení proměnné?
func allowed(v: Type, t: Type, map: Dictionary) -> bool:
	if t.kind in [ERR, HOLE]:
		return true
	for b in v.bounds:
		var bound := subst(b, map)
		if java:
			if not sub(upper(t), bound):
				return false
		elif conversion(t, bound) in [NO, NUM, WRAP, LIFT]:
			return false
	if "struct" in v.rules and (is_ref(t) or t.kind == NULLABLE):
		return false
	return not ("class" in v.rules and not is_ref(t))

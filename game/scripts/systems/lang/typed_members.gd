extends "res://scripts/systems/lang/typed_calls.gd"
## Jména a členy: co znamená jméno na daném místě, co je za tečkou, kdo to smí použít a kam jde zapsat.

## Časté záměny jmen z druhého jazyka nebo z jiné třídy: [jméno, správně]
const JAVA_MEMBERS := {"Length": "length()", "Count": "size()", "size": "size()", "length": "length()", "ToString": "toString()", "Equals": "equals(…)",
	"Contains": "contains(…)", "Add": "add(…)", "WriteLine": "println(…)", "Write": "print(…)", "push_back": "add(…)", "append": "add(…)", "Substring": "substring(…)",
	"ToUpper": "toUpperCase()", "ToLower": "toLowerCase()", "toUpper": "toUpperCase()", "toLower": "toLowerCase()", "count": "size()", "put": "put(…)", "Sqrt": "sqrt(…)",
	"printLine": "println(…)", "printline": "println(…)", "ToArray": "toArray()", "ContainsKey": "containsKey(…)", "Message": "getMessage()", "isEmpty": "isEmpty()"}
const CSHARP_MEMBERS := {"length": "Length", "size": "Count", "count": "Count", "Length": "Count", "Count": "Length", "Size": "Count", "toString": "ToString()", "equals": "Equals(…)",
	"add": "Add(…)", "get": "[index]", "charAt": "[index]", "println": "WriteLine(…)", "Println": "WriteLine(…)", "print": "Write(…)", "Print": "Write(…)", "put": "[klíč] = hodnota",
	"substring": "Substring(…)", "toUpperCase": "ToUpper()", "toLowerCase": "ToLower()", "contains": "Contains(…)", "push_back": "Add(…)", "append": "Append(…)", "Writeline": "WriteLine(…)",
	"writeline": "WriteLine(…)", "containsKey": "ContainsKey(…)", "getMessage": "Message", "remove": "Remove(…)", "Push": "Add(…)", "sort": "Sort()", "readline": "ReadLine()"}

var _creating := false          ## právě se vyplňuje nový objekt { X = 1 }: smí se nastavit i init
var _its: Array = []            ## uzly hodnoty před ?. pro místo za ním


# ---------------------------------------------------------------- hledání jména

## Co znamená jméno: ["local", proměnná, Context], ["field", Field, Info, hops], ["methods", [Method], Info, hops], nebo [].
func find_name(name: String, call := false) -> Array:
	var c := ctx
	var info := ctx.info
	var hops := 0
	while true:
		if not (java and call):
			var found := find_local(name, c)
			if not found.is_empty():
				return ["local", found[0], found[1]]
		while info != null:
			if not (java and call):
				var f := find_field(info.self_type, name)
				if f != null:
					return ["field", f, info, hops]
			if call or not java:
				var methods := methods_of(info.self_type, name)
				if not methods.is_empty():
					return ["methods", methods, info, hops]
			if info.home != null:
				break
			info = info.outer
			hops += 1
		if info == null:
			break
		c = info.home
		info = c.info
		hops += 1
	return []


func find_field(t: Type, name: String) -> Field:
	if t.kind == VAR:
		for b: Type in t.bounds:
			var f := find_field(b, name)
			if f != null:
				return f
		return null
	var info := L.info_of(t)
	while info != null:
		L.members(info)
		if info.fields.has(name):
			return info.fields[name]
		for i: Type in public_faces(info):
			var f := find_field(i, name)
			if f != null:
				return f
		info = info.base.info if info.base != null else null
	return null


## Je na tomto místě k dispozici objekt o hops tříd dál?
func has_object(hops: int) -> bool:
	return not ctx.is_static and not _static_between(ctx.info, hops)


## t je typ výrazu před tečkou. Soukromý člen se v Javě nedědí, přes potomka k němu nevede cesta.
func can_access(access: String, owner: Info, t: Type) -> bool:
	if access in ["public", "", "internal"] or owner == null:
		return true
	var info := ctx.info
	if java:
		return access == "protected" or _outermost(info) == _outermost(owner) and (access != "private" or t == null or t.kind != CLASS or t.info == owner)
	while info != null:
		if info == owner or access == "protected" and L.as_super(info.self_type, owner) != null:
			return true
		info = info.outer if info.outer != null else (info.home.info if info.home != null else null)
	return false


func _outermost(info: Info) -> Info:
	while info != null and (info.outer != null or info.home != null):
		info = info.outer if info.outer != null else info.home.info
	return info


# ---------------------------------------------------------------- jméno ve výrazu

func name_node(a: Dictionary, reading := true) -> Expr:
	var name: String = a.s
	var found := find_name(name)
	if found.is_empty():
		return _outside_name(a, name)
	match found[0]:
		"local":
			return _local_node(found[1], a, reading)
		"field":
			var f: Field = found[1]
			var target: Expr = null
			if not f.is_static:
				if not has_object(found[3]):
					_needs_object(name, a, found[2])
					return bad()
				if ctx.early and found[3] == 0 and not f.ast.has("primary"):
					_too_early(name, a)
					return bad()
				target = made(outer_this(found[3]), a, found[2].self_type)
			if reading:
				_check_field_read(f, a, found[3])
			if java and not _may_use(f.access, f.owner, a, f.name, false, found[2].self_type):
				return bad()
			return field_node(f, target, found[2].self_type, a)
	var g := _own_group(found, a)
	return g


func _local_node(v: Variant, a: Dictionary, reading: bool) -> Expr:
	if v is Part:
		var item := TupleItem.new()
		item.a = made(reach(v.v, ctx), a, v.v.type)
		item.i = v.i
		return made(item, a, v.v.type.args[v.i] if v.i < v.v.type.args.size() else L.err_t, [item.a])
	if v.function != null:
		var g := Group.new()
		g.methods = [v.function]
		g.t = L.hole_t
		return g
	if v.home != ctx:
		if java:
			captures.append([v, a])
		elif (v.by_ref or v.fixed == "in") and ctx.kind == "lambda":
			err(a, "Parametr %s s ref, in nebo out nejde použít v lambdě." % v.name, "The ref, in or out parameter %s cannot be used in a lambda." % v.name, "Ulož ho nejdřív do obyčejné proměnné.", "Store it in an ordinary variable first.")
			return bad()
	if reading:
		check_read(v, a)
	if v.constant and v.value != null and reading:
		return const_node(v.value, v.type, a)
	var n := reach(v, ctx)
	made(n, a, v.type)
	n.name = v.name
	return n


func _own_group(found: Array, _a: Dictionary) -> Group:
	var g := Group.new()
	g.methods = found[1]
	g.from = found[2].self_type
	g.hops = found[3]
	g.instance = has_object(g.hops) and not (ctx.early and g.hops == 0)
	if g.instance:
		g.target = made(outer_this(g.hops), _a, g.from)
	g.t = L.hole_t
	return g


## Jméno, které nepatří žádné proměnné ani členu: typ, nebo chyba.
func _outside_name(a: Dictionary, name: String) -> Expr:
	for info: Info in imported:
		var f := find_field(info.self_type, name)
		if f != null and f.is_static:
			return field_node(f, null, info.self_type, a)
	var args: Array = a.get("targs", []).map(func(x): return type_of(x))
	var info := find_type(name, args.size())
	if info != null:
		check_space(info, a)
		var n := TypeName.new()
		n.of = L.make(info, whole_arguments(info, args))
		n.t = L.hole_t
		return n
	unknown_name(a, name)
	return bad()


func unknown_name(a: Dictionary, name: String, call := false) -> void:
	if silent > 0:
		trouble = true
		return
	if absent(a, name):
		return
	var twins := {"System": "Console.WriteLine(…)", "Scanner": "Console.ReadLine()", "Integer": "int.Parse(…)", "String": "string", "True": "true", "False": "false", "None": "null", "nullptr": "null", "NULL": "null", "nil": "null",
		"println": "Console.WriteLine(…)", "printf": "Console.WriteLine(…)", "self": "this", "ArrayList": "List<…>"} if not java else {"Console": "System.out.println(…)", "True": "true", "False": "false", "None": "null", "NULL": "null", "nullptr": "null",
		"string": "String", "self": "this", "cout": "System.out.println(…)", "println": "System.out.println(…)", "printf": "System.out.printf(…)", "Int": "Integer", "base": "super", "Convert": "Integer.parseInt(…)"}
	var close := ""
	if twins.has(name):
		close = twins[name]
	else:
		close = nearest(name, known_names(call))
	if close != "":
		err(a, "Neznámé jméno %s." % name, "Unknown name %s." % name, "Nemyslíš %s?" % close, "Did you mean %s?" % close, "name")
	elif call:
		err(a, "Neznámá metoda %s." % name, "Unknown method %s." % name, "Zkontroluj jméno, nebo metodu %s napiš." % name, "Check the name or write the method %s." % name, "name")
	else:
		err(a, "Neznámé jméno %s." % name, "Unknown name %s." % name, "Založ proměnnou před prvním použitím a zkontroluj velikost písmen.", "Declare the variable before using it and check the letter case.", "name")


func known_names(call: bool) -> Array:
	var out := []
	var c := ctx
	var info := ctx.info
	while c != null:
		for scope: Dictionary in c.scopes:
			out.append_array(scope.keys().filter(func(k): return scope[k] is Local or scope[k] is Part))
		if c.kind != "method":
			c = c.parent
			continue
		while info != null:
			out.append_array(member_names(info.self_type))
			if info.home != null:
				break
			info = info.outer
		c = info.home if info != null else null
		info = c.info if c != null else null
	if call:
		out.append_array(L.members(L.info("Functions")).methods.keys())
	else:
		out.append_array(type_names())
	return out


func member_names(t: Type) -> Array:
	var out := []
	if t.kind == VAR:
		for b: Type in t.bounds:
			out.append_array(member_names(b))
		return out
	var queue := [L.info_of(t)]
	while not queue.is_empty():
		var info: Info = queue.pop_front()
		if info == null:
			continue
		L.members(info)
		out.append_array(info.fields.keys())
		out.append_array(info.methods.keys())
		if info.base != null:
			queue.append(info.base.info)
		for i: Type in info.ifaces:
			queue.append(i.info)
	return out.filter(func(name): return not name.begins_with("op_") and not name.begins_with("$"))


func _needs_object(name: String, a: Dictionary, info: Info) -> void:
	err(a, "%s patří objektu, ze statické metody na něj nedosáhneš." % name, "%s belongs to an object and cannot be used from a static method." % name,
		"Označ %s jako static, nebo ho použij přes objekt třídy %s." % [name, info.name] if info.name != "" else "Smaž static u metody.",
		"Mark %s as static or use it through an object of %s." % [name, info.name] if info.name != "" else "Remove static from the method.")


func _too_early(name: String, a: Dictionary) -> void:
	err(a, "%s tu ještě nejde použít, objekt teprve vzniká." % name, "%s cannot be used yet, the object is still being created." % name, "Nastav hodnotu v konstruktoru.", "Set the value in the constructor.")


func _check_field_read(f: Field, a: Dictionary, hops: int) -> void:
	if not java or hops != 0:
		return
	if u != null and u.has(f):
		err(a, "Pole %s ještě nemá hodnotu." % f.name, "The field %s has no value yet." % f.name, "Nejdřív ho nastav.", "Assign it first.")
		mark_set(f)
	elif ctx.field != null and f.is_static == ctx.field.is_static and f.owner == ctx.field.owner and f.slot >= ctx.field.slot and not f.is_const:
		err(a, "Pole %s je založené až níž." % f.name, "The field %s is declared later." % f.name, "Přesuň ho nad tenhle řádek.", "Move it above this line.")


# ---------------------------------------------------------------- pole a vlastnosti

## Uzel pole nebo vlastnosti. target = null u statických členů.
func field_node(f: Field, target: Expr, from: Type, at: Dictionary) -> Expr:
	var t := L.subst(f.type, member_map(f.owner, from)) if f.type.open else f.type
	if t.kind == WILD:
		t = L.upper(t)
	if f.owner.kind == "enum" and f.is_static and f.name in f.owner.constants:
		var e := EnumAt.new()
		e.info = f.owner
		e.which = f.name
		return made(e, at, t)
	if f.is_const or java and f.read_only and f.given:
		var v: Variant = constant_value(f)
		if v != null:
			return const_node(v, f.type, at)
	var n: Place
	var home: Expr = static_home(f.owner, from, at) if f.is_static else null
	if f.owner.lib and f.getter != null:
		n = LibProperty.new()
		n.direct = _is_base(target)
		n.a = target if not f.is_static else null
		n.getter = f.getter
		n.setter = f.setter
	elif f.property or f.auto and _is_dispatched(f) and not _is_base(target):
		n = PropertyAt.new()
		n.a = target if not f.is_static else home
		n.getter = f.getter
		n.setter = f.setter
		n.direct = _is_base(target)
	elif f.is_static:
		n = StaticAt.new()
		n.info = f.owner
		n.slot = f.slot
		n.kind = home
	elif target is This:
		n = OwnField.new()
		n.slot = f.slot
	else:
		n = FieldAt.new()
		n.a = target
		n.slot = f.slot
	n.field = f
	n.name = f.name
	return made(n, at, t, [target, home])


func _is_base(target: Expr) -> bool:
	return target != null and target.has_meta("super")


func _is_dispatched(f: Field) -> bool:
	return f.owner.kind == "interface" or "virtual" in f.mods or "override" in f.mods or "abstract" in f.mods


## Hodnota konstanty jazyka, nebo null, když pole konstanta není.
func constant_value(f: Field) -> Variant:
	if f.owner.lib or f.value != null or f.busy:
		return f.value
	var init: Dictionary = f.ast.get("init", {})
	if init.is_empty() or not init.k in ["lit", "text", "char", "bool", "bin", "un", "name", "member", "tern", "cast"] or f.type.kind != PRIM and f.type.key != "String" and not is_enum(f.type):
		return null
	f.busy = true
	var saved := ctx
	ctx = null
	var c := open_context("method", f.owner, true, f.type)
	c.field = f if java else null
	var work := func() -> Variant:
		var n := coerce(expr(init, f.type), f.type, init)
		return n.cv
	var out: Array = attempt(work)
	ctx = saved
	f.busy = false
	if not out[1]:
		f.value = out[0]
	return f.value


# ---------------------------------------------------------------- co je za tečkou

## Tečkované jméno z kódu ("System.Console"), nebo prázdný text.
func _path(a: Dictionary) -> String:
	if a.k == "name" and not a.has("targs"):
		return a.s
	if a.k == "member":
		var start := _path(a.a)
		return start + "." + a.s if start != "" else ""
	return ""


var subscribing := false       ## vlevo od += nebo -=: k události smí i cizí třída


func member_node(a: Dictionary, reading := true, call := false) -> Expr:
	var path := _path(a.a)
	if path.get_slice(".", 0) in (["java", "javax"] if java else ["System", "CodeMageGame"]) or homes.has(path):
		var whole := find_type(path + "." + a.s, a.get("targs", []).size()) if not call else null
		if whole != null:
			var named := TypeName.new()
			named.of = L.make(whole, a.get("targs", []).map(func(x): return type_of(x)))
			named.t = L.hole_t
			return named
		if not java and path in ["System", "System.Collections", "System.Collections.Generic", "System.Text", "System.IO", "System.Threading"]:
			if a.s == "out":
				err(a.a, "V C# se vypisuje jinak.", "C# prints differently.", "Napiš Console.WriteLine(…).", "Write Console.WriteLine(…).", "name")
			else:
				err(a, "Neznámé jméno %s." % a.s, "Unknown name %s." % a.s, "Zkontroluj jméno za System.", "Check the name after System.", "name")
			return bad()
	var o := operand(a.a)
	if o.t != null and o.t.kind == ERR:
		return bad()
	if o is Group:
		var name: String = o.methods[0].name
		err(a.a, "Metodě %s chybí závorky." % name, "The method %s is missing its brackets." % name, "Napiš %s()." % name, "Write %s()." % name)
		return bad()
	if o is TypeName:
		return static_member(o.of, a, call)
	if not java and a.a.k == "name":
		var twin := _type_of_same_name(o.t, a, call)
		if twin != null:
			return static_member(twin, a, call)
	return member_of(o, a, reading, call)


## Color.Red, když se tak jmenuje vlastnost i její typ.
func _type_of_same_name(t: Type, a: Dictionary, call: bool) -> Type:
	var info := L.info_of(t)
	if info == null or info.name != a.a.s:
		return null
	var f := find_field(t, a.s) if not call else null
	if f != null and f.is_static or call and methods_of(t, a.s).any(func(m): return m.is_static):
		return t
	return null


## Za jménem je závorka a vlastnost se volat nedá: seznam.Count(x => …) je metoda LINQ.
func _is_shadowed(f: Field, t: Type, name: String) -> bool:
	return not java and f.type != null and not (f.type.kind == CLASS and f.type.info.kind == "delegate") and f.type.kind != ERR and (not methods_of(t, name).is_empty() or not extensions(name, t).is_empty())


func member_of(o: Expr, a: Dictionary, reading: bool, call: bool) -> Expr:
	var name: String = a.s
	var t := L.upper(o.t)
	match t.kind:
		VOID:
			err(a, "Předchozí volání nic nevrací, za ním tečka být nemůže.", "The call before the dot returns nothing.", "Zavolej metody zvlášť.", "Call the methods separately.")
			return bad()
		NULL:
			err(a, "Na null nejde nic zavolat.", "Nothing can be called on null.")
			return bad()
		PRIM:
			if java:
				err(a, "Typ %s nemá metody ani pole." % show(t), "The type %s has no methods or fields." % show(t), "Použij třídu %s, například %s." % [L.JAVA_BOXES[t.name], _box_example(t, name)], "Use the class %s, for example %s." % [L.JAVA_BOXES[t.name], _box_example(t, name)])
				return bad()
		ARRAY:
			if java and call and name == "clone":
				return _array_clone(o, t)
			if name == ("length" if java else "Length"):
				if call:
					err(a, "Délka pole je bez závorek.", "The array length has no brackets.", "Napiš %s." % name, "Write %s." % name)
					return bad()
				var n := ArrayLength.new()
				n.a = o
				return made(n, a, L.int_t, [o])
		TUPLE:
			var at := t.names.find(name)
			if at < 0 and name.begins_with("Item"):
				at = name.substr(4).to_int() - 1
			if at >= 0 and at < t.args.size():
				var n := TupleItem.new()
				n.a = o
				n.i = at
				return made(n, a, t.args[at], [o])
		NULLABLE:
			if name in ["HasValue", "Value"] and not call:
				return _nullable_member(o, a)
			if name == "GetValueOrDefault" and call:
				var g := Group.new()
				g.set_meta("nullable", o)
				g.t = L.hole_t
				return g
	if not (java and call):
		var f := find_field(t, name)
		if f != null and (not java or f.getter == null or not call) and not (call and _is_shadowed(f, t, name)):
			return _field_of(o, f, t, a, reading)
	if call or not java:
		var methods := methods_of(t, name)
		var more := [] if java else extensions(name, t)
		if not methods.is_empty() or not more.is_empty():
			var g := Group.new()
			g.methods = methods
			g.more = more
			g.from = t
			g.target = o
			g.direct = _is_base(o)
			g.t = L.hole_t
			return g
	unknown_member(t, name, a, call)
	return bad()


## pole.clone() v Javě vrací stejný typ pole.
func _array_clone(o: Expr, t: Type) -> Expr:
	var m := Method.new()
	m.name = "clone"
	m.owner = L.object_t.info
	m.ret = t
	m.fn = L.function("array_clone")
	var g := Group.new()
	g.methods = [m]
	g.from = t
	g.target = o
	g.instance = true
	g.t = L.hole_t
	trash.append(m)
	return g


func _field_of(o: Expr, f: Field, t: Type, a: Dictionary, reading: bool) -> Expr:
	if not _may_use(f.access, f.owner, a, f.name, false, t):
		return bad()
	if f.is_static and not java:
		err(a, "%s patří třídě, ne objektu." % f.name, "%s belongs to the class, not to an object." % f.name, "Napiš %s.%s." % [f.owner.name, f.name], "Write %s.%s." % [f.owner.name, f.name])
		return bad()
	if f.event and not can_access("private", f.owner, t) and reading and not subscribing:
		err(a, "Událost %s jde zvenku jen přidat nebo odebrat." % f.name, "The event %s can only be subscribed to from outside." % f.name, "Použij += nebo -=.", "Use += or -=.")
		return bad()
	if o is This and java and reading:
		_check_field_read(f, a, 0)
	return field_node(f, o, t, a)


func _may_use(access: String, owner: Info, a: Dictionary, name: String, method: bool, t: Type = null) -> bool:
	if can_access(access, owner, t):
		return true
	var kind := ["chráněná", "protected"] if access == "protected" else ["soukromá", "private"]
	if method:
		err(a, "Metoda %s je %s, zvenku třídy %s ji nezavoláš." % [name, kind[0], owner.name], "The method %s is %s in %s." % [name, kind[1], owner.name], "Označ ji jako public, nebo zavolej jinou metodu.", "Mark it public or call another method.", "access")
	else:
		err(a, "%s.%s je %s hodnota." % [owner.name, name, kind[0]], "%s.%s is %s." % [owner.name, name, kind[1]],
			"Přečti ji metodou, například get%s()." % name.capitalize().replace(" ", "") if java else "Udělej z ní veřejnou vlastnost, nebo ji přečti metodou.",
			"Read it with a method, for example get%s()." % name.capitalize().replace(" ", "") if java else "Make it a public property or read it with a method.", "access")
	return false


func _box_example(t: Type, name: String) -> String:
	var box: String = L.JAVA_BOXES[t.name]
	if name == "toString":
		return "%s.toString(x)" % box
	return "x == y" if name == "equals" else "%s.compare(x, y)" % box


func _nullable_member(o: Expr, a: Dictionary) -> Expr:
	if a.s == "HasValue":
		var n := Identical.new()
		n.no = true
		return pair(n, o, const_node(null, L.null_t, a), a, L.bool_t)
	var n := Unbox.new()
	n.a = o
	return made(n, a, o.t.args[0], [o])


## Člen třídy: konstanta, statické pole, metoda nebo vnořený typ.
func static_member(t: Type, a: Dictionary, call: bool) -> Expr:
	var name: String = a.s
	if t.kind == ERR:
		return bad()
	if t.info != null and not call:
		var inner := _nested(t.info, name) if not (t.info.kind == "enum" and name in t.info.constants) else null
		if inner != null and (find_field(t, name) == null):
			if not t.info.lib and not _may_use(inner.get_meta("access", "public"), t.info, a, name, false):
				return bad()
			var n := TypeName.new()
			n.of = L.make(inner, whole_arguments(inner, a.get("targs", []).map(func(x): return type_of(x)), t))
			n.t = L.hole_t
			return n
	if not (java and call):
		var f := find_field(t, name)
		if f != null:
			if not _may_use(f.access, f.owner, a, name, false):
				return bad()
			if not f.is_static:
				err(a, "%s patří objektu, ne třídě %s." % [name, show(t)], "%s belongs to an object, not to the class %s." % [name, show(t)], "Vytvoř objekt a napiš objekt.%s." % name, "Create an object and write object.%s." % name)
				return bad()
			return field_node(f, null, t, a)
	if call or not java:
		var methods := methods_of(t, name)
		if java and t.info != null and t.info.kind == "interface" and t.info.lib:
			methods = methods.filter(func(m): return m.owner == t.info or not m.is_static)
		if not methods.is_empty():
			var g := Group.new()
			g.methods = methods
			g.from = t
			g.static_only = true
			g.t = L.hole_t
			return g
	unknown_member(t, name, a, call, true)
	return bad()


## Rozšiřující metody C#: knihovní (LINQ) i hráčovy.
## Hodí se objekt před tečkou do prvního parametru rozšiřující metody?
func _receiver_fits(m: Method, t: Type) -> bool:
	var p: Type = m.params[0].type
	if L.conversion(t, L.object_t) == NO:
		return false
	if p.kind == VAR:
		return m.tparams.all(func(v): return v.key != p.key or L.allowed(v, t, {}) or v.bounds.any(func(b): return b.open))
	if p.kind == ARRAY:
		return t.kind == ARRAY
	if p.info != null and not p.args.is_empty():
		return L.as_super(t, p.info) != null if t.kind != NULLABLE else false
	return L.conversion(t, p) != NO


func extensions(name: String, t: Type) -> Array:
	var out := []
	for info: Info in infos:
		if info.is_static():
			out.append_array(info.methods.get(name, []).filter(func(m): return m.extension))
	for lib in ["Enumerable", "CollectionExtensions"]:
		if L.known(lib):
			out.append_array(L.members(L.info(lib)).methods.get(name, []).filter(func(m): return m.extension))
	return out.filter(func(m): return _receiver_fits(m, t))


func unknown_member(t: Type, name: String, at: Dictionary, call: bool, is_static := false) -> void:
	if silent > 0:
		trouble = true
		return
	var names := member_names(t)
	if not java and L.known("Enumerable") and L.as_super(t, L.info("IEnumerable`1")) != null:
		names.append_array(L.members(L.info("Enumerable")).methods.keys())
	if t.kind == ARRAY:
		names.append("length" if java else "Length")
	var close := nearest(name, names)
	var twin: String = (JAVA_MEMBERS if java else CSHARP_MEMBERS).get(name, "")
	if twin != "" and (twin.get_slice("(", 0) in names or twin.begins_with("[")):
		close = twin
	elif java and name in ["length", "size", "Length", "Count"]:
		close = "size()" if "size" in names else ("length()" if "length" in names and t.kind != ARRAY else ("length" if t.kind == ARRAY else close))
	elif not java and name in ["length", "size", "Count", "Length", "count"]:
		close = "Count" if "Count" in names and t.kind != ARRAY and t.key != "String" else ("Length" if "Length" in names else close)
	var what := "Typ" if not is_static else "Třída"
	var cs := "%s %s nemá %s %s." % [what, show(t), "metodu" if call else "nic, co se jmenuje", name]
	var en := "%s has no %s called %s." % [show(t), "method" if call else "member", name]
	if close != "" and close.trim_suffix("()") != name:
		err(at, cs, en, "Nemyslíš %s?" % close, "Did you mean %s?" % close, "name")
	elif close != "":
		err(at, cs, en, "Napiš %s." % close, "Write %s." % close, "name")
	elif t.key == L.object_t.key:
		err(at, cs, en, "Hodnota typu Object musí být nejdřív přetypovaná.", "Cast the value of type Object first.", "name")
	else:
		err(at, cs, en, "Zkontroluj jméno a velikost písmen.", "Check the name and the letter case.", "name")


# ---------------------------------------------------------------- zápis a čtení

func check_read(v: Local, at: Dictionary) -> void:
	v.read = true
	if is_set(v):
		return
	mark_set(v)
	if v.pattern:
		err(at, "Proměnná %s tu nemusí mít hodnotu, vzor nemusel sedět." % v.name, "The variable %s may have no value here because the pattern may not match." % v.name, "Použij ji jen tam, kde podmínka platí.", "Use it only where the condition is true.", "unassigned")
	elif v.by_ref:
		err(at, "Parametr %s s out ještě nemá hodnotu." % v.name, "The out parameter %s has no value yet." % v.name, "Nejdřív do něj něco ulož.", "Assign it first.", "unassigned")
	else:
		var sure: bool = u != null
		err(at, "Proměnná %s ještě nemá hodnotu." % v.name, "The variable %s has no value yet." % v.name,
			"Dej jí hodnotu hned při založení, například %s %s = %s;" % [show(v.type), v.name, _example(v.type)] if sure else "",
			"Give it a value when you declare it, for example %s %s = %s;" % [show(v.type), v.name, _example(v.type)] if sure else "", "unassigned")


func _example(t: Type) -> String:
	if t.kind == PRIM:
		return "false" if t.name == "bool" else ("'a'" if t.name == "char" else "0")
	return "\"\"" if t.key == "String" else "null"


func check_local_write(v: Local, at: Dictionary) -> void:
	var first: bool = u == null or u.get(v, false) == true
	if v.function != null:
		err(at, "Do metody %s nejde nic uložit." % v.name, "Nothing can be assigned to the method %s." % v.name)
		return
	if v.fixed != "" and not (v.fixed == "final" and first):
		_fixed_local(v, at)
		return
	if java and v.home != ctx:
		err(at, "Lambda ani místní třída nesmí měnit proměnnou %s." % v.name, "A lambda or a local class cannot change the variable %s." % v.name, "Použij pole třídy, nebo pole o jednom prvku.", "Use a field or an array with one element.")
		return
	if not first:
		v.writes += 1


func _fixed_local(v: Local, at: Dictionary) -> void:
	match v.fixed:
		"foreach":
			err(at, "Proměnnou cyklu foreach nejde měnit.", "The foreach variable cannot be changed.", "Hodnotu ulož do nové proměnné.", "Store the value in a new variable.")
		"using", "try":
			err(at, "Proměnnou %s s otevřeným zdrojem nejde měnit." % v.name, "The resource variable %s cannot be changed." % v.name)
		"in":
			err(at, "Parametr %s s in nejde měnit." % v.name, "The in parameter %s cannot be changed." % v.name)
		"const":
			err(at, "Konstanta %s se nedá změnit." % v.name, "The constant %s cannot be changed." % v.name, "Smaž const, pokud se má hodnota měnit.", "Remove const if the value should change.")
		"catch":
			err(at, "Proměnnou %s tu nejde měnit." % v.name, "The variable %s cannot be changed here." % v.name)
		_:
			err(at, "Proměnná %s je final a hodnotu už má." % v.name, "The variable %s is final and already has a value." % v.name, "Smaž final, pokud se má hodnota měnit.", "Remove final if the value should change.")


## Smí se do pole, vlastnosti nebo prvku zapsat?
func check_write(n: Expr, at: Dictionary) -> void:
	if not java and (n is FieldAt or n is PropertyAt or n is TupleItem) and n.a != null and L.is_struct(n.a.t) and not _is_variable(n.a):
		err(at, "Tohle změní jen kopii struktury.", "This would change only a copy of the struct.", "Ulož ji do proměnné, změň a vlož zpátky.", "Store it in a variable, change it and put it back.")
		return
	if not n is Place:
		return
	var f: Field = n.field
	if f == null:
		return
	var inside: bool = ctx.ctor and ctx.info == f.owner and ctx.kind == "method" and (f.is_static or n is OwnField or n.a is This)
	if f.is_const:
		err(at, "Konstanta %s se nedá změnit." % f.name, "The constant %s cannot be changed." % f.name, "Použij obyčejné pole, pokud se má hodnota měnit.", "Use an ordinary field if the value should change.")
	elif f.name == "this" and f.setter == null:
		if f.owner.name == "String":
			err(at, "Znaky textu měnit nejde.", "The characters of a string cannot be changed.", "Slož nový text, nebo použij StringBuilder.", "Build a new string or use StringBuilder.")
		else:
			err(at, "Prvky typu %s měnit nejde." % f.owner.name, "The elements of %s cannot be changed." % f.owner.name, "Použij List<T> nebo pole.", "Use List<T> or an array.")
	elif f.getter != null or f.setter != null or f.auto:
		_check_property_write(f, at, inside)
	elif f.read_only:
		_check_final_write(f, at, inside)


func _check_property_write(f: Field, at: Dictionary, inside: bool) -> void:
	if f.setter == null:
		if not (f.auto and inside):
			err(at, "Vlastnost %s jde jen číst." % f.name, "The property %s is read-only." % f.name, "Přidej jí set;" if not f.owner.lib else "Změň ji metodou.", "Add set; to it." if not f.owner.lib else "Change it with a method.")
	elif f.init_only and not inside and not _creating and f.owner.kind == "record" and f.ast.get("k", "") != "prop":
		err(at, "Záznam se po vytvoření nemění, takže %s nastavit nejde." % f.name, "A record cannot be changed after it is created, so %s cannot be set." % f.name, "Vytvoř změněnou kopii: objekt with { %s = … }." % f.name, "Create a changed copy: object with { %s = … }." % f.name)
	elif f.init_only and not inside and not _creating:
		err(at, "Vlastnost %s jde nastavit jen při vytvoření objektu." % f.name, "The property %s can only be set when the object is created." % f.name, "Nastav ji ve složených závorkách za new, nebo změň init na set.", "Set it in the braces after new or change init to set.")
	elif not can_access(f.setter.access, f.owner, null):
		err(at, "Vlastnost %s jde zvenku jen číst." % f.name, "The property %s can only be read from outside." % f.name, "Změň ji metodou třídy %s." % f.owner.name, "Change it with a method of %s." % f.owner.name, "access")


func _check_final_write(f: Field, at: Dictionary, inside: bool) -> void:
	var word := "final" if java else "readonly"
	if inside and java:
		if f.given or u != null and u.get(f, false) != true:
			err(at, "Pole %s je final a hodnotu už má." % f.name, "The field %s is final and already has a value." % f.name, "Nastav ho jen jednou.", "Assign it only once.")
		mark_set(f)
	elif not inside and java and f.owner.kind == "record":
		err(at, "Záznam se po vytvoření nemění, takže %s nastavit nejde." % f.name, "A record cannot be changed after it is created, so %s cannot be set." % f.name, "Vytvoř nový: new %s(…). Nebo místo záznamu napiš třídu." % f.owner.name, "Create a new one: new %s(…). Or write a class instead of a record." % f.owner.name)
	elif not inside:
		err(at, "Pole %s je %s, mění se jen v konstruktoru." % [f.name, word], "The field %s is %s and can only be set in a constructor." % [f.name, word], "Smaž %s, pokud se má hodnota měnit." % word, "Remove %s if the value should change." % word)


func _is_variable(n: Expr) -> bool:
	if n is LibProperty or n is PropertyAt:
		return false
	return n is Place or n is This or n is Outer


# ---------------------------------------------------------------- výjimky Javy

## Volání nebo throw může hodit t: musí ji zachytit catch, nebo ji uvede metoda.
func raises(t: Type, at: Dictionary) -> void:
	if not java or t.kind != CLASS:
		return
	for i in range(ctx.handlers.size() - 1, -1, -1):
		for entry: Array in ctx.handlers[i]:             # [typ, zachytí se někdy, co zachytí]
			if L.sub(t, entry[0]):
				entry[1] = true
				entry[2].append(t)
				return
			if L.sub(entry[0], t):
				entry[1] = true
				entry[2].append(entry[0])
	if not is_checked(t) or ctx.throws.any(func(x): return L.sub(t, x)):
		return
	err(at, "Výjimku %s je potřeba zachytit." % show(t), "The exception %s must be handled." % show(t),
		"Obal řádek do try a catch, nebo k metodě připiš throws %s." % show(t) if ctx.kind != "lambda" else "Zachyť ji uvnitř lambdy přes try a catch.",
		"Wrap the line in try and catch, or add throws %s to the method." % show(t) if ctx.kind != "lambda" else "Catch it inside the lambda with try and catch.", "exception")


func is_checked(t: Type) -> bool:
	return L.as_super(t, L.info("RuntimeException")) == null and L.as_super(t, L.info("Error")) == null

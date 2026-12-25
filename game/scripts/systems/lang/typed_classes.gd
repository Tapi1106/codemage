extends "res://scripts/systems/lang/typed_flow.gd"
## Třídy hráče: jejich předci, pole, vlastnosti, metody a konstruktory. Těla metod překládá typed_bodies.gd.

const ACCESS := ["public", "private", "protected", "internal"]

var _defaults: Array = []       ## [Param, typ, Info] výchozí hodnoty parametrů, které čekají na členy všech tříd


# ---------------------------------------------------------------- založení třídy

## Založí třídu i její vnořené třídy. outer je třída, ve které je napsaná, home metoda, když je místní.
func declare_type(d: Dictionary, outer: Info, home: Context) -> Info:
	var info := Info.new()
	infos.append(info)
	trash.append(info)
	info.name = d.name
	info.key = "%s#%s" % [d.name, L.fresh()]
	info.kind = d.kind
	info.mods = d.mods.duplicate()
	info.ast = d
	info.outer = outer
	info.home = home
	info.full = d.get("space", "") + d.name if outer == null or outer.has_meta("program") else outer.full + ("$" if java else "+") + d.name
	if java and outer != null and outer.has_meta("program"):
		info.full = "Main$" + d.name
	info.set_meta("access", _access_of(info.mods, "public" if java or outer == null or outer.kind == "interface" else "private"))
	if java and d.kind == "class":
		if home != null:
			info.inner = not home.is_static
		else:
			info.inner = outer != null and not "static" in d.mods and outer.kind != "interface"
	if java:
		info.mods.erase("static")                # vnořená třída bez vnějšího objektu, ne statická třída C#
	_check_class_modifiers(info, d)
	for p in d.get("tparams", []):
		var t := L.variable(p.name, info.key)
		t.variance = p.variance
		t.rules = p.rules
		if info.tparams.any(func(x): return x.name == p.name):
			err(p, "Typový parametr %s je tu dvakrát." % p.name, "The type parameter %s is repeated." % p.name, "Dej mu jiné jméno.", "Give it another name.")
		info.tparams.append(t)
		trash.append(t)
	if outer != null and (info.inner if java else d.kind not in ["enum", "delegate"]):
		info.borrowed = outer.tparams.size()
		info.tparams = outer.tparams + info.tparams
	info.self_type = L.make(info, info.tparams)
	_declare_nested(info, d.members)
	return info


func _declare_nested(info: Info, members: Array) -> void:
	for m in members:
		if m.k == "class":
			_statement_failed = false
			if info.nested.has(m.name):
				if _is_partial(info.nested[m.name], m):
					continue
				_twice(m, "Třída", "class")
			elif m.name == info.name:
				err(m, "Vnořená třída se nesmí jmenovat stejně jako vnější.", "A nested class cannot have the same name as the outer one.", "Zvol jiné jméno.", "Choose another name.")
			info.nested[m.name] = declare_type(m, info, null)


func _access_of(mods: Array, fallback: String) -> String:
	for a in ACCESS:
		if a in mods:
			return a
	return fallback


## Druhá část třídy partial se přidá k první.
func _is_partial(first: Info, d: Dictionary) -> bool:
	if java or not "partial" in d.mods or not "partial" in first.mods:
		return false
	first.ast.members.append_array(d.members)
	first.ast.bases.append_array(d.bases)
	for m in d.mods:
		if not m in first.mods:
			first.mods.append(m)
	_declare_nested(first, d.members)
	return true


func _twice(a: Dictionary, cs: String, en: String) -> void:
	err(a, "%s %s tu už je." % [cs, a.name], "There is already a %s named %s." % [en, a.name], "Jednu smaž, nebo ji přejmenuj.", "Remove one of them or rename it.", "name")


func _check_class_modifiers(info: Info, d: Dictionary) -> void:
	_statement_failed = false
	for m in d.mods:
		var wrong: bool = m in (["default", "native", "synchronized", "transient", "volatile"] if java else ["virtual", "override", "readonly", "const", "required", "async", "volatile"])
		wrong = wrong and not (m == "readonly" and "struct" in d.kind)
		if m == "static":
			wrong = info.outer == null if java else d.kind != "class"
		elif m == "abstract":
			wrong = d.kind in (["record", "enum"] if java else ["struct", "enum", "interface", "record struct", "delegate"])
		elif m in ["final", "sealed", "non-sealed"]:
			wrong = d.kind == "enum" or d.kind == "record" and m != "final" and java or d.kind == "interface" and (m == "final" or not java) or d.kind == "struct"
		elif not java and m in ["private", "protected"]:
			wrong = info.outer == null
		if wrong:
			err(d, "Slovo %s u %s nemá být." % [m, d.name], "The modifier %s is not allowed for %s." % [m, d.name], "Smaž ho.", "Remove it.")
			return
	if "abstract" in d.mods and ("final" in d.mods or "sealed" in d.mods and not java):
		err(d, "Abstraktní třída nemůže být zároveň %s." % ("final" if java else "sealed"), "An abstract class cannot also be %s." % ("final" if java else "sealed"), "Jedno ze slov smaž.", "Remove one of the words.")


# ---------------------------------------------------------------- předci

## Práce, při které jména hledá třída info.
func in_class(info: Info, work: Callable) -> void:
	var saved := ctx
	ctx = null
	open_context("method", info, true, null)
	work.call()
	ctx = saved


func resolve_header(info: Info) -> void:
	in_class(info, _header_types.bind(info))
	for inner: Info in info.nested.values():
		resolve_header(inner)


func _header_types(info: Info) -> void:
	var d := info.ast
	_statement_failed = false
	_bounds(d.get("tparams", []), info.tparams.slice(info.borrowed))
	if info.kind == "delegate":
		_delegate_method(info)
		return
	if info.kind == "enum" and not java:
		info.base = L.object_t
		info.flags = "Flags" in d.mods
		for x in d.bases:
			var t := type_of(x)
			if L.is_integer(t) and t.name != "char":
				info.under = t.name
			elif t.kind != ERR:
				err(x, "Výčet stojí jen na celém čísle, ne na %s." % show(t), "An enum can only be based on a whole number, not on %s." % show(t), "Napiš například : byte.", "Write for example : byte.")
		return
	for i in d.bases.size():
		_statement_failed = false
		var t := type_of(d.bases[i])
		if t.kind != ERR:
			_add_parent(info, t, d.bases[i], i == 0)
	for x in d.interfaces:
		_statement_failed = false
		var t := type_of(x)
		if t.kind == ERR:
			continue
		if t.kind != CLASS or t.info.kind != "interface":
			err(x, "%s je třída, za implements patří rozhraní." % show(t), "%s is a class, implements needs an interface." % show(t), "Napiš extends %s." % show(t), "Write extends %s." % show(t))
			continue
		_add_interface(info, t, x)
	for x in d.permits:
		info.permits.append(type_of(x))
	if info.base == null and info.kind != "interface":
		info.base = L.object_t
		if java and info.kind == "enum":
			info.base = L.make(L.info("Enum"), [info.self_type])
		elif java and info.kind == "record":
			info.base = L.make(L.info("Record"))


func _bounds(list: Array, tparams: Array) -> void:
	for i in list.size():
		tparams[i].bounds = list[i].bounds.map(func(x): return type_of(x)).filter(func(t): return t.kind != ERR)


func _add_interface(info: Info, t: Type, at: Dictionary) -> void:
	if info.ifaces.any(func(x): return x.info == t.info and (java or x.key == t.key)):
		err(at, "Rozhraní %s je tu dvakrát." % show(t), "The interface %s is repeated." % show(t), "Jedno smaž.", "Remove one of them.")
		return
	info.ifaces.append(t)


func _add_parent(info: Info, t: Type, at: Dictionary, first: bool) -> void:
	if t.kind != CLASS or t.info.kind in ["enum", "delegate"] or java and t.info.kind == "record":
		err(at, "Od typu %s dědit nejde." % show(t), "It is not possible to inherit from %s." % show(t))
		return
	if t.info.kind == "interface":
		if java and info.kind == "class":
			err(at, "%s je rozhraní, za extends patří třída." % show(t), "%s is an interface, extends needs a class." % show(t), "Napiš implements %s." % show(t), "Write implements %s." % show(t))
			return
		_add_interface(info, t, at)
		return
	if info.kind == "interface":
		err(at, "Rozhraní nemůže dědit od třídy %s." % show(t), "An interface cannot inherit from the class %s." % show(t), "Uveď jiné rozhraní.", "Use another interface.")
	elif info.kind in ["struct", "record struct"] or java and info.kind in ["enum", "record"]:
		err(at, "%s nemůže dědit od třídy." % info.name, "%s cannot inherit from a class." % info.name, "Použij rozhraní.", "Use an interface.")
	elif not first or info.base != null:
		err(at, "Třída smí mít jen jednoho předka." if info.base != null else "Předek %s musí být první, až za ním rozhraní." % show(t), "A class can have only one base class." if info.base != null else "The base class %s must come before the interfaces." % show(t))
	elif "final" in t.info.mods or "sealed" in t.info.mods and not java or t.info.is_static() or t.info.kind in ["struct", "record struct"] or t.key == "String" or java and L.unboxed(t) != null:
		var word := "final" if java else ("static" if t.info.is_static() else "sealed")
		err(at, "Třída %s je %s, dědit od ní nejde." % [show(t), word], "The class %s is %s and cannot be inherited." % [show(t), word], "Smaž u ní slovo %s, nebo zvol jiného předka." % word if not t.info.lib else "Zvol jiného předka.", "Remove %s from it or choose another base." % word if not t.info.lib else "Choose another base.")
	elif not java and (info.kind == "record") != (t.info.kind == "record") and t.key != "Object":
		err(at, "Záznam dědí jen od záznamu a třída jen od třídy.", "A record can inherit only from a record and a class only from a class.")
	elif info.is_static():
		err(at, "Statická třída předka mít nemůže.", "A static class cannot have a base class.")
	else:
		info.base = t


func _delegate_method(info: Info) -> void:
	info.base = L.make(L.info("Delegate"))
	var m := Method.new()
	trash.append(m)
	m.name = "Invoke"
	m.owner = info
	m.is_abstract = true
	m.ast = info.ast
	m.ret = type_of(info.ast.ty, true)
	m.params = parameters_of(info.ast.params)
	m.least = _least(m.params)
	info.methods["Invoke"] = [m]


## Kruh v dědičnosti: přeruší se, aby se překlad nezacyklil.
func check_cycle(info: Info) -> void:
	var queue := _parent_infos(info)
	var seen := {}
	while not queue.is_empty():
		var p: Info = queue.pop_front()
		if p == info:
			_statement_failed = false
			err(info.ast, "Třída %s dědí sama od sebe." % info.name, "The class %s inherits from itself." % info.name, "Oprav předka.", "Fix the base class.")
			info.base = L.object_t
			info.ifaces = []
			return
		if not seen.has(p):
			seen[p] = true
			queue.append_array(_parent_infos(p))
	if java and info.base != null and not info.base.info.lib:
		_check_sealed(info, info.base.info)
	for t: Type in info.ifaces if java else []:
		if not t.info.lib:
			_check_sealed(info, t.info)


func _parent_infos(info: Info) -> Array:
	var out := info.ifaces.map(func(t): return t.info)
	if info.base != null:
		out.append(info.base.info)
	return out


func _check_sealed(info: Info, parent: Info) -> void:
	if not "sealed" in parent.mods:
		return
	_statement_failed = false
	if parent.ast.permits.is_empty():
		if not parent.permits.any(func(t): return t.info == info):
			parent.permits.append(info.self_type)
	elif not parent.permits.any(func(t): return t.info == info):
		err(info.ast, "%s nepovoluje potomka %s." % [parent.name, info.name], "%s does not permit the subclass %s." % [parent.name, info.name], "Připiš ho za permits.", "Add it after permits.")
	if info.kind in ["record", "enum"] or info.name == "":
		return
	if not (info.mods.any(func(m): return m in ["final", "sealed", "non-sealed"])):
		err(info.ast, "Potomek sealed typu musí být final, sealed nebo non-sealed.", "A subclass of a sealed type must be final, sealed or non-sealed.", "Napiš final class %s." % info.name if info.kind == "class" else "Napiš sealed nebo non-sealed.", "Write final class %s." % info.name if info.kind == "class" else "Write sealed or non-sealed.")


# ---------------------------------------------------------------- členy

func declare_members(info: Info) -> void:
	if info.has_meta("members"):
		return
	info.set_meta("members", true)
	if info.base != null and not info.base.info.lib:
		declare_members(info.base.info)
		info.slots = info.base.info.slots
		info.layout = info.base.info.layout.duplicate()
	in_class(info, _members_of.bind(info))
	for inner: Info in info.nested.values():
		declare_members(inner)


## Metoda partial: oznámení bez těla patří k metodě s tělem, samotné oznámení nic nedělá.
func _join_partial(d: Dictionary) -> void:
	var loose: Array = d.members.filter(func(m): return m.k == "method" and "partial" in m.mods and not m.has("body") and not m.has("arrow"))
	for m in loose:
		if d.members.any(func(x): return x.k == "method" and x.name == m.name and "partial" in x.mods and (x.has("body") or x.has("arrow")) and x.params.size() == m.params.size()):
			d.members.erase(m)
		else:
			m.body = []


func _members_of(info: Info) -> void:
	var d := info.ast
	if d.has("params") and info.kind != "delegate":
		_statement_failed = false
		_primary(info, d)
	if d.has("constants"):
		_enum_members(info, d)
	if "partial" in d.mods:
		_join_partial(d)
	for m in d.members:
		_statement_failed = false
		match m.k:
			"field":
				_fields(info, m)
			"prop":
				_new_property(info, m)
			"method":
				_method(info, m)
			"operator":
				_operator(info, m)
			"ctor":
				_constructor(info, m)
			"init_block":
				if info.kind == "interface" or info.kind == "record" and not m.static:
					err(m, "Tady blok být nesmí.", "A block is not allowed here.")
	if java and info.kind == "record":
		_record_accessors(info)


func parameters_of(list: Array) -> Array:
	var out := []
	var seen := {}
	for i in list.size():
		var a: Dictionary = list[i]
		var p := Param.new()
		p.name = a.name
		p.ast = a
		p.type = type_of(a.ty)
		p.mode = a.get("mode", "")
		p.variadic = a.get("variadic", false)
		p.optional = a.has("default")
		if seen.has(a.name) and a.name != "_":
			err(a, "Parametr %s je tu dvakrát." % a.name, "The parameter %s is repeated." % a.name, "Dej mu jiné jméno.", "Give it another name.")
		seen[a.name] = true
		if p.variadic and i != list.size() - 1:
			err(a, "Proměnný počet hodnot musí být poslední parametr.", "A variable number of values must be the last parameter.", "Přesuň ho na konec.", "Move it to the end.")
		if p.variadic and p.type.kind not in [ARRAY, ERR]:
			err(a, "Za params patří pole.", "params needs an array.", "Napiš například params int[] %s." % a.name, "Write for example params int[] %s." % a.name)
			p.variadic = false
		if not p.optional and not p.variadic and not out.is_empty() and out[-1].optional:
			err(a, "Parametr bez výchozí hodnoty musí být před těmi s hodnotou.", "A parameter without a default value must come before those with one.", "Přesuň ho dopředu, nebo mu dej hodnotu.", "Move it to the front or give it a value.")
		if p.optional:
			if _defaults.is_empty():
				p.value = _default_value(a, p.type)
			else:
				_defaults.append([p, ctx.info])
		if p.type.info != null and p.type.info.is_static() and p.type.kind == CLASS:
			err(a.ty, "Statická třída %s nemůže být typ parametru." % show(p.type), "The static class %s cannot be the type of a parameter." % show(p.type))
		out.append(p)
	return out


## Dokud nejsou založené členy všech tříd, výchozí hodnoty počkají.
func wait_with_defaults() -> void:
	_defaults = [null]


func finish_defaults() -> void:
	var list := _defaults.slice(1)
	_defaults = []
	for entry in list:
		_statement_failed = false
		in_class(entry[1], func(): entry[0].value = _default_value(entry[0].ast, entry[0].type))


func _default_value(a: Dictionary, t: Type) -> Expr:
	var n := coerce(expr(a.default, t), t, a.default)
	if n.t.kind != ERR and n.cv == null and not (a.default.k in ["null", "default", "new"] or n is EnumAt or n is Fixed or n is DefaultOf):
		err(a.default, "Výchozí hodnota parametru musí být konstanta.", "A default parameter value must be a constant.", "Napiš číslo, text nebo null.", "Write a number, a string or null.")
	return n


func _least(params: Array) -> int:
	return params.reduce(func(n, p): return n + int(not p.optional and not p.variadic), 0)


# ---------------------------------------------------------------- pole a vlastnosti

func new_field(info: Info, name: String, t: Type, at: Dictionary, is_static: bool) -> Field:
	var f := Field.new()
	trash.append(f)
	f.name = name
	f.type = t
	f.owner = info
	f.ast = at
	f.is_static = is_static
	return f


func _add_field(info: Info, f: Field, at: Dictionary) -> void:
	if info.fields.has(f.name) or not java and info.methods.has(f.name):
		_twice(at, "Pole", "field")
	elif not java and f.name == info.name:
		err(at, "%s se nesmí jmenovat stejně jako třída." % f.name, "%s cannot have the same name as its class." % f.name, "Zvol jiné jméno.", "Choose another name.")
	info.fields[f.name] = f


func _give_slot(info: Info, f: Field) -> void:
	if f.is_static:
		f.slot = info.statics
		info.statics += 1
		info.static_layout.append([f, null, null])
	else:
		f.slot = info.slots
		info.slots += 1
		info.layout.append([f, null, null])


func _fields(info: Info, m: Dictionary) -> void:
	if m.ty.get("s", "") == "var" and find_type("var") == null:
		err(m.ty, "Pole třídy potřebuje skutečný typ, var tu nejde.", "A field needs an actual type, var is not allowed here.", "Napiš například int.", "Write for example int.")
		return
	var base := type_of(m.ty)
	var shared: bool = "static" in m.mods or "const" in m.mods or java and info.kind == "interface"
	for v in m.vars:
		var t := base
		for i in v.dims:
			t = L.array(t) if t.kind != ERR else t
		var f := new_field(info, v.name, t, v, shared)
		f.mods = m.mods
		f.event = "event" in m.mods
		f.access = _access_of(m.mods, "public" if java or info.kind == "interface" else "private")
		f.is_const = "const" in m.mods
		f.read_only = "readonly" in m.mods or "final" in m.mods or f.is_const or java and info.kind == "interface"
		f.given = v.has("init")
		_check_field(info, f, m, v)
		_add_field(info, f, v)
		if info.kind != "interface" or java or f.is_static:
			_give_slot(info, f)


func _check_field(info: Info, f: Field, m: Dictionary, v: Dictionary) -> void:
	for x in m.mods:
		if x in (["abstract", "default", "synchronized", "native"] if java else ["abstract", "virtual", "override", "sealed", "async"]) and not f.event:
			err(v, "Pole nemůže být %s." % x, "A field cannot be %s." % x, "Smaž slovo %s." % x, "Remove %s." % x)
			return
	if java and "final" in m.mods and "volatile" in m.mods or not java and "const" in m.mods and ("static" in m.mods or "readonly" in m.mods):
		err(v, "Tahle slova spolu před polem být nemůžou.", "These modifiers cannot be used together.", "Nech jen %s." % ("final" if java else "const"), "Keep only %s." % ("final" if java else "const"))
	elif info.kind == "interface" and not f.is_static and not f.event:
		err(v, "Rozhraní nemůže mít pole.", "An interface cannot have fields.", "Napiš vlastnost: %s %s { get; }" % [show(f.type), f.name], "Write a property: %s %s { get; }" % [show(f.type), f.name])
	elif info.kind == "interface" and java and not f.given:
		err(v, "Konstanta v rozhraní musí mít hodnotu.", "A constant in an interface must have a value.", "Doplň = hodnota.", "Add = value.")
	elif info.is_static() and not f.is_static:
		err(v, "Statická třída může mít jen statická pole.", "A static class can have only static fields.", "Přidej static.", "Add static.")
	elif java and info.kind == "record" and not f.is_static:
		err(v, "Záznam nesmí mít další pole.", "A record cannot have extra fields.", "Přidej hodnotu do závorky za jménem záznamu.", "Add the value to the brackets after the record name.")
	elif f.is_const and not f.given:
		err(v, "Konstanta %s musí mít hned hodnotu." % f.name, "The constant %s must have a value right away." % f.name, "Doplň = hodnota.", "Add = value.")
	elif f.is_const and not java and L.is_ref(f.type) and f.type.key != "String" and v.init.k != "null":
		err(v, "Konstanta může být jen číslo, text, znak nebo bool.", "A constant can only be a number, a string, a char or a bool.", "Napiš static readonly.", "Write static readonly.")
	elif f.type.info != null and f.type.info.is_static() and f.type.kind == CLASS:
		err(m.ty, "Statická třída %s nemůže být typ pole." % show(f.type), "The static class %s cannot be the type of a field." % show(f.type))
	elif f.event and f.type.kind != ERR and (f.type.info == null or f.type.info.kind != "delegate"):
		err(m.ty, "Událost musí mít typ delegátu.", "An event needs a delegate type.", "Napiš například event Action %s;" % f.name, "Write for example event Action %s;" % f.name)


func _new_property(info: Info, m: Dictionary) -> void:
	var is_static: bool = "static" in m.mods
	var t := type_of(m.ty)
	var f := new_field(info, m.name, t, m, is_static)
	f.mods = m.mods
	f.access = _access_of(m.mods, "public" if info.kind == "interface" or not m.explicit.is_empty() else "private")
	f.event = "event" in m.mods
	f.required = "required" in m.mods
	if f.event:
		err(m, "Vlastní add a remove u události hra neumí.", "Custom add and remove accessors of an event are not supported.", "Napiš event %s %s;" % [show(t), m.name], "Write event %s %s;" % [show(t), m.name])
		return
	if m.name == "this":
		f.parameters = parameters_of(m.params)
		var again := 1
		while info.fields.has(f.name):
			f.name = "this#%d" % again
			again += 1
	elif not m.explicit.is_empty():
		f.name = "%s.%s" % [show(type_of(m.explicit)), m.name]
	var plain: bool = m.has("get") and m.get.has("auto")
	f.auto = plain and info.kind != "interface" and not "abstract" in m.mods
	f.property = not f.auto
	_check_property(info, f, m, plain)
	for name in ["get", "set"]:
		if not m.has(name):
			continue
		var a := Method.new()
		trash.append(a)
		a.name = m.name if m.name != "this" else "this[]"
		a.owner = info
		a.is_static = is_static
		a.mods = m.mods
		a.ast = m[name]
		a.field = f
		a.access = _access_of(m[name].mods, f.access)
		a.is_abstract = m[name].has("auto") and not f.auto
		a.params = f.parameters.duplicate()
		a.ret = t if name == "get" else L.void_t
		if name == "set":
			var p := Param.new()
			p.name = "value"
			p.type = t
			a.params.append(p)
			f.init_only = m[name].has("init")
			f.setter = a
		else:
			f.getter = a
	f.given = m.has("init")
	_add_field(info, f, m)
	if f.auto:
		_give_slot(info, f)


func _check_property(info: Info, f: Field, m: Dictionary, plain: bool) -> void:
	var is_abstract: bool = "abstract" in m.mods
	if f.type.kind == VOID:
		err(m.ty, "Vlastnost nemůže být void.", "A property cannot be void.")
	elif m.has("get") and m.has("set") and m.get.has("auto") != m.set.has("auto"):
		err(m, "Vlastnost má kód jen u jedné části.", "Only one accessor of the property has a body.", "Napiš tělo pro get i set, hodnotu ulož do pole.", "Write a body for both get and set and keep the value in a field.")
	elif not m.has("get") and m.has("set") and m.set.has("auto") and info.kind != "interface" and not is_abstract:
		err(m, "Vlastnosti %s chybí get." % f.name, "The property %s has no get." % f.name, "Napiš { get; set; }.", "Write { get; set; }.")
	elif info.is_static() and not f.is_static:
		err(m, "Statická třída může mít jen statické vlastnosti.", "A static class can have only static properties.", "Přidej static.", "Add static.")
	elif m.has("init") and not f.auto:
		err(m.init, "Počáteční hodnotu smí mít jen vlastnost { get; set; }.", "Only a property with { get; set; } can have an initial value.")
	elif is_abstract and not info.is_abstract():
		err(m, "Abstraktní vlastnost patří jen do abstraktní třídy.", "An abstract property belongs only in an abstract class.", "Napiš abstract class %s." % info.name, "Write abstract class %s." % info.name)
	elif is_abstract and not plain and not (m.has("set") and m.set.has("auto")):
		err(m, "Abstraktní vlastnost nesmí mít kód.", "An abstract property cannot have a body.")
	elif info.kind != "interface" and f.access == "private" and m.mods.any(func(x): return x in ["virtual", "abstract", "override"]) and m.explicit.is_empty():
		err(m, "Vlastnost %s nemůže být soukromá." % f.name, "The property %s cannot be private." % f.name, "Přidej public.", "Add public.")
	elif m.mods.any(func(x): return x in ["readonly", "const"]) and not info.kind in ["struct", "record struct"]:
		err(m, "Vlastnost nemůže být readonly.", "A property cannot be readonly.", "Smaž set, nebo použij { get; }.", "Remove set or use { get; }.")


# ---------------------------------------------------------------- záznamy a primární konstruktory

## class Bod(int x) a record Bod(int X): parametry se uloží do polí nebo vlastností.
func _primary(info: Info, d: Dictionary) -> void:
	var params := parameters_of(d.params)
	var record := info.kind in ["record", "record struct"]
	if record:
		info.primary = params
	var m := _new_method(info, info.name, d)
	m.ctor = true
	m.ret = L.void_t
	m.params = params
	m.least = _least(params)
	m.access = "public"
	m.set_meta("primary", true)
	info.ctors.append(m)
	for p: Param in params:
		if record and not java:
			if _declares(d, p.name):
				continue
			var inherited := find_field(info.base, p.name)
			if inherited != null and L.subst(inherited.type, member_map(inherited.owner, info.base)).key == p.type.key:
				continue
		var at: Dictionary = p.ast.duplicate()
		at.primary = true
		var f := new_field(info, p.name, p.type, at, false)
		f.access = "private" if java or not record else "public"
		f.read_only = java
		if record and not java:
			f.auto = true
			f.init_only = info.kind == "record"
			f.getter = _accessor(info, f, p.type, [])
			f.setter = _accessor(info, f, L.void_t, [p])
		_add_field(info, f, p.ast)
		_give_slot(info, f)


func _declares(d: Dictionary, name: String) -> bool:
	return d.members.any(func(m): return m.k == "prop" and m.name == name or m.k == "field" and m.vars.any(func(v): return v.name == name))


func _accessor(info: Info, f: Field, ret: Type, params: Array) -> Method:
	var m := Method.new()
	trash.append(m)
	m.name = f.name
	m.owner = info
	m.field = f
	m.ret = ret
	m.params = params
	m.is_static = f.is_static
	return m


## Java: ke každé hodnotě záznamu metoda stejného jména, pokud ji hráč nenapsal.
func _record_accessors(info: Info) -> void:
	for p: Param in info.primary:
		if info.methods.get(p.name, []).any(func(m): return m.params.is_empty()):
			continue
		var m := _accessor(info, info.fields[p.name], p.type, [])
		m.mods = ["public"]
		m.access = "public"
		info.methods[p.name] = info.methods.get(p.name, []) + [m]


# ---------------------------------------------------------------- výčty

func _enum_members(info: Info, d: Dictionary) -> void:
	var next := 0
	for i in d.constants.size():
		var e: Dictionary = d.constants[i]
		_statement_failed = false
		if e.name in info.constants:
			_twice(e, "Hodnota", "value")
			continue
		info.constants.append(e.name)
		var f := new_field(info, e.name, info.self_type, e, true)
		f.read_only = true
		info.fields[e.name] = f
		if java:
			continue
		if e.has("value"):
			var n := expr(e.value, L.int_t)
			if n is EnumAt and n.info == info:
				next = info.values.get(n.which, 0)
			elif n.t.kind != ERR:
				var v: Variant = _enum_value(info, e.value)
				if v == null:
					err(e.value, "Hodnota výčtu musí být celočíselná konstanta.", "An enum value must be a whole constant.", "Napiš číslo.", "Write a number.")
				else:
					next = v
		if info.under != "ulong" and not Decimal.in_range(next, info.under):
			err(e.get("value", e), "Hodnota %d se do typu %s nevejde." % [next, info.under], "The value %d does not fit in %s." % [next, info.under], "Zvol u výčtu větší typ.", "Choose a larger type for the enum.")
		info.values[e.name] = next
		next += 1
	if not java:
		return
	for name in ["values", "valueOf"]:
		var m := _new_method(info, name, {})
		m.is_static = true
		m.ret = L.array(info.self_type) if name == "values" else info.self_type
		if name == "valueOf":
			var p := Param.new()
			p.type = L.string_t
			m.params = [p]
			m.least = 1
			m.unwrap = [0]
		m.fn = L.function("enum_of_" + name).bind(info)
		info.methods[name] = [m]


## Číslo za rovnítkem výčtu, i složené z jeho dřívějších hodnot (A | B).
func _enum_value(info: Info, e: Dictionary) -> Variant:
	match e.k:
		"name":
			if info.values.has(e.s):
				return info.values[e.s]
		"bin":
			var x: Variant = _enum_value(info, e.a)
			var y: Variant = _enum_value(info, e.b)
			if x == null or y == null:
				return null
			match e.s:
				"|":
					return x | y
				"&":
					return x & y
				"<<":
					return x << y
				"+":
					return x + y
				"-":
					return x - y
				"*":
					return x * y
	var n := expr(e, L.int_t)
	if n.cv is Vector2i:
		return n.cv.x
	return n.cv if n.cv is int else null


# ---------------------------------------------------------------- metody

func _new_method(info: Info, name: String, at: Dictionary) -> Method:
	var m := Method.new()
	trash.append(m)
	m.name = name
	m.owner = info
	m.ast = at
	m.mods = at.get("mods", [])
	return m


## Typové parametry metody vidí její parametry, výsledek i tělo.
func _method_variables(m: Method, at: Dictionary, list: Array) -> void:
	for p in list:
		var t := L.variable(p.name, "%s@%d:%d" % [at.name, at.l, at.c])
		t.rules = p.rules
		trash.append(t)
		m.tparams.append(t)
		ctx.tparams[p.name] = t
	_bounds(list, m.tparams)


func _method(info: Info, d: Dictionary) -> void:
	var m := _new_method(info, d.name, d)
	ctx.tparams = {}
	_method_variables(m, d, d.tparams)
	m.is_static = "static" in d.mods or info.has_meta("static")
	m.ret = type_of(d.ty, true)
	m.params = parameters_of(d.params)
	m.least = _least(m.params)
	m.throws = d.throws.map(func(x): return type_of(x)).filter(func(t): return t.kind != ERR)
	ctx.tparams = {}
	var has_body: bool = d.has("body") or d.has("e")
	var in_interface := info.kind == "interface"
	m.is_abstract = "abstract" in d.mods or in_interface and not has_body
	m.access = _access_of(d.mods, "public" if java or in_interface or info.has_meta("program") else "private")
	m.extension = not d.params.is_empty() and "this" in d.params[0].mods
	_check_method(info, m, d, has_body)
	var name: String = d.name
	if not d.explicit.is_empty():
		var t := type_of(d.explicit)
		if t.kind == ERR:
			return
		m.set_meta("explicit", t)
		name = "%s.%s" % [show(t), name]
	elif not java and name == info.name and name != "":
		err(d, "Metoda se nesmí jmenovat stejně jako třída.", "A method cannot have the same name as its class.", "Konstruktor se píše bez %s." % show(m.ret), "A constructor is written without %s." % show(m.ret))
	if not java and info.fields.has(name):
		_twice(d, "Jméno", "member")
	_add_method(info, m, name, d)


func _add_method(info: Info, m: Method, name: String, d: Dictionary) -> void:
	var list: Array = info.methods.get_or_add(name, [])
	for other: Method in list:
		if _same_parameters(other, m):
			err(d, "Metoda %s se stejnými parametry už tu je." % m.name, "There is already a method %s with the same parameters." % m.name, "Jednu smaž, přejmenuj, nebo jí změň parametry.", "Remove one, rename it or change its parameters.", "name")
			return
	list.append(m)


## Dvě metody vedle sebe se musí lišit typy parametrů; Java nerozliší <…>.
func _same_parameters(a: Method, b: Method) -> bool:
	if a.params.size() != b.params.size() or not java and a.tparams.size() != b.tparams.size():
		return false
	for i in a.params.size():
		var x: Type = a.params[i].type
		var y: Type = b.params[i].type
		if java:
			x = L.erase(x)
			y = L.erase(y)
		if x.key != y.key and not (x.kind == VAR and y.kind == VAR and a.tparams.find(x) == b.tparams.find(y) and a.tparams.has(x)):
			return false
		if (a.params[i].mode == "") != (b.params[i].mode == ""):
			return false
	return true


func _check_method(info: Info, m: Method, d: Dictionary, has_body: bool) -> void:
	var mods: Array = d.mods
	var in_interface := info.kind == "interface"
	if "abstract" in mods and not info.is_abstract() and not (java and info.kind == "enum"):
		err(d, "Abstraktní metoda patří jen do abstraktní třídy.", "An abstract method belongs only in an abstract class.", "Napiš abstract class %s, nebo dej metodě tělo." % info.name, "Write abstract class %s or give the method a body." % info.name)
	elif "abstract" in mods and has_body:
		err(d, "Abstraktní metoda nesmí mít tělo.", "An abstract method cannot have a body.", "Místo { … } napiš středník, nebo smaž abstract.", "Write a semicolon instead of { … } or remove abstract.")
	elif in_interface and java and has_body and not mods.any(func(x): return x in ["default", "static", "private"]):
		err(d, "Metoda v rozhraní nemá tělo.", "A method in an interface has no body.", "Smaž tělo, nebo před ni napiš default.", "Remove the body or write default before it.")
	elif java and "default" in mods and not in_interface:
		err(d, "Slovo default patří jen do rozhraní.", "The word default belongs only in an interface.", "Smaž ho.", "Remove it.")
	elif not has_body and not m.is_abstract:
		err(d, "Metodě %s chybí tělo." % m.name, "The method %s has no body." % m.name, "Místo středníku napiš { … }.", "Write { … } instead of the semicolon.")
	elif info.is_static() and not m.is_static and not java:
		err(d, "Ve statické třídě musí být metoda %s statická." % m.name, "The method %s must be static in a static class." % m.name, "Přidej static.", "Add static.")
	elif not java and m.access == "private" and not in_interface and mods.any(func(x): return x in ["virtual", "abstract", "override"]):
		err(d, "Metoda %s nemůže být soukromá, když ji potomci mění." % m.name, "The method %s cannot be private because subclasses change it." % m.name, "Přidej public.", "Add public.")
	elif m.is_static and not java and mods.any(func(x): return x in ["virtual", "abstract", "override"]) or java and "abstract" in mods and mods.any(func(x): return x in ["static", "private", "final"]):
		err(d, "Tahle slova před metodou %s spolu být nemůžou." % m.name, "These modifiers of %s cannot be used together." % m.name, "Jedno z nich smaž.", "Remove one of them.")
	elif not java and mods.any(func(x): return x in ["const", "required"]) or not java and "readonly" in mods and not info.kind in ["struct", "record struct"]:
		err(d, "Tohle slovo před metodou být nesmí.", "This modifier is not allowed on a method.", "Smaž ho.", "Remove it.")
	elif not java and "sealed" in mods and not "override" in mods:
		err(d, "Slovo sealed patří jen k override.", "The word sealed belongs only next to override.", "Smaž ho.", "Remove it.")
	elif not java and "override" in mods and "virtual" in mods:
		err(d, "Metoda nemůže být virtual a override zároveň.", "A method cannot be virtual and override at the same time.", "Nech jen override.", "Keep only override.")
	elif m.extension and not info.is_static() :
		err(d, "Rozšiřující metoda patří do statické třídy.", "An extension method belongs in a static class.", "Napiš static class %s." % info.name, "Write static class %s." % info.name)


func _operator(info: Info, d: Dictionary) -> void:
	var m := _new_method(info, "op_" + d.s, d)
	m.is_static = true
	m.ret = type_of(d.ty)
	m.params = parameters_of(d.params)
	m.least = m.params.size()
	if not ("public" in d.mods and "static" in d.mods):
		err(d, "Operátor musí být public static.", "An operator must be public static.", "Napiš public static %s operator %s." % [show(m.ret), d.s], "Write public static %s operator %s." % [show(m.ret), d.s])
	elif not m.params.any(func(p): return (p.type.args[0] if p.type.kind == NULLABLE else p.type).info == info) and not (d.s in ["implicit", "explicit"] and m.ret.info == info):
		err(d, "Operátor musí pracovat s typem %s." % info.name, "The operator must work with the type %s." % info.name, "Aspoň jeden parametr má být %s." % info.name, "At least one parameter should be %s." % info.name)
	_add_method(info, m, m.name, d)


## Operátory, které C# chce ve dvojicích.
func check_operators(info: Info) -> void:
	for pair_of in [["==", "!="], ["<", ">"], ["<=", ">="], ["true", "false"]]:
		for i in 2:
			var name: String = pair_of[i]
			if info.methods.has("op_" + name) and not info.methods.has("op_" + pair_of[1 - i]):
				_statement_failed = false
				err(info.methods["op_" + name][0].ast, "K operátoru %s patří i %s." % [name, pair_of[1 - i]], "The operator %s also needs %s." % [name, pair_of[1 - i]], "Doplň druhý operátor.", "Add the other operator.")


func _constructor(info: Info, d: Dictionary) -> void:
	if d.has("compact"):
		info.ctors[0].ast = d
		return
	var m := _new_method(info, info.name, d)
	m.ctor = true
	m.ret = L.void_t
	m.params = parameters_of(d.params)
	m.least = _least(m.params)
	m.is_static = "static" in d.mods
	m.throws = d.throws.map(func(x): return type_of(x)).filter(func(t): return t.kind != ERR)
	m.access = _access_of(d.mods, "public" if java else "private")
	if m.is_static:
		if java or not m.params.is_empty():
			err(d, "Statický konstruktor nemá parametry." if not java else "Konstruktor nemůže být static.", "A static constructor has no parameters." if not java else "A constructor cannot be static.")
		else:
			info.set_meta("static_ctor", m)
		return
	if info.kind == "interface" or info.is_static():
		err(d, "%s nemůže mít konstruktor." % ("Rozhraní" if info.kind == "interface" else "Statická třída"), "%s cannot have a constructor." % ("An interface" if info.kind == "interface" else "A static class"))
		return
	for i in info.ctors.size():
		var other: Method = info.ctors[i]
		if _same_parameters(other, m):
			if java and other.has_meta("primary") and not other.ast.has("compact"):
				m.set_meta("canonical", true)            # záznam Javy s vlastním celým konstruktorem
				info.ctors[i] = m
			else:
				err(d, "Konstruktor se stejnými parametry už tu je.", "There is already a constructor with the same parameters.", "Jeden smaž, nebo mu změň parametry.", "Remove one or change its parameters.")
			return
	info.ctors.append(m)

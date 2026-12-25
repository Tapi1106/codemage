extends "res://scripts/systems/lang/typed_members.gd"
## Přiřazení a výrazy, které tvoří nové hodnoty: objekty, pole, kolekce, n-tice.

var _anonymous := {}            ## jména a typy vlastností -> Info anonymního typu


# ---------------------------------------------------------------- přiřazení

## Místo, do kterého jde zapsat. reading = nejdřív se z něj čte (+=).
func place(e: Dictionary, reading: bool) -> Expr:
	var n: Expr
	match e.k:
		"name":
			if e.s == "_" and not java and find_name("_").is_empty():
				return made(Discard.new(), e, L.hole_t)
			n = name_node(e, reading)
		"member":
			n = member_node(e, reading)
		"index":
			n = index_node(e)
		_:
			n = operand(e)
	if n.t.kind == ERR or n is Place:
		return n
	if n is TypeName:
		err(e, "%s je typ, uložit do něj nejde nic." % show(n.of), "%s is a type, nothing can be assigned to it." % show(n.of), "Založ proměnnou: %s x = …;" % show(n.of), "Declare a variable: %s x = …;" % show(n.of))
	elif n is Group:
		err(e, "%s je metoda, uložit do ní nejde nic." % n.methods[0].name, "%s is a method, nothing can be assigned to it." % n.methods[0].name)
	elif n is ArrayLength:
		err(e, "Délka pole se po vytvoření nemění.", "The length of an array cannot change.", "Vytvoř nové pole, nebo použij %s." % ("ArrayList" if java else "List"), "Create a new array or use %s." % ("ArrayList" if java else "List"))
	elif e.k in ["name", "member"] and (n is Const or n is EnumAt):
		err(e, "Hodnotu %s změnit nejde, je pevná." % e.s, "The value %s is constant and cannot be changed." % e.s, "Smaž %s, pokud se má měnit." % ("final" if java else "const"), "Remove %s if it should change." % ("final" if java else "const"))
	else:
		err(e, "Vlevo od = musí být proměnná.", "The left side of = must be a variable.", "Napiš proměnnou = hodnota.", "Write variable = value.")
	return bad()


func assign(a: Dictionary) -> Expr:
	if a.s == "=":
		return _unpack(a) if a.a.k == "tuple" and not java else _plain_assign(a)
	if a.s == "??=":
		return _assign_missing(a)
	return compound(a.a, a.s.left(-1), a.b, a, false)


func _plain_assign(a: Dictionary) -> Expr:
	var early := ctx.early
	if java and (a.a.k == "name" or a.a.k == "member" and a.a.a.k == "this"):
		ctx.early = false                        # Java 25: pole smí dostat hodnotu už před super(…)
	var to := place(a.a, false)
	ctx.early = early
	if to.t.kind == ERR:
		expr(a.b)
		return bad()
	if to is Discard:
		return expr(a.b)
	var v := copied(coerce(expr(a.b, to.t), to.t, a.b))
	written(to, a.a)
	var n := Assign.new()
	n.to = to
	n.a = v
	n.name = to.name
	return made(n, a, to.t, [to, v])


## Zkontroluje zápis a poznamená, že proměnná má hodnotu.
func written(to: Expr, at: Dictionary) -> void:
	if to.local != null:
		check_local_write(to.local, at)
		mark_set(to.local)
	else:
		check_write(to, at)


func _assign_missing(a: Dictionary) -> Expr:
	var to := place(a.a, true)
	if to.t.kind == ERR:
		return bad()
	if not L.is_ref(to.t) and to.t.kind not in [NULLABLE, VAR]:
		err(a, "Typ %s nikdy není null, ??= tu nic nedělá." % show(to.t), "The type %s is never null, ??= does nothing here." % show(to.t), "Napiš obyčejné =.", "Write a plain =.")
		return bad()
	var before: Variant = u
	var v := expr(a.b, to.t)
	var n := AssignMissing.new()
	n.to = to
	n.a = coerce(v, to.t, a.b)
	u = join(before, u)
	written(to, a.a)
	return made(n, a, to.t.args[0] if to.t.kind == NULLABLE and v.t.kind not in [NULLABLE, NULL] else to.t, [to, n.a])


## x += y, x++ a podobné. b = {} znamená jedničku.
func compound(e: Dictionary, op: String, b: Dictionary, at: Dictionary, post: bool) -> Expr:
	subscribing = op in ["+", "-"] and not b.is_empty()
	var to := place(e, true)
	subscribing = false
	if to.t.kind == ERR:
		if not b.is_empty():
			expr(b)
		return bad()
	if to is Discard:
		unknown_name(e, "_")
		return bad()
	var y := const_node(1, L.int_t, at) if b.is_empty() else expr(b, to.t if to.t.kind == CLASS and to.t.info.kind == "delegate" else null)
	if y.t.kind == ERR:
		return bad()
	if to is Get and not to.local.by_ref and to.t.key == "int" and op in ["+", "-"] and y.t.key == "int":
		written(to, e)
		var s := Step.new()
		s.slot = to.slot
		s.cell = to.cell
		s.by = y
		s.sign = 1 if op == "+" else -1
		s.post = post
		s.checked = ctx.checked
		s.name = to.name
		to.local.uses.append(s)
		return made(s, at, L.int_t, [y])
	var n := Compound.new()
	n.to = to
	n.a = y
	n.left = new_slot()
	n.right = new_slot()
	n.post = post
	n.name = to.name
	var x := get_slot(n.left, to.t)
	var own := _user_operator(op + op, [x], at) if b.is_empty() and not java and to.t.kind == CLASS else null
	n.op = own if own != null else _compound_result(binary(op, x, y if y.cv != null else get_slot(n.right, y.t), at), to.t, y, "<<" if b.is_empty() else op, at)      # ++ převádí zpátky vždycky, jako posun
	if n.op.t.kind == ERR:
		return bad()
	written(to, e)
	return made(n, at, to.t, [to, y, n.op])


func _compound_result(r: Expr, to: Type, y: Expr, op: String, at: Dictionary) -> Expr:
	if r.t.kind == ERR or r.t.key == to.key:
		return r
	if java:
		var plain := L.unboxed(to)
		if plain != null and L.is_number(plain) and L.is_number(r.t):
			return coerce(cast_to(r, plain, at), to, at)
		return coerce(r, to, at)
	if convertible(r, to) != NO:
		return coerce(r, to, at)
	if (convertible(y, to) != NO or op in ["<<", ">>", ">>>"]) and L.castable(r.t, to):
		return cast_to(r, to, at)
	cannot(r, to, at)
	return bad()


# ---------------------------------------------------------------- rozklad na víc proměnných (C#)

func _unpack(a: Dictionary) -> Expr:
	var wanted := _target_types(a.a)
	var v := expr(a.b, wanted)
	if v.t.kind == ERR:
		declare_lost(a.a)
		return bad()
	var n := unpack_into(a.a, v.t, a)
	if n == null:
		return bad()
	n.a = v
	return made(n, a, v.t, [n, v])


## Typ n-tice, kterou cíle rozkladu chtějí, nebo null, když některý typ zjistí až hodnota.
func _target_types(target: Dictionary) -> Type:
	var types := []
	for item in target.items:
		if item.k != "decl_e" or item.ty.get("s", "") == "var":
			return null
		types.append(type_of(item.ty))
	return L.tuple(types)


func unpack_into(target: Dictionary, t: Type, at: Dictionary) -> Unpack:
	var n := Unpack.new()
	var types := []
	var count: int = target.items.size()
	if t.kind == TUPLE:
		if t.args.size() != count:
			err(at, "N-tice má %s, ale proměnných je %d." % [counted(t.args.size(), "hodnotu", "hodnoty", "hodnot"), count], "The tuple has %d values but there are %d variables." % [t.args.size(), count], "Doplň proměnné, nebo dej místo nich _.", "Add variables or use _ in their place.")
			declare_lost(target)
			return null
		types = t.args
	else:
		n.method = _deconstruct(t, count)
		n.record = record_of(t, count)
		if n.method == null and n.record == null:
			err(at, "Typ %s nejde rozložit na %s." % [show(t), counted(count, "hodnotu", "hodnoty", "hodnot")], "The type %s cannot be deconstructed into %s." % [show(t), counted_en(count, "value")], "Přečti jeho vlastnosti zvlášť.", "Read its properties one by one.")
			declare_lost(target)
			return null
		var map := member_map(n.method.owner if n.method != null else n.record, t)
		if n.method != null:
			for p: Param in n.method.params.slice(n.method.params.size() - count):
				types.append(L.subst(p.type, map))
		else:
			for p: Param in n.record.primary:
				types.append(L.subst(p.type, map))
	n.temp = new_slot()
	for i in count:
		var item: Dictionary = target.items[i]
		if item.k == "tuple":
			var inner := unpack_into(item, types[i], item)
			if inner == null:
				return null
			n.to.append(inner)
			n.convert.append(null)
			continue
		var to := _unpack_target(item, types[i])
		n.to.append(to)
		n.convert.append(copied(coerce(get_slot(n.temp, types[i]), to.t, item)) if to != null else null)
	n.l = at.l
	n.h = 4
	return n


## Záznam, jehož hlavička má daný počet hodnot: typ sám, nebo jeho předek.
func record_of(t: Type, count: int) -> Info:
	var info: Info = t.info if t.kind == CLASS and t.info.kind in ["record", "record struct"] else null
	while info != null and info.primary.size() != count and not java:
		info = info.base.info if info.base != null and not info.base.info.lib else null
	return info if info != null and info.primary.size() == count else null


func _unpack_target(item: Dictionary, t: Type) -> Expr:
	if item.k == "decl_e":
		if item.name == "_":
			return null
		var own := t if item.ty.get("s", "") == "var" else type_of(item.ty)
		if own.kind == NULL:
			own = L.object_t
		return fresh_place(declare(item.name, own, item))
	var to := place(item, false)
	if to is Discard:
		return null
	if to.t.kind != ERR:
		written(to, item)
	return to


func _deconstruct(t: Type, count: int) -> Method:
	for m: Method in methods_of(t, "Deconstruct") + (extensions("Deconstruct", t).filter(func(m): return L.conversion(t, m.params[0].type) != NO)):
		if m.params.size() - int(m.extension) == count:
			return m
	return null


## Po chybě se proměnné z rozkladu založí s neznámým typem, ať se chyba neopakuje.
func declare_lost(target: Dictionary) -> void:
	if target.k == "decl_e" and target.name != "_":
		declare(target.name, L.err_t, target)
	for item in target.get("items", []):
		if item is Dictionary:
			declare_lost(item)


# ---------------------------------------------------------------- new

## VIRTUAL: objekt anonymní třídy Javy.
func anonymous_object(_a: Dictionary, _t: Type, _want: Type, _open: bool) -> Expr:
	return bad()


func create(a: Dictionary, want: Type) -> Expr:
	var t := want
	var open := false
	var holder: Expr = null
	if a.has("outer"):
		var o := expr(a.outer)
		if o.t.kind == ERR:
			return bad()
		var inner := _nested(o.t.info, a.ty.s) if o.t.info != null else null
		if inner == null:
			_unknown_type(a.ty, a.ty.s)
			return bad()
		t = L.make(inner, whole_arguments(inner, a.ty.args.map(func(x): return type_of(x)), L.as_super(o.t, inner.outer)))
		open = a.ty.has("generic") and a.ty.args.is_empty()
		holder = o
	elif a.has("ty"):
		a.ty.diamond = true
		t = type_of(a.ty)
		open = java and a.ty.has("generic") and a.ty.args.is_empty()
	elif t == null or t.kind in [HOLE, ERR]:
		if t == null or t.kind == HOLE:
			err(a, "Tady není poznat, co se má vytvořit.", "It is not clear what to create here.", "Za new napiš typ.", "Write a type after new.")
		return bad()
	elif t.kind == NULLABLE:
		t = t.args[0]
	if t.kind == ERR:
		_lost_arguments(a.get("args", []))
		return bad()
	if a.has("body"):
		return anonymous_object(a, t, want, open)
	if open and t.kind == CLASS and t.info.tparams.size() == t.info.borrowed:
		err(a.ty, "Typ %s nemá typové parametry." % t.info.name, "The type %s takes no type arguments." % t.info.name, "Smaž <>.", "Remove <>.")
		return bad()
	var args := arguments(a.args)
	_given_outer = holder
	var n := construct_node(t, args, a, want, open)
	_given_outer = null
	if n is NewObject:
		if a.has("items"):
			_initialize(n, a.items, n.t, a)
		_check_required(n, a)
	return n


## Argumenty volání, které se nepovedlo: proměnné z out se založí, ať se chyba neopakuje.
func _lost_arguments(list: Array) -> void:
	for x in list:
		if x.e.k == "decl_e" and x.e.name != "_":
			declare(x.e.name, L.err_t, x.e)
		elif x.e.k not in TARGETED:
			operand(x.e)


func _check_required(n: NewObject, at: Dictionary) -> void:
	if java or n.t.kind != CLASS or n.t.info.lib or n.method.ast.get("sets_required", false):
		return
	var info := n.t.info
	while info != null and not info.lib:
		for name in info.fields:
			var f: Field = info.fields[name]
			if f.required and not n.sets.any(func(s): return s is Assign and s.to.field == f):
				err(at, "Vlastnost %s je povinná." % name, "The property %s is required." % name, "Nastav ji: new %s { %s = … }." % [n.t.info.name, name], "Set it: new %s { %s = … }." % [n.t.info.name, name])
				return
		info = info.base.info if info.base != null else null


func _initialize(n: Expr, items: Array, t: Type, _at: Dictionary) -> void:
	n.slot = new_slot()
	var slot: int = n.slot
	n.sets = _sets(func() -> Expr: return get_slot(slot, t), items, t)
	for s: Expr in n.sets:
		n.h = maxi(n.h, s.h + 1)


## Příkazy za složenou závorkou. object vrátí uzel nového objektu.
func _sets(object: Callable, items: Array, t: Type) -> Array:
	var out := []
	for item in items:
		var n: Expr
		match item.k:
			"init":
				n = _set_member(object.call(), item, t, out)
			"init_at":
				var to := indexer(object.call(), t, item.args, item)
				n = _set_value(to, item.b, item)
			_:
				n = _add_item(object.call(), item, t)
		if n != null:
			out.append(n)
	return out


func _set_member(o: Expr, item: Dictionary, t: Type, out: Array) -> Expr:
	var f := find_field(t, item.s)
	if f == null or f.is_static:
		unknown_member(t, item.s, item, false)
		return null
	if not _may_use(f.access, f.owner, item, f.name, false):
		return null
	var to := field_node(f, o, t, item)
	if item.has("b"):
		return _set_value(to, item.b, item)
	out.append_array(_sets(func() -> Expr: return field_node(f, o, t, item), item.items, to.t))
	return null


func _set_value(to: Expr, value: Dictionary, at: Dictionary) -> Expr:
	if to.t.kind == ERR:
		return null
	var n := Assign.new()
	n.to = to
	n.a = copied(coerce(expr(value, to.t), to.t, value))
	_creating = true
	check_write(to, at)
	_creating = false
	return made(n, at, to.t, [to, n.a])


func _add_item(o: Expr, item: Dictionary, t: Type) -> Expr:
	var methods := methods_of(t, "Add")
	if methods.is_empty() or L.as_super(t, L.info("IEnumerable")) == null:
		if item.k == "name":
			err(item, "Za %s chybí = a hodnota." % item.s, "%s needs = and a value." % item.s, "Napiš %s = hodnota." % item.s, "Write %s = value." % item.s)
		else:
			err(item, "Typ %s není kolekce, hodnoty se do něj takhle nedají přidat." % show(t), "The type %s is not a collection." % show(t), "Napiš Vlastnost = hodnota.", "Write Property = value.")
		return null
	var list: Array = item.items if item.k == "group" else [item]
	var args := arguments(list.map(func(e): return {"e": e}))
	var c := choose(methods, t, args, [], null, item)
	return call_node(c, o, args, item, null) if c != null else null


func with_node(a: Dictionary) -> Expr:
	var o := expr(a.a)
	if o.t.kind == ERR:
		return bad()
	if o.t.kind != CLASS or not o.t.info.kind in ["record", "struct", "record struct", "anonymous"]:
		err(a, "Slovo with umí jen záznam nebo strukturu.", "The word with works only with a record or a struct.", "Vytvoř nový objekt přes new.", "Create a new object with new.")
		return bad()
	var n := With.new()
	n.a = o
	made(n, a, o.t, [o])
	_initialize(n, a.items, o.t, a)
	return n


## new { Jmeno = "Eva", kniha.Cena }
func anonymous_type(a: Dictionary) -> Expr:
	var names := []
	var nodes := []
	for item in a.items:
		var value: Dictionary = item.b if item.k == "init" and item.has("b") else item
		var name: String = item.s if item.k in ["init", "name", "member"] else ""
		if name == "":
			err(item, "Hodnotě chybí jméno.", "The value has no name.", "Napiš Jmeno = hodnota.", "Write Name = value.")
			return bad()
		if name in names:
			err(item, "Jméno %s je tu dvakrát." % name, "The name %s is repeated." % name, "Dej druhé hodnotě jiné jméno.", "Give the second value another name.")
			return bad()
		var n := expr(value)
		if n.t.kind == ERR:
			return bad()
		if n.t.kind in [NULL, VOID, HOLE]:
			err(value, "Hodnota tu nemá typ.", "The value has no type here.", "Přetypuj ji, například (string)null.", "Cast it, for example (string)null.")
			return bad()
		names.append(name)
		nodes.append(copied(n))
	var n := NewAnonymous.new()
	n.items = nodes
	return made(n, a, _anonymous_info(names, nodes.map(func(x): return x.t)).self_type, nodes)


func _anonymous_info(names: Array, types: Array) -> Info:
	var key := ",".join(names) + "|" + ",".join(types.map(func(t): return t.id))
	if _anonymous.has(key):
		return _anonymous[key]
	var info := Info.new()
	trash.append(info)
	_anonymous[key] = info
	info.name = "{ " + ", ".join(names) + " }"
	info.key = "{%d}" % _anonymous.size()
	info.kind = "anonymous"
	info.full = "<>f__AnonymousType%d" % (_anonymous.size() - 1)
	info.base = L.object_t
	info.mods = ["sealed"]
	info.slots = names.size()
	for i in names.size():
		var f := Field.new()
		f.name = names[i]
		f.type = types[i]
		f.owner = info
		f.slot = i
		f.auto = true
		info.fields[names[i]] = f
		info.layout.append([f, null, null])
	info.self_type = L.make(info)
	return info


# ---------------------------------------------------------------- pole a kolekce

func new_array(a: Dictionary, _want: Type) -> Expr:
	if not a.has("ty"):
		return _array_of_items(a)
	var element := type_of(a.ty)
	if element.kind == ERR:
		return bad()
	if java and element.kind == CLASS and not element.args.is_empty() and element.args.any(func(x): return x != L.any_t) or java and element.kind == VAR:
		err(a.ty, "Pole typu %s Java vytvořit neumí." % show(element), "Java cannot create an array of %s." % show(element), "Použij ArrayList<%s>." % show(element), "Use ArrayList<%s>." % show(element))
		return bad()
	var t := L.array(element, a.rank)
	if java:
		for i in a.sizes.size() - 1:
			if t.args[0].kind != ARRAY:
				t = L.array(t)
	if a.has("items"):
		var out := array_literal(a.items, t, a)
		if not a.sizes.is_empty() and out is Values:
			var size := expr(a.sizes[0])
			if size.cv is int and size.cv != a.items.size():
				err(a.sizes[0], "Délka pole nesedí s počtem hodnot.", "The array length does not match the number of values.", "Smaž délku, spočítá se sama.", "Remove the length, it is counted automatically.")
		return out
	var n := NewArray.new()
	n.rank = a.rank
	for s in a.sizes:
		var size := _whole_index(s)
		if size.cv is int and size.cv < 0 and not java:
			err(s, "Délka pole nesmí být záporná.", "The array length cannot be negative.")
		n.sizes.append(size)
	n.element = actual(t, a)
	return made(n, a, t, n.sizes)


## Celé číslo pro index nebo délku.
func _whole_index(e: Dictionary) -> Expr:
	var n := expr(e)
	if n.t.kind == ERR:
		return n
	if not java and (L.is_integer(n.t) or n.t.key in ["Index", "Range"]):
		return n
	if n.t.key == "double" or n.t.key == "String" or n.t.key == "bool":
		err(e, "Tady musí být celé číslo, ne %s." % show(n.t), "A whole number belongs here, not %s." % show(n.t), "Použij int, nebo hodnotu přetypuj: (int)x.", "Use int or cast the value: (int)x.")
		return bad()
	return coerce(n, L.int_t, e, false)


## new[] { 1, 2, 3 }
func _array_of_items(a: Dictionary) -> Expr:
	var nodes := []
	var rows: bool = a.items.any(func(e): return e.k == "values")
	if rows and a.rank > 1:
		var flat := []
		for row in a.items:
			flat.append_array(row.get("items", [row]))
		a = a.duplicate()
		var element := _common_of(flat, a)
		return array_literal(a.items, L.array(element, a.rank), a) if element.kind != ERR else bad()
	for e in a.items:
		nodes.append(expr(e))
	var t := _common_type(nodes, a.items, a)
	if t.kind == ERR:
		return bad()
	var n := Values.new()
	for i in nodes.size():
		n.items.append(copied(coerce(nodes[i], t, a.items[i])))
	var out := L.array(t)
	n.element = actual(out, a)
	return made(n, a, out, n.items)


func _common_of(items: Array, at: Dictionary) -> Type:
	return _common_type(items.map(func(e): return expr(e)), items, at)


func _common_type(nodes: Array, items: Array, at: Dictionary) -> Type:
	if nodes.any(func(n): return n.t.kind == ERR):
		return L.err_t
	var t := L.common(nodes.map(func(n): return n.t)) if not items.is_empty() else null
	if t == null:
		for n: Expr in nodes:                         # konstanty se přizpůsobí širšímu typu
			if nodes.all(func(o): return convertible(o, n.t) != NO):
				return n.t
		err(at, "Typ pole není z hodnot poznat.", "The array type is not clear from the values.", "Napiš ho, například new int[] { … }.", "Write it, for example new int[] { … }.")
		return L.err_t
	return t


## { 1, 2, 3 } jako pole typu t.
func array_literal(items: Array, t: Type, at: Dictionary) -> Expr:
	if t.kind != ARRAY:
		if t.kind != ERR:
			err(at, "Hodnoty ve složených závorkách patří do pole, ne do typu %s." % show(t), "Values in braces make an array, not %s." % show(t), "Napiš new %s." % ("ArrayList<>(List.of(…))" if java else "List<…> { … }"), "Write new %s." % ("ArrayList<>(List.of(…))" if java else "List<…> { … }"))
		return bad()
	var n := Values.new()
	n.element = actual(t, at)
	if t.rank > 1:
		n.dims.resize(t.rank)
		if not _flatten(items, t, 0, n, at):
			return bad()
		return made(n, at, t, n.items)
	for e in items:
		if e.k == "values":
			n.items.append(array_literal(e.items, t.args[0], e))
		else:
			n.items.append(copied(coerce(expr(e, t.args[0]), t.args[0], e)))
	return made(n, at, t, n.items)


func _flatten(items: Array, t: Type, level: int, n: Values, at: Dictionary) -> bool:
	if n.dims[level] != null and n.dims[level] != items.size():
		err(at, "Řádky pole mají různou délku.", "The rows of the array have different lengths.", "Doplň hodnoty, nebo použij int[][].", "Add values or use int[][].")
		return false
	n.dims[level] = items.size()
	for e in items:
		if level + 1 < t.rank:
			if e.k != "values":
				err(e, "Řádek pole patří do složených závorek.", "A row of the array belongs in braces.", "Napiš { 1, 2 }.", "Write { 1, 2 }.")
				return false
			if not _flatten(e.items, t, level + 1, n, e):
				return false
		elif e.k == "values":
			err(e, "Tady má být hodnota.", "A value belongs here.")
			return false
		else:
			n.items.append(copied(coerce(expr(e, t.args[0]), t.args[0], e)))
	return true


## [1, 2, ..dalsi]
func list_literal(a: Dictionary, want: Type) -> Expr:
	if want == null or want.kind in [HOLE, ERR]:
		if want == null or want.kind == HOLE:
			err(a, "Tady není poznat, jaká kolekce má vzniknout.", "It is not clear which collection to create.", "Napiš typ proměnné, například int[] nebo List<int>.", "Write the type of the variable, for example int[] or List<int>.")
		return bad()
	var element := _element_of(want)
	if element == null or want.kind == ARRAY and want.rank > 1:
		err(a, "Typ %s se takhle vyplnit nedá." % show(want), "The type %s cannot be filled like this." % show(want))
		return bad()
	var v := Values.new()
	for e in a.items:
		if e.k == "spread":
			var s := Spread.new()
			s.a = expr(e.a)
			if s.a.t.kind == ERR:
				return bad()
			var inner := _element_of(s.a.t)
			if inner == null or L.conversion(inner, element) not in [SAME, SUB, BOX]:
				err(e, "Hodnoty typu %s sem nejde rozbalit." % show(s.a.t), "Values of %s cannot be spread here." % show(s.a.t))
				return bad()
			v.items.append(made(s, e, element, [s.a]))
		else:
			v.items.append(copied(coerce(expr(e, element), element, e)))
	var row := L.array(element)
	v.element = actual(row, a)
	made(v, a, row, v.items)
	if want.kind == ARRAY:
		return v
	var n := ListOf.new()
	n.items = v
	made(n, a, L.make(L.info("List`1"), [element]), [v])
	if L.conversion(n.t, want) in [SAME, SUB]:
		return n
	var arg := Arg.new()
	arg.a = a
	arg.e = a
	arg.n = n
	return construct_node(want, [arg], a, null, false)


func _element_of(t: Type) -> Type:
	if t.kind == ARRAY:
		return t.args[0]
	if t.kind == NULLABLE:
		return null
	var s := L.as_super(t, L.info("Iterable" if java else "IEnumerable`1"))
	return s.args[0] if s != null and not s.args.is_empty() else null


func tuple_node(a: Dictionary, want: Type) -> Expr:
	var fits: bool = want != null and want.kind == TUPLE and want.args.size() == a.items.size()
	var n := NewTuple.new()
	var names := []
	var types := []
	if java:
		err(a, "Java n-tice nemá.", "Java has no tuples.", "Použij record nebo pole.", "Use a record or an array.")
		return bad()
	for i in a.items.size():
		var e: Dictionary = a.items[i]
		if e.k == "decl_e":
			err(e, "Proměnná se tu zakládá jen vlevo od =.", "A variable can be declared here only on the left side of =.")
			return bad()
		var item := expr(e, want.args[i] if fits else null)
		if item.t.kind == ERR:
			return bad()
		if fits and convertible(item, want.args[i]) != NO:
			item = coerce(item, want.args[i], e)
			types.append(want.args[i])
		elif item.t.kind in [NULL, VOID, HOLE]:
			err(e, "Hodnota v n-tici tu nemá typ.", "The value in the tuple has no type here.", "Napiš typ proměnné, nebo hodnotu přetypuj.", "Write the type of the variable or cast the value.")
			return bad()
		else:
			types.append(item.t)
		var name: String = a.names[i] if i < a.names.size() else ""
		if name == "" and e.k in ["name", "member"] and not e.s.begins_with("Item"):
			name = e.s
		names.append(name if not name in names or name == "" else "")
		n.items.append(copied(item))
	return made(n, a, L.tuple(types, names), n.items)


# ---------------------------------------------------------------- co doplní potomci

func index_node(_a: Dictionary) -> Expr:
	return bad()


func indexer(_o: Expr, _t: Type, _args: Array, _at: Dictionary) -> Expr:
	return bad()

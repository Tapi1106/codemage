extends "res://scripts/systems/lang/typed_overloads.gd"
## Uzly volání, lambd, odkazů na metody a nových objektů.

const STATEMENT_KINDS := ["call", "set", "pre", "post", "new", "cond"]


## Jméno z dotazu LINQ, které je jen částí n-tice řádku.
class Part extends RefCounted:
	var v: Local
	var i := 0


## Metody Javy, které hledají Object mezi prvky -> pořadí typového argumentu kolekce nebo mapy.
const SOUGHT := {"contains": 0, "indexOf": 0, "lastIndexOf": 0, "remove": 0, "containsKey": 0, "get": 0, "getOrDefault": 0, "containsValue": 1, "removeFirstOccurrence": 0, "removeLastOccurrence": 0, "search": 0}

var waiting: Array = []         ## nové objekty místních tříd, kterým se ještě doplní zachycené proměnné
var _given_outer: Expr = null   ## objekt před tečkou v objekt.new Vnitrni()
var captures: Array = []        ## [Local, místo, kde ji čte lambda nebo místní třída]


# ---------------------------------------------------------------- lambdy

func closure(x: Arg, inputs: Array, ret: Type, goal: Type, m: Method) -> Dictionary:
	var before: Expr = null
	var first: Assign = null
	var kept: Local = null
	if x.kind == "group" and x.n == null:
		before = operand(x.e.a)
		if before.t != null and before.t.kind == ERR:
			return {"node": bad(), "type": L.err_t, "value": true, "plain": true}
	elif x.kind == "group":
		before = x.n.target
	if before != null and not before is TypeName and not (before is This or before is Outer or before is Const or before is EnumAt or before is Group):
		kept = declare("", before.t, x.e)            # objekt před :: se vyhodnotí jen jednou
		first = Assign.new()
		first.to = fresh_place(kept)
		first.a = before
		made(first, x.e, before.t, [before])
	var saved := [u, split, yes, no]
	var outside := enter_types(x.e, inputs)
	var c := open_context("lambda", ctx.info, ctx.is_static, ret)
	c.checked = c.parent.checked
	c.throws = m.throws if m != null else []
	c.code.name = "lambda"
	c.code.line = x.e.l
	c.code.count = inputs.size()
	var out := {"type": null, "value": false, "plain": false}
	if x.kind == "lambda":
		_lambda_body(x.e, inputs, ret, out)
	else:
		_group_body(x, before, kept, inputs, ret, out)
	close_context()
	leave_types(outside)
	u = saved[0]
	split = saved[1]
	yes = saved[2]
	no = saved[3]
	var n := MakeLambda.new()
	n.code = c.code
	n.caps = capture_nodes(c, ctx)
	n.slots = c.caps.map(func(entry): return entry[1])
	made(n, x.e, goal if goal != null else L.object_t)
	if out.has("method"):
		n.key = out.method
		if first != null:
			n.self_from = reach(first.to.local, ctx)
		elif x.kind == "group" and not out.method.is_static:
			n.self_from = This.new()
	out.node = n
	if first != null:
		var s := Sequence.new()
		s.first = [first]
		s.a = n
		out.node = made(s, x.e, n.t, [first, n])
	return out


func _lambda_body(e: Dictionary, inputs: Array, ret: Type, out: Dictionary) -> void:
	var seen := {}
	for i in e.params.size():
		var p: Dictionary = e.params[i]
		var t: Type = inputs[i] if i < inputs.size() else L.err_t
		if p.has("ty") and p.ty.get("s", "") != "var":
			var own := type_of(p.ty)
			if own.key != t.key and t.kind not in [ERR, HOLE] and own.kind != ERR:
				err(p, "Parametr %s tu má mít typ %s." % [p.name, show(t)], "The parameter %s must have the type %s." % [p.name, show(t)], "Typ smaž, pozná se sám.", "Remove the type, it is inferred.")
			t = own
		var repeated: bool = p.name == "_" and seen.has("_")
		if seen.has(p.name) and p.name != "_":
			err(p, "Parametr %s je tu dvakrát." % p.name, "The parameter %s is repeated." % p.name)
		seen[p.name] = true
		var v := declare("" if repeated else p.name, t, p)
		v.parameter = true
		v.by_ref = p.has("mode") and p.mode != "in"
		for k in p.get("parts", []).size():
			var part := Part.new()
			part.v = v
			part.i = k
			ctx.scopes[-1][p.parts[k]] = part
	var wanted: Type = ret if ret != null and ret.kind != VOID and not has_hole(ret) else null
	if e.has("e"):
		var n := expr(e.e, wanted)
		out.plain = e.e.k in STATEMENT_KINDS and not e.e.has("paren") or e.e.k == "throw_e"
		out.value = n.t.kind != VOID
		out.type = n.shape if n.shape != null else n.t
		out.firm = n.t
		if n.cv != null:
			out.literal = n
		_finish_value(n, ret, e.e, out)
		return
	ctx.void_lambda = ret != null and ret.kind == VOID
	var body := block(e.body)
	ctx.code.body = body
	ctx.code.height = body.h + 1
	var types := []
	for r in ctx.rets:
		if r != null:
			types.append(r.shape if r.shape != null else r.t)
	out.value = not types.is_empty() or ctx.rets.is_empty() and u == null
	out.plain = types.is_empty()
	out.type = L.common(types) if not types.is_empty() else L.hole_t
	if java and types.size() == 1:
		out.firm = ctx.rets.filter(func(r): return r != null)[0].t
	if out.type == null:
		out.type = L.err_t if silent == 0 else types[0]
	if ret != null and ret.kind != VOID and u != null:
		err(e, "Lambda na konci nic nevrací.", "The lambda can end without returning a value.", "Doplň return na každou cestu.", "Add a return to every path.")


## Výraz jako celé tělo lambdy nebo metody.
func _finish_value(n: Expr, ret: Type, at: Dictionary, out: Dictionary) -> void:
	if ret == null:
		return
	if ret.kind == VOID:
		if not out.plain and n.t.kind != ERR:
			err(at, "Výsledek výrazu se tu nedá použít.", "The value of this expression cannot be used here.", "Napiš volání metody nebo přiřazení.", "Write a method call or an assignment.")
		var run := Run.new()
		run.a = n
		run.l = at.l
		run.h = n.h + 1
		ctx.code.body = run
		ctx.code.height = run.h + 1
		return
	_answer = "" if n is Group else "Lambda" if at.k != "mref" else "Metoda"
	var value := copied(coerce(n, ret, at))
	_answer = ""
	ctx.code.value = value
	ctx.code.height = value.h + 1


## Tělo za odkaz na metodu: parametry se předají dál.
func _group_body(x: Arg, before: Expr, kept: Local, inputs: Array, ret: Type, out: Dictionary) -> void:
	var args := []
	for t: Type in inputs:
		var v := declare("", t, x.e)
		v.parameter = true
		var a := Arg.new()
		a.a = x.e
		a.e = x.e
		a.n = reach(v, ctx)
		args.append(a)
	if kept != null:
		before = reach(kept, ctx)            # až po parametrech, ty mají první místa
	var n: Expr
	if x.n != null:
		n = _call_group(x.n, before, args, x.e, out)
	else:
		n = _java_reference(x.e, before, args, ret, out)
	out.value = n.t.kind != VOID
	out.type = n.shape if n.shape != null else n.t
	out.firm = n.t
	out.plain = java or n.t.kind == VOID
	if not java and ret != null and ret.kind != VOID and L.conversion(n.t, ret) not in [SAME, SUB]:
		err(x.e, "Metoda vrací %s, ale tady je potřeba %s." % [show(n.t), show(ret)], "The method returns %s but %s is needed here." % [show(n.t), show(ret)])
		return
	_finish_value(n, ret, x.e, out)


func _call_group(g: Group, target: Expr, args: Array, at: Dictionary, out: Dictionary) -> Expr:
	var c := choose(g.methods, g.from, args, [], null, at)
	if c == null:
		return bad()
	out.method = c.m
	return call_node(c, target, args, at, g)


func _java_reference(e: Dictionary, before: Expr, args: Array, ret: Type, out: Dictionary) -> Expr:
	if e.s == "new" and before is TypeName:
		if before.of.kind == ARRAY:
			var made_array := NewArray.new()
			made_array.sizes = [args[0].n] if not args.is_empty() else []
			made_array.element = actual(before.of, e)
			return made(made_array, e, before.of, made_array.sizes)
		return construct_node(before.of, args, e, ret, before.of.args.is_empty())
	var from: Type = before.of if before is TypeName else before.t
	var methods := methods_of(from, e.s)
	if methods.is_empty():
		unknown_member(from, e.s, e, true)
		return bad()
	if not before is TypeName:
		var g := Group.new()
		g.from = from
		g.direct = before.has_meta("super")
		var picked := choose(methods, from, args, [], ret, e)
		if picked == null:
			return bad()
		out.method = picked.m
		return call_node(picked, before, args, e, g)
	var statics := methods.filter(func(m): return m.is_static)
	var own := methods.filter(func(m): return not m.is_static)
	if not args.is_empty() and not own.is_empty() and args[0].n.t.kind != ERR:
		var receiver: Type = args[0].n.t if L.sub(L.boxed(args[0].n.t), L.erase(from)) or args[0].n.t.kind == PRIM else from
		var rest := args.slice(1)
		var tried := attempt(func(): return choose(own, L.boxed(receiver), rest, [], ret, e))
		if tried[0] != null and not tried[1] and (statics.is_empty() or attempt(func(): return choose(statics, from, args, [], ret, e))[1]):
			out.method = tried[0].m
			return call_node(tried[0], coerce(args[0].n, L.boxed(receiver), e), rest, e, null)
	var c := choose(statics if not statics.is_empty() else own, from, args, [], ret, e)
	if c == null:
		return bad()
	if not c.m.is_static:
		err(e, "Metoda %s potřebuje objekt." % e.s, "The method %s needs an object." % e.s, "Před :: dej proměnnou s objektem.", "Put an object before ::.")
		return bad()
	out.method = c.m
	return call_node(c, null, args, e, null)


# ---------------------------------------------------------------- argumenty volání

## Uzel argumentu převedený na typ parametru.
func given(x: Arg, p: Type) -> Expr:
	if silent > 0 and x.kind in ["lambda", "loose", "target", "poly"]:
		var known := fitted(x, p)
		if not known.moved:
			trouble = trouble or known.wrong
			var n := Expr.new()
			n.t = known.t
			return n
	return _given_now(x, p)


func _given_now(x: Arg, p: Type) -> Expr:
	match x.kind:
		"lambda", "group":
			if p.kind == ERR:
				return bad()
			var sig := signature(p)
			if sig.is_empty():
				_not_function(x, p)
				return bad()
			if x.kind == "lambda":
				loosen(x.e, sig[0].size())
			if x.kind == "lambda" and x.e.params.size() != sig[0].size():
				lambda_size(x, sig[0].size())
				return bad()
			return closure(x, sig[0], sig[1], p, sig[2]).node
		"declared":
			var t: Type = p if x.e.ty.get("s", "") == "var" else type_of(x.e.ty)
			var v := declare(x.e.name if x.e.name != "_" else "", t, x.e)
			return _by_reference(fresh_place(v), true, x.a)
		"loose", "target", "poly":
			var n := operand(x.e, p)
			if n is Group or n is TypeName:
				return bad()
			return copied(coerce(n, p, x.a, not java))
	if x.mode != "":
		if x.n.t.kind == ERR:
			return x.n
		if x.n.local != null:
			var v: Local = x.n.local
			check_local_write(v, x.a)
			if x.mode == "out":
				mark_set(v)
			else:
				check_read(v, x.a)
		elif not x.n is Discard:
			check_write(x.n, x.a)
		return _by_reference(x.n, x.mode == "out", x.a)
	return copied(coerce(x.n, p, x.a, not java))


func _not_function(x: Arg, p: Type) -> void:
	if x.kind == "group" and x.n != null:
		var name: String = x.n.methods[0].name
		err(x.a, "Metodě %s chybí závorky." % name, "The method %s is missing its brackets." % name, "Napiš %s()." % name, "Write %s()." % name)
	else:
		err(x.a, "Lambda se nedá uložit jako %s." % show(p), "A lambda cannot be used as %s." % show(p), "Použij typ %s." % ("Function, Runnable nebo Predicate" if java else "Func nebo Action"), "Use the type %s." % ("Function, Runnable or Predicate" if java else "Func or Action"))


func _by_reference(to: Expr, out: bool, at: Dictionary) -> Expr:
	var r := RefArgument.new()
	r.to = to
	r.slot = new_slot()
	r.out = out
	return made(r, at, to.t, [to])


## Argumenty v pořadí parametrů i s výchozími hodnotami.
func placed(c: Choice, args: Array, at: Dictionary) -> Array:
	var m := c.m
	var out := []
	out.resize(m.params.size())
	var rest := []
	for i in args.size():
		var n := given(args[i], c.types[i])
		if not java and m.owner != null and m.owner.lib and m.name in ["Write", "WriteLine", "Append"] and n.t.name == "ulong":
			n = _tag(n, L.object_t, at)
		if c.spread and c.order[i] == m.params.size() - 1:
			rest.append(n)
		else:
			out[c.order[i]] = n
	for i in m.params.size():
		var p: Param = m.params[i]
		if out[i] == null and p.variadic:
			var v := Values.new()
			v.items = rest
			var t := L.subst(p.type, c.map)
			v.element = actual(t, at)
			out[i] = made(v, at, t, rest)
		elif out[i] == null and p.value != null:
			out[i] = p.value
	while m.owner != null and m.owner.lib and not out.is_empty() and out[-1] == null:
		out.pop_back()
	return out


# ---------------------------------------------------------------- volání

func result_type(m: Method, map: Dictionary) -> Type:
	var t := L.subst(m.ret, map)
	return L.upper(t) if t.kind == WILD else t


## Uzel volání vybrané metody. target je objekt před tečkou nebo null.
func call_node(c: Choice, target: Expr, args: Array, at: Dictionary, g: Group) -> Expr:
	var m := c.m
	var ret := result_type(m, c.map)
	if m.owner != null and m.owner.name == "Object" and m.name == "getClass" and target != null and java:
		ret = L.make(L.info("Class"), [L.wild("+", L.boxed(L.erase(target.t)))])
	var nodes := placed(c, args, at)
	if target != null and not m.is_static and m.owner != null and m.owner.name == "Object" and m.name in ["GetType", "getClass", "Equals", "equals"]:
		target = _tag(target, L.object_t, at)
	if java and target != null and m.owner != null and m.owner.lib and SOUGHT.has(m.name) and not nodes.is_empty() and m.params[0].type.key == "Object":
		nodes[0] = _sought(nodes[0], target.t, SOUGHT[m.name], at)
	for t in m.throws:
		raises(L.subst(t, c.map), at)
	var n: Call
	var kids := nodes.duplicate()
	if m.api != "":
		summons = summons or m.api == "World.summon"
		if not rt.api_available(m.api):
			err(at, "Volání %s ještě nemáš odemčené." % rt._api_label(m.api), "You have not unlocked %s yet." % rt._api_label(m.api), "Odemkneš ho v příběhu.", "You unlock it in the story.", "locked")
		n = CallGame.new()
		n.a = target if not m.is_static else null
	elif m.owner != null and m.owner.kind == "delegate":
		n = CallDelegate.new()
		n.a = target
	elif m.owner != null and m.owner.lib or m.fn.is_valid():
		n = _library_call(c, target, ret, at)
	elif m.local != null:
		n = CallLocal.new()
		n.home = frame_of(m.local.home, ctx)
	elif m.is_static:
		n = CallStatic.new()
		n.kind = static_home(m.owner, g.from if g != null else null, at)
		kids.append(n.kind)
	else:
		n = CallMethod.new()
		n.a = target
		n.direct = g != null and g.direct or not _is_virtual(m)
	if not java and not m.tparams.is_empty() and (m.owner == null or not m.owner.lib) and m.owner != null or m.local != null and not m.tparams.is_empty():
		nodes.push_front(_type_arguments(m, c, at))
	n.args = nodes
	n.method = m
	n.refs = args.any(func(x): return x.mode != "")
	kids.append(target)
	made(n, at, ret, kids)
	n.h += 2
	if java and not m.tparams.is_empty() and ret.kind == CLASS and not ret.args.is_empty():
		var open := {}
		for v: Type in m.tparams:
			if c.map.has("~" + v.key):
				open[v.key] = c.map["~" + v.key]
		var shape := L.subst(L.subst(m.ret, open), c.map)
		if has_hole(shape):
			n.shape = shape
	return n


func _sought(n: Expr, holder: Type, which: int, at: Dictionary) -> Expr:
	var home := L.as_super(holder, L.info("Map" if L.as_super(holder, L.info("Map")) != null else "Collection"))
	if home == null or which >= home.args.size() or home.args[which].key not in ["Long", "Short", "Byte"]:
		return n
	var s := Sought.new()
	s.a = n
	s.element = home.args[which]
	s.int_box = L.boxed(L.int_t)
	return made(s, at, n.t, [n])


func _is_virtual(m: Method) -> bool:
	if m.access == "private" and not m.is_abstract:
		return false
	return java or m.is_abstract or "virtual" in m.mods or "override" in m.mods or m.owner.kind == "interface"


func _library_call(c: Choice, target: Expr, ret: Type, at: Dictionary) -> CallLib:
	var m := c.m
	var n := CallLib.new()
	n.a = target if not m.is_static else null
	n.fn = m.fn
	n.unwrap = m.unwrap
	n.wrap = java and ret.key == "String" and m.name != "intern"
	var wanted := ret
	if not java and ret.key == "String" and n.a != null and n.a.t.kind == PRIM:
		wanted = n.a.t                       # (-5L).ToString("X") potřebuje vědět, jak je číslo široké
		if n.a.t.name == "ulong":
			n.a = _tag(n.a, L.object_t, at)
	elif m.tparams.size() == 1 and (m.ret.kind in [PRIM, VOID] or m.ret.key == "String" or m.ret.key == L.array(L.string_t).key):
		wanted = c.map.get(m.tparams[0].key, ret)
	if java and wanted.kind == VAR:
		wanted = L.erase(wanted)
	if java or not wanted.open:
		n.want = wanted
	else:
		n.extra = actual(wanted, at)
	return n


func _type_arguments(m: Method, c: Choice, at: Dictionary) -> Expr:
	var n := TypesOf.new()
	for v: Type in m.tparams:
		n.keys.append(v.key)
		n.kinds.append(actual(c.map.get(v.key, L.object_t), at))
	return made(n, at, L.object_t, n.kinds)


# ---------------------------------------------------------------- nové objekty

## new Typ(args). open = typové argumenty se mají odvodit (<> v Javě).
func construct_node(t: Type, args: Array, at: Dictionary, want: Type, open: bool) -> Expr:
	if t.kind != CLASS:
		if t.kind == VAR and not java:
			if not has_default_constructor(t):
				err(at, "Typ %s nemusí mít konstruktor bez parametrů." % t.name, "The type %s may not have a parameterless constructor." % t.name, "Přidej omezení where %s : new()." % t.name, "Add the constraint where %s : new()." % t.name)
			var made_new := NewObject.new()
			made_new.kind = actual(t, at)
			return made(made_new, at, t)
		if t.kind == TUPLE and args.size() == t.args.size():
			return coerce(expr({"k": "tuple", "items": args.map(func(x): return x.e), "names": t.names, "l": at.l, "c": at.c, "n": at.n}, t), t, at)
		if t.kind != ERR:
			err(at, "Typ %s nejde vytvořit přes new." % show(t), "The type %s cannot be created with new." % show(t))
		return bad()
	var info := t.info
	L.members(info)
	if info.is_abstract() or info.is_static() or info.kind in ["enum", "delegate"] and not (info.kind == "enum" and not java and args.is_empty()):
		_not_creatable(t, at)
		return bad()
	open = open and not info.tparams.is_empty()
	var ctors := info.ctors
	if ctors.is_empty():
		ctors = [default_constructor(info)]
	elif not java and L.is_value_info(info) and not ctors.any(func(m): return m.params.is_empty()):
		ctors = ctors + [default_constructor(info)]
	var c := choose(ctors, null if open else t, args, [], want, at, info.tparams.slice(info.borrowed) if open else [], info.self_type)
	if c == null:
		return bad()
	if c.m.access != "public" and not can_access(c.m.access, info, null):
		err(at, "Konstruktor třídy %s je soukromý." % info.name, "The constructor of %s is private." % info.name, "Použij metodu, která objekt vytvoří.", "Use a method that creates the object.")
	var out := t if not open else L.make(info, info.tparams.map(func(v): return _plain_argument(c.map.get(v.key, v if info.tparams.find(v) < info.borrowed else L.object_t))))
	for x in c.m.throws:
		raises(L.subst(x, c.map), at)
	var n := NewObject.new()
	n.method = c.m
	n.kind = actual(out, at)
	n.args = placed(c, args, at)
	n.refs = args.any(func(x): return x.mode != "")
	if info.home != null:
		_capture_class(n, info)
	if info.inner:
		n.outer = _given_outer if _given_outer != null else _outer_for(info, at)
	made(n, at, out, n.args + [n.outer])
	n.h += 3
	if open and java:
		n.shape = L.make(info, info.tparams.map(func(v): return c.map.get("~" + v.key, c.map.get(v.key, v))))
		if not has_hole(n.shape):
			n.shape = null
	return n


func _plain_argument(t: Type) -> Type:
	return t.args[0] if t.kind == WILD and not t.args.is_empty() else (L.object_t if t.kind == WILD else t)


func default_constructor(info: Info) -> Method:
	if not info.has_meta("plain"):
		var m := Method.new()
		m.name = info.name
		m.owner = info
		m.ctor = true
		m.ret = L.void_t
		info.set_meta("plain", m)
		if not info.lib:
			trash.append(m)
	return info.get_meta("plain")


func _not_creatable(t: Type, at: Dictionary) -> void:
	var name := t.info.name
	if t.info.kind == "interface":
		var hint := ["Vytvoř třídu, která ho provádí.", "Create a class that implements it."]
		var twins := {"List": "ArrayList", "Map": "HashMap", "Set": "HashSet", "Queue": "LinkedList", "Deque": "ArrayDeque", "IList": "List", "IDictionary": "Dictionary"}
		if twins.has(name) and t.info.lib:
			hint = ["Napiš new %s<>()." % twins[name] if java else "Napiš new %s<…>()." % twins[name], "Write new %s<>()." % twins[name] if java else "Write new %s<…>()." % twins[name]]
		err(at, "%s je rozhraní, objekt z něj vytvořit nejde." % name, "%s is an interface and cannot be created." % name, hint[0], hint[1])
	elif t.info.lib and absent(at, name):
		pass
	elif t.info.is_static():
		err(at, "Statickou třídu %s vytvořit nejde." % name, "The static class %s cannot be created." % name, "Volej rovnou %s.Metoda()." % name, "Call %s.Method() directly." % name)
	elif t.info.kind == "enum":
		err(at, "Výčet %s se přes new nevytváří." % name, "The enum %s is not created with new." % name, "Použij jeho hodnotu, například %s.%s." % [name, t.info.constants[0] if not t.info.constants.is_empty() else "X"], "Use one of its values, for example %s.%s." % [name, t.info.constants[0] if not t.info.constants.is_empty() else "X"])
	else:
		err(at, "Třída %s je abstraktní, objekt z ní vytvořit nejde." % name, "The class %s is abstract and cannot be created." % name, "Vytvoř objekt její podtřídy.", "Create an object of its subclass.")


## Místní třída si při vzniku objektu uloží proměnné okolní metody. Které to jsou, se ví až po přeložení třídy.
func _capture_class(n: NewObject, info: Info) -> void:
	waiting.append([info, n, ctx])
	if info.complete:
		finish_captures(info)


## Uzly zachycených proměnných místní třídy, jakmile je celá přeložená.
func finish_captures(info: Info) -> void:
	info.complete = true
	for entry in waiting:
		if entry[0] == info:
			for v: Local in info.captured:
				if is_inside(v, entry[2]):
					entry[1].caps.append([v, reach(v, entry[2])])
	waiting = waiting.filter(func(entry): return entry[0] != info)


func is_inside(v: Local, c: Context) -> bool:
	while c != null:
		if v.home == c:
			return true
		c = c.parent if c.kind != "method" else (c.info.home if c.info != null else null)
	return false


## Objekt vnější třídy pro novou vnitřní třídu Javy.
func _outer_for(info: Info, at: Dictionary) -> Expr:
	var hops := 0
	var seen := ctx.info
	while seen != null:
		if seen == info.outer or info.outer != null and L.as_super(seen.self_type, info.outer) != null:
			if ctx.is_static or _static_between(ctx.info, hops):
				break
			return outer_this(hops)
		seen = seen.outer
		hops += 1
	if info.home != null:
		return This.new() if not ctx.is_static else null
	var owner := ["třídy " + info.outer.name, info.outer.name] if info.outer.name != "" else ["hlavního programu", "the main program"]
	err(at, "Vnitřní třída %s potřebuje objekt %s." % [info.name, owner[0]], "The inner class %s needs an object of %s." % [info.name, owner[1]],
		"Přidej třídě %s slovo static." % info.name, "Mark the class %s as static." % info.name)
	return null


func _static_between(info: Info, hops: int) -> bool:
	for i in hops:
		if not info.inner:
			return true
		info = info.outer
	return false


func outer_this(hops: int) -> Expr:
	if hops == 0:
		return This.new()
	var n := Outer.new()
	n.hops = hops
	n.h = 1
	return n


# ---------------------------------------------------------------- co doplní potomci

func unknown_member(_t: Type, _name: String, _at: Dictionary, _call: bool) -> void:
	pass


func can_access(_access: String, _owner: Info, _t: Type) -> bool:
	return true


func check_write(_n: Expr, _at: Dictionary) -> void:
	pass


func check_local_write(_v: Local, _at: Dictionary) -> void:
	pass


func check_read(_v: Local, _at: Dictionary) -> void:
	pass


func raises(_t: Type, _at: Dictionary) -> void:
	pass

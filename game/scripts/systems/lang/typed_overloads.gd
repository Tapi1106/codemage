extends "res://scripts/systems/lang/typed_convert.gd"
## Výběr metody podle argumentů a odvození typových argumentů, i z těla lambdy a z místa, kam výsledek patří.

const TARGETED := ["lambda", "mref", "list"]
const PLAIN := ["arg", "name", "lit", "text", "char", "bool", "null", "call", "member", "index", "bin", "un", "lambda", "param", "tern", "cast", "new", "list", "mref", "this"]     ## výrazy, které nezakládají proměnné
const MAX_WORK := 10000         ## kolik výrazů smí překlad projít jen na zkoušku, než program odmítne


class Arg extends RefCounted:
	var a := {}                     ## místo pro hlášku
	var e := {}                     ## výraz
	var n: Expr = null              ## hotový uzel, null = potřebuje znát typ parametru
	var kind := ""                  ## lambda, group, loose, target, poly
	var mode := ""
	var name := ""


class Choice extends RefCounted:
	var m: Method
	var map := {}
	var spread := false
	var order: Array = []           ## argument -> parametr
	var types: Array = []           ## argument -> typ parametru po dosazení
	var missing := ""               ## proč metoda nesedí
	var given: Array = []           ## argumenty, se kterými se zkoušela
	var sick := false               ## tělo lambdy s těmihle typy parametrů nejde přeložit
	var weak: Array = []            ## [typ parametru, typ argumentu] odhady, které platí, až když nic lepšího není


var _outer: Array = []          ## [jméno, typ, vždy] parametry lambd, ve kterých se zrovna překládá
var _sick := false
var _last_try: Choice = null    ## poslední metoda, které argumenty neseděly


# ---------------------------------------------------------------- argumenty

func arguments(list: Array) -> Array:
	var out := []
	for item in list:
		var x := Arg.new()
		x.a = item.e
		x.e = item.e
		x.mode = item.get("mode", "")
		x.name = item.get("name", "")
		if x.mode == "in":
			x.mode = ""
		if x.mode == "out" and x.e.k == "decl_e":
			x.kind = "declared"
		elif x.e.k == "lambda":
			x.kind = "lambda"
		elif _needs_target(x.e):
			x.kind = "group" if x.e.k == "mref" else "target"
		elif java and _is_poly(x.e):
			_try_poly(x)
		else:
			var known: Dictionary = x.e.get("poly", {}).get(_types_key(x.e) + "#", {}) if java and x.mode == "" and x.e.k in ["call", "new"] else {}
			if not known.is_empty() and known.shape != null and not known.wrong and not known.moved:
				_stand_in(x, known)
				out.append(x)
				continue
			x.n = operand(x.e) if x.mode != "out" or x.e.k != "name" else place(x.e, false)
			if x.mode != "":
				_check_reference(x)
			elif x.n is Group:
				x.kind = "group"
			elif x.n is TypeName:
				err(x.a, "Jméno typu %s není hodnota." % show(x.n.of), "The type name %s is not a value." % show(x.n.of), "Vytvoř objekt: new %s(…)." % show(x.n.of), "Create an object: new %s(…)." % show(x.n.of))
				x.n = bad()
			elif x.n.shape != null:
				x.kind = "loose"
		out.append(x)
	return out


## Volání obecné metody Javy s lambdou bez typů: Comparator.comparing(x -> x.cena). Typ x může přijít až z okolí.
func _is_poly(e: Dictionary) -> bool:
	if not e.k in ["call", "new"] or not e.has("args"):
		return false
	if not e.has("is_poly"):
		e.is_poly = _call_depth(e) > 3 or e.args.any(func(item): return item.e.k == "lambda" and item.e.params.any(func(p): return not p.has("ty")) or item.e.k == "mref" or _is_poly(item.e))
	return e.is_poly


## Kolik volání je v sobě: hluboká se nejdřív jen zkusí, aby se nepřekládala pro každou úroveň znovu.
func _call_depth(e: Dictionary) -> int:
	if not e.k in ["call", "new"] or not e.has("args"):
		return 0
	if not e.has("depth"):
		e.depth = 1 + e.args.reduce(func(most, item): return maxi(most, _call_depth(item.e)), 0)
	return e.depth


func _try_poly(x: Arg) -> void:
	var known := poly_type(x.e, null)
	if known.wrong:
		x.kind = "poly"
		return
	if known.shape != null or silent > 0 and not known.moved:
		_stand_in(x, known)
	else:
		x.n = operand(x.e)


## Ve zkoušce a u typu, který ještě upřesní okolí, stačí místo uzlu jeho typ.
func _stand_in(x: Arg, known: Dictionary) -> void:
	x.kind = "loose" if known.shape != null else ""
	x.n = Expr.new()
	x.n.t = known.t
	x.n.shape = known.shape


## Typ výrazu pro daný cíl: {t, shape, wrong}. Pamatuje se, aby se vnořená volání nepřekládala pořád dokola.
func poly_type(e: Dictionary, goal: Type) -> Dictionary:
	var memo: Dictionary = e.get_or_add("poly", {})
	var key := _types_key(e) + "#" + (goal.id if goal != null else "")
	if not memo.has(key):
		memo[key] = _tested(func(): return operand(e, goal))
	return memo[key]


## Vyzkouší výraz a vrátí {t, shape, wrong, moved}. moved = přiřazuje do proměnných, takže se zkouška nedá přeskočit.
func _tested(work: Callable) -> Dictionary:
	var moved := [false]
	var out := attempt(func():
		var before: Variant = u.duplicate() if u is Dictionary else u
		var n: Expr = work.call()
		moved[0] = u != before
		return n)
	var n: Expr = out[0]
	return {"t": n.t, "shape": n.shape, "moved": moved[0], "wrong": out[1] or n is TypeName or n is Group or n.t == null or n.t.kind == ERR}


## Hotový argument pro parametr typu p, ve zkoušce jen jednou pro každý typ.
func fitted(x: Arg, p: Type) -> Dictionary:
	var memo: Dictionary = x.e.get_or_add("fitted", {})
	var key := _types_key(x.e) + "#" + p.id
	if not memo.has(key):
		memo[key] = _tested(func(): return _given_now(x, p))
	return memo[key]


## VIRTUAL: uzel argumentu převedený na typ parametru.
func _given_now(_x: Arg, _p: Type) -> Expr:
	return null


## Typy parametrů okolních lambd, na kterých výraz závisí.
func _types_key(e: Dictionary) -> String:
	if _outer.is_empty():
		return ""
	var used := _names_in(e)
	var key := ""
	for entry in _outer:
		if entry[2] or used.has(entry[0]):
			key += entry[0] + ":" + entry[1] + ","
	return key


## Jména použitá ve výrazu. "*" = výraz zakládá i vlastní proměnné.
func _names_in(e: Dictionary) -> Dictionary:
	if not e.has("names_in"):
		var out := {}
		_gather_names(e, out, true)
		e.names_in = out
	return e.names_in


func _gather_names(v: Variant, out: Dictionary, first := false) -> void:
	if v is Array:
		for item in v:
			_gather_names(item, out)
		return
	if not v is Dictionary:
		return
	if not first and v.get("k", "") in ["lambda", "call"]:
		out.merge(_names_in(v))
		return
	if v.has("k") and not v.k in PLAIN:
		out["*"] = true
	if v.get("k", "") == "name":
		out[v.s] = true
	for key in v:
		if not key in ["memo", "poly", "fitted", "names_in"]:
			_gather_names(v[key], out)


## Zapíše parametry lambdy mezi okolní, vrátí předchozí počet.
func enter_types(e: Dictionary, inputs: Array) -> int:
	var before := _outer.size()
	var always := _names_in(e).has("*")
	for i in mini(e.get("params", []).size(), inputs.size()):
		for name in [e.params[i].name] + e.params[i].get("parts", []):
			_outer.append([name, inputs[i].id, always])
	return before


func leave_types(before: int) -> void:
	_outer.resize(before)


## Výraz, který bez typu z okolí nedává smysl.
func _needs_target(e: Dictionary) -> bool:
	if e.k in TARGETED or e.k in ["new", "default"] and not e.has("ty"):
		return true
	if e.k == "tern":
		return _needs_target(e.b) or _needs_target(e.d) or not java and "null" in [e.b.k, e.d.k]
	return e.k == "switch_e" and e.arms.any(func(arm): return arm.has("e") and _needs_target(arm.e))


## VIRTUAL: místo, do kterého jde zapsat.
func place(_e: Dictionary, _reading: bool) -> Expr:
	return null


func _check_reference(x: Arg) -> void:
	if x.n.t.kind == ERR:
		return
	if not x.n is Place or x.n is PropertyAt:
		err(x.a, "Za %s patří proměnná." % x.mode, "%s needs a variable." % x.mode, "Ulož hodnotu do proměnné a předej ji.", "Store the value in a variable and pass that.")
		x.n = bad()


## Zkusí práci bez hlášek. Vrátí [výsledek, jestli se něco pokazilo]. Stav proměnných zůstane, jaký byl.
func attempt(work: Callable) -> Array:
	var saved := [trouble, u, split, _statement_failed, yes, no]
	silent += 1
	trouble = false
	_statement_failed = false
	var out: Variant = work.call()
	var wrong := trouble
	silent -= 1
	trouble = saved[0]
	u = saved[1]
	split = saved[2]
	_statement_failed = saved[3]
	yes = saved[4]
	no = saved[5]
	return [out, wrong]


# ---------------------------------------------------------------- funkční typy

## Podpis delegátu nebo funkčního rozhraní: [typy parametrů, typ výsledku, Method], prázdné pole = typ není funkční.
func signature(t: Type) -> Array:
	if t.kind != CLASS:
		return []
	var info := t.info
	L.members(info)
	if info.kind == "delegate":
		var m: Method = info.methods["Invoke"][0]
		return _signature_of(m, L.mapping(t))
	if not java or info.kind != "interface":
		return []
	if info.single == null:
		info.single = _single_method(info)
	if info.single is bool:
		return []
	var sup := L.as_super(t, info.single.owner)
	return _signature_of(info.single, L.mapping(sup if sup != null else t))


func _signature_of(m: Method, map: Dictionary) -> Array:
	var clean := {}
	for key in map:
		var x: Type = map[key]
		clean[key] = x if x.kind != WILD else (x.args[0] if not x.args.is_empty() else L.object_t)
	return [m.params.map(func(p): return L.subst(p.type, clean)), L.subst(m.ret, clean), m]


func _single_method(info: Info) -> Variant:
	var found := []
	var hidden := []
	var queue := [info]
	while not queue.is_empty():
		var i: Info = queue.pop_front()
		L.members(i)
		for name in i.methods:
			for m: Method in i.methods[name]:
				if m.is_static or m in hidden or name in ["equals", "hashCode", "toString"]:
					continue
				hidden.append_array(m.over)
				if m.is_abstract and not found.any(func(f): return f.name == m.name and f.params.size() == m.params.size()):
					found.append(m)
				elif not m.is_abstract:
					found = found.filter(func(f): return not (f.name == m.name and f.params.size() == m.params.size()))
		for parent: Type in i.ifaces:
			queue.append(parent.info)
	return found[0] if found.size() == 1 else false


func has_hole(t: Type) -> bool:
	return L.has_hole(t)


## Co vrací tělo lambdy nebo metoda, když jsou vstupy těchto typů: {type, value, plain, wrong}.
func body_info(x: Arg, inputs: Array) -> Dictionary:
	var memo: Dictionary = x.e.get_or_add("memo", {})
	var key := _types_key(x.e) + "|"
	for t: Type in inputs:
		key += t.id + ","
	if not memo.has(key):
		var out := attempt(func(): return closure(x, inputs, null, null, null))
		var info: Dictionary = out[0]
		info.wrong = out[1]
		info.inputs = inputs
		info.key = _types_key(x.e)
		memo[key] = info
	return memo[key]


## VIRTUAL: přeloží lambdu nebo odkaz na metodu. ret = null jen zjistí typ výsledku.
func closure(_x: Arg, _inputs: Array, _ret: Type, _goal: Type, _m: Method) -> Dictionary:
	return {}


## Hodí se lambda nebo odkaz na metodu do parametru typu p?
## delegate { … } bez závorek se hodí k jakýmkoli parametrům.
func loosen(e: Dictionary, count: int) -> void:
	if e.has("loose"):
		e.params = []
		for i in count:
			e.params.append({"k": "param", "l": e.l, "c": e.c, "n": 1, "name": "_"})


func _function_fits(x: Arg, p: Type) -> bool:
	if p.kind in [HOLE, ERR]:
		return true
	var sig := signature(p)
	if sig.is_empty():
		return not java and p.kind == CLASS and p.info.name == "Delegate"
	if x.kind == "lambda":
		loosen(x.e, sig[0].size())
		if x.e.params.size() != sig[0].size():
			return false
		for i in x.e.params.size():
			if x.e.params[i].has("ty") and x.e.params[i].ty.get("s", "") != "var":
				var own: Array = attempt(func(): return type_of(x.e.params[i].ty))
				if own[0].kind != ERR and not has_hole(sig[0][i]) and own[0].key != sig[0][i].key:
					return false
	if sig[0].any(has_hole):
		return true
	var info := body_info(x, sig[0])
	if info.wrong:
		_sick = true
		return x.kind == "lambda"
	if sig[1].kind == VOID:
		return info.plain
	if not info.value:
		return false
	return has_hole(sig[1]) or info.type.kind == HOLE or L.conversion(info.type, sig[1]) != NO \
		or not java and info.get("literal") != null and convertible(info.literal, sig[1]) != NO


# ---------------------------------------------------------------- odvození typových argumentů

## Doplní do map typy za vars. Vrátí false, když nejdou zjistit.
func _infer(m: Method, vars: Array, args: Array, choice: Choice, want: Type, result: Type) -> bool:
	var bounds := {}
	for v: Type in vars:
		if not choice.map.has(v.key):
			bounds[v.key] = {"eq": [], "lo": [], "up": []}
	if bounds.is_empty():
		return true
	var pending := []
	for i in args.size():
		var x: Arg = args[i]
		var p := _parameter_type(m, choice, i)
		if not p.open:
			continue
		if x.n != null and x.kind == "":
			L.infer(p, x.n.t, 0 if x.mode != "" else 1, bounds)
		elif x.kind != "declared":
			pending.append([x, p])
		elif x.e.ty.get("s", "") != "var":
			L.infer(p, attempt(func(): return type_of(x.e.ty))[0], 0, bounds)
	if java and want != null and want.kind not in [VOID, HOLE, ERR] and result != null:
		L.infer(L.subst(result, choice.map), want, -1, bounds)
	while not pending.is_empty():
		var left := []
		for item in pending:
			if not _infer_from(item[0], item[1], bounds, choice, false):
				left.append(item)
		if left.size() == pending.size():
			if _use_estimates(choice, bounds):
				continue
			if java:
				for item in left:
					_infer_from(item[0], item[1], bounds, choice, true)
			break
		pending = left
	_use_estimates(choice, bounds)
	for v: Type in vars:
		if choice.map.has(v.key):
			continue
		var t := L.solve(v, bounds)
		if t != null and java and bounds[v.key].eq.is_empty() and bounds[v.key].has("open") and not v.bounds.is_empty():
			t = bounds[v.key].open               # TreeMap::new dostane typy podle meze M extends Map<K, D>
		if t != null and has_hole(t):
			t = _refined(t, _bound_of(v, choice.map, bounds))
		if t == null:
			if not java:
				choice.missing = v.name
				return false
			t = _bound_of(v, choice.map, bounds)
			choice.map["?" + v.key] = true
		if bounds[v.key].eq.is_empty():
			choice.map["~" + v.key] = bounds[v.key].get("open", L.hole_t)       # typ může okolí ještě změnit
		choice.map[v.key] = t
	return true


## Použije odložené odhady: List.of(1, 2) je List<Integer>, když okolí nechce něco jiného.
func _use_estimates(choice: Choice, bounds: Dictionary) -> bool:
	if choice.weak.is_empty():
		return false
	for item in choice.weak:
		var guess := {}
		for key in bounds:
			guess[key] = {"eq": [], "lo": [], "up": []}
		L.infer(item[0], item[1], 1, guess)
		for key in bounds:
			for t: Type in guess[key].eq:
				bounds[key]["eq" if t.kind == WILD else "lo"].append(t)
			bounds[key].lo.append_array(guess[key].lo)
			bounds[key].up.append_array(guess[key].up)
	choice.weak.clear()
	return true


func _bound_of(v: Type, map: Dictionary, bounds: Dictionary) -> Type:
	if v.bounds.is_empty():
		return L.object_t
	var out := L.subst(v.bounds[0], map.merged(_solved(bounds)))
	return L.erase(out) if out.args.any(func(x): return x.kind == HOLE or x.kind == VAR and x.key == v.key) else out


## Doplní neznámé argumenty typu podle typu, na který se má dát převést.
func _refined(t: Type, goal: Type) -> Type:
	if t.kind != CLASS or t.args.is_empty():
		return t if t.kind != HOLE else goal
	var bounds := {}
	for v: Type in t.info.tparams:
		bounds[v.key] = {"eq": [], "lo": [], "up": []}
	if goal != null:
		L.infer(t.info.self_type, goal, -1, bounds)
	var args := []
	for i in t.args.size():
		var x: Type = t.args[i]
		if x.kind == HOLE:
			x = L.solve(t.info.tparams[i], bounds)
			if x == null:
				x = L.object_t
		elif has_hole(x):
			x = _refined(x, null)
		args.append(x)
	return L.make(t.info, args)


## firm: proměnná omezená jen shora zůstane dírou, konkrétní typ jí dá až argument.
func _solved(bounds: Dictionary, firm := false) -> Dictionary:
	var out := {}
	for key in bounds:
		if firm and bounds[key].eq.is_empty() and bounds[key].lo.is_empty():
			out[key] = L.hole_t
			continue
		var v := Type.new()
		v.key = key
		var t := L.solve(v, bounds)
		out[key] = t if t != null else L.hole_t
	return out


func _infer_from(x: Arg, p: Type, bounds: Dictionary, choice: Choice, force: bool) -> bool:
	var nested := x.kind in ["loose", "target", "poly"]
	var goal := L.subst(p, _solved(bounds, nested))
	if nested:
		var known := poly_type(x.e, goal)
		if known.wrong:
			return x.kind != "poly" or force
		_learn(p, known.t, known.shape, bounds, choice)
		return true
	var open := signature(p)
	var closed := signature(goal)
	if open.is_empty() or closed.is_empty():
		return true
	var inputs: Array = closed[0]
	if x.kind == "lambda" and x.e.params.size() == inputs.size():
		inputs = inputs.duplicate()
		for i in inputs.size():
			if x.e.params[i].has("ty") and x.e.params[i].ty.get("s", "") != "var":
				inputs[i] = attempt(func(): return type_of(x.e.params[i].ty))[0]
				L.infer(open[0][i], inputs[i], 0, bounds)
	if inputs.any(has_hole):
		if x.kind == "group" and java and _infer_receiver(x, open, inputs, bounds):
			return true
		if not force:
			return false
		inputs = inputs.map(func(t): return _filled(t))
	var info := body_info(x, inputs)
	if info.has("value") and info.value and info.type != null and not (info.wrong and x.kind == "group"):
		_learn(open[1], info.get("firm", info.type), info.type, bounds, choice)
	return true


## Co o hledaných typech říká výraz typu t. shape je totéž s dírami místo typů, které ještě může určit okolí.
func _learn(p: Type, t: Type, shape: Type, bounds: Dictionary, choice: Choice) -> void:
	L.infer(p, shape if shape != null else t, 1, bounds)
	if shape != null and has_hole(shape):
		choice.weak.append([p, t])


## Comparator.comparing(Kniha::getCena): typ před :: řekne, jaký je vstup.
func _infer_receiver(x: Arg, open: Array, inputs: Array, bounds: Dictionary) -> bool:
	if inputs.is_empty():
		return false
	var before: Array = attempt(func(): return operand(x.e.a))
	if not before[0] is TypeName or before[0].of.kind != CLASS or not before[0].of.info.tparams.is_empty() and before[0].of.args.is_empty() or x.e.s == "new":
		return false
	var methods := methods_of(before[0].of, x.e.s)
	if methods.any(func(m): return m.is_static and m.params.size() == inputs.size()):
		var m: Method = methods.filter(func(o): return o.is_static and o.params.size() == inputs.size())[0]
		for i in inputs.size():
			L.infer(open[0][i], m.params[i].type, -1, bounds)
	elif not methods.is_empty():
		L.infer(open[0][0], before[0].of, 1, bounds)
	else:
		return false
	var again := signature_inputs(open[0], bounds)
	if again.any(has_hole):
		return false
	var info := body_info(x, again)
	if info.has("value") and info.value and not info.wrong:
		L.infer(open[1], info.type, 1, bounds)
	return true


func signature_inputs(types: Array, bounds: Dictionary) -> Array:
	var map := _solved(bounds)
	return types.map(func(t): return L.subst(t, map))


func _filled(t: Type) -> Type:
	if t.kind == HOLE:
		return L.object_t
	return _refined(t, null) if has_hole(t) else t


# ---------------------------------------------------------------- výběr

## Metody typu se jménem name, i zděděné. Přepsaná metoda se vynechá.
func methods_of(t: Type, name: String) -> Array:
	var out := []
	if t.kind == VAR:
		for b: Type in t.bounds:
			out.append_array(methods_of(b, name))
		if t.bounds.is_empty():
			out = methods_of(L.object_t, name)
		return out
	var info := L.info_of(t)
	if info == null:
		return out
	_collect(info, name, out, {})
	if not java and info.kind == "enum":
		_collect(L.info("Enum"), name, out, {})
	if info.kind == "interface" or info.kind == "delegate":
		_collect(L.object_t.info, name, out, {})
	return out


func _collect(info: Info, name: String, out: Array, seen: Dictionary) -> void:
	if seen.has(info):
		return
	seen[info] = true
	L.members(info)
	for m: Method in info.methods.get(name, []):
		if m.is_static and info.kind == "interface" and seen.size() > 1:     # statické metody rozhraní se nedědí
			continue
		if not out.any(func(o): return m in o.over or o.owner != m.owner and same_signature(o, m)):
			out.append(m)
	if info.base != null:
		_collect(info.base.info, name, out, seen)
	for i: Type in public_faces(info):
		_collect(i.info, name, out, seen)


## Rozhraní, jejichž členy jsou vidět i na samotném typu. Pole C# metody a Count z IList skrývá.
func public_faces(info: Info) -> Array:
	return [] if not java and info.lib and info.name == "Array" else info.ifaces


func same_signature(a: Method, b: Method) -> bool:
	if a.params.size() != b.params.size() or a.is_static != b.is_static:
		return false
	for i in a.params.size():
		if a.params[i].mode != b.params[i].mode or L.erase(a.params[i].type).key != L.erase(b.params[i].type).key:
			return false
	return true


## Dosazení typových argumentů třídy, na které se metoda volá.
func _receiver_map(m: Method, from: Type) -> Dictionary:
	return member_map(m.owner, from)


func member_map(owner: Info, from: Type) -> Dictionary:
	if from == null or owner == null or owner.tparams.is_empty():
		return {}
	if from.kind == ARRAY and not java:
		return {owner.tparams[0].key: from.args[0]} if owner.tparams.size() == 1 else {}
	var sup := L.as_super(L.upper(from), owner)
	if sup == null:
		return {}
	var out := L.mapping(sup)
	if java and sup.args.is_empty():
		for v: Type in owner.tparams:            # surový typ
			out[v.key] = L.erase(v)
	return out


func _parameter_type(m: Method, choice: Choice, i: int) -> Type:
	var at: int = choice.order[i]
	var t: Type = m.params[at].type
	if choice.spread and at == m.params.size() - 1:
		t = t.args[0]
	return L.subst(t, choice.map)


## Zkusí metodu. phase 0 = bez obalů Javy, 1 = s obaly, 2 = s proměnným počtem argumentů.
func _applicable(m: Method, from: Type, args: Array, targs: Array, want: Type, phase: int, vars: Array, result: Type) -> Choice:
	var c := Choice.new()
	c.m = m
	c.spread = phase == 2
	var n := args.size()
	if n < m.least or (n > m.params.size() and not c.spread):
		return null
	if c.spread and not m.variadic():
		return null
	for i in n:
		var at := i
		if args[i].name != "":
			at = m.params.find_custom(func(p): return p.name == args[i].name)
			if at < 0:
				return null
		at = mini(at, m.params.size() - 1)
		if at in c.order and not (c.spread and at == m.params.size() - 1):
			return null
		c.order.append(at)
		if m.params[at].mode != args[i].mode and not (m.params[at].mode == "in" and args[i].mode == ""):
			return null
	for i in m.params.size():
		if not i in c.order and not m.params[i].optional and (not m.params[i].variadic or not c.spread):
			return null
	c.map = _receiver_map(m, from)
	if not targs.is_empty():
		if targs.size() != vars.size():
			return null
		for i in vars.size():
			c.map[vars[i].key] = targs[i]
	elif not vars.is_empty() and not _infer(m, vars, args, c, want, result):
		return c
	for i in n:
		var p := _parameter_type(m, c, i)
		if java and p.kind == WILD:
			p = L.lower(p)
		c.types.append(p)
		_sick = false
		if not _fits(args[i], p, phase):
			c.given = args
			if args[i].kind != "lambda" or _last_try == null or not is_same(_last_try.given, args) or signature(p).is_empty() or signature(p)[0].size() == args[i].e.params.size():
				_last_try = c
			return null
		c.sick = c.sick or _sick
	for v: Type in vars:
		var t: Type = c.map[v.key]
		if not L.allowed(v, t, c.map) and not c.map.has("?" + v.key) or "new" in v.rules and not has_default_constructor(t):
			c.missing = "!" + v.name
			return c
	return c


func _fits(x: Arg, p: Type, phase: int) -> bool:
	if x.mode != "":
		if x.kind == "declared":
			return x.e.ty.get("s", "") == "var" or attempt(func(): return type_of(x.e.ty))[0].key == p.key
		return x.n.t.kind in [ERR, HOLE] or x.n.t.key == p.key
	match x.kind:
		"lambda", "group":
			return _function_fits(x, p)
		"target":
			if x.e.k == "list":
				return p.kind == ARRAY or p.kind in [HOLE, ERR] or p.kind == CLASS and p.info.kind != "enum" and p.key not in ["String", "Object"]
			if x.e.k == "tern" or x.e.k == "switch_e":
				return not fitted(x, p).wrong
			return true
		"poly":
			return true
		"loose":
			return p.kind in [HOLE, ERR] or L.conversion(x.n.shape, p) != NO or L.conversion(x.n.t, p) != NO
	if java:
		var kind := L.conversion(x.n.t, p)
		return kind != NO and (phase > 0 or kind in [SAME, SUB, NUM])
	return convertible(x.n, p) != NO


## Vybere metodu, nebo nahlásí, proč žádná nesedí. vars a result: u konstruktoru odvození typů třídy.
func choose(methods: Array, from: Type, args: Array, targs: Array, want: Type, at: Dictionary, vars: Variant = null, result: Type = null) -> Choice:
	var found := []
	var failed: Choice = null
	for phase in ([0, 1, 2] if java else [1, 2]):
		for m: Method in methods:
			var c := _applicable(m, from, args, targs, want, phase, vars if vars != null else m.tparams, result if result != null else m.ret)
			if c != null and c.missing != "":
				failed = c
			elif c != null and not found.any(func(o): return o.m == m):
				found.append(c)
		if java and not found.is_empty():
			break
	if found.is_empty():
		_no_match(methods, from, args, targs, failed, at, vars)
		return null
	if not java and found.size() > 1:
		found = _nearest(found.filter(func(c): return not c.sick) if found.any(func(c): return not c.sick) else found)
	if found.size() == 1:
		return found[0]
	var best := _best(found, args, at)
	if not java and best.m.owner.lib and best.m.name in ["Join", "Concat"] and _torn(best, found, args):
		err(at, "Není jasné, kterou metodu %s zavolat: pole jde vzít jako object[] i jako posloupnost." % best.m.name, "It is not clear which method %s to call: the array fits both object[] and a sequence." % best.m.name, "Převeď prvky na text: pole.Select(x => x.ToString()).", "Turn the items into text: array.Select(x => x.ToString()).")
	return best


## C#: metody napsané v potomkovi mají přednost před metodami předka. Přepsaná metoda patří předkovi.
func _nearest(found: Array) -> Array:
	var homes := found.map(func(c): return _declared_in(c.m))
	var out := []
	for i in found.size():
		if homes[i] == null or homes[i].lib or not homes.any(func(h): return h != null and not h.lib and h != homes[i] and L.as_super(h.self_type, homes[i]) != null):
			out.append(found[i])
	return out


func _declared_in(m: Method) -> Info:
	for o: Method in m.over:
		if o.over.is_empty() and o.owner.kind != "interface":
			return o.owner
	return m.owner


func _best(found: Array, args: Array, at: Dictionary) -> Choice:
	for c: Choice in found:
		if found.all(func(o): return is_same(o, c) or _better(c, o, args) > 0):
			return c
	var best: Choice = found[0]
	for c: Choice in found:
		if _better(c, best, args) > 0:
			best = c
	var rivals := found.filter(func(o): return not is_same(o, best) and _better(best, o, args) == 0 and o.m.owner == best.m.owner)
	if not rivals.is_empty() and not best.m.owner.lib and args.all(func(x): return x.kind == ""):
		err(at, "Není jasné, kterou metodu %s zavolat." % best.m.name, "It is not clear which method %s to call." % best.m.name, "Přetypuj argument na typ, který chceš.", "Cast the argument to the type you want.")
	return best


## Pole objektů v string.Join a Concat: C# nerozhodne mezi params object[] a IEnumerable<T>.
func _torn(best: Choice, found: Array, args: Array) -> bool:
	return args.back().n != null and args.back().n.t.kind == ARRAY and found.any(func(o):
		return not is_same(o, best) and not o.spread and not best.spread and o.types.size() == best.types.size() and o.types[-1].key != best.types[-1].key and _better_type(args.back(), best.types[-1], o.types[-1]) == 0)


## 1 = a je lepší, -1 = b je lepší, 0 = nerozhodně.
func _better(a: Choice, b: Choice, args: Array) -> int:
	var wins := 0
	var losses := 0
	for i in args.size():
		var c := _better_type(args[i], a.types[i], b.types[i])
		wins += int(c > 0)
		losses += int(c < 0)
	if wins > 0 and losses == 0:
		return 1
	if losses > 0 and wins == 0:
		return -1
	if wins > 0 or java and a.spread and not a.m.owner.lib and range(args.size()).any(func(i): return a.types[i].key != b.types[i].key):
		return 0
	for score in [int(b.spread) - int(a.spread), mini(b.m.tparams.size(), 1) - mini(a.m.tparams.size(), 1), b.m.params.size() - a.m.params.size() if a.spread == b.spread and not a.spread else a.m.params.size() - b.m.params.size()]:
		if score != 0:
			return signi(score)
	for i in args.size():                        # obecný parametr T prohraje s konkrétním typem
		var x: Type = a.m.params[a.order[i]].type
		var y: Type = b.m.params[b.order[i]].type
		if x.open != y.open:
			return 1 if y.open else -1
		if (x.kind == VAR) != (y.kind == VAR):
			return 1 if y.kind == VAR else -1
	return 1 if a.m.owner != b.m.owner and L.as_super(a.m.owner.self_type, b.m.owner) != null else 0


func _better_type(x: Arg, p: Type, q: Type) -> int:
	if p.key == q.key:
		return 0
	if x.kind in ["lambda", "group"]:
		return _better_function(x, p, q)
	if x.n != null and x.n.t.key in [p.key, q.key] and not java:
		return 1 if x.n.t.key == p.key else -1
	var forward := L.conversion(p, q)
	var back := L.conversion(q, p)
	if java and (forward == BOX or back == BOX):
		return 0
	if (forward != NO) != (back != NO):
		return 1 if forward != NO else -1
	if not java and p.kind == PRIM and q.kind == PRIM:
		var signed := ["sbyte", "short", "int", "long"]
		if p.name in signed and q.name in ["byte", "ushort", "uint", "ulong"]:
			return 1
		if q.name in signed and p.name in ["byte", "ushort", "uint", "ulong"]:
			return -1
	return 0


func _better_function(x: Arg, p: Type, q: Type) -> int:
	var a := signature(p)
	var b := signature(q)
	if a.is_empty() or b.is_empty() or a[0].size() != b[0].size() or a[1].key == b[1].key or a[0].any(has_hole):
		return 0
	if a[1].kind == VOID or b[1].kind == VOID:
		return 1 if b[1].kind == VOID else -1
	var info := body_info(x, a[0])
	if info.wrong or info.type == null:
		return 0
	if info.type.key in [a[1].key, b[1].key]:
		return 1 if info.type.key == a[1].key else -1
	var forward := L.conversion(a[1], b[1]) != NO
	var back := L.conversion(b[1], a[1]) != NO
	return int(forward) - int(back)


# ---------------------------------------------------------------- hlášky

func _no_match(methods: Array, from: Type, args: Array, targs: Array, failed: Choice, at: Dictionary, vars: Variant) -> void:
	if args.any(func(x): return x.n != null and x.n.t.kind == ERR):
		trouble = true
		return
	if _report_body(args):
		return
	var name: String = methods[0].name
	var label := name if not methods[0].ctor else "new " + name
	var n := args.size()
	if targs.is_empty() and failed == null and _last_try != null and is_same(_last_try.given, args) and _last_try.m in methods and not _last_try.types.is_empty() and methods.all(func(m): return m == _last_try.m or _takes_other_lambda(m, args, from)):
		var at_fault: int = _last_try.types.size() - 1
		if args[at_fault].kind in ["lambda", "group"] and not has_hole(_last_try.types[at_fault]):
			_report_argument(args[at_fault], _last_try.types[at_fault])
			if _statement_failed or silent > 0:
				trouble = true
				return
	var close := methods.filter(func(m): return n >= m.least and (n <= m.params.size() or m.variadic()))
	if failed != null and close.size() <= 1:
		if failed.missing.begins_with("!"):
			var v := failed.missing.substr(1)
			err(at, "Typ dosazený za %s v metodě %s nesplňuje její omezení." % [v, name], "The type used for %s in %s does not satisfy its constraint." % [v, name], "Podívej se, co po něm hlavička metody chce.", "Look at what the method header requires.")
		else:
			err(at, "Typ %s v metodě %s nejde z argumentů poznat." % [failed.missing, name], "The type %s of the method %s cannot be inferred." % [failed.missing, name],
				"Napiš ho za jméno: %s<int>(…)." % name, "Write it after the name: %s<int>(…)." % name)
		return
	if not targs.is_empty() and close.all(func(m): return m.tparams.size() != targs.size()):
		err(at, "Metoda %s má jiný počet typů v <>." % name, "The method %s takes a different number of type arguments." % name, "Smaž <…>, typ se pozná sám.", "Remove <…>, the type is inferred.")
		return
	for x: Arg in args:
		if x.name != "" and not methods.any(func(m): return m.params.any(func(p): return p.name == x.name)):
			err(x.a, "Metoda %s nemá parametr %s." % [name, x.name], "The method %s has no parameter %s." % [name, x.name], "Zkontroluj jméno před dvojtečkou.", "Check the name before the colon.")
			return
	if close.is_empty():
		_wrong_count(methods, args, label, at)
		return
	if close.size() == 1 and n <= close[0].params.size():
		var m: Method = close[0]
		for i in n:
			if m.params[i].mode != args[i].mode and args[i].name == "":
				var mode: String = m.params[i].mode
				if mode == "":
					err(args[i].a, "Tenhle argument se předává bez %s." % args[i].mode, "This argument is passed without %s." % args[i].mode, "Smaž %s." % args[i].mode, "Remove %s." % args[i].mode)
				else:
					err(args[i].a, "Před argument patří %s." % mode, "This argument must be passed with %s." % mode, "Napiš %s před proměnnou." % mode, "Write %s before the variable." % mode)
				return
		var c := Choice.new()
		c.m = m
		c.map = _receiver_map(m, from)
		for i in n:
			c.order.append(i)
		if (m.tparams if vars == null else vars).is_empty():
			for i in n:
				_report_argument(args[i], _parameter_type(m, c, i))
			if _statement_failed or silent > 0:
				trouble = true
				return
	var shown := ", ".join(args.map(func(x): return show(x.n.t) if x.n != null and x.n.t != null else ("lambda" if x.kind == "lambda" else "…")))
	var offer := ", ".join(close.slice(0, 3).map(_header))
	err(at, "Metoda %s neumí vzít hodnoty (%s)." % [label, shown], "The method %s cannot take the values (%s)." % [label, shown], "Umí: %s." % offer, "It can take: %s." % offer)


## Chyba uvnitř lambdy nebo za :: je skutečný důvod, proč žádná metoda nesedí. Vrátí, jestli nějakou ohlásil.
func _report_body(args: Array) -> bool:
	for x: Arg in args:
		if not x.kind in ["lambda", "group"]:
			continue
		var key := _types_key(x.e)
		var tried: Array = x.e.get("memo", {}).values().filter(func(info): return info.key == key)
		if tried.is_empty() or not tried.all(func(info): return info.wrong):
			continue
		if silent > 0:
			trouble = true
			return true
		tried.sort_custom(func(a, b): return a.inputs.count(L.object_t) < b.inputs.count(L.object_t))
		closure(x, tried[0].inputs, null, null, null)
		if _statement_failed:
			return true
	return false


## Metoda, do které se lambdy nehodí už počtem parametrů.
func _takes_other_lambda(m: Method, args: Array, from: Type) -> bool:
	if args.size() < m.least or args.size() > m.params.size():
		return true
	var c := Choice.new()
	c.map = _receiver_map(m, from)
	c.order = range(args.size())
	for i in args.size():
		if args[i].kind == "lambda":
			var sig := signature(_parameter_type(m, c, i))
			if sig.is_empty() or sig[0].size() != args[i].e.params.size():
				return true
	return false


func lambda_size(x: Arg, count: int) -> void:
	err(x.a, "Lambda tu má mít %s." % counted(count, "parametr", "parametry", "parametrů"), "The lambda needs %s here." % counted_en(count, "parameter"), "Uprav závorku před šipkou.", "Change the brackets before the arrow.")


func _header(m: Method) -> String:
	return "%s(%s)" % [m.name, ", ".join(m.params.map(func(p): return (p.mode + " " if p.mode != "" else "") + show(p.type)))]


func _report_argument(x: Arg, p: Type) -> void:
	if x.kind == "lambda":
		if signature(p).is_empty():
			err(x.a, "Sem patří %s, ne lambda." % show(p), "%s belongs here, not a lambda." % show(p))
		elif signature(p)[0].size() != x.e.params.size():
			lambda_size(x, signature(p)[0].size())
		else:
			closure(x, signature(p)[0], signature(p)[1], p, signature(p)[2])
	elif x.n != null and x.kind == "" and x.mode == "":
		coerce(x.n, p, x.a, not java)
	elif x.kind == "group" and not signature(p).is_empty():
		closure(x, signature(p)[0], signature(p)[1], p, signature(p)[2])
	elif x.mode != "" and x.n != null and x.n.t.key != p.key:
		err(x.a, "Proměnná musí mít přesně typ %s." % show(p), "The variable must have exactly the type %s." % show(p))


func _wrong_count(methods: Array, args: Array, label: String, at: Dictionary) -> void:
	var counts := {}
	for m: Method in methods:
		counts[m.params.size()] = true
	var shown := counts.keys()
	shown.sort()
	var n := args.size()
	var cs := "%s dostalo %s, ale chce %s." % [label, _values(n), " nebo ".join(shown.map(str))]
	var en := "%s got %s but needs %s." % [label, counted_en(n, "value"), " or ".join(shown.map(str))]
	var offer := ", ".join(methods.slice(0, 3).map(_header))
	err(at, cs, en, "Zavolej %s." % offer, "Call %s." % offer)


func _values(n: int) -> String:
	return counted(n, "hodnotu", "hodnoty", "hodnot")

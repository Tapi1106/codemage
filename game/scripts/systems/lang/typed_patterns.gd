extends "res://scripts/systems/lang/typed_expressions.gd"
## Vzory a switch: překlad vzorů, kontrola dosažitelnosti a úplnosti větví.
## Vedle uzlu vzniká popis vzoru (Slovník s klíčem k), podle kterého se pozná, co už pokryly dřívější větve.

const SAMPLE_LIMIT := 600


# ---------------------------------------------------------------- vzory

## Přeloží vzor pro hodnotu typu t. Vrací [Pattern, popis], při chybě [null, {}]. bound sbírá nové proměnné.
func pattern(p: Dictionary, t: Type, bound: Array, nested := false) -> Array:
	match p.k:
		"p_any":
			return [IsAny.new(), {"k": "any"}]
		"p_const", "p_name":
			return _constant_pattern(p, t, bound, nested)
		"p_type":
			return _type_pattern(p, t, bound, nested)
		"p_var":
			var n := Matches.new()
			n.nulls = true
			n.to = _binding(p, p.name, t, bound)
			return [n, {"k": "any"}]
		"p_rel":
			return _relation_pattern(p, t)
		"p_not":
			var inner := pattern(p.a, t, bound, nested)
			if inner[0] == null:
				return inner
			var n := IsNot.new()
			n.a = inner[0]
			return [n, {"k": "not", "a": inner[1]}]
		"p_and", "p_or":
			return _joined_pattern(p, t, bound, nested)
		"p_rec":
			return _record_pattern(p, t, bound)
		"p_list":
			return _list_pattern(p, t, bound)
	return [null, {}]


## Proměnná vzoru. Dokud vzor nesedne, nemá hodnotu.
func _binding(at: Dictionary, name: String, t: Type, bound: Array) -> Fresh:
	if name == "" or name == "_":
		return null
	var v := declare(name, t, at)
	v.pattern = true
	bound.append(v)
	return fresh_place(v)


func _joined_pattern(p: Dictionary, t: Type, bound: Array, nested: bool) -> Array:
	var either: bool = p.k == "p_or"
	var count := bound.size()
	var x := pattern(p.a, t, bound, nested)
	var narrowed := t
	if not either and x[0] != null:
		narrowed = _narrowed(x[1], t)
	var y := pattern(p.b, narrowed, bound, nested)
	if x[0] == null or y[0] == null:
		return [null, {}]
	if either and bound.size() > count:
		err(p, "Ve vzoru s or nejde založit proměnnou.", "A pattern with or cannot declare a variable.", "Rozděl ho na dvě větve.", "Split it into two arms.")
		return [null, {}]
	var n := Both.new()
	n.a = x[0]
	n.b = y[0]
	n.either = either
	return [n, {"k": "or" if either else "and", "a": x[1], "b": y[1]}]


## Typ, který hodnota má, když vzor sedí: o is Obd and { A: 2 }.
func _narrowed(about: Dictionary, t: Type) -> Type:
	match about.k:
		"type", "rec":
			return about.t
		"and":
			return _narrowed(about.b, _narrowed(about.a, t))
	return t


func _constant_pattern(p: Dictionary, t: Type, bound: Array, nested: bool) -> Array:
	var e: Dictionary = p.a
	if java and is_enum(t) and e.k == "name":
		if not e.s in t.info.constants:
			var close := nearest(e.s, t.info.constants)
			err(e, "Výčet %s hodnotu %s nemá." % [show(t), e.s], "The enum %s has no value %s." % [show(t), e.s], "Nemyslíš %s?" % close if close != "" else "Hodnoty: %s." % ", ".join(t.info.constants), "Did you mean %s?" % close if close != "" else "Values: %s." % ", ".join(t.info.constants), "name")
			return [null, {}]
		var known := EnumAt.new()
		known.info = t.info
		known.which = e.s
		return _equals_pattern(made(known, e, t), t, e)
	var n := operand(e, t)
	split = null
	if n is TypeName and p.k == "p_name" and not java:
		return _type_pattern({"k": "p_type", "ty": p.ty, "name": "", "l": p.l, "c": p.c, "n": p.n}, t, bound, nested)
	if n is Group or n is TypeName:
		err(e, "Tady má být pevná hodnota.", "A constant value belongs here.", "Napiš číslo, text nebo konstantu.", "Write a number, text or a constant.")
		return [null, {}]
	if n.t.kind == ERR:
		return [null, {}]
	if n.t.kind == NULL:
		if not L.is_ref(t) and t.kind not in [NULLABLE, VAR]:
			cannot(n, t, e)
			return [null, {}]
		return [IsNull.new(), {"k": "null"}]
	if n.cv == null and not n is EnumAt:
		err(e, "Hodnota za case musí být konstanta.", "The value must be a constant." , "Použij číslo nebo text, nebo podmínku %s." % ("if" if java else "when"), "Use a number or text, or a condition with %s." % ("if" if java else "when"))
		return [null, {}]
	return _equals_pattern(n, t, e)


func _equals_pattern(n: Expr, t: Type, e: Dictionary) -> Array:
	var goal: Type = t.args[0] if t.kind == NULLABLE else (L.unboxed(t) if java and L.unboxed(t) != null else t)
	if goal.kind in [PRIM, CLASS] and goal.key != L.object_t.key and goal.kind != VAR:
		if convertible(n, goal) in [NO, USER] or java and goal.kind == CLASS and goal.info.kind == "interface":
			cannot(n, t, e)
			return [null, {}]
		n = coerce(n, goal, e)
	var out := IsConst.new()
	out.a = n
	return [out, {"k": "const", "v": n.which if n is EnumAt else _plain(n.cv), "t": n.t}]


## Konstanta v podobě, která jde porovnávat a třídit.
func _plain(v: Variant) -> Variant:
	if v is Vector2i:
		return v.x
	if v is Vector3:
		return v.x
	return Decimal.to_float(v) if v is Object else v


func _relation_pattern(p: Dictionary, t: Type) -> Array:
	var n := expr(p.a)
	split = null
	if n.t.kind == ERR:
		return [null, {}]
	var goal: Type = t.args[0] if t.kind == NULLABLE else t
	if n is EnumAt and is_enum(n.t):
		n = enum_number(n, p.a)
		if goal.key == t.key and is_enum(goal):
			goal = n.t
	if n.cv == null or not L.is_number(n.t):
		err(p.a, "Za %s patří pevné číslo." % p.s, "A constant number belongs after %s." % p.s)
		return [null, {}]
	if goal.kind == PRIM:
		if convertible(n, goal) == NO:
			cannot(n, goal, p.a)
			return [null, {}]
		n = coerce(n, goal, p.a)
	elif not goal.kind == VAR and not L.sub(goal, L.object_t):
		_wrong_operands(p.s, get_slot(0, t), n, p)
		return [null, {}]
	var out := Relation.new()
	out.a = n
	out.op = ["<", "<=", ">", ">="].find(p.s)
	return [out, {"k": "rel", "op": out.op, "v": _plain(n.cv), "t": n.t}]


## Projde hodnota typu t vzorem pro typ goal? Vrací uzel typu pro kontrolu za běhu, nebo null, když sedí vždy.
func _type_check(t: Type, goal: Type, at: Dictionary) -> Array:
	if goal.kind == ERR or t.kind == ERR:
		return [false, null]
	if java and goal.kind == PRIM and t.key != goal.key or java and t.kind == PRIM and goal.key != t.key:
		err(at, "Operátor instanceof chce objekt, ne %s." % show(t if t.kind == PRIM else goal), "The operator instanceof needs an object, not %s." % show(t if t.kind == PRIM else goal))
		return [false, null]
	var plain: Type = t.args[0] if t.kind == NULLABLE else t
	if plain.key == goal.key or L.conversion(plain, goal) in [SAME, SUB, BOX]:
		return [true, null]
	if L.is_number(plain) and L.is_number(goal) or not L.castable(plain, goal):
		err(at, "Hodnota typu %s nikdy není %s." % [show(t), show(goal)], "A value of type %s is never %s." % [show(t), show(goal)], "Zkontroluj typ.", "Check the type.")
		return [false, null]
	if java and _is_unsafe(plain, goal):
		err(at, "Za běhu Java nepozná, že hodnota je %s." % show(goal), "Java cannot check at run time that the value is %s." % show(goal), "Typové argumenty nahraď otazníkem, například List<?>.", "Replace the type arguments with a question mark, for example List<?>.")
		return [false, null]
	return [true, actual(goal, at)]


## Java typové argumenty za běhu nezná. V pořádku jsou jen ty, které plynou z typu hodnoty.
func _is_unsafe(t: Type, goal: Type) -> bool:
	if goal.kind == VAR:
		return true
	if goal.kind != CLASS or goal.args.all(func(x): return x == L.any_t or x.kind == HOLE):
		return false
	return not L.sub(_refined(L.make(goal.info, goal.info.tparams.map(func(_v): return L.hole_t)), t), goal)


func _type_pattern(p: Dictionary, t: Type, bound: Array, nested: bool) -> Array:
	var goal := t if p.ty.get("s", "") == "var" else type_of(p.ty)
	if goal.kind == CLASS and java and goal.args.is_empty() and not goal.info.tparams.is_empty():
		goal = _refined(L.make(goal.info, goal.info.tparams.map(func(_v): return L.hole_t)), t)
	if goal.kind == NULLABLE:
		err(p.ty, "Ve vzoru se typ píše bez otazníku.", "A pattern type is written without a question mark.", "Napiš %s." % show(goal.args[0]), "Write %s." % show(goal.args[0]))
		return [null, {}]
	var found := _type_check(t, goal, p.ty)
	if not found[0]:
		if p.name not in ["", "_"]:
			bound.append(declare(p.name, goal, p))
		return [null, {}]
	var n := Matches.new()
	n.kind = found[1]
	n.nulls = nested and java and found[1] == null
	n.to = _binding(p, p.name, goal, bound)
	return [n, {"k": "type", "t": goal, "nulls": n.nulls}]


func _record_pattern(p: Dictionary, t: Type, bound: Array) -> Array:
	var goal: Type = t.args[0] if t.kind == NULLABLE else t
	var n := Matches.new()
	if p.has("ty"):
		goal = type_of(p.ty)
		if goal.kind == ERR:
			return [null, {}]
		if java and goal.args.is_empty() and goal.kind == CLASS and not goal.info.tparams.is_empty():
			goal = _refined(L.make(goal.info, goal.info.tparams.map(func(_v): return L.hole_t)), t)
		var found := _type_check(t, goal, p.ty)
		if not found[0]:
			return [null, {}]
		n.kind = found[1]
	var out := {"k": "rec", "t": goal, "items": {}}
	if p.has("pos") and not (p.pos.is_empty() and not java):
		if not _positions(p, goal, n, out, bound):
			return [null, {}]
	n.temp = new_slot()
	for prop in p.get("props", []):
		var item := {"k": "member", "s": prop.path[0], "l": prop.l, "c": prop.c, "n": prop.n, "a": {"k": "bad"}}
		var x := member_of(get_slot(n.temp, goal), item, true, false)
		if x.t.kind == ERR:
			return [null, {}]
		if x is Group:
			err(prop, "%s je metoda, ve vzoru může být jen vlastnost." % prop.path[0], "%s is a method, a pattern can use only properties." % prop.path[0])
			return [null, {}]
		var rest: Dictionary = prop.p
		if prop.path.size() > 1:
			var deeper: Dictionary = prop.duplicate()
			deeper.path = prop.path.slice(1)
			rest = {"k": "p_rec", "l": prop.l, "c": prop.c, "n": prop.n, "props": [deeper], "name": ""}
		var inner := pattern(rest, x.t, bound, true)
		if inner[0] == null:
			return inner
		n.parts.append([x, inner[0]])
		out.items[prop.path[0]] = [inner[1], x.t]
	n.to = _binding(p, p.name, goal, bound)
	return [n, out]


func _positions(p: Dictionary, goal: Type, n: Matches, out: Dictionary, bound: Array) -> bool:
	var types := []
	var names := []
	if goal.kind == TUPLE:
		types = goal.args
		names = range(types.size()).map(func(i): return "#%d" % i)
	elif record_of(goal, p.pos.size()) != null:
		n.record = record_of(goal, p.pos.size())
		var map := member_map(n.record, goal)
		types = n.record.primary.map(func(x): return L.upper(L.subst(x.type, map)))
		names = n.record.primary.map(func(x): return x.name)
	else:
		n.method = _deconstruct(goal, p.pos.size()) if not java else null
		if n.method == null:
			var record: bool = goal.kind == CLASS and goal.info.kind == "record"
			err(p, "Záznam %s má %s, ve vzoru jich je %d." % [show(goal), counted(goal.info.primary.size(), "hodnotu", "hodnoty", "hodnot"), p.pos.size()] if record else "Typ %s nejde ve vzoru rozložit." % show(goal),
				"The record %s has %s but the pattern has %d." % [show(goal), counted_en(goal.info.primary.size(), "value"), p.pos.size()] if record else "The type %s cannot be deconstructed in a pattern." % show(goal))
			return false
		var map := member_map(n.method.owner, goal)
		for x: Param in n.method.params.slice(n.method.params.size() - p.pos.size()):
			types.append(L.subst(x.type, map))
			names.append("#%d" % names.size())
	if types.size() != p.pos.size():
		err(p, "Hodnot je %d, ve vzoru jich je %d." % [types.size(), p.pos.size()], "There are %d values but the pattern has %d." % [types.size(), p.pos.size()])
		return false
	for i in types.size():
		var inner := pattern(p.pos[i], types[i], bound, true)
		if inner[0] == null:
			return false
		n.positions.append(inner[0])
		out.items[names[i]] = [inner[1], types[i]]
	return true


func _list_pattern(p: Dictionary, t: Type, bound: Array) -> Array:
	var element: Type = L.char_t if t.key == "String" else (t.args[0] if t.kind == ARRAY else null)
	if element == null and t.kind == CLASS and L.as_super(t, L.info("IReadOnlyList`1")) != null:
		element = L.as_super(t, L.info("IReadOnlyList`1")).args[0]
	if element == null:
		err(p, "Vzor se seznamem umí jen pole, seznam a text.", "A list pattern works only with arrays, lists and strings.")
		return [null, {}]
	var n := IsList.new()
	for i in p.items.size():
		var item: Dictionary = p.items[i]
		if item.k == "p_slice":
			if n.slice >= 0:
				err(item, "Dvě tečky smí být ve vzoru jen jednou.", "Only one .. is allowed in a pattern.")
				return [null, {}]
			n.slice = i
			n.items.append(null)
			if item.has("a"):
				var rest := pattern(item.a, t, bound, true)
				if rest[0] == null:
					return rest
				n.items[i] = rest[0]
			continue
		var inner := pattern(item, element, bound, true)
		if inner[0] == null:
			return inner
		n.items.append(inner[0])
	n.to = _binding(p, p.name, t, bound)
	return [n, {"k": "other"}]


func is_expression(a: Dictionary) -> Expr:
	var x := expr(a.a)
	split = null
	var bound := []
	if x.t.kind == VOID:
		cannot(x, L.object_t, a.a)
	if x.t.kind in [ERR, VOID]:
		if a.p.get("name", "") not in ["", "_"]:
			declare(a.p.name, L.err_t, a.p)
		return bad()
	var p := pattern(a.p, x.t, bound)
	if p[0] == null:
		return bad()
	var after: Variant = u
	var without: Variant = u
	if u != null and not bound.is_empty():
		without = u.duplicate()
		for v in bound:
			without[v] = true
	var turned: bool = a.p.k == "p_not"
	split = [without, after] if turned else [after, without]
	u = join(after, without)
	if java and a.p.k == "p_type" and a.p.name == "" and p[0].kind == null and x.t.kind == PRIM:
		_wrong_operands("instanceof", x, x, a)
	var n := IsExpression.new()
	n.a = x
	n.p = p[0]
	return made(n, a, L.bool_t, [x])


# ---------------------------------------------------------------- pokrytí větví

## Ukázkové hodnoty typu t, podle kterých se pozná, co vzory pokryly: {t, v, null, at, items}.
func _samples(t: Type, used: Array, with_null: bool, depth := 0) -> Array:
	var out := []
	if t.kind == NULLABLE:
		out = _samples(t.args[0], used, false, depth)
		with_null = true
	elif t.kind == TUPLE:
		out = _product({"t": t}, range(t.args.size()).map(func(i): return ["#%d" % i, t.args[i]]), used, depth)
	elif t.kind == PRIM or java and L.unboxed(t) != null:
		var plain := L.unboxed(t) if java else t
		if plain.name == "bool":
			out = [{"t": t, "v": true}, {"t": t, "v": false}]
		else:
			out = _number_samples(plain, used)
	elif t.key == "String":
		out = _constants_of(used).map(func(v): return {"t": t, "v": v})
		out.append({"t": t, "v": null})
	elif is_enum(t):
		out = t.info.constants.map(func(name): return {"t": t, "v": name})
		if not java:
			out.append({"t": t, "v": null})
	else:
		for kind: Type in _leaves(t, used):
			var keys := {}
			for d in _flat(used):
				if d.k == "rec" and L.sub(kind, L.erase(d.t) if java else d.t):
					for key in d.items:
						keys[key] = d.items[key][1]
			if kind.kind == CLASS and is_enum(kind) or java and kind.key == "String" or L.unboxed(kind) != null and java:
				if kind.key != t.key:
					out.append_array(_samples(kind, used, false, depth + 1))
					continue
			out.append_array(_product({"t": kind}, keys.keys().map(func(key): return [key, keys[key]]), used, depth))
			for d in _flat(used):
				if d.k == "const" and d.t.key != kind.key and L.sub(L.boxed(d.t), kind):
					out.append({"t": d.t, "v": d.v})
	if with_null:
		out.append({"t": t, "null": true})
	return out


func _flat(used: Array) -> Array:
	var out := []
	var queue := used.duplicate()
	while not queue.is_empty():
		var d: Dictionary = queue.pop_back()
		out.append(d)
		for key in ["a", "b"]:
			if d.has(key):
				queue.append(d[key])
	return out


func _constants_of(used: Array) -> Array:
	var out := []
	for d in _flat(used):
		if d.k in ["const", "rel"] and not d.v in out:
			out.append(d.v)
	return out


## Čísla se rozdělí na jednotlivé konstanty a mezery mezi nimi.
func _number_samples(t: Type, used: Array) -> Array:
	var points := _constants_of(used).filter(func(v): return v is int or v is float)
	points.sort()
	var whole: bool = L.RANGES.has(t.name)
	var out := []
	for i in points.size() + 1:
		var lo: Variant = points[i - 1] if i > 0 else null
		var hi: Variant = points[i] if i < points.size() else null
		var empty := false
		if whole:
			empty = lo != null and hi != null and hi - lo <= 1 or lo == null and hi != null and hi <= L.RANGES[t.name][0] or hi == null and lo != null and lo >= L.RANGES[t.name][1]
		if not empty:
			out.append({"t": t, "v": null, "at": i - 0.5})
		if hi != null:
			out.append({"t": t, "v": hi, "at": float(i)})
	for s in out:
		s.points = points
	return out


func _leaves(t: Type, used: Array) -> Array:
	var out := []
	if t.kind == CLASS and "sealed" in t.info.mods and java and not t.info.permits.is_empty():
		if not t.info.is_abstract():
			out.append(t)
		for p: Type in t.info.permits:
			out.append_array(_leaves(_refined(L.make(p.info, p.info.tparams.map(func(_v): return L.hole_t)), t) if not p.info.tparams.is_empty() else p, used))
		return out
	out.append(t)
	for d in _flat(used):
		if d.k in ["type", "rec"] and d.t.key != t.key and L.sub(L.boxed(d.t), t) and not out.any(func(o): return o.key == d.t.key):
			out.append(d.t)
	return out


func _product(first: Dictionary, keys: Array, used: Array, depth: int) -> Array:
	var out := [first]
	if keys.is_empty() or depth > 4:
		return out
	first.items = {}
	for pair_of in keys:
		var inner := []
		for d in _flat(used):
			if d.k == "rec" and d.items.has(pair_of[0]):
				inner.append(d.items[pair_of[0]][0])
		var options := _samples(pair_of[1], inner, L.is_ref(pair_of[1]) and not java, depth + 1)
		var next := []
		for s in out:
			for o in options:
				var one: Dictionary = s.duplicate()
				one.items = s.items.merged({pair_of[0]: o})
				next.append(one)
				if next.size() > SAMPLE_LIMIT:
					return next
		out = next
	return out


func _hits(d: Dictionary, s: Dictionary) -> bool:
	match d.k:
		"any":
			return true
		"null":
			return s.has("null")
		"or":
			return _hits(d.a, s) or _hits(d.b, s)
		"and":
			return _hits(d.a, s) and _hits(d.b, s)
		"not":
			return not _hits(d.a, s)
		"other":
			return false
	if s.has("null"):
		return d.get("nulls", false)
	match d.k:
		"const":
			return typeof(s.get("v")) == typeof(d.v) and s.v == d.v
		"rel":
			if not s.has("at"):
				return false
			var at: float = s.points.find(d.v)
			return [s.at < at, s.at <= at, s.at > at, s.at >= at][d.op]
		"type":
			return L.sub(L.boxed(s.t), L.boxed(d.t)) or L.sub(L.boxed(s.t), L.erase(L.boxed(d.t))) and java
		"rec":
			if not L.sub(L.boxed(s.t), L.erase(d.t) if java else d.t) and s.t.kind != TUPLE:
				return false
			for key in d.items:
				if s.has("items") and s.items.has(key) and not _hits(d.items[key][0], s.items[key]):
					return false
			return true
	return false


func _has_other(d: Dictionary) -> bool:
	if d.k == "other" or d.has("a") and _has_other(d.a) or d.has("b") and _has_other(d.b):
		return true
	return d.k == "rec" and d.items.values().any(func(x): return _has_other(x[0]))


## arms: [popisy, podmínka, místo]. Nahlásí větev, na kterou se nikdy nedostane, a vrátí, jestli je pokryté všechno.
func check_arms(arms: Array, t: Type) -> bool:
	var all := []
	for arm in arms:
		all.append_array(arm[0])
	var samples := _samples(t, all, not java and (L.is_ref(t) or t.kind == NULLABLE) or all.any(func(d): return d.k == "null"))
	var before := []
	for arm in arms:
		for d in arm[0]:
			if _is_covered(d, before, samples):
				err(arm[2], "Na tuhle větev se program nikdy nedostane.", "This arm can never be reached.", "Přesuň ji výš, nebo ji smaž. Její hodnoty už chytá větev nad ní.", "Move it up or remove it. An arm above already handles its values.", "unreachable")
				return true
			if arm[1] == null or arm[1].cv is bool and arm[1].cv:
				before.append(d)
	for s in samples:
		if not s.has("null") and not before.any(func(d): return _hits(d, s)):
			return false
	return true


func _is_covered(d: Dictionary, before: Array, samples: Array) -> bool:
	if before.is_empty() or _has_other(d):
		return false
	var mine := samples.filter(func(s): return _hits(d, s))
	if mine.is_empty():
		return false
	if java:
		return before.any(func(b): return (b.k != "const" or d.k == "const") and mine.all(func(s): return _hits(b, s)))
	return mine.all(func(s): return before.any(func(b): return _hits(b, s)))


# ---------------------------------------------------------------- switch

func _switch_subject(a: Dictionary) -> Expr:
	var x := expr(a.a)
	split = null
	if x.t.kind in [VOID, NULL]:
		cannot(x, L.int_t, a.a)
		return bad()
	var plain := L.unboxed(x.t) if java else null
	if plain != null and plain.name in ["long", "float", "double", "bool"]:
		err(a.a, "Switch v Javě typ %s neumí." % show(x.t), "A Java switch does not support %s." % show(x.t), "Použij if a else.", "Use if and else.")
		return bad()
	return x


## Vzory jedné větve: [vzory, popisy]
func _arm_patterns(arm: Dictionary, t: Type, bound: Array) -> Array:
	var nodes := []
	var shapes := []
	for label in arm.labels:
		var p := pattern(label, t, bound) if t.kind != ERR else [null, {}]
		if p[0] != null:
			nodes.append(p[0])
			shapes.append(p[1])
	if arm.labels.size() > 1 and not bound.is_empty():
		err(arm, "Větev s víc vzory nemůže zakládat proměnnou.", "An arm with several patterns cannot declare a variable.", "Rozděl ji na dvě větve.", "Split it into two arms.")
	return [nodes, shapes]


func switch_expression(a: Dictionary, want: Type) -> Expr:
	var x := _switch_subject(a)
	var n := SwitchValue.new()
	n.a = x
	n.slot = new_slot()
	var start: Variant = u
	var give := {"kind": "value", "nodes": [], "state": null, "want": want}
	var checks := []
	var values := []                    # [uzel, místo, index větve]
	var blocks := []
	var last := false
	var wrong: bool = x.t.kind == ERR
	ctx.loops.append(give)
	var fall: Variant = null
	for arm in a.arms:
		push()
		u = start
		var bound := []
		var p := _arm_patterns(arm, x.t, bound)
		wrong = wrong or p[0].size() < arm.labels.size()
		var guard: Expr = null
		if arm.has("guard"):
			guard = test(arm.guard)
			u = yes
		var row := [p[0], guard, null]
		if arm.has("default"):
			last = true
		if not arm.has("default") or not p[1].is_empty():
			checks.append([p[1], guard, arm])
		if arm.has("e"):
			var value := expr(arm.e, want)
			wrong = wrong or value.t.kind == ERR
			if value.t.kind == VOID:
				cannot(value, want if want != null else L.int_t, arm.e)
				wrong = true
			values.append([value, arm.e, n.arms.size()])
			give.state = join(give.state, u)
		else:
			n.blocks = true
			u = join(u, fall)
			var body := block(arm.body)
			row[2] = body
			blocks.append([body, n.arms.size()])
			fall = u if not arm.has("arrow") else null
			if arm.has("arrow") and u != null:
				err(arm, "Větev switch nekončí hodnotou.", "This switch arm does not produce a value.", "Na konec dej yield hodnota;", "End it with yield value;")
		n.arms.append([row, arm.has("default")])
		pop()
	ctx.loops.pop_back()
	u = give.state
	var covered := check_arms(checks, x.t) if not wrong else true
	if not covered and not last:
		if java:
			err(a, "Switch nepokrývá všechny hodnoty.", "The switch does not cover all values.", "Doplň větev default.", "Add a default arm.")
			wrong = true
		elif silent == 0 and not _statement_failed:
			warn(a, "Switch nepokrývá všechny hodnoty.", "The switch does not cover all values.", "Doplň větev _ => ….", "Add the arm _ => ….")
	return _switch_result(n, x, values, blocks, give, want, a) if not wrong else bad()


## Výchozí větev se zkouší poslední; u zápisu s dvojtečkou se pokračuje do dalších bloků.
func _arrange(n: SwitchValue, blocks: Array) -> void:
	for i in blocks.size():
		var all := Block.new()
		for k in range(i, blocks.size()):
			all.list.append(blocks[k][0])
			all.h = maxi(all.h, blocks[k][0].h + 1)
		n.arms[blocks[i][1]][0][2] = all
		n.h = maxi(n.h, all.h + 1)
	var rows := []
	var other := []
	for entry in n.arms:
		if entry[1]:
			other.append([[], null, entry[0][2]])
		if not entry[1] or not entry[0][0].is_empty():
			rows.append(entry[0])
	n.arms = rows + other


func _switch_result(n: SwitchValue, x: Expr, values: Array, blocks: Array, give: Dictionary, want: Type, a: Dictionary) -> Expr:
	var all: Array = values.map(func(v): return v[0]) + give.nodes.map(func(g): return g[0].a)
	var t := _arms_type(all, want)
	if t == null:
		err(a, "Větve switch mají různé typy.", "The switch arms have different types.", "Dej do všech hodnotu stejného typu.", "Use values of the same type in all arms.")
		return bad()
	var kids := [x]
	for v in values:
		var value := copied(coerce(v[0], t, v[1]))
		n.arms[v[2]][0][2] = value
		kids.append(value)
	for g in give.nodes:
		g[0].a = copied(coerce(g[0].a, t, g[1]))
	_arrange(n, blocks)
	return made(n, a, t, kids)


func _arms_type(all: Array, want: Type) -> Type:
	if want != null and want.kind not in [HOLE, ERR, VAR] and all.all(func(v): return v.t.kind == HOLE or convertible(v, want) != NO):
		return want
	var real := all.filter(func(v): return v.t.kind != HOLE)
	if real.is_empty():
		return want if want != null else L.hole_t
	for v: Expr in real:
		if real.all(func(o): return convertible(o, v.t) != NO):
			if java or real.all(func(o): return o.t.key == v.t.key or L.conversion(o.t, v.t) != NO or o.cv != null):
				return v.t
	if want != null and want.kind not in [HOLE, ERR]:
		return want
	return L.common(real.map(func(v): return L.boxed(v.t)))


## Proměnné jedné větve starého switch platí i v dalších větvích, jen tam zatím nemají hodnotu.
func _share_section(bound: Array, start: Dictionary) -> Dictionary:
	var out := start.duplicate()
	var section: Dictionary = ctx.scopes[-1]
	for name in section.keys():
		var v: Variant = section[name]
		if not v is Local or bound.has(v):
			continue
		out[v] = true
		if not java:                           # proměnné ze vzorů patří jen své větvi
			ctx.scopes[-2][name] = v
			section.erase(name)
	return out


func switch_statement(a: Dictionary) -> Stmt:
	var x := _switch_subject(a)
	var n := Switch.new()
	n.a = x
	n.l = a.l
	n.slot = new_slot()
	n.arrows = a.arms.any(func(arm): return arm.has("arrow"))
	var start: Variant = u
	var jump := {"kind": "switch", "state": null, "used": false}
	ctx.loops.append(jump)
	push()
	var checks := []
	var fall: Variant = null
	var last := false
	var wrong: bool = x.t.kind == ERR
	var failed := _statement_failed
	for arm in a.arms:
		_statement_failed = failed
		if n.arrows or not java:
			push()
		u = start
		var bound := []
		var p := _arm_patterns(arm, x.t, bound)
		wrong = wrong or p[0].size() < arm.labels.size()
		var guard: Expr = null
		if arm.has("guard"):
			guard = test(arm.guard)
			u = yes
		if arm.has("default"):
			if last:
				err(arm, "Větev default je tu dvakrát.", "There are two default arms.", "Jednu smaž.", "Remove one of them.")
			last = true
		if not p[1].is_empty():
			checks.append([p[1], guard, arm])
		u = join(u, fall)
		var body: Block
		if arm.has("e"):
			body = block([{"k": "expr", "e": arm.e, "l": arm.e.l, "c": arm.e.c, "n": arm.e.n}])
		else:
			body = block(arm.body, n.arrows)
		fall = u
		n.arms.append([p[0], guard, body, arm.has("default")])
		n.h = maxi(n.h, body.h + 1)
		if n.arrows:
			if dead == 0:
				jump.state = join(jump.state, u)
			fall = null
		elif not java and u != null:
			_statement_failed = false
			err(arm, "Větev case musí končit break.", "A case must end with break.", "Doplň break; nebo return.", "Add break; or return.")
		if not n.arrows and start != null:
			start = _share_section(bound, start)
		if n.arrows or not java:
			pop()
	pop()
	ctx.loops.pop_back()
	_statement_failed = failed
	var covered := check_arms(checks, x.t) if not wrong else true
	var patterns: bool = java and (a.arms.any(func(arm): return arm.labels.any(func(p): return p.k in ["p_type", "p_rec"] or p.k == "p_const" and p.a.k == "null")) or not is_enum(x.t) and x.t.key != "String" and L.unboxed(x.t) == null)
	if patterns and not covered and not last:
		err(a, "Switch nepokrývá všechny hodnoty.", "The switch does not cover all values.", "Doplň větev default.", "Add a default arm.")
	u = join(jump.state, fall)
	var complete := last or covered and (patterns or not java and not checks.is_empty())
	if not complete:
		u = join(u, start)
	n.h = maxi(n.h, x.h + 1)
	return n


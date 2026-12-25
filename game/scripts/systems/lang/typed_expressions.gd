extends "res://scripts/systems/lang/typed_creation.gd"
## Překlad výrazů: konstanty, operátory, volání, indexy, podmínky, lambdy a texty s vloženými hodnotami.

const LEVELS := 28              ## po kolika vnořených výrazech překlad pokračuje na prázdném zásobníku
const TOO_HIGH := 700           ## vyšší strom výrazu by za běhu přetekl zásobník
const SIZES := {"sbyte": 1, "byte": 1, "short": 2, "ushort": 2, "char": 2, "int": 4, "uint": 4, "long": 8, "ulong": 8, "float": 4, "double": 8, "decimal": 16, "bool": 1}
const LOGICAL := ["bin", "un", "is"]

var _level := 0
var _work := 0                  ## kolik výrazů prošel překlad jen na zkoušku
var _refused := false
var _deep := 0                  ## totéž bez ohledu na zásobníky


# ---------------------------------------------------------------- vstupní body

func expr(a: Dictionary, want: Type = null) -> Expr:
	var n := operand(a, want)
	if n is Group:
		return _group_value(n, a, want)
	if n is TypeName:
		err(a, "Jméno typu %s není hodnota." % show(n.of), "The type name %s is not a value." % show(n.of), "Vytvoř objekt: new %s(…)." % show(n.of), "Create an object: new %s(…)." % show(n.of))
		return bad()
	return n


func operand(a: Dictionary, want: Type = null) -> Expr:
	_level += 1
	_deep += 1
	var n: Expr
	if silent > 0:
		_work += 1
	if _work > MAX_WORK:
		n = _overworked(a)
	elif _deep > TOO_HIGH:
		n = null
	elif _level > LEVELS:
		var saved := _level
		_level = 1
		n = rt.on_fresh_stack(func() -> Expr: return _operand(a, want))
		_level = saved
	else:
		n = _operand(a, want)
	_level -= 1
	_deep -= 1
	if not a.k in LOGICAL:
		split = null
	if n == null or n.h > TOO_HIGH:
		err(a, "Výraz je příliš dlouhý.", "The expression is too long.", "Rozděl ho na víc příkazů.", "Split it into several statements.")
		return bad()
	return n


## Program, na kterém by překlad strávil příliš mnoho času, se odmítne. Hláška stačí jedna.
func _overworked(a: Dictionary) -> Expr:
	if silent == 0 and not _refused:
		_refused = true
		_statement_failed = false
		err(a, "Výraz je na překlad moc složitý.", "The expression is too complex to compile.", "Ulož vnořená volání do proměnných s napsaným typem.", "Store the nested calls in variables with a written type.")
	trouble = true
	return bad()


func _operand(a: Dictionary, want: Type) -> Expr:
	match a.k:
		"lit":
			return _literal(a)
		"text":
			return const_node(a.v, L.string_t, a)
		"char":
			return const_node(Vector2i(a.v, 1), L.char_t, a)
		"bool":
			return const_node(a.v, L.bool_t, a)
		"null":
			return made(Fixed.new(), a, L.null_t)
		"name":
			return name_node(a)
		"member":
			return member_node(a)
		"index":
			return index_node(a)
		"call":
			return call_expression(a, want)
		"bin":
			return _binary_chain(a, want)
		"un":
			return _unary(a)
		"pre", "post":
			return compound(a.a, a.s[0], {}, a, a.k == "post")
		"set":
			return assign(a)
		"tern":
			return _ternary(a, want)
		"cast":
			return _cast_expression(a)
		"is":
			return is_expression(a)
		"as":
			return _as_expression(a)
		"new":
			return create(a, want)
		"new_array":
			return new_array(a, want)
		"values":
			return array_literal(a.items, want if want != null else L.err_t, a)
		"list":
			return list_literal(a, want)
		"anon":
			return anonymous_type(a)
		"with":
			return with_node(a)
		"tuple":
			return tuple_node(a, want)
		"holes":
			return _holes(a)
		"lambda", "mref":
			return function_value(a, want, null)
		"cond":
			return _conditional(a)
		"it":
			return get_slot(_its[-1][0], _its[-1][1])
		"this":
			return _this(a)
		"base":
			return _base(a)
		"outer_this":
			return _outer_this(a)
		"switch_e":
			return switch_expression(a, want)
		"throw_e":
			return _throw_expression(a)
		"type_e":
			var n := TypeName.new()
			n.of = type_of(a.ty, true)
			n.t = L.hole_t if n.of.kind != ERR else L.err_t
			return n
		"checked":
			var saved: bool = ctx.checked
			var free: bool = ctx.wraps
			ctx.checked = a.on
			ctx.wraps = not a.on
			var n := expr(a.a, want)
			ctx.checked = saved
			ctx.wraps = free
			return n
		"class_e", "typeof":
			return _type_object(a)
		"nameof":
			return _name_of(a)
		"sizeof":
			var t := type_of(a.ty)
			return const_node(SIZES.get(t.name, 4), L.int_t, a)
		"default":
			return _default(a, want)
		"range":
			return _range_value(a)
		"decl_e":
			err(a, "Proměnnou tady založit nejde.", "A variable cannot be declared here.")
		"from_end":
			return coerce(_range_end(a), L.make(L.info("Index")), a)
		_:
			trouble = true
	return bad()


# ---------------------------------------------------------------- jednoduché hodnoty

func _literal(a: Dictionary) -> Expr:
	var v: Variant = a.v
	if a.t == "decimal":
		v = Decimal.parse(a.v)
	elif a.t == "float":
		v = Vector3(a.v, 0, 0)
	return const_node(v, L.prims[a.t], a)


func _this(a: Dictionary) -> Expr:
	if ctx.is_static or ctx.info == null:
		err(a, "Slovo this tu nemá objekt.", "There is no object for this here.", "Statická metoda patří třídě. Smaž static, nebo objekt předej parametrem.", "A static method belongs to the class. Remove static or pass the object as a parameter.")
		return bad()
	if ctx.early:
		_too_early("this", a)
		return bad()
	return made(This.new(), a, ctx.info.self_type)


func _base(a: Dictionary) -> Expr:
	if ctx.is_static or ctx.info == null:
		err(a, "Slovo %s tu nemá objekt." % ("super" if java else "base"), "There is no object for %s here." % ("super" if java else "base"), "Statická metoda předka volat nemůže.", "A static method cannot call the parent.")
		return bad()
	var t: Type = ctx.info.base if ctx.info.base != null else L.object_t
	if a.has("of"):
		var info := find_type(a.of.get("s", ""))
		var found: Type = null
		for i: Type in ctx.info.ifaces:
			if i.info == info:
				found = i
		if found == null:
			err(a.of, "Třída rozhraní %s neprovádí." % a.of.get("s", ""), "The class does not implement %s." % a.of.get("s", ""))
			return bad()
		t = found
	var n := This.new()
	n.set_meta("super", true)
	return made(n, a, t)


func _outer_this(a: Dictionary) -> Expr:
	var info := ctx.info
	var hops := 0
	while info != null:
		if info.name == a.a.get("s", ""):
			if not has_object(hops):
				_needs_object("this", a, info)
				return bad()
			return made(outer_this(hops), a, info.self_type)
		info = info.outer
		hops += 1
	err(a, "Vnější třída %s tu není." % a.a.get("s", "?"), "There is no enclosing class %s here." % a.a.get("s", "?"))
	return bad()


func _type_object(a: Dictionary) -> Expr:
	var t: Type
	if a.k == "typeof":
		t = type_of(a.ty, true)
	else:
		var n := operand(a.a)
		if not n is TypeName:
			if n.t.kind != ERR:
				err(a, "Před .class patří jméno typu.", "A type name belongs before .class.", "U objektu zavolej getClass().", "Call getClass() on an object.")
			return bad()
		t = n.of
	if t.kind == ERR:
		return bad()
	var out := TypeObject.new()
	out.kind = actual(t, a)
	return made(out, a, L.make(L.info("Class"), [L.boxed(t) if t.kind != VOID else L.object_t]) if java else L.make(L.info("Type")), [out.kind])


func _name_of(a: Dictionary) -> Expr:
	var path: String = a.ty.get("s", "")
	var first := path.get_slice(".", 0)
	if find_name(first).is_empty() and find_name(first, true).is_empty() and find_type(first) == null and _type_variable(first) == null and first != "this":
		unknown_name(a.ty, first)
		return bad()
	return const_node(path.get_slice(".", path.get_slice_count(".") - 1), L.string_t, a)


func _default(a: Dictionary, want: Type) -> Expr:
	var t := type_of(a.ty) if a.has("ty") else want
	if t == null or t.kind in [HOLE, ERR]:
		if t == null or t.kind == HOLE:
			err(a, "Tady není poznat typ hodnoty default.", "The type of default is not clear here.", "Napiš default(int).", "Write default(int).")
		return bad()
	if t.kind == PRIM:
		return const_node(Decimal.number(0, "int", t.name, false) if t.name != "bool" else false, t, a)
	var n := DefaultOf.new()
	n.kind = actual(t, a)
	return made(n, a, t, [n.kind])


func _range_value(a: Dictionary) -> Expr:
	var n := RangeValue.new()
	n.from = _range_end(a.get("a", {}))
	n.to = _range_end(a.get("b", {}))
	return made(n, a, L.make(L.info("Range")), [n.from, n.to])


func _range_end(e: Dictionary) -> Expr:
	if e.is_empty():
		return null
	if e.k != "from_end":
		var x := expr(e)
		return x if x.t.key == "Index" else coerce(x, L.int_t, e)
	var n := FromEnd.new()
	n.a = coerce(expr(e.a), L.int_t, e)
	return made(n, e, L.make(L.info("Index")), [n.a])


## $"…{hodnota,šířka:formát}…"
func _holes(a: Dictionary) -> Expr:
	var n := Holes.new()
	var kids := []
	for part in a.parts:
		if part is String:
			n.parts.append(part)
			continue
		var x := expr(part.e)
		if x.t.kind == VOID:
			cannot(x, L.object_t, part.e)
		var width := 0
		if part.has("width"):
			var w := expr(part.width)
			if not w.cv is int:
				err(part.width, "Šířka musí být pevné číslo.", "The width must be a constant number.", "Napiš například {x,5}.", "Write for example {x,5}.")
			else:
				width = w.cv
		x = _tag(x, L.object_t, part.e) if x.t.name == "ulong" else x
		n.parts.append([x, width, part.format if part.format != null else ""])
		kids.append(x)
	return made(n, a, L.string_t, kids)


func _throw_expression(a: Dictionary) -> Expr:
	var n := ThrowIt.new()
	n.a = thrown_value(a.a)
	u = null
	return made(n, a, L.hole_t, [n.a])


## Hodnota za throw musí být výjimka.
func thrown_value(e: Dictionary) -> Expr:
	var n := expr(e, null if java else L.make(L.info("Exception")))
	if n.t.kind == ERR:
		return n
	if not L.sub(n.t, L.make(L.info("Throwable" if java else "Exception"))) or n.t.kind == PRIM:
		err(e, "Vyhodit jde jen výjimka, ne %s." % show(n.t), "Only an exception can be thrown, not %s." % show(n.t), "Napiš throw new %s(\"…\");" % ("RuntimeException" if java else "Exception"), "Write throw new %s(\"…\");" % ("RuntimeException" if java else "Exception"))
		return bad()
	return n


# ---------------------------------------------------------------- operátory

## a + b + c je hluboký strom vlevo; projde se bez vnořování.
func _binary_chain(a: Dictionary, want: Type) -> Expr:
	if a.s == "??":
		return _coalesce(a, want)
	var chain := []
	var x := a
	while x.k == "bin" and x.s != "??":
		chain.append(x)
		x = x.a
	var n := operand(x)
	for i in range(chain.size() - 1, -1, -1):
		n = _binary_step(chain[i], n)
	return n


func _binary_step(a: Dictionary, left: Expr) -> Expr:
	if a.s in ["&&", "||"]:
		return _logic(a, left)
	split = null
	var right := operand(a.b, left.t if not java and a.b.k in ["default", "new"] and a.s in ["==", "!="] else null)
	split = null
	var n := binary(a.s, left, right, a)
	if n is Pair or n is Concat:
		n.l = a.l
	return n


func _logic(a: Dictionary, left: Expr) -> Expr:
	var states := _states(left)
	var all: bool = a.s == "&&"
	left = _truth(left, a)
	u = states[0] if all else states[1]
	split = null
	var right := operand(a.b)
	var more := _states(right)
	right = _truth(right, a)
	if left.t.kind == ERR or right.t.kind == ERR:
		split = null
		u = join(join(states[0], states[1]), join(more[0], more[1]))
		return bad()
	split = [more[0], join(states[1], more[1])] if all else [join(states[0], more[0]), more[1]]
	u = join(split[0], split[1])
	if left.cv is bool and right.cv is bool:
		return const_node(left.cv and right.cv if all else left.cv or right.cv, L.bool_t, a)
	var n: Expr = And.new() if all else Or.new()
	n.a = left
	n.b = right
	return made(n, a, L.bool_t, [left, right])


## Stav proměnných, když výraz platí a když neplatí.
func _states(n: Expr) -> Array:
	var out := [split[0], split[1]] if split != null else [u, u]
	if n.cv is bool:
		out[int(n.cv)] = null
	return out


func _truth(n: Expr, a: Dictionary) -> Expr:
	if n.t.kind == ERR or n.t.key == "bool":
		return n
	if java and n.t.key == "Boolean":
		return coerce(n, L.bool_t, a)
	if n is Group or n is TypeName:
		return _wrong_operands(a.s, n, n, a)
	err(a, "Operátor %s spojuje podmínky, tady je %s." % [a.s, show(n.t)], "The operator %s joins conditions, but this is %s." % [a.s, show(n.t)], "Na obou stranách napiš porovnání: x > 0 %s x < 10." % a.s, "Write a comparison on both sides: x > 0 %s x < 10." % a.s)
	return bad()


func _unary(a: Dictionary) -> Expr:
	if a.s == "!":
		var x := operand(a.a)
		if x is Group or x is TypeName:
			return _wrong_operands("!", x, x, a)
		var states := _states(x)
		var n := unary("!", x, a)
		split = [states[1], states[0]] if n.t.kind != ERR else null
		return n
	var x := expr(a.a)
	split = null
	if x.t.kind == VOID:
		cannot(x, L.int_t, a)
		return bad()
	return unary(a.s, x, a)


func _coalesce(a: Dictionary, want: Type) -> Expr:
	var x := expr(a.a)
	if x.t.kind == ERR:
		return bad()
	if not L.is_ref(x.t) and x.t.kind not in [NULLABLE, VAR]:
		err(a, "Typ %s nikdy není null, ?? tu nic nedělá." % show(x.t), "The type %s is never null, ?? does nothing here." % show(x.t), "Smaž ?? i hodnotu za ním.", "Remove ?? and the value after it.")
		return bad()
	var before: Variant = u
	var inner: Type = x.t.args[0] if x.t.kind == NULLABLE else x.t
	var y := expr(a.b, inner if want == null or not _needs_target(a.b) else want)
	u = join(before, u)
	if y.t.kind == ERR:
		return bad()
	var t := x.t
	if x.t.kind == NULL:
		t = y.t
	elif y.t.kind != HOLE and convertible(y, inner) != NO:
		t = inner
	elif y.t.kind != HOLE and convertible(y, x.t) == NO:
		if L.conversion(x.t, y.t) == NO:
			cannot(y, inner, a.b)
			return bad()
		t = y.t
	elif y.t.kind == HOLE:
		t = inner
	var n := Coalesce.new()
	n.a = coerce(x, t, a.a) if t.kind != PRIM and t.key != inner.key else x
	n.b = coerce(y, t, a.b)
	return made(n, a, t, [n.a, n.b])


func _ternary(a: Dictionary, want: Type) -> Expr:
	var c := test(a.a)
	var states := [yes, no]
	u = states[0]
	var x := expr(a.b, want)
	var after: Variant = u
	u = states[1]
	var y := expr(a.d, want)
	u = join(after, u)
	if c.t.kind == ERR or x.t.kind == ERR or y.t.kind == ERR:
		return bad()
	if x.t.kind == VOID or y.t.kind == VOID:
		cannot(x if x.t.kind == VOID else y, want if want != null else L.int_t, a.b if x.t.kind == VOID else a.d)
		return bad()
	var t := _ternary_type(x, y, want)
	if t == null:
		err(a, "Větve ? a : mají různé typy: %s a %s." % [show(x.t), show(y.t)], "The branches of ? and : have different types: %s and %s." % [show(x.t), show(y.t)], "Dej do obou hodnotu stejného typu.", "Use values of the same type in both.")
		return bad()
	x = coerce(x, t, a.b, true)
	y = coerce(y, t, a.d, true)
	if c.cv is bool and x.cv != null and y.cv != null:
		return const_node(x.cv if c.cv else y.cv, t, a)
	var n := Ternary.new()
	n.a = c
	n.b = copied(x)
	n.d = copied(y)
	return made(n, a, t, [c, n.b, n.d])


func _ternary_type(x: Expr, y: Expr, want: Type) -> Type:
	if x.t.kind == HOLE or y.t.kind == HOLE:
		return y.t if x.t.kind == HOLE else x.t
	if x.t.key == y.t.key:
		return x.t
	if not java:
		var there := convertible(x, y.t) != NO
		var back := convertible(y, x.t) != NO
		if there != back:
			return y.t if there else x.t
		if there:
			return y.t if x is Const and x.cv is int else x.t
		return want if want != null and want.kind != HOLE and convertible(x, want) != NO and convertible(y, want) != NO else null
	var a := L.unboxed(x.t)
	var b := L.unboxed(y.t)
	if a != null and b != null and (x.t.kind == PRIM or y.t.kind == PRIM or L.is_number(a) and L.is_number(b)):
		if a.key == b.key:
			return a
		if L.is_number(a) and L.is_number(b):
			if is_whole_constant(x) and x.t.name == "int" and b.name in ["byte", "short", "char"] and L.fits(x.cv, b):
				return b
			if is_whole_constant(y) and y.t.name == "int" and a.name in ["byte", "short", "char"] and L.fits(y.cv, a):
				return a
			var small := const_node(null, a, {})
			var other := const_node(null, b, {})
			return promoted(small, other)
	if want != null and want.kind not in [HOLE, PRIM, VAR] and convertible(x, want) != NO and convertible(y, want) != NO:
		return want
	if x.t.kind == NULL or y.t.kind == NULL:
		return L.boxed(y.t if x.t.kind == NULL else x.t)
	return L.lub(L.boxed(x.t), L.boxed(y.t))


func _cast_expression(a: Dictionary) -> Expr:
	var t := type_of(a.ty)
	var n := operand(a.a, t if _needs_target(a.a) or a.a.k in ["lambda", "mref"] else null)
	if n is Group:
		n = _group_value(n, a.a, t)
	elif n is TypeName:
		return expr(a.a)
	return cast_to(n, t, a)


func _as_expression(a: Dictionary) -> Expr:
	var n := expr(a.a)
	var t := type_of(a.ty)
	if n.t.kind == ERR or t.kind == ERR:
		return bad()
	if not L.is_ref(t) and t.kind != NULLABLE:
		err(a.ty, "Za as patří typ, který může být null.", "The type after as must allow null.", "Napiš %s?, nebo přetypuj: (%s)x." % [show(t), show(t)], "Write %s? or cast: (%s)x." % [show(t), show(t)])
		return bad()
	if L.conversion(n.t, t) == NO and not L.castable(n.t, t):
		err(a, "Typ %s nikdy není %s." % [show(n.t), show(t)], "The type %s is never %s." % [show(n.t), show(t)])
		return bad()
	var out := AsType.new()
	out.a = n
	out.kind = actual(t.args[0] if t.kind == NULLABLE else t, a)
	return made(out, a, t, [n, out.kind])


# ---------------------------------------------------------------- lambdy a odkazy na metody

func _group_value(g: Group, a: Dictionary, want: Type) -> Expr:
	if java or g.methods.is_empty():
		if silent > 0:
			trouble = true
			return bad()
		var name: String = g.methods[0].name if not g.methods.is_empty() else a.get("s", "")
		err(a, "Metodě %s chybí závorky." % name, "The method %s is missing its brackets." % name, "Napiš %s()." % name, "Write %s()." % name)
		return bad()
	return function_value(a, want, g)


func function_value(a: Dictionary, want: Type, g: Group) -> Expr:
	var x := Arg.new()
	x.a = a
	x.e = a
	x.kind = "lambda" if a.k == "lambda" else "group"
	x.n = g
	if want != null and want.kind == ERR:
		return bad()
	if want != null and want.kind != HOLE and not (not java and want.key in ["Object", "Delegate"]):
		return given(x, want)
	if java:
		err(a, "Tady není poznat typ lambdy.", "The type of the lambda is not clear here.", "Ulož ji do proměnné typu Function, Runnable nebo podobného.", "Store it in a variable of the type Function, Runnable or a similar one.")
		return bad()
	return _natural_function(x)


## var f = (int x) => x + 1; dostane typ Func nebo Action.
func _natural_function(x: Arg) -> Expr:
	var inputs := []
	if x.kind == "lambda":
		for p in x.e.params:
			if not p.has("ty") or p.ty.get("s", "") == "var":
				err(p, "Parametru %s lambdy chybí typ." % p.name, "The lambda parameter %s has no type." % p.name, "Napiš (int %s) => …, nebo místo var napiš Func<int, int>." % p.name, "Write (int %s) => … or use Func<int, int> instead of var." % p.name)
				return bad()
			inputs.append(type_of(p.ty))
	else:
		if x.n.methods.size() != 1:
			err(x.a, "Není jasné, která metoda %s to má být." % x.n.methods[0].name, "It is not clear which method %s to use." % x.n.methods[0].name, "Místo var napiš typ, například Func<int, int>.", "Write a type such as Func<int, int> instead of var.")
			return bad()
		inputs = x.n.methods[0].params.map(func(p): return p.type)
	var info := body_info(x, inputs)
	if info.wrong:
		closure(x, inputs, null, null, null)
		return bad()
	var gives: bool = info.value and info.type != null and info.type.kind not in [NULL, HOLE]
	var args := inputs + ([info.type] if gives else [])
	var family: Info = L.generic("Func" if gives else "Action", args.size())
	if family == null or family.tparams.size() != args.size():
		err(x.a, "Lambda má příliš mnoho parametrů.", "The lambda has too many parameters.")
		return bad()
	return given(x, L.make(family, args))


# ---------------------------------------------------------------- volání

func call_expression(a: Dictionary, want: Type) -> Expr:
	var callee: Dictionary = a.a
	var g: Expr
	match callee.k:
		"name":
			g = _callable(callee)
		"member":
			g = member_node(callee, true, true)
		"base", "this":
			err(callee, "%s(…) patří jen do konstruktoru." % ("super" if callee.k == "base" else "this"), "%s(…) belongs only in a constructor." % ("super" if callee.k == "base" else "this"))
			return bad()
		_:
			g = operand(callee)
	if g is Group:
		return _call_methods(g, a, want)
	if g.t.kind == ERR:
		_lost_arguments(a.args)
		return bad()
	if g is TypeName:
		err(callee, "Před %s chybí new." % show(g.of), "The word new is missing before %s." % show(g.of), "Napiš new %s(…)." % show(g.of), "Write new %s(…)." % show(g.of))
		return bad()
	if g.t.kind == CLASS and g.t.info.kind == "delegate":
		var args := arguments(a.args)
		var c := choose(L.members(g.t.info).methods["Invoke"], g.t, args, [], want, callee)
		return call_node(c, g, args, a, null) if c != null else bad()
	var name: String = callee.get("s", "")
	err(callee, "%s není metoda, ale hodnota typu %s." % [name, show(g.t)] if name != "" else "Tahle hodnota se zavolat nedá.", "%s is not a method but a value of type %s." % [name, show(g.t)] if name != "" else "This value cannot be called.",
		"Smaž závorky.", "Remove the brackets.")
	return bad()


## To, co stojí před závorkou volání.
func _callable(a: Dictionary) -> Expr:
	var found := find_name(a.s, true)
	if found.is_empty():
		for info: Info in imported + [L.info("Functions")]:
			var methods := methods_of(info.self_type, a.s).filter(func(m): return m.is_static)
			if not methods.is_empty():
				var g := Group.new()
				g.methods = methods
				g.from = info.self_type
				g.t = L.hole_t
				return g
		var info := find_type(a.s)
		if info != null:
			var n := TypeName.new()
			n.of = L.make(info, whole_arguments(info, []))
			n.t = L.hole_t
			return n
		if java and not find_name(a.s).is_empty():
			err(a, "%s není metoda." % a.s, "%s is not a method." % a.s, "Smaž závorky, nebo zkontroluj jméno metody.", "Remove the brackets or check the method name.")
			return bad()
		unknown_name(a, a.s, true)
		return bad()
	if found[0] == "methods":
		return _own_group(found, a)
	return name_node(a)


func _call_methods(g: Group, a: Dictionary, want: Type) -> Expr:
	var callee: Dictionary = a.a
	var args := arguments(a.args)
	if g.has_meta("nullable"):
		return _value_or_default(g.get_meta("nullable"), args, a)
	var open := g.methods.filter(func(m): return can_access(m.access, m.owner, g.from))
	if open.is_empty() and g.more.is_empty():
		_may_use(g.methods[0].access, g.methods[0].owner, callee, g.methods[0].name, true, g.from)
		return bad()
	var targs: Array = callee.get("targs", []).map(func(x): return type_of(x))
	if targs.any(func(t): return t.kind == ERR):
		return bad()
	if not g.more.is_empty() and (open.is_empty() or attempt(func(): return choose(open, g.from, args, targs, want, callee))[1]):
		var c := _choose_extension(g, args, targs, want, callee, open)
		if c != null:
			return c
		if open.is_empty():
			return bad()
	var c := choose(open, g.from, args, targs, want, callee)
	if c == null or not _check_target(c.m, g, callee):
		return bad()
	return call_node(c, g.target, args, a if callee.k != "member" else callee, g)


func _choose_extension(g: Group, args: Array, targs: Array, want: Type, at: Dictionary, open: Array) -> Expr:
	var first := Arg.new()
	first.a = at.get("a", at)
	first.e = first.a
	first.n = g.target
	var all: Array = [first] + args
	var fitting := g.more.filter(func(m): return _receiver_fits(m, g.target.t))
	if fitting.is_empty():
		if open.is_empty():
			unknown_member(g.target.t, g.more[0].name, at, true)
		return null
	if not open.is_empty() and attempt(func(): return choose(fitting, null, all, targs, want, at))[1]:
		return null
	var c := choose(fitting, null, all, targs, want, at)
	return call_node(c, null, all, at, null) if c != null else (bad() if open.is_empty() else null)


func _check_target(m: Method, g: Group, at: Dictionary) -> bool:
	if m.is_static or m.local != null:
		if g.target != null and not java and at.k == "member" and not g.static_only:
			err(at, "Metoda %s patří třídě, ne objektu." % m.name, "The method %s belongs to the class, not to an object." % m.name, "Napiš %s.%s(…)." % [m.owner.name, m.name], "Write %s.%s(…)." % [m.owner.name, m.name])
			return false
		return true
	if g.static_only:
		err(at, "Metoda %s potřebuje objekt." % m.name, "The method %s needs an object." % m.name, "Vytvoř objekt a zavolej objekt.%s(…)." % m.name, "Create an object and call object.%s(…)." % m.name)
		return false
	if not g.instance:
		if ctx.early and g.hops == 0 and not ctx.is_static:
			_too_early(m.name, at)
		else:
			_needs_object(m.name, at, m.owner)
		return false
	if g.direct and m.is_abstract:
		err(at, "Metoda %s předka nemá tělo." % m.name, "The parent method %s has no body." % m.name, "Napiš její obsah tady.", "Write its content here.")
		return false
	return true


func _value_or_default(o: Expr, args: Array, a: Dictionary) -> Expr:
	var t: Type = o.t.args[0]
	var n := Coalesce.new()
	n.a = o
	if args.is_empty():
		n.b = _default({"l": a.l, "c": a.c, "n": a.n}, t)
	else:
		n.b = given(args[0], t)
	return made(n, a, t, [o, n.b])


# ---------------------------------------------------------------- indexy

func index_node(a: Dictionary) -> Expr:
	var o := expr(a.a)
	if o.t.kind == ERR:
		return bad()
	var n := indexer(o, o.t, a.args, a)
	if n is Place and a.a.k == "name" and not n is PropertyAt:
		n.name = a.a.s
	return n


func indexer(o: Expr, t: Type, args: Array, a: Dictionary) -> Expr:
	if t.kind == ARRAY:
		return _element(o, t, args, a)
	if java or t.kind == NULLABLE:
		return _no_index(t, a)
	var last: Dictionary = args[0]
	if last.k == "range":
		if t.key != "String":
			err(last, "Rozsah .. umí jen pole a text.", "A range .. works only with arrays and strings.", "U seznamu použij GetRange(od, počet).", "Use GetRange(from, count) for a list.")
			return bad()
		return _slice(o, t, last, a)
	var found := _indexers(t)
	if found.is_empty():
		return _no_index(t, a)
	if last.k == "name" and args.size() == 1 and not find_name(last.s).is_empty():
		var by := expr(last)
		if by.t.key == "Index" and found[0].parameters[0].type.key == "int" or by.t.key == "Range" and t.key == "String":
			return _index_by(o, t, by, last, a)
	if last.k == "from_end":
		var slot := new_slot()
		var keep := Remember.new()
		keep.slot = slot
		keep.a = o
		made(keep, a, t, [o])
		return _property(found[0], keep, [_from_end(last, slot)], t, a)
	if found.size() == 1:
		var f: Field = found[0]
		if f.parameters.size() != args.size():
			err(a, "Do hranatých závorek patří %s." % counted(f.parameters.size(), "hodnota", "hodnoty", "hodnot"), "The square brackets need %s." % counted_en(f.parameters.size(), "value"))
			return bad()
		var map := member_map(f.owner, t)
		var nodes := []
		for i in args.size():
			var p := L.subst(f.parameters[i].type, map)
			nodes.append(copied(coerce(expr(args[i], p), p, args[i])))
		return _property(f, o, nodes, t, a)
	var list := arguments(args.map(func(e): return {"e": e}))
	var c := choose(found.map(func(f): return f.getter if f.getter != null else f.setter), t, list, [], null, a)
	if c == null:
		return bad()
	return _property(c.m.field, o, placed(c, list, a), t, a)


func _indexers(t: Type) -> Array:
	var out := []
	if t.kind == VAR:
		for b: Type in t.bounds:
			out.append_array(_indexers(b))
		return out
	var info := L.info_of(t)
	while info != null:
		L.members(info)
		for name in info.fields:
			if name.begins_with("this"):
				out.append(info.fields[name])
		if out.is_empty():
			for i: Type in info.ifaces:
				out.append_array(_indexers(i))
		if not out.is_empty():
			break
		info = info.base.info if info.base != null else null
	return out


func _property(f: Field, o: Expr, args: Array, from: Type, a: Dictionary) -> Expr:
	if not _may_use(f.access, f.owner, a, "[]", false):
		return bad()
	var n: PropertyAt = LibProperty.new() if f.owner.lib else PropertyAt.new()
	n.a = o
	n.args = args
	n.getter = f.getter
	n.setter = f.setter
	n.field = f
	n.direct = _is_base(o)
	n.name = o.name
	return made(n, a, L.subst(f.type, member_map(f.owner, from)), [o] + args)


func _element(o: Expr, t: Type, args: Array, a: Dictionary) -> Expr:
	if args.size() != t.rank:
		err(a, "Pole má %s, ale indexů je %d." % [counted(t.rank, "rozměr", "rozměry", "rozměrů"), args.size()] if t.rank > 1 else "Pole má jen jeden rozměr.", "The array has %s, but the number of indexes is %d." % [counted_en(t.rank, "dimension"), args.size()],
			"Napiš %s." % ("pole[radek, sloupec]" if t.rank > 1 else "pole[radek][sloupec]"), "Write %s." % ("array[row, column]" if t.rank > 1 else "array[row][column]"))
		return bad()
	if t.rank > 1:
		var many := ElementMany.new()
		many.a = o
		for e in args:
			many.args.append(_whole_index(e))
		return made(many, a, t.args[0], [o] + many.args)
	var e: Dictionary = args[0]
	if e.k == "range":
		return _slice(o, t, e, a)
	var n := ElementAt.new()
	if e.k == "from_end":
		var slot := new_slot()
		var keep := Remember.new()
		keep.slot = slot
		keep.a = o
		n.a = made(keep, a, t, [o])
		n.i = _from_end(e, slot)
	else:
		n.a = o
		n.i = _whole_index(e)
		if not java and n.i.t.key in ["Index", "Range"]:
			return _index_by(o, t, n.i, e, a)
		if n.i.t.kind == ERR:
			return bad()
		if n.i.cv is int and n.i.cv < 0:
			if not java:
				warn(e, "Index nesmí být záporný.", "The index must not be negative.", "První prvek má index 0.", "The first element has the index 0.")
	return made(n, a, t.args[0], [n.a, n.i])


## pole[i], kde i je hodnota typu Index nebo Range
func _index_by(o: Expr, t: Type, by: Expr, e: Dictionary, a: Dictionary) -> Expr:
	if by.t.key == "Range":
		var cut := Slice.new()
		cut.a = o
		cut.whole = by
		return made(cut, a, t, [o, by])
	var slot := new_slot()
	var keep := Remember.new()
	keep.slot = slot
	keep.a = o
	made(keep, a, t, [o])
	var at := IndexFromEnd.new()
	at.slot = slot
	at.a = by
	at.stored = true
	made(at, e, L.int_t, [by])
	if t.kind != ARRAY:
		return _property(_indexers(t)[0], keep, [at], t, a)
	var n := ElementAt.new()
	n.a = keep
	n.i = at
	return made(n, a, t.args[0], [keep, at])


func _from_end(e: Dictionary, slot: int) -> Expr:
	var n := IndexFromEnd.new()
	n.slot = slot
	n.a = coerce(expr(e.a), L.int_t, e)
	return made(n, e, L.int_t, [n.a])


func _slice(o: Expr, t: Type, e: Dictionary, a: Dictionary) -> Expr:
	var n := Slice.new()
	n.a = o
	n.from = _range_end(e.get("a", {}))
	n.to = _range_end(e.get("b", {}))
	return made(n, a, t, [o, n.from, n.to])


func _no_index(t: Type, a: Dictionary) -> Expr:
	var cs := "Typ %s hranaté závorky neumí." % show(t)
	var en := "The type %s cannot be used with square brackets." % show(t)
	if java and t.key == "String":
		err(a, cs, en, "Znak přečteš přes text.charAt(i).", "Read a character with text.charAt(i).")
	elif java and L.as_super(t, L.info("List")) != null:
		err(a, cs, en, "Prvek přečteš přes seznam.get(i).", "Read an element with list.get(i).")
	elif java and L.as_super(t, L.info("Map")) != null:
		err(a, cs, en, "Hodnotu přečteš přes mapa.get(klic).", "Read a value with map.get(key).")
	else:
		err(a, cs, en, "Index mají pole a seznamy.", "Arrays and lists have an index.")
	return bad()


# ---------------------------------------------------------------- a?.b

func _conditional(a: Dictionary) -> Expr:
	var o := expr(a.a)
	if o.t.kind == ERR:
		return bad()
	if not L.is_ref(o.t) and o.t.kind not in [NULLABLE, VAR]:
		err(a, "Typ %s nikdy není null, stačí tečka." % show(o.t), "The type %s is never null, a plain dot is enough." % show(o.t), "Nahraď ?. tečkou.", "Replace ?. with a dot.")
		return bad()
	var n := Conditional.new()
	n.a = o
	n.slot = new_slot()
	_its.append([n.slot, o.t.args[0] if o.t.kind == NULLABLE else o.t])
	var before: Variant = u
	n.b = expr(a.b)
	u = join(before, u)
	_its.pop_back()
	if n.b.t.kind == ERR:
		return bad()
	return made(n, a, n.b.t if n.b.t.kind in [VOID, VAR] else L.nullable(n.b.t), [o, n.b])


# ---------------------------------------------------------------- co doplní potomci

func is_expression(_a: Dictionary) -> Expr:
	return bad()


func switch_expression(_a: Dictionary, _want: Type) -> Expr:
	return bad()

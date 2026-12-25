extends "res://scripts/systems/lang/typed_scope.gd"
## Převody hodnot mezi typy a operátory: co jazyk dovolí, jaký uzel to provede a kolik vyjde z konstant.

const Decimal = preload("res://scripts/systems/lang/typed_decimal.gd")
const PARSERS := {"int": ["int.Parse(…)", "Integer.parseInt(…)"], "double": ["double.Parse(…)", "Double.parseDouble(…)"],
	"long": ["long.Parse(…)", "Long.parseLong(…)"], "decimal": ["decimal.Parse(…)", ""], "float": ["float.Parse(…)", "Float.parseFloat(…)"]}
const OPERATOR_NAMES := {"+": "sčítat", "-": "odečítat", "*": "násobit", "/": "dělit", "%": "dělit se zbytkem", "<": "porovnávat přes <",
	">": "porovnávat přes >", "<=": "porovnávat přes <=", ">=": "porovnávat přes >="}

enum {ADD, SUB_OP, MUL, DIV, REST}


# ---------------------------------------------------------------- převody

## Jméno zápisu čísla za běhu: byte Javy má znaménko.
func number_name(t: Type) -> String:
	return "byte_java" if java and t.name == "byte" else t.name


func is_whole_constant(n: Expr) -> bool:
	return (n.cv is int or n.cv is Vector2i) and n.t.kind == PRIM


## Druh převodu hodnoty na typ. assigned = přiřazení, kde Java dovolí zúžit konstantu.
func convertible(n: Expr, to: Type, assigned := true) -> int:
	var kind := L.conversion(n.t, to)
	if kind != NO:
		return kind
	if is_whole_constant(n) and (assigned or not java):
		var goal := to
		if java and to.kind == CLASS:
			goal = L.unboxed(to)
			if goal == null or goal.name not in ["byte", "short", "char"]:
				return NO
		elif to.kind == NULLABLE:
			goal = to.args[0]
		if goal.kind == PRIM and goal.name in L.RANGES and L.fits(n.cv, goal):
			if java and n.t.name in ["byte", "short", "char", "int"] and goal.name in ["byte", "short", "char"]:
				return LITERAL
			if not java and (n.t.name == "int" and goal.name != "char" or n.t.name == "long" and goal.name == "ulong"):
				return LITERAL
		if not java and goal.kind == CLASS and goal.info.kind == "enum" and n.cv is int and n.cv == 0 and n is Const:
			return LITERAL
	if not java and user_conversion(n.t, to, false) != null:
		return USER
	return NO


## Typ knihovny C# s vlastními operátory a převody.
func _has_operators(info: Info) -> bool:
	return not java and info.name in ["BigInteger", "Index"] and L.members(info) != null


## Uživatelský převod C# (implicit operator, s explicit i explicit operator).
func user_conversion(from: Type, to: Type, explicit: bool) -> Method:
	var best: Method = null
	for t in [from, to]:
		var x: Type = t.args[0] if t.kind == NULLABLE else t
		if x.kind != CLASS or x.info.lib and not _has_operators(x.info):
			continue
		for name in (["op_implicit", "op_explicit"] if explicit else ["op_implicit"]):
			for m: Method in x.info.methods.get(name, []):
				var map := L.mapping(x)
				var given := L.conversion(from, L.subst(m.params[0].type, map))
				var made := L.conversion(L.subst(m.ret, map), to)
				if given == SAME and made == SAME:
					return m
				if best == null and given != NO and made != NO:
					best = m
	return best


## Převede hodnotu na typ, nebo nahlásí, proč to nejde.
func coerce(n: Expr, to: Type, at: Dictionary, assigned := true) -> Expr:
	if n.t.kind == ERR or to.kind in [ERR, HOLE]:
		return n
	var kind := convertible(n, to, assigned)
	if kind == NO:
		cannot(n, to, at)
		return bad()
	return turn(n, to, kind, at)


## Uzel převodu, o kterém už víme, že jde.
func turn(n: Expr, to: Type, kind: int, at: Dictionary) -> Expr:
	match kind:
		SAME, SUB:
			if java and n.t.kind == CLASS and n.t.key != to.key and to.kind != ERR:
				return _tag(n, to, at)
			return n
		NUM, LITERAL:
			return _number(n, to, at)
		BOX:
			var out := n
			if java:
				var inner := L.unboxed(to)
				if inner != null and inner.key != n.t.key:
					out = _number(n, inner, at)
				return _tag(out, to, at) if inner == null else out
			return _tag(n, to, at)
		UNBOX:
			var u_node := Unbox.new()
			u_node.a = n
			var inner := L.unboxed(n.t)
			made(u_node, at, inner, [n])
			return u_node if inner.key == to.key else _number(u_node, to, at)
		WRAP:
			var inner: Type = to.args[0]
			var k := convertible(n, inner)
			return turn(n, inner, k, at) if k != NO else n
		LIFT:
			if n.t.args[0].key == to.args[0].key:
				return n
			return _lifted_number(n, to, at)
		PAIRS:
			return _pairs(n, to, at)
		USER:
			return _by_user(n, to, user_conversion(n.t, to, false), at)
	return n


func _by_user(n: Expr, to: Type, m: Method, at: Dictionary) -> Expr:
	var map := L.mapping(n.t if n.t.kind == CLASS and n.t.info == m.owner else to)
	var given := coerce(n, L.subst(m.params[0].type, map), at)
	if m.owner.lib:
		return coerce(_library_operator(m, [given], m.ret, at), to, at)
	var c := CallOne.new()
	c.a = given
	c.method = m
	var out := made(c, at, L.subst(m.ret, map), [c.a])
	return coerce(out, to, at)


func _library_operator(m: Method, given: Array, ret: Type, at: Dictionary) -> Expr:
	var c := CallLib.new()
	c.fn = m.fn
	c.want = ret
	c.args.assign(given)
	return made(c, at, ret, given)


## long, short a podobná čísla si v proměnné typu Object pamatují, čím byla.
func _tag(n: Expr, to: Type, at: Dictionary) -> Expr:
	var from: Type = L.unboxed(n.t) if java else (n.t.args[0] if n.t.kind == NULLABLE else n.t)
	if from == null or from.kind != PRIM or from.name in ["int", "double", "float", "char", "bool", "decimal"]:
		return n
	if to.kind == CLASS and L.unboxed(to) != null and java or to.kind == HOLE:
		return n
	var b := Box.new()
	b.a = n
	b.as_type = L.boxed(from)
	return made(b, at, n.t, [n])


## Číselný převod; konstantu spočítá hned.
func _number(n: Expr, to: Type, at: Dictionary) -> Expr:
	if java and to.kind == CLASS:
		to = L.unboxed(to)
	if to.kind == NULLABLE:
		to = to.args[0]
	if to.kind == CLASS and to.info.kind == "enum":
		var e := IntToEnum.new()
		e.a = n
		return made(e, at, to, [n])
	if n.t.key == to.key or to.kind != PRIM:
		return n
	if n.cv != null:
		var v: Variant = Decimal.number(n.cv, number_name(n.t), number_name(to), java)
		return const_node(v, to, at)
	if to.name == "double" and n.t.name not in ["decimal", "ulong"]:
		var d := ToDouble.new()
		d.a = n
		return made(d, at, to, [n])
	if L.is_integer(n.t) and L.is_integer(to) and to.name in L.wider.get(n.t.name, []):
		return _retyped(n, to, at)
	return _cast(n, n.t, to, at)


## Stejná hodnota pod jiným typem.
func _retyped(n: Expr, to: Type, at: Dictionary) -> Expr:
	var s := Retype.new()
	s.a = n
	return made(s, at, to, [n])


func _cast(n: Expr, from: Type, to: Type, at: Dictionary) -> Expr:
	var c := Cast.new()
	c.a = n
	c.from = number_name(from)
	c.to = number_name(to)
	c.checked = ctx != null and ctx.checked
	return made(c, at, to, [n])


func _lifted_number(n: Expr, to: Type, at: Dictionary) -> Expr:
	var c := Cast.new()
	c.a = n
	c.from = number_name(n.t.args[0])
	c.to = number_name(to.args[0])
	return made(c, at, to, [n])


func _pairs(n: Expr, to: Type, at: Dictionary) -> Expr:
	var temp := new_slot()
	var items := []
	var plain := true
	for i in to.args.size():
		var from := get_slot(temp, n.t.args[i])
		var item := coerce(from, to.args[i], at)
		plain = plain and item == from
		items.append(item)
	if plain:
		return n
	var p := Pairs.new()
	p.a = n
	p.items = items
	p.temp = temp
	return made(p, at, to, [n] + items)


## Struktura uložená v proměnné se při dalším použití kopíruje.
func copied(n: Expr) -> Expr:
	if java or not (n is Place or n is CallLib or n is This) or n.t == null or not L.is_struct(n.t):
		return n
	var c := Copy.new()
	c.a = n
	c.l = n.l
	c.h = n.h + 1
	c.t = n.t
	return c


var _answer := ""               ## "Lambda" nebo "Metoda", když se převádí její výsledek


## Hlášky k převodu, který nejde.
func cannot(n: Expr, to: Type, at: Dictionary) -> void:
	var from := n.t
	if from.kind == VOID:
		err(at, "Tahle metoda nic nevrací.", "This method returns nothing.", "Zavolej ji samostatně, nebo jí změň návratový typ.", "Call it on its own line or change its return type.")
		return
	if from.kind == NULL:
		var nullable_name := show(L.boxed(to)) if java else show(to) + "?"
		err(at, "Typ %s nemůže mít hodnotu null." % show(to), "The type %s cannot be null." % show(to), "Použij typ %s, nebo jinou hodnotu." % nullable_name, "Use the type %s or another value." % nullable_name)
		return
	var a := show(from)
	var b := show(to)
	var cs := "Hodnota typu %s se nedá uložit jako %s." % [a, b]
	var en := "A value of type %s cannot be used as %s." % [a, b]
	if _answer != "":
		cs = "%s tu má vracet %s, ale vrací %s." % [_answer, b, a]
		en = "The %s must return %s here but returns %s." % ["lambda" if _answer == "Lambda" else "method", b, a]
	var hint := _conversion_hint(n, from, to)
	err(at, cs, en, hint[0], hint[1])


func _conversion_hint(n: Expr, from: Type, to: Type) -> Array:
	var text := from.key == "String"
	if java and from.kind == CLASS and from.info.lib and from.info.name.begins_with("Optional") and not (to.kind == CLASS and to.info.name.begins_with("Optional")):
		return ["Hodnota tam nemusí být. Vytáhni ji přes orElse(…).", "The value may be missing. Get it with orElse(…)."]
	if from.kind == CLASS and to.kind == CLASS and from.info == to.info and from.info.lib and L.as_super(from, L.info("Collection" if java else "IEnumerable")) != null:
		return ["Kolekce s jinými prvky je jiný typ. Vytvoř novou: new ArrayList<>(…).", "A collection with other elements is a different type. Create a new one: new ArrayList<>(…)."] if java else \
			["Kolekce s jinými prvky je jiný typ. Vytvoř novou: new %s(…)." % show(to), "A collection with other elements is a different type. Create a new one: new %s(…)." % show(to)]
	if to.key == "String":
		if from.key == "char":
			return ["Text piš do uvozovek \"…\".", "Write text in double quotes \"…\"."] if n.cv != null else \
				["Napiš %s." % ("String.valueOf(…)" if java else "….ToString()"), "Write %s." % ("String.valueOf(…)" if java else "….ToString()")]
		return ["Převeď ji přes %s." % ("String.valueOf(…)" if java else ".ToString()"), "Convert it with %s." % ("String.valueOf(…)" if java else ".ToString()")]
	if text and to.key == "char":
		return ["Jeden znak piš do apostrofů 'a'.", "Write a single character in single quotes 'a'."]
	if text and to.kind == PRIM and PARSERS.has(to.name):
		return ["Text převeď na číslo přes %s." % PARSERS[to.name][int(java)], "Convert the text to a number with %s." % PARSERS[to.name][int(java)]]
	if to.key == "bool":
		return ["Podmínka musí být pravda, nebo nepravda. Napiš porovnání, například x > 0.", "A condition must be true or false. Write a comparison, for example x > 0."]
	if from.kind == NULLABLE and from.args[0].key == to.key:
		return ["Hodnota tu nemusí být. Napiš x ?? 0, nebo x.Value.", "The value may be missing. Write x ?? 0 or x.Value."]
	if L.is_number(from) and L.is_number(to):
		if n is Const and n.t.name == "double" and to.name in ["float", "decimal"]:
			var suffix := "f" if to.name == "float" else "m"
			return ["Za číslo napiš %s." % suffix, "Add %s after the number." % suffix]
		return ["Přetypuj ji: (%s)hodnota. Část čísla se tím může ztratit." % show(to), "Cast it: (%s)value. A part of the number may be lost." % show(to)]
	if L.castable(from, to):
		return ["Jestli tam ten typ opravdu je, přetypuj ho: (%s)hodnota." % show(to), "If the value really has that type, cast it: (%s)value." % show(to)]
	if to.kind == CLASS and to.info.kind == "interface" and from.kind == CLASS and not from.info.lib:
		return ["Třída %s rozhraní %s neuvádí v hlavičce." % [from.info.name, show(to)], "The class %s does not list the interface %s." % [from.info.name, show(to)]]
	return ["Změň typ, nebo hodnotu.", "Change the type or the value."]


## (typ)hodnota
func cast_to(n: Expr, to: Type, at: Dictionary) -> Expr:
	if n.t.kind == ERR or to.kind == ERR:
		return bad()
	if n.t.kind == VOID or to.kind == VOID:
		cannot(n, to, at)
		return bad()
	if n.t.kind == PRIM and to.kind == PRIM and L.is_number(n.t) and L.is_number(to):
		if n.cv != null and not java and not ctx.wraps and L.is_integer(to) and not Decimal.in_range(n.cv, to.name):
			err(at, "Číslo se do typu %s nevejde." % show(to), "The constant does not fit in %s." % show(to), "Použij menší číslo nebo větší typ.", "Use a smaller number or a larger type.")
			return bad()
		var out := _number(n, to, at) if n.t.key != to.key else n
		if out is Const:
			return const_node(out.cv, to, at)
		return _retyped(out, to, at) if out is Place else out
	var kind := convertible(n, to)
	if kind != NO:
		var out := turn(n, to, kind, at)
		return out if out.t.key == to.key and not out is Place else _retyped(out, to, at)
	if not java:
		var out := _cast_csharp(n, to, at)
		if out != null:
			return out
	if not L.castable(n.t, to):
		var hint := _conversion_hint(n, n.t, to)
		err(at, "Typ %s nejde přetypovat na %s." % [show(n.t), show(to)], "The type %s cannot be cast to %s." % [show(n.t), show(to)], hint[0], hint[1])
		return bad()
	if java and to.kind == PRIM:
		var goal := L.unboxed(n.t)
		if goal == null:
			n = _checked_cast(n, L.boxed(to), at)
		var u_node := Unbox.new()
		u_node.a = n
		made(u_node, at, goal if goal != null else to, [n])
		return _number(u_node, to, at)
	if java and L.erase(to).key == L.object_t.key:
		return _retyped(n, to, at)
	return _checked_cast(n, to, at)


func _checked_cast(n: Expr, to: Type, at: Dictionary) -> Expr:
	var c := CastTo.new()
	c.a = n
	c.kind = actual(to, at)
	return made(c, at, to, [n, c.kind])


func _cast_csharp(n: Expr, to: Type, at: Dictionary) -> Expr:
	var m := user_conversion(n.t, to, true)
	if m != null:
		return _by_user(n, to, m, at)
	var from := n.t
	if from.kind == NULLABLE and to.kind != NULLABLE and to.kind != CLASS or from.kind == NULLABLE and to.kind == CLASS and L.is_value_info(to.info):
		var u_node := Unbox.new()
		u_node.a = n
		return cast_to(made(u_node, at, from.args[0], [n]), to, at)
	if to.kind == NULLABLE and from.kind != CLASS or to.kind == NULLABLE and from.kind == CLASS and from.info.kind == "enum":
		if from.kind == NULLABLE:
			return _lifted_number(n, to, at) if L.is_number(from.args[0]) and L.is_number(to.args[0]) else null
		return _retyped(cast_to(n, to.args[0], at), to, at)
	if from.kind == CLASS and from.info.kind == "enum" and (L.is_number(to) or to.kind == CLASS and to.info.kind == "enum"):
		return cast_to(enum_number(n, at), to, at) if to.name != "int" else enum_number(n, at)
	if to.kind == CLASS and to.info.kind == "enum" and L.is_number(from):
		var e := IntToEnum.new()
		e.a = _number(n, L.int_t, at)
		return made(e, at, to, [e.a])
	return null


func enum_number(n: Expr, at: Dictionary) -> Expr:
	if n is EnumAt:
		return const_node(n.info.values[n.which], L.int_t, at)
	var e := EnumToInt.new()
	e.a = n
	return made(e, at, L.int_t if n.t.kind != NULLABLE else L.nullable(L.int_t), [n])


## Uzel, který za běhu vrátí skutečný typ.
func actual(t: Type, at: Dictionary) -> Expr:
	var n := Actual.new()
	n.of = t
	if not java and t.open:
		var c := ctx
		while c != null and c.types == null:
			c = c.parent if c.kind != "method" else null
		if c != null and c.types != null:
			n.types = reach(c.types, ctx)
	return made(n, at, t, [n.types] if n.types != null else [])


## C#: sestavený typ generické třídy, na kterém se používá její statický člen. Jinde null.
func static_home(info: Info, from: Type, at: Dictionary) -> Expr:
	if java or info == null or info.lib or info.tparams.is_empty():
		return null
	var t: Type = L.as_super(from, info) if from != null and from.kind == CLASS else null
	return actual(t if t != null else info.self_type, at)


# ---------------------------------------------------------------- operátory

## Po operaci s chybou vrátí bad(), aby se chyba neopakovala.
func binary(op: String, x: Expr, y: Expr, at: Dictionary) -> Expr:
	if x.t.kind == ERR or y.t.kind == ERR:
		return bad()
	if x is TypeName or y is TypeName or x is Group or y is Group:
		return _wrong_operands(op, x, y, at)
	if x.t.kind == VOID or y.t.kind == VOID:
		cannot(x if x.t.kind == VOID else y, L.int_t, at)
		return bad()
	if not java:
		var own := _user_operator(op, [x, y], at)
		if own != null:
			return own
	if op in ["==", "!="]:
		return equality(x, y, op == "!=", at)
	if op == "+" and (x.t.key == "String" or y.t.key == "String"):
		return concat(x, y, at)
	if not java:
		var special := _binary_csharp(op, x, y, at)
		if special != null:
			return special
	else:
		if x.t.kind != PRIM and L.unboxed(x.t) != null:
			x = turn(x, L.unboxed(x.t), UNBOX, at)
		if y.t.kind != PRIM and L.unboxed(y.t) != null:
			y = turn(y, L.unboxed(y.t), UNBOX, at)
	if x.t.key == "bool" and y.t.key == "bool" and op in ["&", "|", "^"]:
		var b := BoolOp.new()
		b.op = op
		return pair(b, x, y, at, L.bool_t)
	if not L.is_number(x.t) or not L.is_number(y.t):
		return _wrong_operands(op, x, y, at)
	return _arithmetic(op, x, y, at)


func _wrong_operands(op: String, x: Expr, y: Expr, at: Dictionary) -> Expr:
	if silent > 0:
		trouble = true
		return bad()
	var a := show(x.t) if x.t != null else "?"
	var b := show(y.t) if y.t != null else "?"
	if x is Group or y is Group:
		var group: Group = x if x is Group else y
		var name: String = (group.methods + group.more)[0].name
		err(at, "Metodě %s chybí závorky." % name, "The method %s is missing its brackets." % name, "Napiš %s()." % name, "Write %s()." % name)
		return bad()
	var cs := "Hodnoty %s a %s nejde %s." % [a, b, OPERATOR_NAMES.get(op, "spojit operátorem " + op)]
	var en := "The operator %s cannot be used with %s and %s." % [op, a, b]
	if "String" in [x.t.key, y.t.key] and op in ["<", ">", "<=", ">="] and (L.is_number(x.t) or L.is_number(y.t)):
		err(at, cs, en, "Text nejdřív převeď na číslo přes %s." % PARSERS.int[int(java)], "Convert the text to a number first with %s." % PARSERS.int[int(java)])
	elif x.t.key == "String" and y.t.key == "String" and op in ["<", ">", "<=", ">="]:
		var way := ("a.compareTo(b) %s 0" if java else "string.Compare(a, b) %s 0") % op
		err(at, cs, en, "Texty porovnej přes %s." % way, "Compare texts with %s." % way)
	elif "decimal" in [a, b] and ("double" in [a, b] or "float" in [a, b]):
		err(at, cs, en, "Číslu decimal napiš na konec m, nebo jednu stranu přetypuj.", "Add m to the decimal number or cast one side.")
	elif "String" in [x.t.key, y.t.key] and op in ["-", "*", "/", "%"]:
		var parser: String = PARSERS.int[int(java)]
		err(at, cs, en, "Text nejdřív převeď na číslo přes %s." % parser, "Convert the text to a number first with %s." % parser)
	elif NULLABLE in [x.t.kind, y.t.kind]:
		err(at, cs, en, "Hodnota s otazníkem může chybět. Napiš x ?? 0.", "A value with a question mark may be missing. Write x ?? 0.")
	else:
		err(at, cs, en, "Zkontroluj typy na obou stranách.", "Check the types on both sides.")
	return bad()


## Zlomky, výčty, delegáty, vektory a int? v C#. null = obyčejná operace.
func _binary_csharp(op: String, x: Expr, y: Expr, at: Dictionary) -> Expr:
	if x.t.kind == NULLABLE or y.t.kind == NULLABLE or NULL in [x.t.kind, y.t.kind]:
		return _lifted(op, x, y, at)
	if x.t.key == "Vec2" and (op in ["+", "-"] and y.t.key == "Vec2" or op == "*" and convertible(y, L.double_t) != NO):
		var v := VectorOp.new()
		v.op = op
		return pair(v, x, y if op != "*" else coerce(y, L.double_t, at), at, x.t)
	if op in ["+", "-"] and x.t.kind == CLASS and x.t.info.kind == "delegate" and L.conversion(y.t, x.t) != NO:
		var c := Combine.new()
		c.remove = op == "-"
		return pair(c, x, y, at, x.t)
	var ex := x.t.kind == CLASS and x.t.info.kind == "enum"
	var ey := y.t.kind == CLASS and y.t.info.kind == "enum"
	if not (ex or ey):
		return null
	if ex and ey and x.t.key != y.t.key:
		return _wrong_operands(op, x, y, at)
	var a := enum_number(x, at) if ex else x
	var b := enum_number(y, at) if ey else y
	if op in ["<", ">", "<=", ">="] and ex and ey or op == "-" and ex and ey:
		return _arithmetic(op, a, b, at)
	if op in ["&", "|", "^"] and ex and ey or op in ["+", "-"] and (L.is_integer(a.t) and L.is_integer(b.t)):
		var e := IntToEnum.new()
		e.a = _arithmetic(op, a, b, at)
		return made(e, at, x.t if ex else y.t, [e.a])
	return _wrong_operands(op, x, y, at)


## Operace nad int?: počítá se, jen když jsou obě hodnoty.
func _lifted(op: String, x: Expr, y: Expr, at: Dictionary) -> Expr:
	if x.t.kind == NULL or y.t.kind == NULL:
		return _wrong_operands(op, x, y, at)
	var left := new_slot()
	var right := new_slot()
	var inner := binary(op, get_slot(left, x.t.args[0] if x.t.kind == NULLABLE else x.t), get_slot(right, y.t.args[0] if y.t.kind == NULLABLE else y.t), at)
	if inner.t.kind == ERR:
		return inner
	var n := Lift.new()
	n.a = x
	n.b = y
	n.op = inner
	n.left = left
	n.right = right
	var compares := op in ["<", ">", "<=", ">="]
	n.missing = false if compares else null
	if inner.t.key == "bool" and op in ["&", "|"]:
		n.decides = op == "|"
	return made(n, at, L.bool_t if compares else L.nullable(inner.t), [x, y, inner])


func _user_operator(op: String, given: Array, at: Dictionary) -> Expr:
	var found := []
	for n: Expr in given:
		var t: Type = n.t.args[0] if n.t.kind == NULLABLE else n.t
		var seen := t
		while seen != null and seen.kind == CLASS and (not seen.info.lib or _has_operators(seen.info)):
			for m: Method in seen.info.methods.get("op_" + op, []):
				if m.params.size() == given.size() and not found.any(func(f): return f[0] == m):
					found.append([m, L.mapping(seen)])
			seen = L.subst(seen.info.base, L.mapping(seen)) if seen.info.base != null else null
	var best: Array = []
	for f in found:
		var fits := true
		var exact := 0
		for i in given.size():
			var kind := convertible(given[i], L.subst(f[0].params[i].type, f[1]))
			fits = fits and kind != NO
			exact += int(kind == SAME)
		if fits and (best.is_empty() or exact > best[2]):
			best = [f[0], f[1], exact]
	if best.is_empty():
		return null
	var list := []
	for i in given.size():
		list.append(copied(coerce(given[i], L.subst(best[0].params[i].type, best[1]), at)))
	if best[0].owner.lib:
		return _library_operator(best[0], list, best[0].ret, at)
	var c := CallStatic.new()
	c.method = best[0]
	c.args.assign(list)
	c.kind = static_home(best[0].owner, L.subst(best[0].owner.self_type, best[1]), at)
	return made(c, at, L.subst(best[0].ret, best[1]), c.args)


## Společný typ obou čísel podle pravidel jazyka, nebo null.
func promoted(x: Expr, y: Expr) -> Type:
	var a := x.t.name
	var b := y.t.name
	if not java:
		for pick in [[x, b], [y, a]]:          # konstanta int se přizpůsobí uint a ulong
			if pick[0].cv is int and pick[0].t.name == "int" and pick[1] in ["uint", "ulong"] and pick[0].cv >= 0:
				return L.prims[pick[1]]
	for name in ["decimal", "double", "float", "ulong", "long", "uint"]:
		if name != a and name != b:
			continue
		var other := b if name == a else a
		if name == "decimal" and other in ["double", "float"] or name == "ulong" and other in ["long", "int", "short", "sbyte"]:
			return null
		if name == "uint" and other in ["int", "short", "sbyte"]:
			return L.long_t
		return L.prims[name]
	return L.int_t


func _arithmetic(op: String, x: Expr, y: Expr, at: Dictionary) -> Expr:
	if op in ["<<", ">>", ">>>"]:
		return _shift(op, x, y, at)
	var t := promoted(x, y)
	if t == null or op in ["&", "|", "^"] and not L.is_integer(t):
		return _wrong_operands(op, x, y, at)
	x = _number(x, t, at)
	y = _number(y, t, at)
	if op in ["<", "<=", ">", ">="]:
		var less: Pair = LessBy.new() if t.name == "decimal" else (LessUlong.new() if t.name == "ulong" else Less.new())
		less.op = ["<", "<=", ">", ">="].find(op)
		var out := pair(less, x, y, at, L.bool_t)
		if x.cv != null and y.cv != null and not less is LessUlong:
			var c := Decimal.order(x.cv, y.cv)
			out = const_node([c == -1, c == -1 or c == 0, c == 1, c == 1 or c == 0][less.op], L.bool_t, at)
		return out
	if not java and op in ["/", "%"] and x.cv != null and y.cv != null and (L.is_integer(t) or t.name == "decimal") and Decimal.order(y.cv, Decimal.number(0, "int", t.name, false)) == 0:
		err(at, "Dělíš nulou.", "This divides by zero.", "Dělitele změň, nebo ho předem zkontroluj.", "Change the divisor or check it first.")
		return bad()
	var n := _arithmetic_node(op, t)
	pair(n, x, y, at, t)
	if x.cv != null and y.cv != null and not (L.is_integer(t) and op in ["/", "%"] and y.cv == 0):
		return _folded(op, n, x, y, at)
	return n


func _arithmetic_node(op: String, t: Type) -> Pair:
	if t.name == "decimal":
		var d := DecimalOp.new()
		d.op = op
		return d
	if t.name == "float":
		var f := FloatOp.new()
		f.op = op
		return f
	if L.is_integer(t) and op in ["/", "%"]:
		var d := DivInt.new()
		d.kind = t.name
		d.rest = op == "%"
		return d
	if t.name == "double" or t.name == "long" and op in ["+", "-", "*"] and not ctx.checked:
		var p := Plain.new()
		p.op = ["+", "-", "*", "/", "%"].find(op)
		return p
	if t.name == "int" and op in ["+", "-", "*"] and not ctx.checked:
		return {"+": AddInt, "-": SubInt, "*": MulInt}[op].new()
	var w := Whole.new()
	w.op = op
	w.kind = t.name
	w.checked = ctx.checked
	return w


func _folded(op: String, n: Pair, x: Expr, y: Expr, at: Dictionary) -> Expr:
	if n.t.name == "ulong" and (x.cv < 0 or y.cv < 0):
		return n
	var out: Variant = Decimal.fold(op, x.cv, y.cv, n.t.name)
	if out == null:
		return n
	if out is int and not java and not ctx.wraps and op in ["+", "-", "*", "/"] and (not Decimal.in_range(out, n.t.name) or n.t.name == "long" and Decimal.long_overflow(op, x.cv, y.cv, out)):
		err(at, "Výsledek se do typu %s nevejde." % show(n.t), "The result does not fit in %s." % show(n.t), "Počítej s long: jednomu číslu přidej na konec L.", "Use long: add L to one of the numbers.")
		return bad()
	if out is int:
		out = V.narrow(out, n.t.name)
	return const_node(out, n.t, at)


func _shift(op: String, x: Expr, y: Expr, at: Dictionary) -> Expr:
	var a := _unary_type(x.t)
	if a == null or not L.is_integer(a) or not (L.is_integer(y.t) or y.t.name == "char") or not java and y.t.name not in ["int", "short", "byte", "sbyte", "ushort", "char"]:
		return _wrong_operands(op, x, y, at)
	var w := Whole.new()
	w.op = op
	w.kind = a.name
	x = _number(x, a, at)
	y = _number(y, L.long_t if y.t.name == "long" else L.int_t, at)
	pair(w, x, y, at, a)
	if x.cv != null and y.cv != null:
		return const_node(w.shifted(x.cv, y.cv), a, at)
	return w


## Typ po jednočlenném operátoru: menší čísla se počítají jako int.
func _unary_type(t: Type) -> Type:
	if not L.is_number(t):
		return null
	return L.int_t if t.name in ["byte", "sbyte", "short", "ushort", "char"] else t


func unary(op: String, x: Expr, at: Dictionary) -> Expr:
	if x.t.kind == ERR:
		return x
	if not java:
		var own := _user_operator(op, [x], at)
		if own != null:
			return own
		if x.t.kind == NULLABLE:
			var slot := new_slot()
			var inner := unary(op, get_slot(slot, x.t.args[0]), at)
			if inner.t.kind == ERR:
				return inner
			var lift := Lift.new()
			lift.a = x
			lift.op = inner
			lift.left = slot
			lift.right = new_slot()
			return made(lift, at, L.nullable(inner.t), [x, inner])
		if op == "~" and x.t.kind == CLASS and x.t.info.kind == "enum":
			var e := IntToEnum.new()
			e.a = unary(op, enum_number(x, at), at)
			return made(e, at, x.t, [e.a])
	elif x.t.kind != PRIM and L.unboxed(x.t) != null:
		x = turn(x, L.unboxed(x.t), UNBOX, at)
	if op == "!":
		if x.t.key != "bool":
			err(at, "Vykřičník neguje jen pravdu a nepravdu, tady je %s." % show(x.t), "The operator ! needs a boolean, not %s." % show(x.t), "Napiš porovnání, například x == 0.", "Write a comparison, for example x == 0.")
			return bad()
		if x.cv != null:
			return const_node(not x.cv, L.bool_t, at)
		var n := Not.new()
		n.a = x
		return made(n, at, L.bool_t, [x])
	var t := _unary_type(x.t) if x.t.kind == PRIM else null
	if t == null or op == "~" and not L.is_integer(t):
		err(at, "Operátor %s chce číslo, ne %s." % [op, show(x.t)], "The operator %s needs a number, not %s." % [op, show(x.t)], "Zkontroluj typ hodnoty.", "Check the type of the value.")
		return bad()
	if t.name == "uint" and op == "-":
		t = L.long_t
	x = _number(x, t, at)
	if op == "+":
		return _retyped(x, t, at) if x.cv == null else x
	if x.cv != null:
		var v: Variant = Decimal.negated(x.cv) if op == "-" else ~x.cv
		return const_node(V.narrow(v, t.name) if v is int else v, t, at)
	var n := Negate.new()
	n.a = x
	n.kind = t.name
	n.bits = op == "~"
	n.checked = ctx.checked
	return made(n, at, t, [x])


# ---------------------------------------------------------------- rovnost a texty

func equality(x: Expr, y: Expr, different: bool, at: Dictionary) -> Expr:
	var a := x.t
	var b := y.t
	var n: Pair
	if a.kind == TUPLE and b.kind == TUPLE and a.args.size() == b.args.size():
		n = Equal.new()
	elif not java and (a.kind == NULLABLE or b.kind == NULLABLE):
		return _nullable_equality(x, y, different, at)
	elif a.kind == PRIM and b.kind == PRIM or java and (a.kind == PRIM and L.unboxed(b) != null or b.kind == PRIM and L.unboxed(a) != null):
		if a.kind != PRIM:
			x = turn(x, L.unboxed(a), UNBOX, at)
		if b.kind != PRIM:
			y = turn(y, L.unboxed(b), UNBOX, at)
		if x.t.key != y.t.key or not x.t.key in ["bool", "decimal"]:
			if not L.is_number(x.t) or not L.is_number(y.t):
				return _incomparable(x, y, at)
			var t := promoted(x, y)
			if t == null:
				return _incomparable(x, y, at)
			x = _number(x, t, at)
			y = _number(y, t, at)
		n = Same.new() if x.t.name != "decimal" else Equal.new()
		if x.cv != null and y.cv != null:
			return const_node((Decimal.order(x.cv, y.cv) == 0) != different, L.bool_t, at)
	elif not java and (is_enum(a) or is_enum(b)):
		if a.key != b.key and convertible(x, b) == NO and convertible(y, a) == NO:
			return _incomparable(x, y, at)
		x = coerce(x, b, at) if not is_enum(a) else x
		y = coerce(y, a, at) if not is_enum(b) else y
		n = Same.new()
	elif not java and a.key == b.key and a.kind == CLASS and a.info.kind == "record struct":
		n = Equal.new()
	elif not java and (not _is_reference(a, b) or not _is_reference(b, a)):
		return _incomparable(x, y, at)
	else:
		if not (a.kind == NULL or b.kind == NULL or L.castable(a, b) or L.conversion(a, b) != NO or L.conversion(b, a) != NO):
			return _incomparable(x, y, at)
		if not java and a.key == "String" and b.key == "String":
			if x.cv != null and y.cv != null:
				return const_node((x.cv == y.cv) != different, L.bool_t, at)
			n = Same.new()
		elif not java and (_is_record(a) and _is_record(b)):
			n = Equal.new()
		else:
			n = Identical.new()
			if a.key == "String" and b.key == "String" and x.cv != null and y.cv != null:
				return const_node((x.cv == y.cv) != different, L.bool_t, at)
			if java and a.key == "String" and b.key == "String":
				warn(at, "Operátor == u textů porovnává objekty, ne jejich obsah.", "The operator == compares objects, not the contents of the texts.", "Napiš a.equals(b).", "Write a.equals(b).")
			elif java and L.unboxed(a) != null and L.unboxed(b) != null:
				warn(at, "Operátor == u typu %s porovnává objekty, ne čísla." % show(a), "The operator == compares %s objects, not their values." % show(a), "Napiš a.equals(b).", "Write a.equals(b).")
	n.no = different
	return pair(n, x, y, at, L.bool_t)


func is_enum(t: Type) -> bool:
	return t.kind == CLASS and t.info.kind == "enum"


func _is_reference(t: Type, other: Type) -> bool:
	return L.is_ref(t) or t.kind == VAR and other.kind == NULL and not "struct" in t.rules


func _is_record(t: Type) -> bool:
	return t.kind == CLASS and t.info.kind == "record"


func _nullable_equality(x: Expr, y: Expr, different: bool, at: Dictionary) -> Expr:
	if x.t.kind == NULL or y.t.kind == NULL:
		var i := Identical.new()
		i.no = different
		return pair(i, x, y, at, L.bool_t)
	var left := new_slot()
	var right := new_slot()
	var a: Type = x.t.args[0] if x.t.kind == NULLABLE else x.t
	var b: Type = y.t.args[0] if y.t.kind == NULLABLE else y.t
	var xx := get_slot(left, a)
	var yy := get_slot(right, b)
	xx.cv = null
	var inner := binary("!=" if different else "==", xx, yy, at)
	if inner.t.kind == ERR:
		return inner
	var n := Lift.new()
	n.a = x
	n.b = y
	n.op = inner
	n.left = left
	n.right = right
	n.equality = 2 if different else 1
	return made(n, at, L.bool_t, [x, y, inner])


func _incomparable(x: Expr, y: Expr, at: Dictionary) -> Expr:
	var hint := ["Porovnávej hodnoty stejného typu.", "Compare values of the same type."]
	if "char" in [x.t.key, y.t.key] and "String" in [x.t.key, y.t.key]:
		hint = ["Jeden znak piš do apostrofů 'a', text do uvozovek \"a\".", "Write a character in single quotes 'a' and text in double quotes \"a\"."]
	elif "String" in [x.t.key, y.t.key] and (L.is_number(x.t) or L.is_number(y.t)):
		hint = ["Text nejdřív převeď na číslo přes %s." % PARSERS.int[int(java)], "Convert the text to a number first with %s." % PARSERS.int[int(java)]]
	elif x.t.kind == NULL or y.t.kind == NULL:
		hint = ["Typ %s nikdy není null." % show(x.t if y.t.kind == NULL else y.t), "The type %s is never null." % show(x.t if y.t.kind == NULL else y.t)]
	err(at, "Hodnoty typů %s a %s nejde porovnat." % [show(x.t), show(y.t)], "Values of types %s and %s cannot be compared." % [show(x.t), show(y.t)], hint[0], hint[1])
	return bad()


func concat(x: Expr, y: Expr, at: Dictionary) -> Expr:
	x = _tag(x, L.object_t, at) if x.t.name == "ulong" else x
	y = _tag(y, L.object_t, at) if y.t.name == "ulong" else y
	if x.cv != null and y.cv != null and not (x.cv is float or y.cv is float or x.cv is Vector3 or y.cv is Vector3 or x.cv is RefCounted or y.cv is RefCounted):
		return const_node(Decimal.plain_text(x.cv, java) + Decimal.plain_text(y.cv, java), L.string_t, at)
	var n := Concat.new()
	for side: Expr in [x, y]:
		if side is Concat and side == x:
			n.parts.append_array(side.parts)
		else:
			n.parts.append(side)
	return made(n, at, L.string_t, n.parts)


# ---------------------------------------------------------------- podmínky

## Podmínka: vrátí uzel a do yes a no dá stav proměnných, když platí a když neplatí.
func test(a: Dictionary, cs := "", en := "") -> Expr:
	var n := expr(a, L.bool_t)
	if n is TypeName or n is Group:
		n = _wrong_operands("!", n, n, a)
	if n.t.kind == ERR:
		yes = u
		no = u
		return n
	if java and n.t.key == "Boolean":
		n = coerce(n, L.bool_t, a)
	elif n.t.key != "bool":
		var own := _user_operator("true", [n], a) if not java and n.t.kind == CLASS else null
		if own != null:
			n = own
		elif n.t.kind == NULLABLE and n.t.args[0].key == "bool":
			err(a, "Podmínka může být null.", "The condition may be null.", "Napiš podmínku == true.", "Write condition == true.")
		elif a.k == "set" and a.s == "=":
			err(a, "Podmínka přiřazuje, místo aby porovnávala.", "The condition assigns instead of comparing.", "Rovnost se píše dvěma rovnítky: ==.", "Equality uses two equal signs: ==.")
		elif convertible(n, L.bool_t) != NO:
			n = coerce(n, L.bool_t, a)
		elif cs != "":
			err(a, cs, en)
		else:
			err(a, "Podmínka musí být pravda, nebo nepravda, tady je %s." % show(n.t), "A condition must be true or false, this is %s." % show(n.t),
				"Napiš porovnání, například x > 0.", "Write a comparison, for example x > 0.")
	yes = split[0] if split != null else u
	no = split[1] if split != null else u
	if n.cv is bool:
		if n.cv:
			no = null
		else:
			yes = null
	return n

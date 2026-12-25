extends "res://scripts/systems/lang/typed_rules.gd"
## Překlad těl: počáteční hodnoty polí, konstruktory, metody, vlastnosti, místní funkce a místní nebo anonymní třídy.

var _open_methods := 0          ## kolik těl metod se právě překládá, místní třídy počítaje


## Přeloží práci stranou od rozdělané metody.
func aside(work: Callable) -> void:
	var saved := [ctx, u, split, yes, no, _statement_failed]
	ctx = null
	u = {}
	_statement_failed = false
	_open_methods += 1
	work.call()
	_open_methods -= 1
	ctx = saved[0]
	u = saved[1]
	split = saved[2]
	yes = saved[3]
	no = saved[4]
	if _open_methods == 0:
		_check_captures()
	_statement_failed = saved[5]


## Java: lambda a místní třída smí číst jen proměnnou, která se po přiřazení nemění.
func _check_captures() -> void:
	var seen := {}
	for entry in captures:
		var v: Local = entry[0]
		if v.writes > 0 and not seen.has(v):
			seen[v] = true
			_statement_failed = false
			err(entry[1], "Proměnná %s se mění, lambda ani místní třída ji použít nemůže." % v.name, "The variable %s changes, so a lambda or a local class cannot use it." % v.name,
				"Zkopíruj ji do nové proměnné, která se už nezmění.", "Copy it to a new variable that never changes.")
	captures = []


# ---------------------------------------------------------------- celá třída

func compile_class(info: Info) -> void:
	if not (info.kind == "delegate" or info.kind == "enum" and not java):
		aside(_compile_members.bind(info))
	for inner: Info in info.nested.values():
		compile_class(inner)


func _compile_members(info: Info) -> void:
	info.start = _initial_code(info, true)
	if info.kind != "interface":
		info.setup = _initial_code(info, false)
		for m: Method in info.ctors:
			ctx = null
			_constructor_code(info, m)
		if not info.is_static() and (info.ctors.is_empty() or not java and L.is_value_info(info)):
			ctx = null
			_default_code(info)
	for name in info.methods:
		for m: Method in info.methods[name]:
			ctx = null
			_method_code(info, m)
	for f: Field in info.fields.values():
		if f.property and f.ast.has("k") and f.ast.k == "prop":
			for m: Method in [f.getter, f.setter]:
				if m != null and not m.ast.has("auto"):
					ctx = null
					_method_code(info, m)


# ---------------------------------------------------------------- počáteční hodnoty

## Kód, který nastaví pole třídy nebo objektu v pořadí zápisu. null = není co nastavovat.
func _initial_code(info: Info, is_static: bool) -> Code:
	ctx = null
	var c := open_context("method", info, is_static, L.void_t)
	c.ctor = true
	c.early = not java and not is_static
	c.code.name = info.name
	u = {}
	if java:
		for f: Field in info.fields.values():
			if f.read_only and f.is_static == is_static and not f.given and not f.name in info.constants:
				u[f] = true
	var b := Block.new()
	if is_static and java and info.kind == "enum":
		_enum_constants(info, b)
	for m in info.ast.members:
		_statement_failed = false
		if m.k == "field":
			for v in m.vars:
				var f: Field = info.fields.get(v.name)
				if f != null and is_same(f.ast, v) and f.is_static == is_static and v.has("init"):
					_statement_failed = false
					_initial_field(f, v, b)
		elif m.k == "prop" and m.has("init"):
			var f: Field = info.fields.get(m.name)
			if f != null and is_same(f.ast, m) and f.is_static == is_static and f.auto:
				_initial_field(f, m, b)
		elif m.k == "init_block" and m.static == is_static:
			c.field = null
			if u == null:
				u = {}
			b.list.append(block(m.body))
			b.list[-1].l = m.l
	if is_static and info.has_meta("static_ctor"):
		_statement_failed = false
		var m: Method = info.get_meta("static_ctor")
		b.list.append(block(m.ast.get("body", [])))
		b.list[-1].l = m.ast.l
	var left: Dictionary = u if u != null else {}
	if is_static or info.ctors.is_empty():
		for f: Field in left:
			_statement_failed = false
			err(f.ast, "Pole %s je final a nikdy nedostane hodnotu." % f.name, "The final field %s never gets a value." % f.name, "Doplň = hodnota, nebo smaž final.", "Add = value or remove final.", "unassigned")
	else:
		info.set_meta("open", left)
	if b.list.is_empty():
		return null
	for s: Stmt in b.list:
		b.h = maxi(b.h, s.h + 1)
	c.code.body = b
	c.code.height = b.h + 1
	return c.code


func _initial_field(f: Field, v: Dictionary, b: Block) -> void:
	ctx.field = f if java else null
	var value := _initial_value(v, f.type)
	if value.t.kind == ERR:
		return
	value = copied(coerce(value, f.type, v.init))
	if value.t.kind == ERR:
		return
	if f.is_const and constant_value(f) == null and value.cv == null and not value is EnumAt and v.init.k != "null":
		err(v.init, "Hodnota const musí být známá už při překladu.", "The value of a const must be known at compile time.", "Napiš static readonly.", "Write static readonly.")
	b.list.append(_run(_store_field(f, value, v), v))


func _store_field(f: Field, value: Expr, at: Dictionary) -> Expr:
	var to: Place
	if f.is_static:
		to = StaticAt.new()
		to.info = f.owner
		to.slot = f.slot
		to.kind = static_home(f.owner, null, at)
	else:
		to = OwnField.new()
		to.slot = f.slot
	to.t = f.type
	var n := Assign.new()
	n.to = to
	n.a = value
	return made(n, at, f.type, [value])


func _enum_constants(info: Info, b: Block) -> void:
	for i in info.ast.constants.size():
		var e: Dictionary = info.ast.constants[i]
		_statement_failed = false
		var n := MakeConstant.new()
		n.l = e.l
		n.info = info
		n.name = e.name
		n.number = i
		var ctors: Array = info.ctors if not info.ctors.is_empty() else [default_constructor(info)]
		var args := arguments(e.args)
		var c := choose(ctors, info.self_type, args, [], null, e)
		if c == null:
			continue
		n.args = placed(c, args, e)
		n.method = c.m
		for x: Expr in n.args:
			n.h = maxi(n.h, x.h + 1)
		if e.has("body"):
			n.sub = _nameless(e.body, info, null, e)
			n.sub.base = info.self_type
			n.sub.set_meta("forwarding", true)
			_finish_type(n.sub)
			n.method = _forwarding(n.sub, c, e)
		b.list.append(n)


# ---------------------------------------------------------------- konstruktory

func _declare_parameters(m: Method) -> Array:
	var out := []
	for p: Param in m.params:
		var at: Dictionary = p.ast if not p.ast.is_empty() else m.ast
		_statement_failed = false
		var v := declare(p.name if p.name != "_" or not java else "", p.type, at)
		v.parameter = true
		v.by_ref = p.mode in ["ref", "out"]
		if p.mode == "in":
			v.fixed = "in"
			v.by_ref = true
		elif "final" in at.get("mods", []):
			v.fixed = "final"
		if p.mode == "out":
			mark_unset(v)
		out.append(v)
	return out


func _open_method(info: Info, m: Method, ret: Type) -> Context:
	var c := open_context("method", info, m.is_static, ret)
	c.method = m
	c.throws = m.throws
	for t: Type in m.tparams:
		c.tparams[t.name] = t
	c.code.name = m.name if m.name != "" else "lambda"
	c.code.line = m.ast.get("l", 1)
	c.code.statements = m.ast.get("count", 0)
	m.code = c.code
	u = {}
	return c


func _constructor_code(info: Info, m: Method) -> void:
	var d := m.ast
	var c := _open_method(info, m, L.void_t)
	c.ctor = true
	c.code.name = info.name
	var params := _declare_parameters(m)
	c.code.count = params.size()
	_statement_failed = false
	if m.has_meta("primary"):
		_primary_code(info, m, params)
		return
	var chain: Expr
	if java:
		var explicit := _explicit_chain(d.get("body", []))
		if explicit != "this":
			u = info.get_meta("open", {}).duplicate()
		c.early = explicit != ""
		if info.kind == "record" and explicit != "this" and not m.has_meta("canonical"):
			err(d, "Další konstruktor záznamu musí začít voláním this(…).", "Another record constructor must start by calling this(…).", "Předej v něm všechny hodnoty.", "Pass all the values in it.")
		if explicit == "":
			chain = chain_node(true, [], d, true)
			c.code.before = [chain]
	else:
		var to_this: bool = d.has("chain") and d.chain.to == "this"
		if not to_this and info.ctors.any(func(x): return x.has_meta("primary")):
			err(d, "Konstruktor musí volat primární konstruktor přes : this(…).", "The constructor must call the primary constructor with : this(…).", "Napiš %s(…) : this(…)." % info.name, "Write %s(…) : this(…)." % info.name)
		c.early = true
		chain = chain_node(not to_this, d.chain.args if d.has("chain") else [], d.get("chain", d), not d.has("chain"))
		c.early = false
		c.code.before = [chain]
	_statement_failed = false
	_fill_body(m, d)
	if chain != null:
		c.code.height = maxi(c.code.height, chain.h + 1)


## Volá konstruktor Javy předka nebo jiný konstruktor? Vrací "super", "this" nebo "".
func _explicit_chain(body: Array) -> String:
	for s in body:
		if s.k == "expr" and s.e.k == "call" and s.e.a.k in ["base", "this"]:
			return "super" if s.e.a.k == "base" else "this"
	return ""


func chain_call(to_base: bool, args: Array, at: Dictionary) -> Expr:
	if ctx.kind != "method" or not ctx.loops.is_empty() or ctx.has_meta("chained"):
		err(at, "Tohle volání patří na začátek konstruktoru.", "This call belongs at the start of the constructor.", "Přesuň ho na první řádek.", "Move it to the first line.")
		return bad()
	ctx.set_meta("chained", true)
	ctx.early = true
	var n := chain_node(to_base, args, at, false)
	ctx.early = false
	return n


## Volání konstruktoru předka (i s počátečními hodnotami polí) nebo jiného konstruktoru téže třídy.
func chain_node(to_base: bool, list: Array, at: Dictionary, implicit: bool) -> Expr:
	var info := ctx.info
	var n := Chain.new()
	n.t = L.void_t
	n.l = at.get("l", 1)
	if to_base:
		n.setup = info
	var t: Type = info.base if to_base else info.self_type
	if to_base and (t == null or t.info.lib and t.info.key in ["Object", "Record", "Enum"]):
		if not list.is_empty():
			err(at, "Předek tu žádné hodnoty nechce.", "The parent takes no values here.", "Smaž je.", "Remove them.")
		return n
	L.members(t.info)
	var ctors: Array = t.info.ctors
	if ctors.is_empty():
		ctors = [default_constructor(t.info)]
	if implicit and not ctors.any(func(m): return m.least == 0 and m.access != "private"):
		var first: Method = ctors[0]
		var call_text := "super(…);" if java else ": base(…)"
		err(at, "Předek %s nemá konstruktor bez parametrů." % show(t), "The parent %s has no parameterless constructor." % show(t),
			"Zavolej %s s hodnotami pro %s." % [call_text, _header(first)], "Call %s with values for %s." % [call_text, _header(first)])
		return n
	var args := arguments(list)
	var c := choose(ctors, t, args, [], null, at)
	if c == null:
		return bad()
	if c.m.access == "private" and not can_access("private", t.info, null):
		err(at, "Konstruktor třídy %s je soukromý." % show(t), "The constructor of %s is private." % show(t), "Změň mu viditelnost na protected.", "Make it protected.")
	for x in c.m.throws:
		raises(L.subst(x, c.map), at)
	n.info = t.info
	n.method = c.m
	n.args = placed(c, args, at)
	n.refs = args.any(func(x): return x.mode != "")
	if t.info.lib:
		n.type = actual(t, at)
	made(n, at, L.void_t, n.args)
	n.h += 2
	return n


## Primární konstruktor C# a záznamu Javy: parametry se uloží do polí.
func _primary_code(info: Info, m: Method, params: Array) -> void:
	var code := ctx.code
	var stores := []
	for i in params.size():
		var f: Field = info.fields.get(params[i].name)
		if f != null and f.ast.has("primary"):
			stores.append(_store_field(f, made(reach(params[i], ctx), f.ast, f.type), f.ast))
	if java:
		var chain := Chain.new()
		chain.setup = info
		code.before = [chain]
		var b := Block.new()
		if m.ast.has("compact"):
			b = block(m.ast.body)
			b.list.append_array(stores.map(func(n): return _run(n, m.ast)))
		else:
			code.before += stores
			b = null
		code.body = b
		code.height = b.h + 2 if b != null else 4
		return
	ctx.early = true
	var given_args: Array = info.ast.get("base_args", [])
	var chain := chain_node(true, given_args, info.ast, not info.ast.has("base_args"))
	code.before = stores + [chain]
	code.height = chain.h + 3


func _default_code(info: Info) -> void:
	if info.has_meta("forwarding") or info.setup == null and (info.base == null or info.base.info.lib and info.base.info.key in ["Object", "Record", "Enum"]):
		return
	var m := default_constructor(info)
	trash.append(m)
	m.ast = {"l": info.ast.l, "c": info.ast.c, "n": info.ast.n}
	_open_method(info, m, L.void_t)
	_statement_failed = false
	var chain := chain_node(true, [], info.ast, true)
	m.code.before = [chain]
	m.code.height = chain.h + 2


# ---------------------------------------------------------------- metody

func _method_code(info: Info, m: Method) -> void:
	if m.is_abstract or m.fn.is_valid() or m.field != null and m.ast.is_empty():
		return
	var c := _open_method(info, m, m.ret)
	c.ctor = m.field != null and m.field.init_only and m == m.field.setter
	_method_body(m)


## Tělo metody nebo místní funkce, jejíž Context je otevřený.
func _method_body(m: Method) -> void:
	var c := ctx
	var d := m.ast
	c.iterator = not java and d.has("body") and has_yield(d.body)
	c.code.iterator = c.iterator
	if not java and not m.tparams.is_empty() and m.name.left(3) != "op_":
		c.types = declare("", L.object_t, d)
		c.types.parameter = true
	var params := _declare_parameters(m)
	c.code.count = params.size() + int(c.types != null)
	if c.iterator:
		for v: Local in params:
			if v.by_ref:
				_statement_failed = false
				err(v.ast, "Iterátor nemůže mít parametr ref ani out.", "An iterator cannot have ref or out parameters.")
	_statement_failed = false
	if d.has("e"):
		var out := {"plain": (d.e.k in STATEMENT_KINDS or d.e.k == "throw_e") and not d.e.has("paren")}
		var n := expr(d.e, m.ret if m.ret.kind != VOID else null)
		split = null
		_finish_value(n, m.ret, d.e, out)
		_leave_method(d)
		return
	_fill_body(m, d)


func _fill_body(m: Method, d: Dictionary) -> void:
	var c := ctx
	if d.has("e"):
		var n := expr(d.e)
		_finish_value(n, L.void_t, d.e, {"plain": true})
		return
	var b := body_of(d.get("body", []))
	c.code.body = b
	c.code.height = b.h + 1
	_statement_failed = false
	var end: Dictionary = d.get("end", d)
	if u != null and c.ret.kind not in [VOID, ERR] and not c.iterator:
		err(end if java else d, "Metoda %s nevrací hodnotu na všech cestách." % m.name, "Not all paths in %s return a value." % m.name,
			"Doplň return na konec, nebo do větve, kde chybí.", "Add a return at the end or in the branch where it is missing.", "return")
	else:
		_leave_method(end)


# ---------------------------------------------------------------- místní funkce C#

func declare_function(d: Dictionary) -> void:
	var m := Method.new()
	trash.append(m)
	m.name = d.name
	m.ast = d
	m.mods = d.mods
	m.is_static = true
	for x in d.mods:
		if x in ACCESS or x in ["virtual", "override", "abstract", "sealed"]:
			err(d, "Slovo %s před místní funkcí být nemůže." % x, "The modifier %s is not allowed on a local function." % x, "Smaž ho.", "Remove it.")
	var before := ctx.tparams
	ctx.tparams = before.duplicate()
	_method_variables(m, d, d.tparams)
	m.ret = type_of(d.ty, true)
	m.params = parameters_of(d.params)
	m.least = _least(m.params)
	ctx.tparams = before
	var v := declare(d.name, L.hole_t, d)
	v.function = m
	m.local = v
	d.method = m


func compile_function(d: Dictionary) -> void:
	var m: Method = d.method
	var saved := [u, split, yes, no]
	var c := open_context("local", ctx.info, ctx.is_static, m.ret)
	c.method = m
	c.checked = c.parent.checked
	for t: Type in m.tparams:
		c.tparams[t.name] = t
	c.code.name = m.name
	c.code.line = d.l
	c.code.statements = d.get("count", 0)
	m.code = c.code
	u = {}
	_method_body(m)
	close_context()
	d.erase("method")
	u = saved[0]
	split = saved[1]
	yes = saved[2]
	no = saved[3]


# ---------------------------------------------------------------- místní a anonymní třídy

## Projde třídou od předků až po těla metod.
func _finish_type(info: Info) -> void:
	var saved := [ctx, u, split, yes, no, _statement_failed]
	resolve_header(info)
	check_cycle(info)
	declare_members(info)
	_check_all(info)
	compile_class(info)
	ctx = saved[0]
	u = saved[1]
	split = saved[2]
	yes = saved[3]
	no = saved[4]
	_statement_failed = saved[5]
	finish_captures(info)


func _check_all(info: Info) -> void:
	check_class(info)
	for inner: Info in info.nested.values():
		_check_all(inner)


func local_class(d: Dictionary) -> void:
	var key: String = "class " + d.name
	if not find_local(key, ctx).is_empty():
		_twice(d, "Třída", "class")
		return
	var info := declare_type(d, ctx.info, ctx)
	ctx.scopes[-1][key] = info
	_finish_type(info)


## Třída bez jména: tělo za new nebo za konstantou výčtu.
func _nameless(body: Dictionary, outer: Info, home: Context, at: Dictionary) -> Info:
	var d := {"k": "class", "kind": "class", "name": "", "mods": [], "tparams": [], "bases": [], "interfaces": [], "permits": [],
		"members": body.members, "l": at.l, "c": at.c, "n": at.n}
	var info := declare_type(d, outer, home)
	info.full = outer.full + "$1" if outer.full != "" else "Main$1"
	return info


## Konstruktor třídy bez jména jen předá hodnoty předkovi.
func _forwarding(info: Info, c: Choice, at: Dictionary) -> Method:
	var m := default_constructor(info)
	trash.append(m)
	aside(func():
		m.ast = at
		var params := []
		for p: Param in c.m.params:
			var q := Param.new()
			q.type = L.subst(p.type, c.map)
			q.name = ""
			params.append(q)
		m.params = params
		m.least = params.size()
		_open_method(info, m, L.void_t)
		var chain := Chain.new()
		chain.setup = info
		chain.t = L.void_t
		for v: Local in _declare_parameters(m):
			chain.args.append(reach(v, ctx))
		m.code.count = params.size()
		if not (info.base.info.lib and info.base.info.key in ["Object", "Enum"]):
			chain.info = info.base.info
			chain.method = c.m
			if info.base.info.lib:
				chain.type = actual(info.base, at)
		m.code.before = [chain]
		m.code.height = 4)
	return m


func anonymous_object(a: Dictionary, t: Type, want: Type, open: bool) -> Expr:
	if t.kind != CLASS or t.info.kind in ["enum", "record"] or "final" in t.info.mods:
		_not_creatable(t, a)
		return bad()
	if open:
		var goal := L.as_super(L.upper(want), t.info) if want != null and want.kind == CLASS else null
		t = L.make(t.info, goal.args.map(func(x): return _plain_argument(x)) if goal != null and not goal.args.is_empty() else t.info.tparams.map(func(_v): return L.object_t))
	L.members(t.info)
	var base := t if t.info.kind != "interface" else L.object_t
	var args := arguments(a.args)
	var ctors: Array = base.info.ctors if not base.info.ctors.is_empty() else [default_constructor(base.info)]
	var c := choose(ctors, base, args, [], null, a)
	if c == null:
		return bad()
	var n := NewObject.new()
	n.args = placed(c, args, a)
	for x in c.m.throws:
		raises(L.subst(x, c.map), a)
	var info := _nameless(a.body, ctx.info, ctx, a)
	info.set_meta("parents", true)
	info.set_meta("forwarding", true)
	info.base = base
	if base != t:
		info.ifaces = [t]
	_capture_class(n, info)
	_finish_type(info)
	n.method = _forwarding(info, c, a)
	var actual_kind := Actual.new()
	actual_kind.of = info.self_type
	n.kind = actual_kind
	if info.inner:
		n.outer = This.new()
	made(n, a, t, n.args)
	n.h += 3
	return n

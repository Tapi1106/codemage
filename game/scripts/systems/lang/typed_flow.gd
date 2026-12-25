extends "res://scripts/systems/lang/typed_patterns.gd"
## Překlad příkazů: deklarace, větvení, cykly, výjimky, návraty a iterátory C#. Hlídá i to, kam se program nedostane.

var _loop_label := ""           ## návěstí Javy před právě překládaným cyklem


# ---------------------------------------------------------------- blok

func block(list: Array, own := true) -> Block:
	var marks := {}
	if not java:
		for s in list:
			if s.k == "label":
				if marks.has(s.name):
					err(s, "Návěstí %s je tu dvakrát." % s.name, "The label %s is repeated." % s.name, "Přejmenuj jedno z nich.", "Rename one of them.")
				marks[s.name] = {"kind": "mark", "label": s.name, "state": null}
	if marks.is_empty():
		var b := Block.new()
		_fill_block(b, list, own)
		return b
	var out := MarkedBlock.new()
	ctx.loops.append_array(marks.values())
	_fill_block(out, list, own)
	ctx.loops = ctx.loops.slice(0, ctx.loops.size() - marks.size())
	return out


## Blok iterátoru C#, který obsahuje yield, umí po přerušení pokračovat.
func body_of(list: Array, own := true) -> Stmt:
	if not ctx.iterator or not list.any(has_yield):
		return block(list, own)
	var b := YieldBlock.new()
	b.slot = new_slot()
	_fill_block(b, list, own)
	return b


func _fill_block(b: Stmt, list: Array, own: bool) -> void:
	var saved := _statement_failed
	var count := errors.size()
	var warned := false
	if own:
		push()
	if not java:
		for s in list:
			if s.k == "func":
				_statement_failed = false
				declare_function(s.m)
	for i in list.size():
		var s: Dictionary = list[i]
		_statement_failed = false
		if s.k == "label" and b is MarkedBlock:
			b.marks[s.name] = b.list.size()
			for entry in ctx.loops:
				if entry.kind == "mark" and entry.label == s.name:
					u = join(u, entry.state)
			s = s.body
			if s.is_empty():
				continue
		var lost: bool = u == null and s.k not in ["func", "class_s"]
		if lost:
			if java or not warned:
				_unreachable(s)
			warned = true
			u = {}
			dead += 1
			if s.k == "empty":
				u = null
		var n: Stmt = _using(s, list.slice(i + 1)) if s.k == "using" else statement(s)
		if n != null:
			n.l = s.l
			b.list.append(n)
			b.h = maxi(b.h, n.h + 1)
		if lost:
			dead -= 1
		if lost and not java:
			u = null   # C# jen varuje a dál se tam program nedostane, takže nechybí ani return
		if s.k == "using" and s.has("rest"):
			break
	if own:
		pop()
	_statement_failed = saved or errors.size() > count and errors.slice(count).any(func(e): return e[8] == "error")


func _unreachable(s: Dictionary) -> void:
	if java:
		err(s, "Sem se program nikdy nedostane.", "The program can never get here.", "Smaž tenhle příkaz, nebo ho přesuň výš.", "Remove this statement or move it up.", "unreachable")
	else:
		warn(s, "Sem se program nikdy nedostane.", "The program can never get here.", "Smaž tenhle příkaz, nebo ho přesuň výš.", "Remove this statement or move it up.")


func has_yield(s: Variant) -> bool:
	if s is Array:
		return s.any(has_yield)
	if not s is Dictionary or not s.has("k"):
		return false
	if s.k in ["yield", "yield_break"]:
		return true
	if s.k in ["func", "class_s", "expr", "decl", "return", "throw"]:
		return false
	for key in ["body", "bodies", "other", "arms", "catches", "cleanup"]:
		if s.has(key) and has_yield(s[key]):
			return true
	return false


func statement(s: Dictionary) -> Stmt:
	var label := _loop_label
	_loop_label = ""
	match s.k:
		"empty":
			return null
		"expr":
			return _expression_statement(s)
		"decl":
			return _declaration(s)
		"block":
			return body_of(s.body)
		"if":
			return _if(s)
		"while", "do":
			return _while(s, label)
		"for":
			return _for(s, label)
		"each":
			return _each(s, label)
		"switch":
			return switch_statement(s)
		"return":
			return _return(s)
		"break", "continue":
			return _jump(s)
		"throw":
			return _throw(s)
		"try":
			return _try(s)
		"yield":
			return _yield_return(s)
		"yield_break":
			_leave_method(s)
			u = null
			return Return.new()
		"yield_value":
			return _yield_value(s)
		"goto":
			return _goto(s)
		"label":
			return _labeled(s)
		"lock":
			var b := block(s.body)
			var run := Run.new()
			run.a = expr(s.a)
			run.l = s.l
			b.list.push_front(run)
			return b
		"checked_s":
			var saved: bool = ctx.checked
			var free: bool = ctx.wraps
			ctx.checked = s.on
			ctx.wraps = not s.on
			var b := body_of(s.body)
			ctx.checked = saved
			ctx.wraps = free
			return b
		"func":
			compile_function(s.m)
		"class_s":
			local_class(s.d)
		"assert":
			var before: Variant = u
			var n := Assert.new()
			n.a = test(s.a)
			if s.has("b"):
				expr(s.b)
			u = before
			return n
	return null


# ---------------------------------------------------------------- výrazy a deklarace

func _expression_statement(s: Dictionary) -> Stmt:
	var n: Expr
	if s.e.k == "call" and s.e.a.k in ["base", "this"] and java and ctx.ctor:
		n = chain_call(s.e.a.k == "base", s.e.args, s.e)
	else:
		n = operand(s.e, L.void_t if s.e.k == "switch_e" else null)
	split = null
	if n is Group or n is TypeName:
		n = expr(s.e)
	return _run(n, s)


func _run(n: Expr, s: Dictionary) -> Run:
	var r := Run.new()
	r.a = n
	r.l = s.l
	r.h = n.h + 1
	return r


func _declaration(s: Dictionary) -> Stmt:
	var out := []
	for v in s.vars:
		_statement_failed = false
		out.append(declared_variable(s, v))
	if out.size() == 1:
		return out[0]
	var b := Block.new()
	for n: Declare in out:
		b.list.append(n)
		b.h = maxi(b.h, n.h + 1)
	return b


func declared_variable(s: Dictionary, v: Dictionary, fixed := "") -> Declare:
	var n := Declare.new()
	n.l = v.l
	n.name = v.name
	var infer: bool = s.ty.k == "ty" and s.ty.s == "var" and s.ty.args.is_empty() and find_type("var") == null
	var t: Type = null
	if not infer:
		t = type_of(s.ty)
		for i in v.dims:
			t = L.array(t) if t.kind != ERR else t
		if t.info != null and t.info.is_static() and t.kind == CLASS and not (t.info.lib and absent(s.ty, t.info.name)):
			err(s.ty, "Statická třída %s nemůže být typ proměnné." % show(t), "The static class %s cannot be the type of a variable." % show(t))
	if fixed == "":
		fixed = "const" if "const" in s.mods else ("final" if "final" in s.mods else "")
	var local: Local = null
	if t != null:
		local = declare(v.name, t, v, fixed)
		mark_unset(local)
	var value: Expr = null
	if v.has("init"):
		value = _initial_value(v, t)
		if t == null:
			t = _inferred_type(value, v)
	elif t == null:
		err(v, "Proměnná s var musí mít hned hodnotu.", "A variable with var must have a value right away.", "Napiš var %s = hodnota, nebo místo var typ." % v.name, "Write var %s = value or a type instead of var." % v.name)
		t = L.err_t
	elif fixed == "const":
		err(v, "Konstanta %s musí mít hned hodnotu." % v.name, "The constant %s must have a value right away." % v.name)
	if local == null:
		local = declare(v.name, t, v, fixed)
	if value != null:
		value = copied(coerce(value, t, v.init))
		if value.t.kind == ERR:
			value = null
		elif value.cv != null and (t.kind == PRIM or t.key == "String") and (fixed == "const" or java and fixed == "final"):
			local.constant = true
			local.value = value.cv
		elif fixed == "const":
			err(v.init, "Hodnota const musí být známá už při překladu.", "The value of a const must be known at compile time.", "Místo const použij obyčejnou proměnnou.", "Use an ordinary variable instead of const.")
		mark_set(local)
	n.a = value
	n.slot = local.slot
	n.cell = local.cell
	n.t = t
	local.uses.append(n)
	if value != null:
		n.h = value.h + 1
	return n


func _initial_value(v: Dictionary, t: Type) -> Expr:
	if v.init.k == "values":
		if t == null:
			err(v.init, "Pole s var se zakládá přes new.", "An array with var needs new.", "Napiš var %s = new int[] { … }." % v.name, "Write var %s = new int[] { … }." % v.name)
			return bad()
		return array_literal(v.init.items, t, v.init)
	var n := expr(v.init, t)
	split = null
	return n


func _inferred_type(n: Expr, v: Dictionary) -> Type:
	match n.t.kind:
		ERR, HOLE:
			return L.err_t
		VOID:
			cannot(n, L.int_t, v.init)
			return L.err_t
		NULL:
			err(v.init, "Z hodnoty null se typ nepozná.", "The type cannot be inferred from null.", "Místo var napiš typ, například %s." % ("String" if java else "string"), "Write a type instead of var, for example %s." % ("String" if java else "string"))
			return L.err_t
	return L.upper(n.t)


# ---------------------------------------------------------------- if a cykly

func _if(s: Dictionary) -> Stmt:
	if s.has("early"):
		warn(s.early, "Středník za podmínkou ukončí if dřív, než začne.", "The semicolon after the condition ends the if too early.", "Smaž středník.", "Remove the semicolon.")
	var tests := []
	var bodies := []
	var end: Variant = null
	var first := true
	var h := 1
	for i in s.tests.size():
		_statement_failed = false
		if i == 1:
			push()
		var before: Variant = u
		var c := test(s.tests[i])
		var other: Variant = no
		if java and c.cv is bool:
			yes = before
			other = before
		u = yes
		var b := body_of(s.bodies[i])
		end = u if first else join(end, u)
		first = false
		u = other
		tests.append(c)
		bodies.append(b)
		h = maxi(h, maxi(c.h, b.h) + 1)
	if s.has("other"):
		bodies.append(body_of(s.other))
		h = maxi(h, bodies[-1].h + 1)
	if s.tests.size() > 1:
		pop()
	u = join(end, u)
	if ctx.iterator and has_yield(s):
		var y := YieldIf.new()
		y.tests = tests
		y.bodies = bodies
		y.slot = new_slot()
		y.h = h
		return y
	var n := If.new()
	n.tests = tests
	n.bodies = bodies.slice(0, tests.size())
	n.other = bodies[-1] if bodies.size() > tests.size() else null
	n.h = h
	return n


func _enter_loop(label: String) -> Dictionary:
	var entry := {"kind": "loop", "label": label, "state": null, "next": null}
	ctx.loops.append(entry)
	ctx.depth += 1
	return entry


func _leave_loop() -> void:
	ctx.loops.pop_back()
	ctx.depth -= 1


func _while(s: Dictionary, label: String) -> Stmt:
	var after: bool = s.k == "do"
	var stays: bool = java and not after and s.a.k == "un"      # while (!(o instanceof Integer n)): n platí za cyklem
	if not stays:
		push()
	var c: Expr
	var exit: Variant = null
	if not after:
		c = test(s.a)
		exit = no
		u = yes
	var entry := _enter_loop(label)
	var body := body_of(s.body)
	_leave_loop()
	if after:
		_statement_failed = false
		u = join(u, entry.next)
		c = test(s.a)
		exit = no
	u = join(exit, entry.state)
	if not stays:
		pop()
	return _loop(s, c, body, [], [], after, label)


func _loop(s: Dictionary, c: Expr, body: Stmt, start: Array, steps: Array, after: bool, label: String) -> Stmt:
	var h := body.h + 1
	for x in steps + start + [c]:
		if x != null:
			h = maxi(h, x.h + 1)
	if ctx.iterator and has_yield(s):
		var y := YieldLoop.new()
		y.a = c
		y.start = start
		y.body = body
		y.steps = steps
		y.after = after
		y.slot = new_slot()
		y.l = s.l
		y.h = h
		return y
	var n := Loop.new()
	n.a = c
	n.body = body
	n.steps = steps
	n.after = after
	n.label = label
	n.l = s.l
	n.h = h
	if start.is_empty():
		return n
	var b := Block.new()
	b.list = start + [n]
	b.h = h + 1
	return b


func _for(s: Dictionary, label: String) -> Stmt:
	push()
	var start := []
	for i in s.init:
		_statement_failed = false
		var n := statement(i)
		if n != null:
			n.l = i.l
			start.append(n)
	_statement_failed = false
	var c: Expr = null
	var exit: Variant = null
	if s.has("a"):
		c = test(s.a)
		exit = no
		u = yes
	var entry := _enter_loop(label)
	var body := body_of(s.body)
	_leave_loop()
	u = join(u, entry.next)
	if u == null:
		u = {}
	var steps := []
	for e in s.step:
		_statement_failed = false
		steps.append(expr(e.e))
	u = join(exit, entry.state)
	pop()
	return _loop(s, c, body, start, steps, false, label)


func _each(s: Dictionary, label: String) -> Stmt:
	var source := expr(s.a)
	split = null
	var element := _walked_type(source, s.a)
	var n := Each.new()
	n.a = source
	n.label = label
	n.l = s.l
	n.temp = new_slot()
	push()
	var before: Variant = u
	if s.has("target"):
		if element.kind == ERR:
			declare_lost(s.target)
		else:
			n.to = unpack_into(s.target, element, s.target)
	else:
		var at := {"l": s.name_l, "c": s.name_c, "n": s.name.length()}
		var t: Type = element if s.ty.get("s", "") == "var" and find_type("var") == null else type_of(s.ty)
		var v := declare(s.name, t, at, "foreach" if not java else "")
		n.to = fresh_place(v)
		if t.kind != ERR and element.kind != ERR:
			var item := get_slot(n.temp, element)
			var value := coerce(item, t, s.a) if java or convertible(item, t) != NO else cast_to(item, t, s.ty)
			value = copied(value) if L.is_struct(t) else value
			n.convert = value if value != item else null
	var entry := _enter_loop(label)
	var body := body_of(s.body)
	_leave_loop()
	u = join(before, entry.state)
	pop()
	n.h = maxi(source.h, body.h) + 2
	if ctx.iterator and has_yield(s):
		var y := YieldEach.new()
		y.each = n
		y.body = body
		y.slot = new_slot()
		y.l = s.l
		y.h = n.h
		return y
	n.body = body
	return n


## Typ prvku kolekce, kterou cyklus prochází.
func _walked_type(source: Expr, at: Dictionary) -> Type:
	var t := L.upper(source.t)
	if t.kind == ERR:
		return t
	if t.kind == ARRAY:
		return t.args[0]
	if t.kind == VOID:
		cannot(source, L.object_t, at)
		return L.err_t
	if t.kind in [CLASS, VAR]:
		var s := L.as_super(t, L.info("Iterable" if java else "IEnumerable`1"))
		if s != null:
			return L.upper(s.args[0]) if not s.args.is_empty() else L.object_t
		if not java and L.as_super(t, L.info("IEnumerable")) != null:
			return L.object_t
		for m: Method in methods_of(t, "GetEnumerator") if not java else []:
			if m.params.is_empty():
				var walker := L.subst(m.ret, member_map(m.owner, t))
				var f := find_field(walker, "Current")
				if f != null:
					return L.subst(f.type, member_map(f.owner, walker))
	var hint := ["Cyklus umí pole a kolekce.", "The loop works with arrays and collections."]
	if java and t.key == "String":
		hint = ["Znaky projdeš přes text.toCharArray().", "Walk the characters with text.toCharArray()."]
	elif java and L.as_super(t, L.info("Map")) != null:
		hint = ["Mapu projdeš přes mapa.entrySet() nebo mapa.keySet().", "Walk a map with map.entrySet() or map.keySet()."]
	elif L.is_number(t):
		hint = ["Na počítání použij for (int i = 0; i < n; i++).", "Use for (int i = 0; i < n; i++) to count."]
	err(at, "Typ %s nejde procházet." % show(t), "The type %s cannot be walked by a loop." % show(t), hint[0], hint[1])
	return L.err_t


# ---------------------------------------------------------------- skoky

func _jump(s: Dictionary) -> Stmt:
	var label: String = s.get("label", "")
	var found := {}
	for i in range(ctx.loops.size() - 1, -1, -1):
		var entry: Dictionary = ctx.loops[i]
		if entry.kind == "value":
			err(s, "Z výrazu switch se přes %s vyskočit nedá." % s.k, "A switch expression cannot be left with %s." % s.k, "Vrať hodnotu přes yield.", "Give a value with yield.")
			u = null
			return Jump.new()
		if label != "":
			if entry.get("label", "") == label and (entry.kind == "loop" or s.k == "break"):
				found = entry
				break
		elif entry.kind == "loop" or entry.kind == "switch" and s.k == "break":
			found = entry
			break
	if found.is_empty():
		if label != "":
			err(s, "Návěstí %s tu není." % label, "There is no label %s here." % label, "Zkontroluj jméno před cyklem.", "Check the name before the loop.")
		else:
			err(s, "%s patří jen do cyklu%s." % [s.k, " nebo switch" if s.k == "break" else ""], "%s belongs only inside a loop%s." % [s.k, " or a switch" if s.k == "break" else ""], "Z metody se vrátíš přes return.", "Use return to leave a method.")
	else:
		var key := "state" if s.k == "break" else "next"
		if dead == 0:
			found[key] = join(found[key], u)
	u = null
	var n := Jump.new()
	n.kind = BREAK if s.k == "break" else CONTINUE
	n.label = label
	return n


func _labeled(s: Dictionary) -> Stmt:
	if s.body.is_empty():
		return null
	if s.body.k in ["while", "do", "for", "each"]:
		_loop_label = s.name
		return statement(s.body)
	var entry := {"kind": "label", "label": s.name, "state": null}
	ctx.loops.append(entry)
	var n := Labeled.new()
	n.body = block([s.body])
	n.label = s.name
	n.h = n.body.h + 1
	ctx.loops.pop_back()
	u = join(u, entry.state)
	return n


func _goto(s: Dictionary) -> Stmt:
	var n := Goto.new()
	if s.has("to"):
		n.to = s.to
		var marks := ctx.loops.filter(func(entry): return entry.kind == "mark" and entry.label == s.to)
		if marks.is_empty():
			err(s, "Návěstí %s tu není." % s.to, "There is no label %s here." % s.to, "Napiš na cílový řádek %s: a příkaz." % s.to, "Write %s: and a statement on the target line." % s.to)
		else:
			if dead == 0:
				marks[-1].state = join(marks[-1].state, u)
		u = null
		return n
	if s.has("e"):
		n.a = expr(s.e)
	if not ctx.loops.any(func(entry): return entry.kind == "switch"):
		err(s, "Skok goto case patří do switch.", "goto case belongs inside a switch.")
	u = null
	return n


## Před odchodem z metody musí mít hodnotu parametry out a pole final.
func _leave_method(at: Dictionary) -> void:
	if u == null:
		return
	for scope: Dictionary in ctx.scopes:
		for name in scope:
			var v: Variant = scope[name]
			if v is Local and v.by_ref and u.has(v):
				err(at, "Parametr %s s out musí před koncem metody dostat hodnotu." % name, "The out parameter %s must be assigned before the method ends." % name, "Ulož do něj něco: %s = …;" % name, "Assign it: %s = …;" % name, "unassigned")
	if java and ctx.ctor and ctx.kind == "method":
		for f in u:
			if f is Field:
				err(f.ast if not f.ast.is_empty() else at, "Pole %s je final a konstruktor ho nenastaví." % f.name, "The final field %s is not set by the constructor." % f.name, "Doplň do konstruktoru this.%s = …;" % f.name, "Add this.%s = …; to the constructor." % f.name, "unassigned")
				return


func _return(s: Dictionary) -> Stmt:
	var n := Return.new()
	for entry in ctx.loops:
		if entry.kind == "value":
			err(s, "Uvnitř výrazu switch nejde použít return.", "return cannot be used inside a switch expression.", "Hodnotu vrať přes yield.", "Give the value with yield.")
	if ctx.iterator:
		err(s, "Iterátor nevrací hodnotu přes return.", "An iterator does not use return.", "Napiš yield return hodnota; nebo yield break;", "Write yield return value; or yield break;")
	elif not s.has("e"):
		if ctx.ret != null and ctx.ret.kind not in [VOID, ERR]:
			err(s, "Za return chybí hodnota typu %s." % show(ctx.ret), "return needs a value of type %s." % show(ctx.ret), "Napiš return hodnota;", "Write return value;")
		ctx.rets.append(null)
	elif ctx.ret != null and ctx.ret.kind == VOID:
		var value := expr(s.e)
		if value.t.kind != ERR:
			if ctx.ctor:
				err(s, "Konstruktor nic nevrací.", "A constructor returns nothing.", "Smaž hodnotu za return.", "Remove the value after return.")
			else:
				err(s, "Metoda je void, hodnotu vrátit nemůže.", "The method is void and cannot return a value.", "Smaž hodnotu, nebo změň void na %s." % show(L.upper(value.t) if value.t.kind != NULL else L.object_t), "Remove the value or change void to %s." % show(L.upper(value.t) if value.t.kind != NULL else L.object_t))
	else:
		var value := expr(s.e, ctx.ret)
		split = null
		if ctx.ret != null:
			_answer = "Lambda" if ctx.kind == "lambda" else ""
			value = copied(coerce(value, ctx.ret, s.e))
			_answer = ""
		ctx.rets.append(value)
		n.a = value
		n.h = value.h + 1
	_leave_method(s)
	u = null
	return n


func _throw(s: Dictionary) -> Stmt:
	var n := Throw.new()
	if not s.has("e"):
		if ctx.caught.is_empty():
			err(s, "Samotné throw patří jen do catch.", "A plain throw belongs only inside catch.", "Napiš throw new Exception(\"…\");", "Write throw new Exception(\"…\");")
		else:
			n.slot = ctx.caught[-1]
	else:
		n.a = thrown_value(s.e)
		n.h = n.a.h + 1
		if java and n.a.t.kind != ERR:
			var v: Local = n.a.local if n.a is Place else null
			if v != null and v.has_meta("thrown") and v.writes == 0:
				for t in v.get_meta("thrown"):
					raises(t, s)
			else:
				raises(n.a.t, s)
	u = null
	return n


func _yield_return(s: Dictionary) -> Stmt:
	var n := YieldReturn.new()
	n.slot = new_slot()
	var element: Type = L.err_t
	if not ctx.iterator or ctx.ret == null or _element_of(ctx.ret) == null and L.as_super(ctx.ret, L.info("IEnumerator`1")) == null and ctx.ret.key not in ["IEnumerable", "IEnumerator"]:
		err(s, "Metoda s yield return musí vracet IEnumerable<…>.", "A method with yield return must return IEnumerable<…>.", "Změň její typ, například na IEnumerable<int>.", "Change its type, for example to IEnumerable<int>.")
	else:
		element = _element_of(ctx.ret)
		if element == null:
			var it := L.as_super(ctx.ret, L.info("IEnumerator`1"))
			element = it.args[0] if it != null else L.object_t
	n.a = copied(coerce(expr(s.e, element), element, s.e))
	n.h = n.a.h + 1
	return n


func _yield_value(s: Dictionary) -> Stmt:
	var n := Give.new()
	var entry := {}
	for i in range(ctx.loops.size() - 1, -1, -1):
		if ctx.loops[i].kind == "value":
			entry = ctx.loops[i]
			break
	if entry.is_empty():
		err(s, "yield patří jen do výrazu switch.", "yield belongs only inside a switch expression.")
		n.a = bad()
		return n
	n.a = expr(s.e, entry.want)
	split = null
	n.h = n.a.h + 2
	entry.nodes.append([n, s.e])
	if dead == 0:
		entry.state = join(entry.state, u)
	u = null
	return n


# ---------------------------------------------------------------- výjimky a zdroje

func _try(s: Dictionary) -> Stmt:
	var n := Try.new()
	n.l = s.l
	var start: Variant = u
	var entries := []
	for c in s.catches:
		var types := []
		for x in c.get("types", []):
			types.append(type_of(x))
		c.found = types
		entries.append_array(types.filter(func(t): return t.kind != ERR).map(func(t): return [t, false, []]))
	if java:
		ctx.handlers.append(entries)
	var body: Stmt
	if not s.resources.is_empty():
		body = Block.new()
		var with := _resources(s)
		with.l = s.l
		body.list.append(with)
		body.h = with.h + 1
	else:
		body = body_of(s.body)
	if java:
		ctx.handlers.pop_back()
	n.h = body.h + 1
	var end: Variant = u
	var middle: Variant = join(start, u) if start != null else {}
	var seen := []
	for c in s.catches:
		_statement_failed = false
		u = middle
		n.catches.append(_catch(c, seen, entries))
		n.h = maxi(n.h, n.catches[-1][4].h + 1)
		end = join(end, u)
	u = end
	if s.has("cleanup"):
		u = middle
		n.cleanup = block(s.cleanup)
		n.h = maxi(n.h, n.cleanup.h + 1)
		if u != null and end != null:
			for v in end.keys():
				if not u.has(v):
					end = end.duplicate()
					end.erase(v)
			u = end
		else:
			u = null
	if ctx.iterator and has_yield(s):
		if not s.catches.is_empty():
			err(s, "Yield return nesmí být v try s blokem catch.", "yield return cannot be inside a try with a catch block.")
		var y := YieldTry.new()
		y.body = body
		y.cleanup = n.cleanup
		y.slot = new_slot()
		y.h = n.h
		return y
	if n.catches.is_empty() and n.cleanup == null:
		return body
	n.body = body
	return n


func _catch(c: Dictionary, seen: Array, entries: Array) -> Array:
	var types: Array = c.found
	var root := L.make(L.info("Throwable" if java else "Exception"))
	for i in types.size():
		var t: Type = types[i]
		if t.kind == ERR:
			continue
		if not L.sub(t, root):
			err(c.types[i], "Za catch patří typ výjimky, ne %s." % show(t), "catch needs an exception type, not %s." % show(t), "Napiš například catch (Exception e).", "Write for example catch (Exception e).")
			continue
		for other: Type in seen:
			if L.sub(t, other):
				err(c.types[i], "Výjimku %s už zachytí catch nad tímhle." % show(t), "The exception %s is already caught above." % show(t), "Přesuň ho nad catch (%s)." % show(other), "Move it above catch (%s)." % show(other), "unreachable")
		if java and is_checked(t) and t.info.name not in ["Exception", "Throwable"] and not entries.any(func(e): return is_same(e[0], t) and e[1]):
			err(c.types[i], "Výjimku %s blok try nikdy nevyhodí." % show(t), "The try block never throws %s." % show(t), "Smaž tenhle catch.", "Remove this catch.")
		if not c.has("guard"):
			seen.append(t)
	if types.is_empty() and not c.has("guard"):
		seen.append(root)
	push()
	var slot := new_slot()
	var place_of: Fresh = null
	var t: Type = L.err_t
	if types.size() == 1:
		t = types[0]
	elif types.size() > 1:
		t = types[0]
		for x in types:
			t = L.lub(t, x) if x.kind != ERR and t.kind != ERR else L.err_t
	if c.has("name"):
		var v := declare(c.name, t, {"l": c.name_l, "c": c.name_c, "n": c.name.length()}, "catch" if types.size() > 1 else "")
		var thrown := []
		for e in entries:
			if types.any(func(x): return is_same(x, e[0])):
				thrown.append_array(e[2])
		v.set_meta("thrown", thrown)
		place_of = fresh_place(v)
	ctx.caught.append(slot)
	var guard: Expr = null
	if c.has("guard"):
		guard = test(c.guard)
		u = yes
	var body := block(c.body)
	ctx.caught.pop_back()
	pop()
	return [types, place_of, slot, guard, body]


func _resources(s: Dictionary) -> Using:
	var n := Using.new()
	push()
	for r in s.resources:
		_statement_failed = false
		var d: Declare
		if r.k == "decl":
			d = declared_variable(r, r.vars[0], "try")
		else:
			d = _unnamed_resource(r.e)
		if d.t != null and d.t.kind != ERR:
			if not L.sub(d.t, L.make(L.info("AutoCloseable"))):
				err(r, "Typ %s nejde zavřít, neprovádí AutoCloseable." % show(d.t), "The type %s cannot be closed, it does not implement AutoCloseable." % show(d.t), "Přidej třídě implements AutoCloseable.", "Add implements AutoCloseable to the class.")
			else:
				for m: Method in methods_of(d.t, "close").slice(0, 1):
					for t in m.throws:
						raises(t, r)
		n.list.append(d)
		n.h = maxi(n.h, d.h + 1)
	n.body = block(s.body)
	n.h = maxi(n.h, n.body.h + 1) + s.resources.size()
	pop()
	return n


func _unnamed_resource(e: Dictionary) -> Declare:
	var d := Declare.new()
	d.a = expr(e)
	d.t = d.a.t
	d.slot = new_slot()
	d.h = d.a.h + 1
	d.l = e.l
	return d


func _using(s: Dictionary, rest: Array) -> Stmt:
	var list := []
	push()
	if s.has("d"):
		for v in s.d.vars:
			list.append(declared_variable(s.d, v, "using"))
	else:
		list.append(_unnamed_resource(s.e))
	for d: Declare in list:
		if d.t.kind not in [ERR, NULL] and L.as_super(d.t, L.info("IDisposable")) == null:
			err(s, "Typ %s nejde použít v using, neprovádí IDisposable." % show(d.t), "The type %s cannot be used in using, it does not implement IDisposable." % show(d.t), "Přidej třídě rozhraní IDisposable s metodou Dispose().", "Add the interface IDisposable with the method Dispose() to the class.")
	var inside: Array = rest if s.has("rest") else s.body
	if s.has("rest"):
		var names: Dictionary = ctx.scopes.pop_back()       # deklarace platí do konce okolního bloku
		ctx.scopes[-1].merge(names)
	if ctx.iterator and inside.any(has_yield):
		var out: Stmt = body_of(inside, not s.has("rest"))
		for i in range(list.size() - 1, -1, -1):
			var y := YieldTry.new()
			y.using = list[i]
			y.body = out
			y.slot = new_slot()
			y.h = out.h + 1
			y.l = s.l
			out = y
		if not s.has("rest"):
			pop()
		return out
	var n := Using.new()
	n.list = list
	n.body = block(inside, not s.has("rest"))
	n.h = n.body.h + 2 + list.size()
	for d: Declare in list:
		n.h = maxi(n.h, d.h + 1)
	if not s.has("rest"):
		pop()
	return n


# ---------------------------------------------------------------- co doplní potomci

func declare_function(_m: Dictionary) -> void:
	pass


func compile_function(_m: Dictionary) -> void:
	pass


func local_class(_d: Dictionary) -> void:
	pass


func chain_call(_to_base: bool, _args: Array, _at: Dictionary) -> Expr:
	return bad()

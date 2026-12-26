extends "res://scripts/systems/lang/py_builtins.gd"
## Vyhodnocení AST, prostředí funkcí, pokračování generátorů a metody tříd.

const METHODS_PY = {
	"max_hp": "maxHp", "max_mana": "maxMana", "nearest_enemy": "nearestEnemy", "is_boss": "isBoss", "recover_mana": "recoverMana"
}
const METHODS = {
	"Mage": ["shoot", "heal", "shield", "dash", "hp", "maxHp", "mana", "maxMana", "pos", "facing", "recoverMana"],
	"World": ["nearestEnemy", "enemies", "time", "distance", "summon"],
	"Enemy": ["hp", "maxHp", "pos", "weakness", "isBoss"],
	"Familiar": ["pos", "shoot"]
}
var programs = {}
var entries = {}
var explanations = {}
var modules = {}
var env
var active_error
var flow = ""
var returned
var ran_main = false
var call_depth = 0


func to_game_value(x, incoming, level = 0):
	if _failed:
		return null
	if level > 48:
		return too_deep()
	if x is Array or is_set(x) or tagged(x, "tuple") or tagged(x, "deque"):
		var out = []
		if not charge(data(x).size()):
			return null
		for v in data(x):
			out.append(to_game_value(v, incoming, level + 1))
			if _failed:
				break
		return out
	if mapping(x) or tagged(x, "object"):
		var d = x.d if tagged(x, "object") else data(x)
		var out = {}
		if not charge(d.size()):
			return null
		for k in d:
			if not k is Box:
				out[k] = to_game_value(d[k], incoming, level + 1)
			if _failed:
				break
		return out
	if x is Box:
		return null
	if incoming and x is float and int(x) == x and absf(x) <= NUMBER_LIMIT:
		return int(x)
	return x


func scope(parent, attrs = {}, cls = null):
	return box("scope", parent, {"vars": attrs, "redirect": {}, "cls": cls, "module": parent.d.module if parent != null else attrs})


func load_module(key):
	if key in modules:
		return modules[key]
	var path = "main.py" if key == "__main__" else key.replace(".", "/") + ".py"
	if path not in programs:
		var lib = library(key)
		if lib == null:
			return fail(
				"ModuleNotFoundError",
				"Modul " + key + " není dostupný.",
				"No module named " + key,
				"Přidej soubor " + path + " nebo použij vestavěný modul.",
				"Add " + path + " or use a built-in module."
			)
		modules[key] = lib
		return lib
	if modules.size() > 40:
		return too_deep()
	var mod = box("module", key, {"__name__": key, "__file__": path})
	modules[key] = mod
	var old = env
	var source = file
	env = scope(null, mod.d)
	file = path
	execute(programs[path])
	env = old
	file = source
	return mod


func find_name(key):
	var cursor = env
	var candidates = []
	while cursor != null:
		if key in cursor.d.redirect and key in cursor.d.redirect[key]:
			return cursor.d.redirect[key][key]
		if key in cursor.d.vars:
			return cursor.d.vars[key]
		cursor = cursor.v
	if key in builtins:
		return builtins[key]
	cursor = env
	while cursor != null:
		if not charge(cursor.d.vars.size()):
			return null
		candidates.append_array(cursor.d.vars.keys())
		cursor = cursor.v
	var local_count = candidates.size()
	candidates.append_array(builtins.keys())
	var best = ""
	var score = 0.35
	if not charge(candidates.size()):
		return null
	for i in candidates.size():
		var word = candidates[i]
		var ratio = key.left(48).similarity(word.left(48)) + (0.25 if i < local_count else 0.0)
		if ratio > score:
			score = ratio
			best = word
	return fail(
		"NameError",
		"Neznámé jméno " + key + ".",
		"Name '" + key + "' is not defined.",
		"Myslíš " + best + "?" if best else "Nejdřív hodnotu přiřaď. U atributu přidej self.",
		"Did you mean " + best + "?" if best else "Assign the value first. For an attribute use self."
	)


func bind(key, value):
	if _failed:
		return
	var d = env.d.redirect.get(key, env.d.vars)
	if _trace.size() < _trace_limit:
		var preview = "<" + kind(value) + ">" if value is Box and not tagged(value, "tuple") else show(value)
		trace_variable(key, kind(value), preview, not d.has(key))
	d[key] = value


func execute(body):
	var todo = [{"body": body, "i": 0}]
	resume(todo)
	for frame in todo:
		if frame.has("loop"):
			leave_loop()


# Pokračování generátoru drží index příkazu a rozpracované iterátory.
func resume(todo):
	while todo:
		if _failed and not _exception or not _failed and not charge():
			break
		var f = todo.back()
		if f.has("guard"):
			todo.pop_back()
			finish_guard(f, todo)
			continue
		if _failed:
			if f.has("loop"):
				leave_loop()
			todo.pop_back()
			continue
		if f.has("loop"):
			if f.has("actions"):
				loop_pass(f.actions)
			if flow == "break":
				flow = ""
				todo.pop_back()
				leave_loop()
				continue
			if flow == "continue":
				flow = ""
			if flow:
				break
			var n = f.loop
			_line = n.l
			var run_body = false
			if n.t == "for":
				var item = advance(f.it)
				run_body = not is_same(item, end_marker)
				if run_body:
					assign(n.target, item)
			else:
				run_body = truth(evaluate(n.a))
			if run_body:
				f.actions = _stats.actions
				todo.append({"body": n.b, "i": 0})
			else:
				todo.pop_back()
				leave_loop()
				todo.append({"body": n.c, "i": 0})
			continue
		if flow or f.i >= f.body.size():
			todo.pop_back()
			continue
		var n = f.body[f.i]
		f.i += 1
		trace_statement(n.l)
		match n.t:
			"break", "continue":
				flow = n.t
			"return":
				returned = evaluate(n.a)
				if not _failed:
					flow = "return"
			"yield":
				if n.b:
					if not f.has("sub"):
						f.sub = iterator(evaluate(n.a))
					var item = advance(f.sub)
					if not is_same(item, end_marker):
						f.i -= 1
						return item
					f.erase("sub")
				else:
					return evaluate(n.a)
			"if":
				var chosen = n.b
				for pair in n.a:
					if truth(evaluate(pair[0])):
						chosen = pair[1]
						break
				todo.append({"body": chosen, "i": 0})
			"for", "while":
				enter_loop()
				todo.append({"loop": n, "it": iterator(evaluate(n.a)) if n.t == "for" else null})
			"expr":
				var unused = evaluate(n.a)
				if n.a.t in ["attr", "name"] and unused is Box and unused.k in ["function", "bound", "method", "builtin", "native"]:
					fail(
						"TypeError",
						"Funkci jsi nezavolal.",
						"The function was not called.",
						"Doplň za jméno závorky ().",
						"Add () after the name."
					)
			"assign", "annotation":
				if n.has("annotation") and env.d.cls != null and n.a.t == "name":
					env.d.cls.d.annotations.append(n.a.a)
				if n.t == "assign":
					if n.b == "=":
						var value = evaluate(n.c)
						for target in n.targets:
							assign(target, value)
					else:
						augment(n)
			"del":
				assign(n.a, null, true)
			"global", "nonlocal":
				for key in n.a:
					if n.t == "global":
						env.d.redirect[key] = env.d.module
					else:
						var outer = env.v
						while outer != null and outer.v != null and not outer.d.vars.has(key):
							outer = outer.v
						if outer == null or outer.v == null:
							fail("NameError")
						else:
							env.d.redirect[key] = outer.d.vars
			"def", "class":
				define(n)
			"try":
				if n.final:
					todo.append({"guard": "finally", "body": n.final})
				todo.append({"guard": "except", "n": n})
				todo.append({"body": n.a, "i": 0})
			"with":
				context(n, todo)
			"assert":
				if not truth(evaluate(n.a)):
					raise_value(exception("AssertionError", show(evaluate(n.b)) if n.b != null else ""))
			"raise":
				var err = active_error if n.a == null else evaluate(n.a)
				if tagged(err, "type") or tagged(err, "class"):
					err = invoke(err, [], {})
				if n.b != null and tagged(err, "exception"):
					err.d.__cause__ = evaluate(n.b)
				raise_value(err)
			"from", "import":
				for pair in n.b:
					var key = pair[0]
					var alias = pair[1]
					var mod = load_module(key if n.t == "import" else n.a)
					if _failed:
						break
					if key == "*":
						for k in mod.d:
							if not k.begins_with("_"):
								bind(k, mod.d[k])
					elif n.t == "from":
						bind(alias if alias else key, attribute(mod, key))
					elif alias:
						bind(alias, mod)
					else:
						bind(key.get_slice(".", 0), load_module(key.get_slice(".", 0)))
			"match":
				var x = evaluate(n.a)
				for arm in n.b:
					var captures = {}
					if pattern(arm[0], x, captures):
						for key in captures:
							bind(key, captures[key])
						if arm[1] == null or truth(evaluate(arm[1])):
							todo.append({"body": arm[2], "i": 0})
							break
	return end_marker


func exception(key, message, cls = null):
	return box(
		"exception", key, {"message": message, "args": box("tuple", [message] if message != "" else []), "cls": cls, "__cause__": null}
	)


func raise_value(err):
	if _failed:
		return
	if not tagged(err, "exception"):
		fail("TypeError", "Vyvolej výjimku.", "Expected an exception.")
		return
	raised = err
	fail(err.v, err.d.message, err.d.message)


func suspend():
	var state = [_error, _exception, raised, flow, returned]
	if _failed:
		if raised == null:
			state[2] = exception(_exception, _error.message.trim_prefix(_exception + ": "))
		catch_error()
	raised = null
	flow = ""
	return state


func restore(state):
	if not _failed and not flow:
		_error = state[0]
		_exception = state[1]
		_failed = _exception != ""
		raised = state[2]
		flow = state[3]
		returned = state[4]


# Úklid bloku je na stejném zásobníku jako pokračování cyklů. Yield jej
# pouze pozastaví. Výjimka, break nebo return jej naopak musí provést.
func finish_guard(f, todo):
	match f.guard:
		"except":
			if not _failed:
				if not flow:
					todo.append({"body": f.n.c, "i": 0})
				return
			var state = suspend()
			for arm in f.n.b:
				if arm[0] == null or instance_of(state[2], evaluate(arm[0])):
					todo.append({"guard": "cleanup", "old": active_error, "key": arm[1]})
					active_error = state[2]
					if arm[1]:
						bind(arm[1], active_error)
					todo.append({"body": arm[2], "i": 0})
					return
				if _failed:
					return
			restore(state)
		"cleanup":
			if f.key:
				env.d.vars.erase(f.key)
			active_error = f.old
		"finally":
			var state = suspend()
			todo.append({"guard": "restore", "state": state, "old": active_error})
			if state[2] != null:
				active_error = state[2]
			todo.append({"body": f.body, "i": 0})
		"restore":
			active_error = f.old
			restore(f.state)
		"exit":
			var state = suspend()
			var result = invoke(f.fn, [type_of(state[2]) if state[2] != null else null, state[2], null], {})
			if not state[1] or not truth(result):
				restore(state)


func context(n, todo):
	for pair in n.a:
		var obj = evaluate(pair[0])
		var exit = attribute(obj, "__exit__")
		var value = invoke(attribute(obj, "__enter__"), [], {})
		if _failed:
			return
		todo.append({"guard": "exit", "fn": exit})
		if pair[1] != null:
			assign(pair[1], value)
		if _failed:
			return
	todo.append({"body": n.b, "i": 0})


func evaluate(n):
	if n == null or not charge():
		return null
	if depth >= 105:
		return too_deep()
	depth += 1
	var x = eval_node(n)
	# Drž i nezměněné uzly do úklidu. Dlouhý řetěz vnořených polí se tak
	# uvolní po jednotlivých kolekcích a nezaplní zásobník enginu.
	if x is Array or x is Dictionary:
		mutated.append(x)
	depth -= 1
	return x


func eval_node(n):
	match n.t:
		"name":
			return find_name(n.a)
		"lit":
			return n.a
		"number":
			return literal(n.a)
		"group":
			return evaluate(n.a)
		"attr":
			return attribute(evaluate(n.a), n.b)
		"index":
			return item_at(evaluate(n.a), evaluate(n.b))
		"slice":
			return box("slice", [evaluate(n.a), evaluate(n.b), evaluate(n.c)])
		"call":
			var fn = evaluate(n.a)
			var args = []
			var kw = {}
			arguments(n.b, args, kw)
			_line = n.l
			return invoke(fn, args, kw)
		"compare":
			var a = evaluate(n.a)
			for p in n.b:
				var b = evaluate(p[1])
				if not truth(binary(p[0], a, b)):
					return false
				a = b
			return true
		"unary":
			if n.a == "-" and n.b.t == "number":
				return literal("-" + n.b.a) if n.b.a.left(2).to_lower() not in ["0x", "0o", "0b"] else integer("-" + n.b.a, 0)
			return unary(n.a, evaluate(n.b))
		"binary":
			if n.a == ":=":
				var x = evaluate(n.c)
				var local = env
				while env.d.has("comprehension"):
					env = env.v
				assign(n.b, x)
				env = local
				return x
			var a = evaluate(n.b)
			if n.a == "and":
				return evaluate(n.c) if truth(a) else a
			if n.a == "or":
				return a if truth(a) else evaluate(n.c)
			return binary(n.a, a, evaluate(n.c))
		"if":
			return evaluate(n.b) if truth(evaluate(n.a)) else evaluate(n.c)
		"lambda":
			return function("<lambda>", n.a, [{"t": "return", "a": n.b, "l": n.l}], false)
		"comp":
			return comprehension(n)
		"format":
			return format_value(evaluate(n.a), n.b)
		"join":
			var parts = []
			for y in n.a:
				parts.append(evaluate(y))
				if _failed:
					return null
			return "".join(parts)
		"list", "tuple", "set", "dict":
			var out = {} if n.t in ["dict", "set"] else []
			for part in n.a:
				if part.t == "unary" and part.a in ["*", "**"]:
					var more = evaluate(part.b)
					if part.a == "**" and mapping(more) and out is Dictionary:
						if charge(data(more).size()):
							out.merge(data(more), true)
					elif out is Array:
						out.append_array(collect(more))
					elif n.t == "set":
						for x in collect(more):
							out[key_for(out, x)] = true
					else:
						fail("TypeError")
				elif n.t == "dict":
					if part.t != "pair":
						return fail("SyntaxError")
					out[key_for(out, evaluate(part.a))] = evaluate(part.b)
				elif n.t == "set":
					out[key_for(out, evaluate(part))] = true
				else:
					out.append(evaluate(part))
				if _failed:
					return null
			return box(n.t, out) if n.t in ["tuple", "set"] else out
	return null


func arguments(parts, args, kw):
	for pair in parts:
		var x = evaluate(pair[1])
		if _failed:
			return
		match pair[0]:
			"":
				args.append(x)
			"*":
				args.append_array(collect(x))
			"**":
				if not mapping(x) or not charge(data(x).size()):
					return fail("TypeError")
				for key in data(x):
					if not key is String or kw.has(key):
						return fail("TypeError")
				kw.merge(data(x), true)
			_:
				if pair[0] in kw:
					return fail("TypeError")
				kw[pair[0]] = x


func augment(n):
	var obj
	var key
	var a
	var target = n.a
	if target.t == "attr":
		obj = evaluate(target.a)
		a = attribute(obj, target.b)
	elif target.t == "index":
		obj = evaluate(target.a)
		key = evaluate(target.b)
		a = item_at(obj, key)
	else:
		a = evaluate(target)
	var b = evaluate(n.c)
	if _failed:
		return
	var op = n.b.left(-1)
	var val
	if has_special(a, "__i" + SPECIAL.get(op, "") + "__"):
		val = special(a, "__i" + SPECIAL[op] + "__", [b])
	elif a is Array and op == "+":
		var items = collect(b)
		if _failed:
			return
		mutated.append(a)
		a.append_array(items)
		val = a
	elif a is Array and op == "*":
		var product = binary(op, a, b)
		if _failed:
			return
		a.assign(product)
		val = a
	elif tagged(a, "set") and op in ["&", "|", "-", "^"] and is_set(b):
		var result = set_op(op, a, b)
		if _failed:
			return
		a.v = result.v
		val = a
	elif mapping(a) and op == "|" and mapping(b):
		if not charge(data(b).size()):
			return
		mutated.append(data(a))
		data(a).merge(data(b), true)
		val = a
	else:
		val = binary(op, a, b)
	if _failed:
		return
	if target.t == "attr":
		put_attr(obj, target.b, val)
	elif target.t == "index":
		put_item(obj, key, val)
	else:
		assign(target, val)


func assign(target, x, erase = false):
	if _failed:
		return
	match target.t:
		"group":
			assign(target.a, x, erase)
		"name":
			if erase:
				env.d.vars.erase(target.a)
			else:
				bind(target.a, x)
		"attr":
			put_attr(evaluate(target.a), target.b, x, erase)
		"index":
			put_item(evaluate(target.a), evaluate(target.b), x, erase)
		"tuple", "list":
			if erase:
				for t in target.a:
					assign(t, null, true)
				return
			var values = collect(x)
			var star = -1
			for i in target.a.size():
				if target.a[i].t == "unary":
					star = i
			var extra = values.size() - target.a.size()
			if (star < 0 and extra != 0) or extra < -1:
				fail("ValueError", "Počet hodnot neodpovídá počtu proměnných.", "Wrong number of values to unpack.")
				return
			for i in target.a.size():
				if i == star:
					assign(target.a[i].b, values.slice(i, i + extra + 1))
				else:
					assign(target.a[i], values[i + extra if star >= 0 and i > star else i])
		_:
			fail("SyntaxError")


func function(key, params, body, gen):
	var defaults = {}
	for p in params:
		if p.default != null:
			defaults[p.name] = evaluate(p.default)
	var doc = null
	if body and body[0].t == "expr" and body[0].a.t == "lit":
		doc = body[0].a.a
	return box(
		"function",
		key,
		{
			"params": params,
			"body": body,
			"defaults": defaults,
			"gen": gen,
			"env": env.v if env.d.cls != null else env,
			"file": file,
			"cls": env.d.cls,
			"__doc__": doc,
			"__name__": key
		}
	)


func define(n):
	var dec = []
	for part in n.dec:
		dec.push_front(evaluate(part))
	var fn
	if n.t == "def":
		fn = function(n.a, n.b, n.c, n.gen)
	else:
		var bases = []
		arguments(n.b, bases, {})
		if _failed:
			return
		var attrs = {}
		var lineage = []
		for base in bases:
			if not base is Box or base.k not in ["type", "class"]:
				return fail("TypeError")
			lineage.append(base)
			for parent in base.d.get("lineage", []):
				if not charge():
					return
				if not charge(lineage.size()):
					return
				if not lineage.has(parent):
					lineage.append(parent)
		fn = box("class", n.a, {"attrs": attrs, "lineage": lineage, "annotations": []})
		var outer = env
		env = scope(outer, attrs, fn)
		execute(n.c)
		env = outer
		if _failed:
			return
		for base in lineage:
			if base.v == "Enum":
				fn.d.enum = []
				for key in attrs:
					if key.begins_with("_") or tagged(attrs[key], "function"):
						continue
					var value = attrs[key]
					if tagged(value, "auto"):
						value = fn.d.enum.size() + 1
					var obj = box("object", fn, {"name": key, "value": value})
					fn.d.enum.append(obj)
					attrs[key] = obj
	for decorator in dec:
		fn = invoke(decorator, [fn], {})
	bind(n.a, fn)


func invoke(fn, args, kw):
	if not charge():
		return null
	if call_depth >= 44 or depth > 105:
		return too_deep()
	if not charge(args.size() + kw.size()):
		return null
	call_depth += 1
	var line = _line
	var out = dispatch(fn, args, kw)
	_line = line
	call_depth -= 1
	return out


func dispatch(fn, args, kw):
	if not fn is Box:
		return fail("TypeError", "Tuto hodnotu nelze zavolat.", "This value is not callable.")
	match fn.k:
		"bound":
			return invoke(fn.v, [fn.d.obj] + args, kw)
		"function":
			return invoke_user(fn, args, kw)
		"class":
			return construct(fn, args, kw)
		"object":
			return special(fn, "__call__", args, kw)
		"method":
			return method(fn.d.obj, fn.v, args, kw)
		"builtin", "type":
			return builtin(fn.v, args, kw)
		"native":
			return native(fn.v, args, kw, fn.d.get("obj"))
		"partial":
			if not charge(fn.d.args.size() + fn.d.kw.size()):
				return null
			return invoke(fn.v, fn.d.args + args, fn.d.kw.merged(kw, true))
		"cached":
			var key = show(args) + show(kw)
			if not fn.d.cache.has(key):
				var value = invoke(fn.v, args, kw)
				if fn.d.cache.size() >= fn.d.maxsize and fn.d.cache and charge(fn.d.cache.size()):
					fn.d.cache.erase(fn.d.cache.keys()[0])
				fn.d.cache[key] = value
			return fn.d.cache[key]
	return fail("TypeError")


func invoke_user(fn, args, kw):
	if fn.v == "main" and fn.d.file == "main.py":
		ran_main = true
	if not charge(fn.d.params.size()):
		return null
	var local = scope(fn.d.env)
	var pos = 0
	var mismatch = false
	for p in fn.d.params:
		var key = p.name
		if p.star == "*":
			local.d.vars[key] = box("tuple", args.slice(pos))
			pos = args.size()
		elif p.star == "**":
			local.d.vars[key] = kw
			kw = {}
		elif not p.kw and pos < args.size():
			local.d.vars[key] = args[pos]
			pos += 1
			if key in kw and not p.pos:
				mismatch = true
		elif key in kw and not p.pos:
			local.d.vars[key] = kw[key]
			kw.erase(key)
		elif key in fn.d.defaults:
			local.d.vars[key] = fn.d.defaults[key]
		else:
			mismatch = true
	if mismatch or pos != args.size() or kw:
		return fail(
			"TypeError",
			"Nesprávné argumenty funkce " + fn.v + ".",
			"Invalid arguments for " + fn.v + ".",
			"Zkontroluj parametry. U metody nezapomeň na první parametr self.",
			"Check the parameters. Methods need self first."
		)
	local.d.owner = fn.d.cls
	local.d.receiver = args[0] if args else null
	var frame = {"env": local, "fn": fn, "todo": [{"body": fn.d.body, "i": 0}]}
	if fn.d.gen:
		return box("generator", frame)
	return run_frame(frame)


func run_frame(frame):
	if frame.get("busy", false):
		return fail("ValueError")
	var fn = frame.fn
	if vm._stack.size() >= 44:
		return too_deep()
	if not enter_function(fn.v):
		return null
	var saved = [env, file, flow, returned, _loops, _line, active_error]
	_loops += frame.get("loops", 0)
	active_error = frame.get("error", active_error)
	env = frame.env
	file = fn.d.file
	flow = ""
	returned = null
	frame.busy = true
	var result = resume(frame.todo)
	frame.busy = false
	frame.loops = _loops - saved[4]
	frame.error = active_error
	active_error = saved[6]
	if not fn.d.gen:
		result = returned
	if flow == "return" or _failed:
		frame.todo.clear()
	env = saved[0]
	file = saved[1]
	flow = saved[2]
	returned = saved[3]
	_loops = saved[4]
	_line = saved[5]
	leave_function()
	return result


func class_member(cls, key, skip = null):
	if not tagged(cls, "class"):
		return end_marker
	if skip == null and key in cls.d.attrs:
		return cls.d.attrs[key]
	for base in cls.d.lineage:
		if not charge():
			break
		if key in base.d.get("attrs", {}):
			return base.d.attrs[key]
	return end_marker


func has_special(x, key):
	return tagged(x, "object") and not is_same(class_member(x.v, key), end_marker)


func special(x, key, args, kw = {}):
	if not has_special(x, key):
		return fail("TypeError")
	return invoke(class_member(x.v, key), [x] + args, kw)


func construct(cls, args, kw):
	if cls.d.has("enum"):
		for obj in cls.d.enum:
			if args and equal(obj.d.value, args[0]):
				return obj
		return fail("ValueError")
	for base in [cls] + cls.d.lineage:
		if base != cls and (base.v in PARENTS or base.v == "BaseException"):
			return exception(cls.v, show(args[0]) if args else "", cls)
		for key in base.d.get("attrs", {}):
			if not charge():
				return null
			var val = class_member(cls, key)
			if tagged(val, "function") and val.d.get("abstract", false):
				return fail("TypeError", "Chybí metoda " + key + ".", "Abstract method " + key + ".")
	var x = box("object", cls)
	if cls.d.has("fields"):
		if args.size() > cls.d.fields.size():
			return fail("TypeError")
		var i = 0
		for key in cls.d.fields:
			if i < args.size():
				x.d[key] = args[i]
			elif key in kw:
				x.d[key] = kw[key]
				kw.erase(key)
			elif key in cls.d.attrs:
				var val = cls.d.attrs[key]
				if tagged(val, "field"):
					val = invoke(val.d.default_factory, [], {}) if "default_factory" in val.d else val.d.get("default")
				x.d[key] = val
			else:
				return fail("TypeError")
			i += 1
		if kw:
			return fail("TypeError")
		if has_special(x, "__post_init__"):
			special(x, "__post_init__", [])
	elif has_special(x, "__init__"):
		special(x, "__init__", args, kw)
	elif args or kw:
		return fail("TypeError")
	return x


func attribute(x, key, missing = false):
	if _failed:
		return null
	if key == "__class__":
		return type_of(x)
	if x is Handle:
		var label = METHODS_PY.get(key, key)
		if label in METHODS[x.kind]:
			return box("method", label, {"obj": x})
	elif x is Vector2 and key in ["x", "y"]:
		return x[key]
	elif tagged(x, "module"):
		if key in x.d:
			return x.d[key]
		if x.v == "typing":
			return box("type", key)
	elif tagged(x, "class") or tagged(x, "object") or tagged(x, "super"):
		var cls = x if x.k == "class" else x.v
		var inst = x if x.k == "object" else x.d.get("receiver")
		if key == "__name__" and x.k == "class":
			return cls.v
		if x.k == "object" and key in x.d:
			return x.d[key]
		var val = class_member(cls, key, cls if x.k == "super" else null)
		if not is_same(val, end_marker):
			if tagged(val, "static"):
				return val.v
			if tagged(val, "classmethod"):
				return box("bound", val.v, {"obj": cls})
			if inst != null:
				if tagged(val, "property"):
					return invoke(val.v, [inst], {})
				if tagged(val, "function"):
					return box("bound", val, {"obj": inst})
			return val
		if key.begins_with("assert") or key == "fail":
			for base in cls.d.lineage:
				if base.v == "TestCase":
					return box("native", "unittest." + key)
		if x.k == "object" and has_special(x, "__getattr__"):
			return special(x, "__getattr__", [key])
	elif tagged(x, "type"):
		if key == "__name__":
			return x.v
		if x.v == "date" and key == "today":
			return box("native", "datetime.today")
		if key == "fromkeys":
			return box("method", key, {"obj": {}})
		if key in METHODS_BY_TYPE.get(x.v, []):
			return box("native", "unbound." + key)
	elif tagged(x, "function") and key in ["__name__", "__doc__"]:
		return x.d[key]
	elif tagged(x, "exception") and key in ["args", "__cause__"]:
		return x.d[key]
	elif tagged(x, "property") and key == "setter":
		return box("native", "setter", {"obj": x})
	elif tagged(x, "date") and key in ["year", "month", "day"]:
		return x.d[key]
	elif tagged(x, "file") and key == "closed":
		return x.d.closed
	elif tagged(x, "range") and key in ["start", "step", "stop"]:
		return x.v if key == "start" else x.d[key]
	if (
		key in METHODS_BY_TYPE.get(kind(x), [])
		or (mapping(x) and key in METHODS_BY_TYPE.dict)
		or (is_set(x) and key in METHODS_BY_TYPE.set)
	):
		return box("method", key, {"obj": x})
	if missing:
		return end_marker
	return fail(
		"AttributeError",
		"Hodnota typu " + kind(x) + " nemá atribut " + key + ".",
		kind(x) + " has no attribute " + key + ".",
		"Zkontroluj jméno a závorky () u volání.",
		"Check the name and the parentheses () on calls."
	)


func put_attr(x, key, value, erase = false):
	if _failed:
		return
	if tagged(x, "class"):
		x.d.attrs[key] = value
	elif tagged(x, "object") or tagged(x, "module"):
		if x.k == "object":
			if truth(x.v.d.get("options", {}).get("frozen", false)):
				return fail("FrozenInstanceError")
			var prop = class_member(x.v, key)
			if tagged(prop, "property"):
				if "setter" not in prop.d:
					return fail("AttributeError")
				return invoke(prop.d.setter, [x, value], {})
		if erase:
			x.d.erase(key)
		else:
			x.d[key] = value
	else:
		fail("AttributeError")


func pattern(n, x, captures):
	if not charge():
		return false
	match n.t:
		"group":
			return pattern(n.a, x, captures)
		"name":
			if n.a != "_":
				captures[n.a] = x
			return true
		"binary":
			if n.a == "|":
				var options = {}
				if pattern(n.b, x, options):
					captures.merge(options, true)
					return true
				return pattern(n.c, x, captures)
		"list", "tuple":
			if not x is Array and not tagged(x, "tuple"):
				return false
			var values = data(x)
			var pos = 0
			for part in n.a:
				if part.t == "unary" and part.a == "*":
					var end = pos + values.size() - n.a.size() + 1
					if end < pos or not pattern(part.b, values.slice(pos, end), captures):
						return false
					pos = end
				else:
					if pos >= values.size() or not pattern(part, values[pos], captures):
						return false
					pos += 1
			return pos == values.size()
		"dict":
			if not mapping(x) or not charge(data(x).size()):
				return false
			var rest = data(x).duplicate()
			for part in n.a:
				if part.t == "unary":
					return pattern(part.b, rest, captures)
				if part.t != "pair":
					return false
				var key = evaluate(part.a)
				if not rest.has(key) or not pattern(part.b, rest[key], captures):
					return false
				rest.erase(key)
			return true
		"call":
			var cls = evaluate(n.a)
			if not instance_of(x, cls):
				return false
			var fields = cls.d.get("fields", [])
			if tagged(cls, "class") and tagged(cls.d.attrs.get("__match_args__"), "tuple"):
				fields = cls.d.attrs.__match_args__.v
			for i in n.b.size():
				var key = n.b[i][0]
				if not key and i < fields.size():
					key = fields[i]
				var v = attribute(x, key, true) if key else x
				if is_same(v, end_marker) or not pattern(n.b[i][1], v, captures):
					return false
			return true
	return equal(x, evaluate(n))


func comprehension(n):
	var outer = env
	var first = iterator(evaluate(n.c[0][1]))
	var it = box("comprehension", n, {"env": scope(outer), "stack": [first]})
	it.d.env.d.comprehension = true
	if n.a == "tuple":
		return it
	if n.a == "list":
		return collect(it)
	var d = {}
	while charge():
		var v = advance(it)
		if is_same(v, end_marker) or _failed:
			break
		if n.a == "dict" and v is Array:
			d[key_for(d, v[0])] = v[1]
		else:
			d[key_for(d, v)] = true
	return box("set", d) if n.a == "set" else d


func next_comp(it):
	var outer = env
	env = it.d.env
	var stack = it.d.stack
	var n = it.v
	var result = end_marker
	while stack and charge():
		var part = n.c[stack.size() - 1]
		var x = advance(stack.back())
		if is_same(x, end_marker):
			stack.pop_back()
			continue
		assign(part[0], x)
		var ok = true
		for cond in part[2]:
			if not truth(evaluate(cond)):
				ok = false
				break
		if not ok:
			continue
		if stack.size() == n.c.size():
			result = [evaluate(n.b.a), evaluate(n.b.b)] if n.b.t == "pair" else evaluate(n.b)
			break
		stack.append(iterator(evaluate(n.c[stack.size()][1])))
	env = outer
	return result

extends "res://scripts/systems/lang/c_bridge.gd"

var frame := {}
var flow := ""
var returned: Variant = 0
var nesting := 0
var names := []


func run(program: RefCounted, runtime: RefCounted, name: String, args: Array) -> Variant:
	rt = runtime
	# scanf, fgets a getchar sdílejí pozici v bajtech, i pro český text.
	input_bytes = rt._input.to_utf8_buffer()
	rt._input = input_bytes.get_string_from_ascii()
	records = program.records
	arrays = program.arrays
	functions = program.functions
	api_names = program.api_names
	names = functions.keys()
	var fn: Dictionary = functions[name]
	if args.size() != fn.args.size():
		rt.abort("Zkontroluj počet parametrů funkce %s." % name,"Check the number of parameters of %s." % name)
		return null
	for d in program.globals:
		execute(d)
	var values := []
	for i in args.size():
		values.append(import_value(fn.params[i],args[i]))
	var result: Variant = invoke(fn.id,values,{})
	var value: Variant = status if exited else export_value(fn.t,result,true)
	if not stopped():
		for i in args.size():
			var t: String = fn.params[i]
			var v: Variant = args[i]
			if v is Array and pointer(t):
				v = export_array(values[i],sub(t),v.size())
				if is_same(args[i],rt._familiar_state):
					rt._familiar_state = v
			elif v is String and t in ["char*","char!*"]:
				v = c_string(values[i])
			elif v is Object and "id" in v:
				v = v.id
			rt._ref_args.append(v)
	if not rt._failed and heap:
		var lines := PackedStringArray()
		for line in heap.values():
			if str(line) not in lines:
				lines.append(str(line))
			if lines.size() == 8:
				break
		rt._line = heap.values()[0]
		rt.abort("Neuvolněná paměť. Počet bloků: %d. Řádky: %s." % [heap.size(),", ".join(lines)],
			"Memory leak. Blocks: %d. Lines: %s." % [heap.size(),", ".join(lines)],
			"Pro každý blok zavolej free.","Call free for each block.")
	return value


func invoke(id: int, args: Array, node: Dictionary) -> Variant:
	if stopped():
		return 0
	if id <= 0 or id > names.size():
		rt.abort("Neplatný ukazatel na funkci.","Invalid function pointer.")
		return 0
	var name: String = names[id-1]
	var fn: Dictionary = functions[name]
	if node.is_empty() and not rt._stack.is_empty() and (fn.sig != "@cmp" or fn.has("header")):
		rt.abort("Pro qsort použij porovnávací funkci.","Use a comparison function with qsort.")
		return 0
	if node and (node.params != fn.params or node.t != fn.t):
		rt.abort("Nesouhlasí typ ukazatele na funkci.","Incompatible function pointer.")
		return 0
	if fn.has("header"):
		if name in api_names or name in VECTORS:
			return game_call(name,args)
		return library(name,args,node)
	if not fn.has("body") or fn.params.size() != args.size():
		rt.abort("Neplatné volání funkce.","Invalid function call.")
		return 0
	if not rt.enter_function(name):
		return 0
	var caller := frame
	frame = {}
	var mark := locals.size()
	for i in args.size():
		var d: Dictionary = fn.args[i]
		var p := alloc(size(d.t))
		frame[d.slot] = p
		store_at(p,d.t,args[i])
	execute(fn.body)
	var result: Variant = 0
	if flow == "return":
		result = coerce(returned,fn.t)
	elif fn.t != "void" and name != "main" and not stopped():
		rt.abort("Chybí return.","Missing return.")
	flow = ""
	returned = 0
	unwind(mark)
	frame = caller
	rt.leave_function()
	return result


func step(n: Dictionary) -> bool:
	if stopped():
		return false
	rt._line = n.line
	if nesting > 220:
		rt.abort("Příliš hluboké vnoření výpočtu.","Computation nested too deeply.")
		return false
	return rt.tick()


func execute(n: Dictionary) -> void:
	if not step(n):
		return
	if n.k != "block":
		rt.trace_statement(n.line)
	nesting += 1
	match n.k:
		"block","switch":
			var mark := locals.size()
			var first := 0
			if n.k == "switch":
				var value: Variant = evaluate(n.cond)
				first = n.cases.get(value,n.cases.get("default",n.body.size()))
			for i in range(first,n.body.size()):
				execute(n.body[i])
				if flow or stopped():
					break
			if n.k == "switch" and flow == "break":
				flow = ""
			unwind(mark)
		"decl":
			for d in n.items:
				var env := static_vars if d.persistent else frame
				if d.persistent and d.slot in env:
					continue
				var p := alloc(size(d.t),"static" if d.persistent else "auto",d.persistent)
				env[d.slot] = p
				if "init" in d:
					initialize(p,d.t,d.init)
				var elem: String = d.t
				while elem in arrays:
					elem = sub(elem)
				if p and elem.ends_with("!"):
					blocks[p >> 32].readonly = true
				if not stopped() and ("init" in d or d.persistent) and rt._trace.size() < rt._trace_limit:
					rt._line = d.token.line
					rt.trace_variable(d.name,label(d.t),display(load_at(p,d.t),d.t),true)
		"expr":
			evaluate(n.e)
		"if":
			if evaluate(n.cond):
				execute(n.yes)
			elif n.no:
				execute(n.no)
		"while","do","for":
			loop(n)
		"return":
			returned = evaluate(n.e) if "e" in n else 0
			flow = "return"
		"break","continue":
			flow = n.k
	nesting -= 1


func loop(n: Dictionary) -> void:
	var mark := locals.size()
	if "init" in n:
		execute(n.init)
	rt.enter_loop()
	while not stopped():
		if n.k != "do" and "cond" in n and not evaluate(n.cond):
			break
		var before: int = rt._stats.actions
		execute(n.body)
		rt.loop_pass(before)
		if flow == "break":
			flow = ""
			break
		if flow == "return" or stopped():
			break
		flow = ""
		if "next" in n:
			evaluate(n.next)
		if n.k == "do" and not evaluate(n.cond):
			break
	rt.leave_loop()
	unwind(mark)


func initialize(p: int, t: String, e: Dictionary) -> void:
	if stopped():
		return
	match e.k:
		"init":
			if not step(e):
				return
			fill(p,0,size(t))
			for item in e.items:
				initialize(p+item.offset,item.t,item.e)
				if stopped():
					break
		"text":
			if not step(e):
				return
			fill(p,0,size(t))
			put_bytes(p,e.bytes.slice(0,size(t)))
		_:
			store_at(p,t,coerce(evaluate(e),t,decay(e.t)))


func evaluate(e: Dictionary, address := false) -> Variant:
	if not step(e):
		return 0
	nesting += 1
	var value: Variant = inner(e,address)
	nesting -= 1
	rt._line = e.line
	return 0 if stopped() else value


func inner(e: Dictionary, address: bool) -> Variant:
	match e.k:
		"num","fn":
			return coerce(e.v,"float") if e.t == "float" else e.v
		"str":
			if not e.id in strings:
				strings[e.id] = string_ptr(e.bytes,true)
			return strings[e.id]
		"cast":
			return coerce(evaluate(e.a),e.t,decay(e.a.t))
		"cond":
			var branch: Dictionary = e.yes if evaluate(e.a) else e.no
			return coerce(evaluate(branch),e.t,decay(branch.t))
		"call":
			var id: int = evaluate(e.a)
			var args := []
			for i in e.args.size():
				var arg: Dictionary = e.args[i]
				var v: Variant = evaluate(arg)
				if stopped():
					return 0
				if i < e.params.size() and e.params[i] != "?":
					v = coerce(v,e.params[i],decay(arg.t))
				args.append(v)
			rt._line = e.line
			var result: Variant = invoke(id,args,e)
			rt._line = e.line
			return result
		"unary":
			if e.op == "&":
				return evaluate(e.a,true)
			if e.op != "*":
				var a: Variant = evaluate(e.a)
				if stopped():
					return 0
				rt._line = e.line
				match e.op:
					"!": return int(not a)
					"~": return fit(~a,e.t)
					"-": return -a if a is float else arithmetic("-",0,a,e.t)
					"+": return a
		"inc","assign":
			var p: int = evaluate(e.a,true)
			var old: Variant = 0
			var value: Variant
			if e.k == "inc" or e.op != "=":
				old = load_at(p,e.t)
			if e.k == "inc":
				value = offset(old,e.step,1) if pointer(e.t) else arithmetic("+",old,e.step,promote(e.t))
			else:
				value = evaluate(e.b)
				if e.op != "=":
					value = calculate(e,old,value)
			rt._line = e.line
			value = coerce(value,e.t)
			store_at(p,e.t,value)
			if not stopped() and rt._trace.size() < rt._trace_limit:
				rt.trace_variable(e.a.get("name","*"),label(e.t),display(value,e.t),false)
			return old if e.get("post",false) else value
		"binary":
			var x: Variant = evaluate(e.a)
			if stopped():
				return 0
			if e.op == "&&":
				return int(bool(x) and bool(evaluate(e.b)))
			if e.op == "||":
				return int(bool(x) or bool(evaluate(e.b)))
			var y: Variant = evaluate(e.b)
			return y if e.op == "," else calculate(e,x,y)
	var p := location(e)
	return p if address else load_at(p,e.t)


func location(e: Dictionary) -> int:
	match e.k:
		"var":
			return (static_vars if e.persistent else frame).get(e.slot,0)
		"unary":
			return evaluate(e.a)
		"field":
			var base: int
			if e.through:
				base = evaluate(e.a)
			elif e.a.get("lv",false):
				base = evaluate(e.a,true)
			else:
				base = alloc(size(e.a.t))
				store_at(base,e.a.t,evaluate(e.a))
			rt._line = e.line
			return offset(base,e.offset,1)
		"index":
			var base: int = evaluate(e.a)
			var i: int = evaluate(e.b)
			rt._line = e.line
			return offset(base,i,size(e.t))
		"init":
			var p := alloc(size(e.t))
			initialize(p,e.t,e)
			return p
	return 0


func calculate(e: Dictionary, x: Variant, y: Variant) -> Variant:
	rt._line = e.line
	if stopped():
		return 0
	if "scale" in e:
		return offset(x,y,e.scale if e.op == "+" else -e.scale)
	if "diff" in e:
		if (x >> 32) != (y >> 32):
			rt.abort("Odečítej jen ukazatele do stejného pole.","Subtract pointers into the same array only.")
			return 0
		@warning_ignore("integer_division")
		return (x-y)/e.diff
	var a := decay(e.a.t)
	var b := decay(e.b.t)
	if pointer(a) or pointer(b):
		return arithmetic(e.op,x,y,"long")
	x = coerce(x,e.calc,a)
	if e.op not in ["<<",">>"]:
		y = coerce(y,e.calc,b)
	return arithmetic(e.op,x,y,e.calc)


func display(v: Variant, t: String) -> String:
	if t in records or t in arrays:
		return label(t)
	if pointer(t):
		return "NULL" if v == 0 else "#%d+%d" % [v >> 32,v & MASK]
	return str(v)

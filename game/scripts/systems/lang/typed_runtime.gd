extends "res://scripts/systems/lang/lang_runtime.gd"
## Jeden strom a vyhodnocení pro obě výukové podmnožiny.
const Parser = preload("res://scripts/systems/lang/typed_parser.gd")
const Checker = preload("res://scripts/systems/lang/typed_checker.gd")
const Library = preload("res://scripts/systems/lang/typed_library.gd")
const Box = Library.Box
var dialect := ""
var classes := {}
var funcs: Array = []
var top: Array = []
var tuples := {}
var lib: Library
var globals := {}
var statics := {}
var nesting := 0
var java: bool
var thrown: Box
var enum_values := {}


func _compile(code: String) -> void:
	var parser := Parser.new()
	parser.parse(self,code)
	classes = parser.classes
	funcs = parser.funcs
	top = parser.top
	tuples = parser.tuples
	if not parser.bad:
		Checker.new().check(self,top)


func _copy_program(other: RefCounted) -> void:
	classes = other.classes
	funcs = other.funcs
	top = other.top
	tuples = other.tuples
	_statements = other._statements


func _entry_name(entry: String) -> String:
	if entry == "on_finish":
		entry = "onFinish"
	if dialect == "csharp":
		var upper := Library.upper(entry)
		if entry in ["main","cast","build","update","onFinish"] or entry in GEAR_MAGE_ARGUMENT or find_entry(upper) >= 0:
			return upper
	return entry


func _api_label(api: String) -> String:
	if dialect == "java":
		return api
	var i := api.find(".") + 1
	return api.left(i) + Library.upper(api.substr(i))


func find_entry(name: String) -> int:
	for i in funcs.size():
		if funcs[i].name == name and funcs[i].owner in ["","Main","Program"]:
			return i
	return -1


func _arity(name: String) -> int:
	if name == "Main" and not top.is_empty():
		return 0
	var i := find_entry(name)
	return funcs[i].params.size() if i >= 0 else -1


func count_statements(name := "") -> int:
	if name == "":
		return _statements
	var i := find_entry(_entry_name(name))
	return funcs[i].count if i >= 0 else (_statements if name == "main" else 0)


func _call(name: String,args: Array,_opts: Dictionary) -> Variant:
	lib = Library.new()
	lib.rt = self
	java = dialect == "java"
	lib.java = java
	nesting = 0
	globals = {}
	statics = {}
	enum_values = {}
	thrown = null
	var result: Variant
	for cl in classes.values():
		statics[cl.name] = lib.box(cl.name,{})
	for cl in classes.values():
		init_fields(statics[cl.name],cl,true)
		if cl.k == "enum":
			enum_values[cl.name] = []
			for i in cl.constants.size():
				var v := lib.box(cl.name,{"$name":cl.constants[i],"$ordinal":i})
				init_fields(v,cl,false)
				var entry: Dictionary = cl.entries[i]
				if entry.has("fn"):
					invoke(entry.fn,arguments(entry.args,{}),v)
				enum_values[cl.name].append(v)
	if not top.is_empty() and enter_function("Main"):
		result = execute(top,globals).get("value")
		leave_function()
	var idx := find_entry(name)
	if not _failed and idx >= 0 and not (name == "Main" and not top.is_empty()):
		var fn: Dictionary = funcs[idx]
		if name in ["main","Main"] and args.is_empty() and fn.params.size() == 1 and fn.params[0].ty == "string[]":
			args = [[]]
		if args.size() != fn.params.size():
			abort("Zkontroluj počet parametrů funkce %s." % name,"Check the parameter count of %s." % name)
		else:
			var values := []
			for i in args.size():
				var p: Dictionary = fn.params[i]
				var v: Variant = lib.from_game(args[i],p.ty)
				values.append(v if p.mode == "" else [v])
			result = invoke(idx,values,null)
			for i in values.size():
				var v: Variant = values[i]
				var value: Variant = lib.to_game(v[0] if v is Array else v)
				_ref_args.append(value)
				if not _failed and _familiar_state is Dictionary and is_same(args[i],_familiar_state) and value is Dictionary:
					_familiar_state.assign(value)
	result = lib.to_game(result)
	globals.clear()
	statics.clear()
	enum_values.clear()
	thrown = null
	lib.release()
	return result


func init_fields(obj: Box,cl: Dictionary,is_static: bool) -> void:
	for f in cl.fields.values():
		if _failed or ("static" in f.mods) != is_static:
			continue
		var value: Variant = lib.default_value(f.ty)
		if not f.a.is_empty():
			value = lib.coerce(evaluate(f.a,{"this":[obj]}),f.ty)
		obj.d[f.name] = value


func invoke(idx: int,values: Array,obj: Variant,virtual_call := false) -> Variant:
	if _failed:
		return null
	var f: Dictionary = funcs[idx]
	if virtual_call and obj is Box:
		if obj.t == "$lambda":
			return invoke_lambda(obj,values)
		if Library.root(obj.t) != f.owner:
			for candidate in funcs:
				if candidate.owner == Library.root(obj.t) and (java or "override" in candidate.mods or classes[f.owner].k == "interface") and candidate.name == f.name and candidate.params.map(func(p): return p.ty) == f.params.map(func(p): return p.ty):
					f = candidate
					break
	if not enter_function(f.name):
		return null
	var env := globals.duplicate() if f.owner == "" else {}
	if obj != null:
		env["this"] = [obj]
	for i in f.params.size():
		var p: Dictionary = f.params[i]
		env[p.name] = [lib.coerce(values[i],p.ty)] if p.mode == "" else values[i]
	if f.has("exception_base") and obj is Box:
		obj.d.Message = "" if f.base_args.is_empty() else lib.text(evaluate(f.base_args[0],env))
	if f.has("parent_call"):
		var base: Dictionary = f.parent_call
		if base.has("fn"):
			invoke(base.fn,arguments(base.args,env),obj)
	if f.get("iterator",false):
		env["$yield"] = []
	var flow := execute(f.body,env)
	if f.get("compact",false) and obj is Box:
		for p in f.params:
			obj.d[p.name] = env[p.name][0]
	leave_function()
	if f.get("iterator",false):
		return lib.box(f.ty,env["$yield"])
	return lib.coerce(flow.get("value"),f.ty)


func invoke_lambda(obj: Variant,args: Array) -> Variant:
	if _failed:
		return null
	if not obj is Box or obj.t != "$lambda":
		lib.null_error()
		return null
	var n: Dictionary = obj.d.node
	if not enter_function("lambda"):
		return null
	var value: Variant
	if n.k == "composition":
		value = invoke_lambda(n.second,[invoke_lambda(n.first,args)])
	elif n.k == "reference":
		if n.has("fn"):
			var static_method: bool = "static" in funcs[n.fn].mods
			value = invoke(n.fn,args if static_method else args.slice(1),null if static_method else args[0],not static_method)
		else:
			value = lib.method_reference(n,args)
	elif args.size() == n.names.size():
		var env: Dictionary = obj.d.env.duplicate()
		for i in args.size():
			env[n.names[i]] = [args[i]]
		value = evaluate(n.a,env) if n.has("a") else execute(n.body,env).get("value")
	else:
		abort("Nesprávný počet argumentů lambdy.","Wrong lambda argument count.")
	leave_function()
	return value


func execute(body: Array,env: Dictionary) -> Dictionary:
	nesting += 1
	if nesting > 165:
		abort("Příliš hluboké vnoření.","Nesting is too deep.")
	var flow := {}
	for n in body:
		if _failed:
			break
		trace_statement(n.l)
		if not tick():
			break
		match n.k:
			"return":
				flow = {"kind":"return","value":evaluate(n.a,env) if not n.a.is_empty() else null}
			"break","continue":
				flow = {"kind":n.k,"label":n.get("label","")}
			"throw":
				raise_value(env.get("$caught") if n.a.is_empty() else evaluate(n.a,env))
			"yield":
				var value: Variant = evaluate(n.a,env)
				if java:
					flow = {"kind":"yield","value":value}
				elif lib.reserve(1):
					env["$yield"].append(value)
			"yield_end":
				flow = {"kind":"return"}
			"checked":
				lib.checked += 1
				flow = execute(n.body,env.duplicate())
				lib.checked -= 1
			"expr":
				evaluate(n.a,env)
			"decl":
				var value: Variant = lib.coerce(evaluate(n.a,env),n.ty) if not n.a.is_empty() else null
				if java and value == null and n.ty in Library.NUM + ["bool"] and not n.boxed and not n.a.is_empty():
					lib.null_error()
				bind_local(n,value,env)
			"group","block":
				flow = execute(n.body,env if n.k == "group" else env.duplicate())
			"if":
				var test: Variant = evaluate(n.a,env)
				if not _failed:
					flow = execute(n.body if test else n.other,env.duplicate())
			"while","do","for","each":
				flow = run_loop(n,env.duplicate())
			"switch":
				var test: Variant = evaluate(n.a,env)
				var start := arm_index(n,test,env)
				while start >= 0 and start < n.arms.size() and not _failed:
					var arm: Dictionary = n.arms[start]
					flow = execute(arm.body,env.duplicate())
					if not flow.is_empty() or arm.stop:
						break
					start += 1
				if flow.get("kind") == "break" and flow.get("label","") == "":
					flow = {}
			"try","using":
				flow = run_try(n,env.duplicate())
		if not flow.is_empty():
			break
	nesting -= 1
	return flow


func bind_local(n: Dictionary,value: Variant,env: Dictionary) -> void:
	if n.has("names") and value is Box:
		var parts: Array = value.d.values() if value.d is Dictionary else value.d
		for i in mini(parts.size(),n.names.size()):
			env[n.names[i]] = [parts[i]]
	else:
		env[n.name] = [value]
		trace_value(n,n.name,value,true)


func raise_value(ex: Variant) -> void:
	if _failed:
		return
	if ex is Box:
		thrown = ex
		var msg: String = ex.d.get("Message","") if ex.d is Dictionary else ""
		throw_error(ex.t,msg,msg)
	else:
		lib.null_error()


func matches_pattern(p: Dictionary,v: Variant,env: Dictionary) -> bool:
	if not tick():
		return false
	match p.k:
		"not": return not matches_pattern(p.a,v,env)
		"and": return matches_pattern(p.a,v,env) and matches_pattern(p.b,v,env)
		"or": return matches_pattern(p.a,v,env) or matches_pattern(p.b,v,env)
		"relation": return v != null and lib.binary(p.s,v,evaluate(p.a,env),"bool")
		"type_test":
			if not lib.instance_of(v,p.ty):
				return false
			if p.has("bind"):
				env[p.bind] = [v]
			for component in p.fields:
				if not v is Box or not v.d is Dictionary or not matches_pattern(component,v.d.get(component.field),env):
					return false
			return true
	return lib.equal(v,evaluate(p,env),true)


func arm_index(n: Dictionary,test: Variant,env: Dictionary) -> int:
	var fallback := -1
	for i in n.arms.size():
		var key: Dictionary = n.arms[i].key
		if key.is_empty():
			fallback = i
		elif matches_pattern(key,test,env):
			if not n.arms[i].has("guard") or evaluate(n.arms[i].guard,env):
				return i
	return fallback


func run_loop(n: Dictionary,env: Dictionary) -> Dictionary:
	var data := []
	if n.k == "each":
		data = lib.items(evaluate(n.a,env))
	elif n.k == "for" and not n.init.is_empty():
		execute([n.init],env)
	var i := 0
	var flow := {}
	enter_loop()
	while not _failed and tick():
		if n.k == "each":
			if i >= data.size():
				break
			var value: Variant = lib.coerce(data[i],n.init.ty)
			bind_local(n.init,value,env)
		elif (n.k != "do" or i > 0) and not n.a.is_empty() and not evaluate(n.a,env):
			break
		var actions: int = _stats.actions
		flow = execute(n.body,env.duplicate())
		loop_pass(actions)
		if flow.get("label","") not in ["",n.get("label","")] or flow.get("kind") in ["break","return","yield"] or _failed:
			break
		flow = {}
		if n.k == "for":
			for inc in n.inc:
				evaluate(inc,env)
		i += 1
	leave_loop()
	if flow.get("kind") == "break" and flow.get("label","") in ["",n.get("label","")]:
		return {}
	return flow


func run_try(n: Dictionary,env: Dictionary) -> Dictionary:
	execute(n.resources,env)
	var flow := execute(n.body,env)
	for i in range(n.resources.size()-1,-1,-1):
		var res: Dictionary = n.resources[i]
		if env.get(res.name,[null])[0] != null:
			flow = cleanup([],env,flow,res)
	if _failed and _exception != "":
		for h in n.handlers:
			if not h.get("types",[h.ty]).any(func(t): return Library.exception_is(t,_exception,classes,java)):
				continue
			var pending := _error
			var kind := _exception
			var msg: String = _error.message.trim_prefix(_exception + ": ")
			var ex := thrown if thrown != null and thrown.t == kind else lib.box(kind,{"Message":msg})
			thrown = null
			env[h.name] = [ex]
			env["$caught"] = ex
			catch_error()
			if h.has("guard") and not evaluate(h.guard,env):
				if _failed and _exception == "":
					break
				_failed = true
				_error = pending
				_exception = kind
				thrown = ex
				continue
			flow = execute(h.body,env)
			break
	return cleanup(n.cleanup,env,flow) if not n.cleanup.is_empty() else flow


func cleanup(body: Array,env: Dictionary,flow: Dictionary,res := {}) -> Dictionary:
	if _failed and _exception == "":
		return flow
	var pending := _error
	var kind := _exception
	var saved := thrown
	thrown = null
	catch_error()
	var final_flow := {}
	if res.is_empty():
		final_flow = execute(body,env)
	else:
		invoke(res.close,[],env[res.name][0])
	if not final_flow.is_empty():
		return final_flow
	if not _failed and kind != "":
		_failed = true
		_exception = kind
		thrown = saved
		_error = pending
	return flow


func trace_value(n: Dictionary,name: String,value: Variant,decl: bool) -> void:
	if _trace.size() < _trace_limit and not _failed:
		_line = n.l
		trace_variable(name,n.ty,lib.text(value).left(200),decl)


func arguments(nodes: Array,env: Dictionary) -> Array:
	var result := []
	for a in nodes:
		result.append(evaluate(a,env))
		if _failed:
			break
	return result


func bound_args(n: Dictionary,env: Dictionary) -> Array:
	var args := arguments(n.args,env)
	if not n.has("binding") or _failed:
		return args
	var params: Array = funcs[n.fn].params
	var values := []
	for p in params:
		if p.has("optional"):
			values.append(evaluate(p.optional,env))
		else:
			values.append(lib.box(p.ty,[]) if p.get("variadic",false) else null)
	for i in args.size():
		var entry: Array = n.binding[i]
		if entry[2]:
			values[entry[0]].d.append(args[i])
		else:
			values[entry[0]] = args[i]
	return values


func evaluate(n: Dictionary,env: Dictionary) -> Variant:
	if _failed:
		return null
	_line = n.l
	if nesting > 165:
		abort("Příliš hluboké vnoření.","Nesting is too deep.")
		return null
	if not tick():
		return null
	nesting += 1
	var value: Variant = compute(n,env)
	nesting -= 1
	return value

func compute(n: Dictionary,env: Dictionary) -> Variant:
	match n.k:
		"literal":
			if n.ty in enum_values:
				return enum_values[n.ty][classes[n.ty].constants.find(n.v)]
			if n.ty == "float":
				return lib.coerce(n.v,n.ty)
			if n.ty == "decimal":
				return lib.box(n.ty,[n.v,n.s.get_slice(".",1).rstrip("mM").length()])
			return lib.box("char",n.v) if n.ty == "char" else n.v
		"tuple":
			return lib.box(n.ty,arguments(n.args,env))
		"matches":
			return matches_pattern(n.b,evaluate(n.a,env),env)
		"raise":
			raise_value(evaluate(n.a,env))
			return null
		"slice":
			var source: Variant = evaluate(n.a,env)
			if source == null:
				lib.null_error()
				return null
			var size: int = source.length() if source is String else source.d.size()
			var begin := offset_of(n.b,env,size,0)
			var end := offset_of(n.end,env,size,size)
			if begin < 0 or end < begin or end > size:
				lib.bounds(false)
				return null
			if not lib.reserve(end-begin):
				return null
			return source.substr(begin,end-begin) if source is String else lib.box(n.ty,source.d.slice(begin,end))
		"name","member","index":
			if n.has("v"):
				if n.ty in enum_values and n.v is String:
					return enum_values[n.ty][classes[n.ty].constants.find(n.v)]
				return n.v
			if n.has("indexer"):
				var f: Dictionary = classes[n.indexer].fields["this"]
				return evaluate(f.getter,{"this":[evaluate(n.a,env)],f.index_name:[evaluate(n.b,env)]})
			if n.get("static_type",false):
				return n.ty
			if n.k == "member" or n.get("implicit",false):
				var obj: Variant = receiver(n,env)
				if obj == null:
					if n.name == "Value" and n.get("a",{}).get("ty","").ends_with("?"):
						throw_error("InvalidOperationException","Chybí hodnota.","The nullable value is empty.","Ověř HasValue.","Check HasValue.")
						return null
					if n.s != "?." and n.name != "HasValue":
						lib.null_error()
					return false if n.name == "HasValue" else null
				if n.has("tuple_index"):
					return obj.d[n.tuple_index]
				if n.has("getter_owner"):
					return evaluate(classes[n.getter_owner].fields[n.name].getter,{"this":[obj]})
				if not n.has("field"):
					return lib.property(obj,n.name)
				return obj.d.get(n.field) if obj is Box and obj.d is Dictionary else null
			var loc := location(n,env,false)
			return loc[0][loc[1]] if not loc.is_empty() else null
		"out","ref":
			if n.get("decl",false):
				env[n.name] = [null]
			return env.get(n.name,[null])
		"assign","post","unary":
			if n.k == "unary" and n.s not in ["++","--"]:
				var v: Variant = lib.number(evaluate(n.a,env))
				if v == null:
					lib.null_error()
					return null
				if n.s == "!":
					return not v
				if v is int or v is float:
					if n.s == "~" and v is int:
						return lib.coerce(~v,n.ty)
					return lib.coerce(-v if n.s == "-" else v,n.ty)
				return null
			return assign(n,env)
		"binary":
			var a: Variant = evaluate(n.a,env)
			if _failed or (n.s == "&&" and not a) or (n.s == "||" and a):
				return a
			if n.s == "??":
				return a if a != null else evaluate(n.b,env)
			var b: Variant = evaluate(n.b,env)
			_line = n.l
			if n.has("fn") and n.fn >= 0:
				return invoke(n.fn,[a,b],null)
			return lib.binary(n.s,a,b,n.ty,n.constant)
		"ternary":
			return lib.coerce(evaluate(n.b if evaluate(n.a,env) else n.other,env),n.ty)
		"choose":
			var i := arm_index(n,evaluate(n.a,env),env)
			if i < 0:
				abort("Chybí větev switch.","Missing switch arm.")
				return null
			if n.arms[i].has("a"):
				return evaluate(n.arms[i].a,env)
			return execute(n.arms[i].body,env.duplicate()).get("value")
		"convert":
			var v: Variant = evaluate(n.a,env)
			if n.ty in enum_values and v is int:
				if v >= 0 and v < enum_values[n.ty].size():
					return enum_values[n.ty][v]
				return v
			if n.a.ty in enum_values and v is Box:
				return v.d["$ordinal"]
			if v != null and not (n.a.ty.trim_suffix("?") in Library.NUM and n.ty in Library.NUM) and not lib.instance_of(v,n.ty):
				throw_error("ClassCastException" if java else "InvalidCastException","Neplatné přetypování.","Invalid cast.")
				return null
			return lib.coerce(v,n.ty)
		"lambda","reference":
			return lib.box("$lambda",{"node":n,"env":env.duplicate()})
		"format":
			var s := ""
			for part in n.args:
				var v: Variant = evaluate(part,env)
				if _failed:
					return null
				s += lib.render(v,part.get("spec",""),part.get("width_format",0))
			return lib.string_value(s)
		"call":
			var obj: Variant = env.get("this",[null])[0] if n.get("implicit",false) else null
			if n.has("receiver"):
				obj = evaluate(n.receiver,env)
				if obj == null and n.get("op") != "nullableDefault":
					if not n.get("safe",false):
						lib.null_error()
					return null
			var args := bound_args(n,env)
			if _failed:
				return null
			_line = n.l
			if n.has("api"):
				if obj != null and not obj is Handle:
					abort("Neplatný herní objekt.","Invalid game object.")
					return null
				var result: Variant = api_call(n.api,obj,args)
				return lib.box(n.ty,result) if result is Array else lib.coerce(result,n.ty)
			if n.has("accessor"):
				return obj.d.get(n.accessor) if obj is Box and obj.d is Dictionary else null
			if n.has("fn"):
				return invoke(n.fn,args,obj,n.virtual_call)
			if n.has("invoke"):
				return invoke_lambda(obj,args)
			return lib.builtin(n,obj,args)
		"new","with":
			return construct(n,env)
	return null


func receiver(n: Dictionary,env: Dictionary) -> Variant:
	if n.has("storage"):
		return statics[n.storage]
	if n.get("implicit",false):
		var obj: Variant = env.get("this",[null])[0]
		return obj.outer if n.get("outer",false) and obj is Box else obj
	return evaluate(n.a,env)


func offset_of(n: Dictionary,env: Dictionary,size: int,fallback: int) -> int:
	if n.is_empty():
		return fallback
	var v: Variant = evaluate(n.a if n.k == "from_end" else n,env)
	if not v is int:
		return -1
	return size-v if n.k == "from_end" else v


func location(n: Dictionary,env: Dictionary,writing: bool) -> Array:
	if n.k == "name" and not n.get("implicit",false):
		if not env.has(n.name):
			abort("Chybí hodnota %s." % n.name,"Missing value %s." % n.name)
			return []
		return [env[n.name],0]
	var obj: Variant = receiver(n,env)
	if obj == null:
		lib.null_error()
		return []
	if n.k != "index":
		if obj is Box and obj.d is Dictionary and n.has("field"):
			return [obj.d,n.field]
		abort("Neplatný přístup k poli.","Invalid field access.")
		return []
	var key: Variant
	if n.b.k == "from_end":
		key = offset_of(n.b,env,obj.length() if obj is String else obj.d.size(),0)
	else:
		key = lib.unbox(evaluate(n.b,env))
	if n.has("column") and not _failed:
		if not obj is Box or key < 0 or key >= obj.d.size():
			lib.bounds()
			return []
		obj = obj.d[key]
		key = evaluate(n.column,env)
	_line = n.l
	if _failed:
		return []
	if obj is Box and obj.d is Dictionary:
		if not writing and not obj.d.has(key):
			throw_error("KeyNotFoundException","Klíč ve slovníku chybí.","Key not found.")
			return []
		return [obj.d,key]
	if key is int and key >= 0:
		if obj is String:
			var offset := lib.char_offset(obj,key)
			if offset >= 0 and offset < obj.length() and lib.char_offset(obj,key+1) >= 0:
				return [[lib.box("char",obj[offset])],0]
		if obj is Box and obj.d is Array and key < obj.d.size():
			return [obj.d,key]
	if java and obj is Box and obj.t.ends_with("[]"):
		var msg := "Index %s out of bounds for length %s" % [key,obj.d.size()]
		throw_error("ArrayIndexOutOfBoundsException",msg,msg)
	else:
		lib.bounds(not obj is Box or obj.t.ends_with("[]"))
	return []


func assign(n: Dictionary,env: Dictionary) -> Variant:
	if not tick():
		return null
	if n.a.k == "tuple":
		var tuple: Variant = evaluate(n.b,env)
		if tuple is Box:
			for i in n.a.args.size():
				var slot := location(n.a.args[i],env,true)
				if not slot.is_empty():
					slot[0][slot[1]] = tuple.d[i]
		return tuple
	if n.a.has("indexer") or n.a.has("setter_owner") or n.a.has("builder_length"):
		return assign_property(n,env)
	var loc := location(n.a,env,n.s == "=")
	if loc.is_empty() or _failed:
		return null
	var prev: Variant = loc[0][loc[1]] if n.s != "=" else null
	if n.s == "??=" and prev != null:
		return prev
	var value: Variant = evaluate(n.b,env) if n.k == "assign" else 1
	_line = n.l
	if n.s not in ["=","??="]:
		value = lib.binary(n.s[0],prev,value,n.get("calc",n.ty))
	value = lib.coerce(value,n.ty)
	if _failed:
		return null
	if loc[0] is Array and loc[1] >= loc[0].size():
		lib.bounds()
		return null
	loc[0][loc[1]] = value
	trace_value(n,n.a.get("name",n.a.s),value,false)
	return prev if n.k == "post" else value


func assign_property(n: Dictionary,env: Dictionary) -> Variant:
	var obj: Variant = receiver(n.a,env)
	if not obj is Box:
		lib.null_error()
		return null
	var local := {"this":[obj]}
	var f := {}
	if n.a.has("indexer"):
		f = classes[n.a.indexer].fields["this"]
		local[f.index_name] = [evaluate(n.a.b,env)]
	elif n.a.has("setter_owner"):
		f = classes[n.a.setter_owner].fields[n.a.name]
	var prev: Variant
	if n.s != "=":
		prev = evaluate(f.getter,local) if not f.is_empty() else obj.d.length()
	var v: Variant = evaluate(n.b,env) if n.k == "assign" else 1
	if n.s != "=":
		v = lib.binary(n.s[0],prev,v,n.ty)
	if not _failed:
		if n.a.has("builder_length"):
			lib.builder_length(obj,v)
		else:
			local.value = [v]
			evaluate(f.setter,local)
	return prev if n.k == "post" else v


func construct(n: Dictionary,env: Dictionary) -> Variant:
	var t: String = n.ty
	var key := Library.root(t)
	var obj: Box
	if n.k == "with":
		var old: Variant = evaluate(n.a,env)
		if not old is Box or not old.d is Dictionary:
			lib.null_error()
			return null
		obj = lib.box(t,old.d.duplicate())
	else:
		var args := bound_args(n,env)
		if _failed:
			return null
		if key in Library.LIST + ["[]","Matrix"]:
			var data := []
			if not n.size_expr.is_empty():
				var size_value: Variant = evaluate(n.size_expr,env)
				if not size_value is int or size_value < 0:
					throw_error("NegativeArraySizeException" if java else "OverflowException","Neplatná délka pole.","Invalid array length.")
					return null
				if not lib.reserve(size_value):
					return null
				var width: Variant = evaluate(n.width,env) if n.has("width") and not n.width.is_empty() else null
				if width != null and (not width is int or width < 0 or width > 16384 or not lib.reserve(size_value*width)):
					abort("Neplatná velikost pole.","Invalid array size.")
					return null
				for i in size_value:
					if width != null:
						var element := Library.first(t) if key == "Matrix" else Library.first(Library.first(t))
						var row := []
						for j in width:
							row.append(lib.default_value(element))
						data.append(lib.box(element+"[]",row))
					else:
						data.append(lib.default_value(Library.first(t)))
					if _failed:
						return null
			obj = lib.box(t,data)
			if not args.is_empty():
				if args[0] is Box and Library.root(args[0].t) == "Comparator":
					obj.comparator = args[0]
				elif not args[0] is int:
					obj.d = lib.items(args[0]).duplicate()
					if key == "TreeSet":
						obj.d.sort_custom(lib.less)
			if key == "Matrix":
				obj.width = width_for_matrix(data,n)
		elif key == "Vec2":
			if not lib.numeric(args[0]) or not lib.numeric(args[1]):
				return null
			return Vector2(lib.number(args[0]),lib.number(args[1]))
		elif key == "Scanner":
			return lib.scanner()
		elif key == "string" and not java:
			if args.size() == 1:
				return lib.concat(args[0])
			return lib.text(args[0]).repeat(args[1]) if lib.reserve(args[1]) else null
		elif key in ["StringBuilder","string"]:
			var s := lib.text(args[0]) if not args.is_empty() else ""
			return lib.box(t,s)
		else:
			obj = lib.box(t,{})
			if key in Library.GAME:
				var fields: Dictionary = Library.GAME[key]
				for i in fields.size():
					var field: String = fields.keys()[i]
					obj.d[field] = lib.coerce(args[i],fields[field]) if i < args.size() else lib.default_value(fields[field])
			elif key in Library.EXCEPTIONS:
				if key == "ArgumentNullException" and not args.is_empty():
					obj.d.ParamName = args[0]
				obj.d.Message = lib.text(args[0]) if not args.is_empty() else ""
			elif key in classes:
				var cl: Dictionary = classes[key]
				if env.get("this",[null])[0] is Box and cl.outer != "":
					obj.outer = env["this"][0]
				for i in range(cl.lineage.size()-1,-1,-1):
					if cl.lineage[i] in classes:
						init_fields(obj,classes[cl.lineage[i]],false)
				if not cl.primary.is_empty() and not n.has("fn"):
					for i in args.size():
						obj.d[cl.primary[i].name] = args[i]
				elif n.has("fn"):
					invoke(n.fn,args,obj)
				if not obj.d.has("Message") and cl.lineage.any(func(base): return base in Library.EXCEPTIONS):
					obj.d.Message = ""
	for item in n.items:
		if _failed:
			break
		if obj.d is Array:
			if item.k == "spread":
				var extra := lib.items(evaluate(item.a,env))
				if lib.reserve(extra.size()):
					obj.d.append_array(extra)
				continue
			var value: Variant = evaluate(item,env)
			if key != "Matrix":
				value = lib.coerce(value,Library.first(t))
			if key != "HashSet" or lib.index_of(obj.d,value) < 0:
				obj.d.append(value)
		elif key in Library.MAP:
			var k: Variant = lib.unbox(evaluate(item.items[0],env))
			obj.d[k] = evaluate(item.items[1],env)
		elif obj.d is Dictionary:
			obj.d[item.a.get("field",item.a.name)] = evaluate(item.b,env)
	return obj

func width_for_matrix(data: Array,n: Dictionary) -> int:
	if not data.is_empty():
		return data[0].d.size()
	if not n.items.is_empty():
		return n.items[0].items.size()
	return n.get("width",{}).get("v",0)

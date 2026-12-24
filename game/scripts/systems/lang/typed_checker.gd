extends "res://scripts/systems/lang/typed_scope.gd"

func check(runtime: RefCounted, top: Array) -> void:
	rt = runtime
	java = rt.dialect == "java"
	sig.java = java
	classes = rt.classes
	funcs = rt.funcs
	enums = {"Element":rt.ELEMENTS,"Event":Equipment.RingEvent.keys()}
	if not java:
		for key in enums:
			enums[key] = enums[key].map(func(s): return s.to_pascal_case())
	for cl in classes.values():
		if cl.k == "enum":
			enums[cl.name] = cl.constants
		cl.lineage = [cl.name]
		cl.methods = {}
		for base in cl.bases:
			var pending := [base]
			while not pending.is_empty():
				var parent: String = pending.pop_front()
				if parent.ends_with("<>") and cl.name.begins_with("$anonymous"):
					for method in funcs:
						if method.owner == cl.name and method.name == "next":
							parent = root(parent) + "<" + norm(method.ty) + ">"
				if parent == cl.name or cl.lineage.size() > 32:
					error(cl,"Zkontroluj dědičnost.","Check the inheritance chain.")
					return
				if not parent in cl.lineage:
					cl.lineage.append(parent)
					pending.append_array(classes.get(parent,{}).get("bases",[]))
		for f in cl.fields.values():
			f.ty = norm(f.ty)
	var signatures := {}
	for fn in funcs:
		fn.ty = norm(fn.ty)
		if fn.owner != "":
			classes[fn.owner].methods[fn.name] = funcs.find(fn)
		for p in fn.params:
			p.ty = norm(p.ty)
		var signature := "%s.%s(%s)" % [fn.owner,fn.name,",".join(fn.params.map(func(p): return p.mode + p.ty))]
		if signature in signatures:
			error(fn,"Funkce se stejnými parametry už existuje.","A function with the same parameters already exists.")
			return
		signatures[signature] = true
	for cl in classes.values():
		owner = cl.name
		for f in cl.fields.values():
			validate(f,f.ty)
			var field_env := {}
			if f.has("index_name"):
				field_env[f.index_name] = {"ty":norm(f.index_ty),"ready":true,"fixed":false}
			for a in [f.a,f.get("getter",{})]:
				if not a.is_empty():
					require(a,f.ty,infer(a,field_env,f.ty))
			if f.has("setter"):
				field_env.value = {"ty":f.ty,"ready":true,"fixed":false}
				infer(f.setter,field_env)
		if cl.k == "enum":
			for entry in cl.entries:
				if not entry.args.is_empty():
					resolve(entry,cl.name,cl.name,{})
	owner = ""
	expected_return = "void"
	var globals := {}
	statements(top,globals)
	for value in globals.values():
		value.global = true
	for fn in funcs:
		if bad:
			break
		owner = fn.owner
		generic = fn.generic
		current_fn = fn
		bound = fn.constraint
		in_ctor = fn.ctor
		allowed = fn.throws.duplicate()
		expected_return = fn.ty
		if fn.ty != "void":
			validate(fn,fn.ty)
		var env := globals.duplicate(true) if owner == "" and not java else {}
		for p in fn.params:
			validate(p,p.ty)
			env.erase(p.name)
			declare(p,env,p.mode != "out")
			if p.has("optional"):
				require(p,p.ty,infer(p.optional,{},p.ty))
			if p.get("variadic",false) and (p != fn.params.back() or not p.ty.ends_with("[]")):
				error(p,"Proměnný počet argumentů patří na konec.","Variadic array must come last.")
		if "abstract" in fn.mods:
			if not owner in classes or (classes[owner].k != "interface" and not "abstract" in classes[owner].mods):
				error(fn,"Chybí tělo funkce.","Missing method body.")
			continue
		if fn.ctor and not classes[owner].bases.is_empty():
			var base: String = classes[owner].bases[0]
			if base in classes and classes[base].k != "interface":
				fn.parent_call = {"s":base,"l":fn.l,"c":fn.c,"args":fn.base_args}
				fn.parent_call.base_call = true
				constructor(fn.parent_call,base,env)
			elif base in EXCEPTIONS:
				fn.exception_base = true
				check_args({"s":base,"l":fn.l,"c":fn.c,"args":fn.base_args},[] if fn.base_args.is_empty() else ["string"],env)
			else:
				for a in fn.base_args:
					infer(a,env)
		if not statements(fn.body,env) and fn.ty != "void" and not fn.get("iterator",false):
			error(fn,"Funkce %s nevrací hodnotu na všech cestách." % fn.name,
				"Not all paths in %s return a value." % fn.name,"Doplň return i pro ostatní případy.","Add a return for the other cases.")


func expression(n: Dictionary,env: Dictionary,want: String) -> String:
	match n.k:
		"literal":
			n.constant = true
			return n.ty
		"name":
			if n.name in env:
				var local: Dictionary = env[n.name]
				if not local.ready and not n.get("write",false):
					return error(n,"Proměnná %s nemá hodnotu." % n.name,"Variable %s has no value." % n.name,"Nejdřív do ní něco přiřaď.","Assign a value first.")
				n.fixed = local.fixed
				n.constant = local.get("constant",false)
				if java and local.get("level",lambda_level) < lambda_level:
					captured[local.slot] = true
					if local.slot in modified:
						return capture_error(n)
				return local.ty
			if n.name == ("super" if java else "base") and owner != "" and not classes[owner].bases.is_empty():
				n.base_call = true
				n.name = "this"
				return classes[owner].bases[0]
			if n.name == "this" and owner != "":
				return owner
			if n.name in classes or n.name in enums or n.name in (["Stream","IntStream","Comparator","Collectors","Character","Map","Objects","IO","System","Math","Integer","String","Double","Arrays","Collections","List","Optional","Long"] if java else ["Enum","Enumerable","StringComparison","Convert","char","Console","Math","Array","int","double","long","string","String"]):
				n.static_type = true
				return n.name
			if owner != "" and not field(owner,n.name).is_empty():
				n.implicit = true
				return property_type(n,owner)
			var outer: String = classes.get(owner,{}).get("outer","")
			if outer != "" and not field(outer,n.name).is_empty():
				n.implicit = true
				n.outer = true
				return property_type(n,outer)
			return unknown(n,n.name,env.keys()+classes.keys())
		"member":
			var obj := infer(n.a,env)
			var ty := property_type(n,obj.trim_suffix("?") if n.s == "?." or obj == "string?" else obj)
			return ty + "?" if n.s == "?." and ty in NUM + ["bool"] else ty
		"matches":
			check_pattern(n.b,infer(n.a,env),env)
			return "bool"
		"raise":
			check_exception(n,infer(n.a,env))
			return "$throw"
		"from_end":
			require(n,"int",infer(n.a,env))
			return "int"
		"tuple":
			var parts := []
			for item in n.args:
				parts.append(infer(item,env))
			return "Tuple<" + ",".join(parts) + ">"
		"slice":
			var source := infer(n.a,env)
			if source != "string" and root(source) != "[]":
				return mismatch(n,"..")
			for end in [n.b,n.end]:
				if not end.is_empty():
					require(end,"int",infer(end,env))
			return source
		"index":
			var obj := infer(n.a,env)
			var parts := params(obj)
			if n.has("column"):
				require(n,"int",infer(n.column,env))
				require(n,"int",infer(n.b,env))
				return first(obj) if root(obj) == "Matrix" else mismatch(n,"[,]")
			var indexer := field(obj,"this")
			if not indexer.is_empty():
				require(n,norm(indexer.index_ty),infer(n.b,env))
				n.indexer = indexer.owner
				n.fixed = not indexer.has("setter")
				return indexer.ty
			if not java and root(obj) == "Dictionary" and parts.size() == 2:
				require(n,parts[0],infer(n.b,env))
				return parts[1]
			require(n,"int",infer(n.b,env))
			if obj == "string" and not java:
				n.fixed = true
				return "char"
			if root(obj) == "[]" or (not java and root(obj) == "List"):
				return first(obj)
			return error(n,"Tady nelze použít index.","Cannot index this type.")
		"call":
			return call_type(n,env,want)
		"new":
			var t := norm(n.ty)
			if t == "":
				t = want
			if t.ends_with("<>"):
				if "<" in want:
					t = root(t) + want.substr(want.find("<"))
				elif root(t) == "EnumMap" and n.args.size() == 1:
					t = root(t)+"<"+first(infer(n.args[0],env)) + ",int>"
				elif not n.args.is_empty():
					var param := infer(n.args[0],env)
					if root(t) in LIST and root(param) in LIST:
						param = first(param)
					t = root(t) + "<" + param + ">"
			if t.ends_with("<>") and root(t) in LIST:
				t = root(t)+"<object>"
			if t == "var[]" and not n.items.is_empty():
				t = infer(n.items[0],env) + "[]"
			validate(n,t)
			if not n.size_expr.is_empty():
				require(n,"int",infer(n.size_expr,env))
			if n.has("width") and not n.width.is_empty():
				require(n,"int",infer(n.width,env))
			constructor(n,t,env)
			initializers(n,t,env)
			return t
		"with":
			var t := infer(n.a,env)
			if classes.get(t,{}).get("k") != "record":
				return error(n,"with potřebuje record.","Use with on a record.")
			initializers(n,t,env)
			return t
		"format":
			for arg in n.args:
				var t := infer(arg,env)
				if arg.has("spec") and t not in NUM:
					return error(arg,"Formát F potřebuje číslo.","Format F needs a number.")
			return "string"
		"convert":
			var t := infer(n.a,env)
			n.ty = norm(n.ty)
			validate(n,n.ty)
			if compatible(t,n.ty) or compatible(n.ty,t) or (not java and ((t in enums and n.ty == "int") or (t == "int" and n.ty in enums))):
				return n.ty
			if t.trim_suffix("?") not in NUM or n.ty not in NUM:
				return error(n,"Neplatné přetypování.","Invalid cast.")
			return n.ty
		"post","unary":
			var t := infer(n.a,env)
			if n.s == "!":
				require(n,"bool",t)
				return "bool"
			if t not in NUM or (t == "double" and n.s == "~"):
				return error(n,"Tento operátor potřebuje číslo.","This operator requires a number.")
			if n.s in ["++","--"]:
				writable(n.a,env)
				return t
			if n.s == "-" and n.a.get("v") == 2147483648 and not n.a.s.to_lower().ends_with("l"):
				return "int"
			return "int" if t == "char" else t
		"assign","binary":
			n.a.write = n.s == "="
			var x := infer(n.a,env)
			var y := infer(n.b,env,x)
			if n.k == "assign":
				writable(n.a,env)
				if n.s in ["=","??="]:
					require(n,x,y)
				else:
					n.calc = binary(n,n.s[0],x,y)
					if not java and n.calc != x and x not in ["char","byte","short","uint"]:
						require(n,x,n.calc)
				return x
			n.constant = n.a.get("constant",false) and n.b.get("constant",false)
			return binary(n,n.s,x,y)
		"ternary":
			condition(n.a,env)
			var x := infer(n.b,env,want)
			var y := infer(n.other,env,want)
			if x in NUM and y in NUM and x != y:
				return promote(x,y)
			if compatible(y,x):
				return y
			require(n,x,y)
			return x
		"choose":
			return arms(n,env,true,want)
		"lambda","reference":
			return lambda_type(n,env,want)
		"ref","out":
			if n.ty != "":
				n.ty = want if n.ty == "var" else norm(n.ty)
				declare(n,env)
				n.decl = true
			if not n.name in env or env[n.name].fixed or (n.k == "ref" and not env[n.name].ready):
				return error(n,"Očekávám proměnnou pro zápis.","Expected a writable variable.")
			env[n.name].ready = true
			return env[n.name].ty
	return error(n,"Neplatný výraz.","Invalid expression.")


func initializers(n: Dictionary,t: String,env: Dictionary) -> void:
	for item in n.items:
		if bad:
			return
		if item.k == "spread":
			require(item,first(t),first(infer(item.a,env)))
		elif root(t) == "Matrix":
			require(item,first(t)+"[]",infer(item,env,first(t)+"[]"))
		elif root(t) in ["[]"] + LIST:
			require(item,first(t),infer(item,env,first(t)))
		elif root(t) == "Dictionary":
			if item.k == "assign" and item.a.k == "key":
				item.items = [item.a.a,item.b]
			if item.get("items",[]).size() != 2 or params(t).size() != 2:
				error(item,"Zadej klíč a hodnotu.","Provide a key and a value.")
				return
			for i in 2:
				require(item,params(t)[i],infer(item.items[i],env))
		elif not java and item.k == "assign" and item.a.k == "name":
			var ty := property_type(item.a,t)
			if item.a.fixed and n.k != "with":
				error(item,"Vlastnost nelze nastavit.","Property is read-only.")
			require(item,ty,infer(item.b,env,ty))
		else:
			error(item,"Neplatná počáteční hodnota.","Invalid initializer.")


func constructor(n: Dictionary,t: String,env: Dictionary) -> void:
	if bad:
		return
	var key := root(t)
	var types := []
	if key in classes:
		var cl: Dictionary = classes[key]
		if not n.get("base_call",false) and (cl.k in ["interface","enum"] or "abstract" in cl.mods):
			error(n,"Tento typ nelze vytvořit.","Cannot instantiate this type.")
			return
		if not cl.primary.is_empty() and not funcs.any(func(f): return f.owner == key and f.ctor):
			for f in cl.primary:
				types.append(f.ty)
		elif funcs.any(func(f): return f.owner == key and f.ctor):
			resolve(n,t,key,env)
			return
	elif key in GAME:
		if not n.args.is_empty():
			types = GAME[key].values()
			if key == "Spell" and n.args.size() == 4:
				types = types.slice(0,4)
	elif key == "Vec2":
		types = ["double","double"]
	elif key == "Scanner":
		types = ["InputStream"]
	elif key == "EnumMap":
		types = ["Class<"+first(t)+">"]
	elif key == "string" and not java:
		types = ["char[]"] if n.args.size() == 1 else ["char","int"]
	elif key in EXCEPTIONS or key in ["StringBuilder","string"]:
		if not n.args.is_empty():
			types = ["string"]
	elif key in LIST and not n.args.is_empty():
		types = ["*"]
	elif key not in MAP + LIST + ["[]","Matrix"]:
		error(n,"Nepodporovaný konstruktor.","Unsupported constructor.")
	check_args(n,types,env)

func resolve(n: Dictionary,obj: String,name: String,env: Dictionary) -> String:
	var actual := []
	for a in n.args:
		actual.append("" if a.k in ["lambda","reference","out","ref"] else infer(a,env))
	var best := -1
	var score := -1
	var best_types := []
	var binding := []
	var result := ""
	for idx in candidates(obj,name):
		var f: Dictionary = funcs[idx]
		var plan := bind_arguments(n,f,actual)
		if plan.is_empty():
			continue
		var param: String = f.generic if f.generic != "" else classes.get(root(obj),{}).get("generic","")
		var arg: String = norm(n.get("a",{}).get("generic","")) if f.generic != "" else first(obj)
		var rank := 0
		var types := []
		for i in actual.size():
			var offset: int = plan[0][i][0]
			var p: Dictionary = f.params[offset]
			var raw: String = plan[0][i][1]
			if arg == "" and param != "":
				if raw == param:
					arg = actual[i]
				elif first(raw) == param:
					arg = first(actual[i])
			var t := substitute(raw,param,arg)
			types.append(t)
			if p.mode != (n.args[i].k if n.args[i].k in ["ref","out"] else "") or (actual[i] != "" and not compatible(t,actual[i])):
				rank = -1
				break
			if actual[i] == t:
				rank += 1
		if f.constraint != "" and arg != "":
			var limit := substitute(f.constraint,param,arg)
			var comparable: bool = root(limit) in ["Comparable","IComparable"] and arg in NUM + ["string","bool"]
			if not comparable and not compatible(limit,arg):
				continue
		if rank > score:
			binding = plan[0]
			score = rank
			best = idx
			best_types = types
			result = substitute(f.ty,param,arg)
	if best < 0:
		return mismatch(n,name)
	n.fn = best
	var chosen: Dictionary = funcs[best]
	for exception in chosen.throws:
		check_exception(n,exception)
	if chosen.params.size() != n.args.size() or chosen.params.any(func(p): return p.has("optional") or p.get("variadic",false)) or n.args.any(func(a): return a.has("named")):
		n.binding = binding
	n.virtual_call = java or classes.get(funcs[best].owner,{}).get("k") == "interface" or funcs[best].mods.any(func(m): return m in ["virtual","override","abstract"])
	if n.get("receiver",{}).get("base_call",false) or "static" in chosen.mods:
		n.virtual_call = false
	for i in actual.size():
		if actual[i] == "":
			require(n.args[i],best_types[i],infer(n.args[i],env,best_types[i]))
	return result


func lambda_type(n: Dictionary,env: Dictionary,want: String) -> String:
	var types := callable_signature(want)
	if types.is_empty():
		return error(n,"Nelze určit typ lambdy.","Cannot infer the lambda type.")
	var result: String = types.pop_back()
	if n.k == "reference":
		var base: String = n.a.get("name","")
		var refs := {
			"Integer.sum":["int","int","int"],"Integer.compare":["int","int","int"],"Integer.intValue":["int","int"],
			"Integer.parseInt":["string","int"],"String.length":["string","int"],"String.toUpperCase":["string","string"],
			"String.toLowerCase":["string","string"],"IO.println":["*","void"],"IO.print":["*","void"]
		}
		var spec: Array = refs.get(base+"."+n.name,[])
		if base == "List" and n.name == "stream" and types.size() == 1 and root(types[0]) in LIST:
			spec = [types[0],"Stream<"+first(types[0])+">"]
		if base in classes:
			for idx in candidates(base,n.name):
				var fn: Dictionary = funcs[idx]
				spec = ([] if "static" in fn.mods else [base]) + fn.params.map(func(p): return p.ty) + [fn.ty]
				if spec.size() == types.size()+1:
					n.fn = idx
					break
		if spec.size() != types.size()+1:
			return mismatch(n,n.name)
		n.result = spec.back()
		for i in types.size():
			require(n,spec[i],types[i])
		require(n,result,n.result)
		return want
	if n.names.size() != types.size():
		return mismatch(n,"lambda")
	var local := env.duplicate(true)
	lambda_level += 1
	for i in types.size():
		next_slot += 1
		local[n.names[i]] = {"ty":types[i],"fixed":false,"ready":true,"level":lambda_level,"slot":next_slot}
	n.result = result
	if n.has("a"):
		n.result = infer(n.a,local,result)
		if result != "void":
			require(n,result,n.result)
	else:
		var old := expected_return
		expected_return = result
		if not statements(n.body,local) and result != "void":
			error(n,"V lambdě chybí return.","Missing return in lambda.")
		expected_return = old
	lambda_level -= 1
	return want


func call_type(n: Dictionary,env: Dictionary,want: String) -> String:
	var target: Dictionary = n.a
	var obj := ""
	n.method = target.get("name","")
	var name: String = n.method
	if target.k == "name" and name == "nameof" and not java and n.args.size() == 1:
		infer(n.args[0],env)
		n.k = "literal"
		n.v = n.args[0].get("name","")
		return "string"
	if target.k == "member":
		obj = infer(target.a,env)
		n.receiver = target.a
		n.safe = target.s == "?."
		if n.safe or obj == "string?":
			obj = obj.trim_suffix("?")
		if java and classes.get(root(obj),{}).get("k") == "record" and name in classes[root(obj)].fields:
			check_args(n,[],env)
			n.accessor = name
			return classes[root(obj)].fields[name].ty
	elif target.k == "name" and not name in env:
		if owner != "" and (not candidates(owner,name).is_empty() or (owner in enums and name in ["ordinal","name","values"])):
			obj = owner
			n.implicit = true
	elif not java:
		obj = infer(target,env)
		n.receiver = target
		n.method = "Invoke"
		name = "Invoke"
	else:
		return mismatch(n,name)
	if bad:
		return ""
	if obj in enums and obj in classes and java and name in ["values","name","ordinal","valueOf"]:
		check_args(n,["string"] if name == "valueOf" else [],env)
		n.op = name
		n.obj = obj
		return {"values":obj+"[]","name":"string","ordinal":"int","valueOf":obj}[name]
	if obj == "Enum" and name == "GetValues" and target.get("generic") in enums:
		check_args(n,[],env)
		n.op = "values"
		n.obj = target.generic
		return n.obj+"[]"
	if not candidates(obj,name).is_empty():
		var resolved := resolve(n,obj,name,env)
		if not bad and n.get("safe",false) and resolved in NUM + ["bool"]:
			return resolved + "?"
		return resolved
	var call_sig := callable_signature(obj)
	if not call_sig.is_empty() and name == {"Func":"Invoke","Action":"Invoke","Runnable":"run","Function":"apply","BiFunction":"apply","Supplier":"get","Consumer":"accept","Predicate":"Invoke" if not java else "test","UnaryOperator":"apply","IntBinaryOperator":"applyAsInt"}.get(root(obj),""):
		var result: String = call_sig.pop_back()
		check_args(n,call_sig,env)
		n.invoke = true
		return result
	var short_name := name if java else lower(name)
	var api := (obj + "." if obj != "" else "") + short_name
	if api in rt.API and (java or name == upper(short_name)):
		n.api = api
		var spec: String = rt.API[api]
		var kinds := []
		for ch in spec:
			if ch == "?":
				if n.args.size() == kinds.size():
					break
			else:
				kinds.append({"e":"Element","v":"Vec2","n":"double"}[ch])
		check_args(n,kinds,env)
		if not rt.api_available(api):
			return error(n,"Volání %s ještě nemáš odemčené." % name,"You have not unlocked %s yet." % name)
		return {"nearestEnemy":"Enemy","enemies":"List<Enemy>","time":"double","distance":"double","pos":"Vec2","facing":"Vec2",
			"weakness":"Element","isBoss":"bool","hp":"int","mana":"int","maxHp":"int","maxMana":"int","level":"int","rand":"int"}.get(short_name,"void")
	if java and name == "getMessage" and compatible("Exception",obj):
		check_args(n,[],env)
		n.op = "message"
		n.obj = obj
		return "string"
	if obj == generic and root(bound) in ["Comparable","IComparable"] and name == ("compareTo" if java else "CompareTo"):
		check_args(n,[generic],env)
		n.op = "compareTo"
		n.obj = obj
		return "int"
	if obj in ["Arrays","Array","System","Collections"] or (obj == "Stream" and name == "iterate") or (not java and name == "Zip"):
		var special := collection_call(n,obj,name,env)
		if special != "":
			return special
	if obj == "Collectors":
		n.item = first(want)
	var decl := sig.lookup(obj,name,n.args,want)
	if decl.is_empty():
		return unknown(target,name,funcs.map(func(f): return f.name))
	n.op = decl[0]
	n.obj = obj
	var result: String = decl[1]
	var types: Array = decl.slice(2)
	check_args(n,types,env)
	if bad:
		return ""
	if n.op in ["sort","arrayStream"] and types.size() == 1 and obj in ["Array","Arrays","Collections"]:
		var collection := root(n.args[0].ty)
		if collection not in (["List","ArrayList"] if obj == "Collections" else ["[]"]):
			return mismatch(n,name)
	if n.op == "of" and obj == "List" and not n.args.is_empty():
		for arg in n.args:
			require(arg,n.args[0].ty,arg.ty)
	if result == "infer":
		result = sig.inferred(n)
		if obj == "Optional" and root(want) == "Optional" and result == "Optional<null>":
			result = want
		if obj == "List" and want.begins_with("List<") and n.args.is_empty():
			result = want
		if result == "":
			return mismatch(n,name)
	if n.get("safe",false) and result in NUM + ["bool"]:
		result += "?"
	return result

# U těchto přetížení závisí typ dalších parametrů na prvním argumentu.
func collection_call(n: Dictionary,obj: String,name: String,env: Dictionary) -> String:
	var m := name if java else lower(name)
	var args: Array = n.args
	if args.is_empty() or m not in ["fill","indexOf","copy","resize","copyOf","copyOfRange","arraycopy","equals","reverse","max","min","sort","iterate","zip"]:
		return ""
	if (obj == "Array" and java) or (not java and name != upper(name)):
		return ""
	n.obj = obj
	n.op = m
	var a: String
	if m == "resize":
		if args[0].k != "ref" or not env.has(args[0].name):
			return mismatch(n,name)
		a = env[args[0].name].ty
	else:
		a = infer(args[0],env)
	if bad:
		return ""
	var t := first(a)
	if m == "iterate":
		check_args(n,[a,"Func<%s,%s>" % [a,a]],env)
		return "Stream<%s>" % a
	if m == "zip" and root(obj) in LIST+["[]"] and root(a) in LIST+["[]"]:
		check_args(n,[a,"Func<%s,%s,*>" % [first(obj),t]],env)
		return "IEnumerable<"+args[1].result+">" if not bad else ""
	if root(a) not in (["List","ArrayList","LinkedList"] if obj == "Collections" else ["[]"]):
		return mismatch(n,name)
	var signature := []
	var result := "void"
	match m:
		"fill": signature = [a,t]
		"indexOf":
			signature = [a,t]
			result = "int"
		"resize": signature = ["ref "+a,"int"]
		"copy": signature = [a,a,"int"] if args.size() == 3 else [a,"int",a,"int","int"]
		"arraycopy": signature = [a,"int",a,"int","int"]
		"copyOf","copyOfRange":
			signature = [a,"int"] if m == "copyOf" else [a,"int","int"]
			result = a
		"equals":
			signature = [a,a]
			result = "bool"
		"reverse": signature = [a]
		"max","min":
			signature = [a]
			result = t
		"sort":
			signature = [a] if args.size() == 1 else [a,"Comparator<%s>" % t if java else "Func<%s,%s,int>" % [t,t]]
		_: return mismatch(n,name)
	n.op = "array_"+m
	check_args(n,signature,env)
	return result

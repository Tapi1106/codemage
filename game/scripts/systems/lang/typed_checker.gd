extends "res://scripts/systems/lang/typed_types.gd"
## Při překladu vybereme přetížení a doplníme typ i způsob přístupu ke každému uzlu.
const Signatures = preload("res://scripts/systems/lang/typed_signatures.gd")
var rt: RefCounted
var java: bool
var classes: Dictionary
var funcs: Array
var owner := ""
var expected_return := ""
var generic := ""
var loops := 0
var switches := 0
var depth := 0
var bad := false
var sig := Signatures.new()
var enums := {}
var lambda_level := 0
var next_slot := 0
var modified := {}
var captured := {}


func error(n: Dictionary, cs: String, en: String, hc := "Zkontroluj typ a název.", he := "Check the type and name.") -> String:
	if not bad:
		rt.report(n.l,n.c,n.s.length(),"type",cs,en,hc,he)
	bad = true
	return ""


func unknown(n: Dictionary, name: String, options: Array) -> String:
	var best := ""
	var score := 0.3
	for key: String in options:
		var ratio := name.to_lower().similarity(key.to_lower())
		if ratio > score:
			score = ratio
			best = key
	if best != "":
		return error(n,"Neznámé jméno „%s“." % name,"Unknown name '%s'." % name,"Myslíš %s?" % best,"Did you mean %s?" % best)
	return error(n,"Neznámé jméno „%s“." % name,"Unknown name '%s'." % name,"Nejdřív ho deklaruj.","Declare it first.")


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
		for base in cl.bases:
			var pending := [base]
			while not pending.is_empty():
				var parent: String = pending.pop_front()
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
		for p in fn.params:
			p.ty = norm(p.ty)
		var signature := "%s.%s(%s)" % [fn.owner,fn.name,",".join(fn.params.map(func(p): return p.mode + p.ty))]
		if signature in signatures:
			error(fn,"Funkce se stejn?mi parametry u? existuje.","A function with the same parameters already exists.")
			return
		signatures[signature] = true
	for cl in classes.values():
		owner = cl.name
		for f in cl.fields.values():
			validate(f,f.ty)
			for a in [f.a,f.get("getter",{})]:
				if not a.is_empty():
					require(a,f.ty,infer(a,{},f.ty))
	owner = ""
	expected_return = "void"
	var globals := {}
	statements(top,globals)
	for fn in funcs:
		if bad:
			break
		owner = fn.owner
		generic = fn.generic
		expected_return = fn.ty
		if fn.ty != "void":
			validate(fn,fn.ty)
		var env := globals.duplicate(true) if owner == "" and not java else {}
		for p in fn.params:
			validate(p,p.ty)
			declare(p,env,p.mode != "out")
		if "abstract" in fn.mods:
			if not owner in classes or (classes[owner].k != "interface" and not "abstract" in classes[owner].mods):
				error(fn,"Chybí tělo funkce.","Missing method body.")
			continue
		if fn.ctor and not classes[owner].bases.is_empty():
			var base: String = classes[owner].bases[0]
			if base in classes:
				fn.parent_call = {"s":base,"l":fn.l,"c":fn.c,"args":fn.base_args}
				fn.parent_call.base_call = true
				constructor(fn.parent_call,base,env)
			elif base in EXCEPTIONS:
				fn.exception_base = true
				check_args({"s":base,"l":fn.l,"c":fn.c,"args":fn.base_args},[] if fn.base_args.is_empty() else ["string"],env)
			else:
				for a in fn.base_args:
					infer(a,env)
		if not statements(fn.body,env) and fn.ty != "void":
			error(fn,"Funkce %s nevrací hodnotu na všech cestách." % fn.name,
				"Not all paths in %s return a value." % fn.name,"Doplň return i pro ostatní případy.","Add a return for the other cases.")


func validate(n: Dictionary,t: String) -> void:
	if bad:
		return
	var key := root(t.trim_suffix("?"))
	if key in ["int","long","bool","string","char","double","object","Vec2","Mage","World","Enemy","Familiar","Target","StringBuilder","IDisposable","AutoCloseable","Action"] or key in GAME or key in enums or key in EXCEPTIONS:
		return
	if key in [generic,classes.get(owner,{}).get("generic","")] and key != "":
		return
	var p := params(t)
	if key in classes or key in MAP or key in LIST or key in FUNCTIONS or key in ["Optional","Entry","KeyValuePair","[]"]:
		var arity: int = 2 if key in MAP or key in ["Entry","KeyValuePair","Function"] else 1
		if key in classes:
			arity = int(classes[key].generic != "")
		if key in ["BiFunction","Runnable","Func","Action"]:
			arity = {"BiFunction":3,"Runnable":0}.get(key,p.size())
		if p.size() == arity:
			for arg in p:
				validate(n,arg)
			return
	error(n,"Neznámý nebo neúplný typ %s." % t,"Unknown or incomplete type %s." % t)


func compatible(t: String, actual: String) -> bool:
	if t.ends_with(",*>") and root(actual) in FUNCTIONS:
		return params(t).slice(0,-1) == params(actual).slice(0,-1)
	if t == actual or t == "*" or (t == "object" and actual != "void"):
		return true
	if actual == "null":
		return not t in NUM + ["bool","void"]
	if t.ends_with("?"):
		return compatible(t.left(-1),actual)
	if t in NUM and actual in NUM:
		return NUM.find(actual) <= NUM.find(t)
	var key := root(actual)
	if t in classes.get(key,{}).get("lineage",[]):
		return true
	if t == "Exception" and (actual in EXCEPTIONS or classes.get(key,{}).get("lineage",[]).any(func(base): return base in EXCEPTIONS)):
		return true
	return root(t) in {"HashMap":["Map"],"HashSet":["Set"],"ArrayList":["List","Collection"],"ArrayDeque":["Deque","Queue"]}.get(key,[]) and params(t) == params(actual)


func require(n: Dictionary,t: String,actual: String) -> void:
	if not bad and not compatible(t,actual):
		error(n,"Typ %s nejde přiřadit do %s." % [actual,t],"Cannot assign %s to %s." % [actual,t],
			"Změň typ nebo použij přetypování (%s)." % t,"Change the type or use a cast (%s)." % t)


func declare(n: Dictionary,env: Dictionary,ready := true) -> void:
	if env.has(n.name):
		error(n,"Jméno %s už používáš." % n.name,"Name %s is already in use." % n.name)
	next_slot += 1
	env[n.name] = {"ty":n.ty,"ready":ready,"fixed":n.get("fixed",false),"slot":next_slot,"level":lambda_level,
		"constant":n.get("fixed",false) and n.get("a",{}).get("constant",false)}


func condition(n: Dictionary,env: Dictionary) -> void:
	if n.k == "assign" and n.s == "=":
		error(n,"V podmínce přiřazuješ hodnotu.","You are assigning in a condition.","Pro porovnání použij ==.","Use == to compare.")
	elif infer(n,env) != "bool":
		var kind := "boolean" if java else "bool"
		error(n,"Podmínka musí být %s." % kind,"The condition must be %s." % kind,"Porovnej hodnotu pomocí ==.","Compare the value with ==.")


func statements(body: Array,env: Dictionary) -> bool:
	var ended := false
	for n in body:
		if bad:
			break
		if ended:
			error(n,"Na tento příkaz se program nedostane.","This statement is unreachable.","Přesuň ho před return.","Move it before return.")
			break
		match n.k:
			"return":
				require(n,expected_return,infer(n.a,env,expected_return) if not n.a.is_empty() else "void")
				ended = true
			"throw":
				require(n,"Exception",infer(n.a,env) if not n.a.is_empty() else "void")
				ended = true
			"break","continue":
				if not loops and not (switches and n.k == "break"):
					error(n,"Tady %s nejde použít." % n.k,"Cannot use %s here." % n.k)
			"block","group":
				ended = statements(n.body,env.duplicate() if n.k == "block" else env)
			"decl":
				n.ty = norm(n.ty)
				var val := infer(n.a,env,n.ty) if not n.a.is_empty() else ""
				if n.ty == "var":
					if val in ["","null","void"]:
						error(n,"U var doplň počáteční hodnotu.","Give var an initial value.")
					n.ty = val
				else:
					validate(n,n.ty)
					if val != "":
						require(n,n.ty,val)
				declare(n,env,val != "")
			"expr":
				infer(n.a,env)
				if n.a.k not in ["assign","call","new","post"] and not (n.a.k == "unary" and n.a.s in ["++","--"]):
					error(n,"Výraz nemá účinek.","Expression has no effect.")
			"if":
				condition(n.a,env)
				var yes := env.duplicate(true)
				var no := env.duplicate(true)
				var y := statements(n.body,yes)
				var z := statements(n.other,no)
				for name in env:
					env[name].ready = (y or yes[name].ready) and (z or no[name].ready)
				ended = y and z
			"for","while","do","each":
				var scope := env.duplicate(true)
				if n.k == "for" and not n.init.is_empty():
					statements([n.init],scope)
				if n.k == "each":
					var src := infer(n.a,scope)
					var item := first(src)
					if src == "string" and not java:
						item = "char"
					elif root(src) == "Dictionary":
						item = src.replace("Dictionary","KeyValuePair")
					elif root(src) not in LIST + ["[]"]:
						error(n,"Cyklus potřebuje kolekci.","Expected an iterable collection.")
					n.init.ty = item if n.init.ty == "var" else norm(n.init.ty)
					require(n,n.init.ty,item)
					declare(n.init,scope)
				elif not n.a.is_empty():
					condition(n.a,scope)
				loops += 1
				statements(n.body,scope)
				if n.k == "for" and not n.inc.is_empty():
					infer(n.inc,scope)
				loops -= 1
			"switch":
				ended = arms(n,env,false) == "return"
			"try","using":
				var scope := env.duplicate()
				statements(n.resources,scope)
				for res in n.resources:
					var it := "AutoCloseable" if java else "IDisposable"
					require(res,it,res.ty)
					res.close = method_index(root(res.ty),"close" if java else "Dispose",[])
					if res.close < 0:
						error(res,"Chybí metoda pro uzavření zdroje.","Missing resource cleanup method.")
				ended = statements(n.body,scope)
				for h in n.handlers:
					var local := env.duplicate()
					local[h.name] = {"ty":h.ty,"ready":true,"fixed":false}
					ended = statements(h.body,local) and ended
				ended = statements(n.cleanup,env.duplicate()) or ended
	return ended


func arms(n: Dictionary,env: Dictionary,expression: bool) -> String:
	var test := infer(n.a,env)
	var result := ""
	var fallback := false
	var ends := true
	switches += 1
	for arm in n.arms:
		if arm.key.is_empty():
			fallback = true
		elif java and test in enums and arm.key.get("name") in enums[test]:
			arm.key.k = "literal"
			arm.key.ty = test
			arm.key.v = enums[test].find(arm.key.name) if test in ["Element","Event"] else arm.key.name
		else:
			require(arm.key,test,infer(arm.key,env))
		if expression:
			var ty := infer(arm.a,env)
			if result != "":
				require(arm.a,result,ty)
			result = ty
		else:
			ends = statements(arm.body,env.duplicate()) and ends
	switches -= 1
	if expression and not fallback and not (test in enums and n.arms.size() == enums[test].size()):
		return error(n,"Doplň výchozí větev switch.","Add a default switch arm.")
	return result if expression else ("return" if fallback and ends else "")


func infer(n: Dictionary,env: Dictionary,want := "") -> String:
	if bad or n.is_empty():
		return ""
	depth += 1
	if depth > 80:
		return error(n,"Výraz je příliš hluboký.","Expression is too deeply nested.")
	var t := expression(n,env,want)
	depth -= 1
	if t.length() > 400 or t.count("<") > 24 or t.count("[]") > 16:
		return error(n,"Typ je příliš složitý.","Type too complex.")
	n.ty = t
	return t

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
			if n.name == "this" and owner != "":
				return owner
			if n.name in classes or n.name in enums or n.name in (["IO","System","Math","Integer","String","Double","Arrays","Collections","List","Optional","Long"] if java else ["Console","Math","Array","int","double","long","string","String"]):
				n.static_type = true
				return n.name
			if owner != "" and not field(owner,n.name).is_empty():
				n.implicit = true
				return property_type(n,owner)
			return unknown(n,n.name,env.keys()+classes.keys())
		"member":
			var obj := infer(n.a,env)
			var ty := property_type(n,obj.trim_suffix("?") if n.s == "?." else obj)
			return ty + "?" if n.s == "?." and ty in NUM + ["bool"] else ty
		"index":
			var obj := infer(n.a,env)
			var parts := params(obj)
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
				elif not n.args.is_empty():
					var param := infer(n.args[0],env)
					if root(t) in LIST and root(param) in LIST:
						param = first(param)
					t = root(t) + "<" + param + ">"
			if t == "var[]" and not n.items.is_empty():
				t = infer(n.items[0],env) + "[]"
			validate(n,t)
			if not n.size_expr.is_empty():
				require(n,"int",infer(n.size_expr,env))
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
				if arg.has("digits") and t not in NUM:
					return error(arg,"Formát F potřebuje číslo.","Format F needs a number.")
			return "string"
		"convert":
			var t := infer(n.a,env)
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
				if n.s == "=":
					require(n,x,y)
				else:
					n.calc = binary(n,n.s[0],x,y)
					if not java and n.calc != x and x != "char":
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
			return arms(n,env,true)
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


func writable(n: Dictionary,env: Dictionary) -> void:
	if n.k not in ["member","index","name"] or n.get("static_type",false) or n.get("fixed",false) or n.s == "?.":
		error(n,"Tuto hodnotu nelze změnit.","This value cannot be changed.","Použij proměnnou bez const nebo final.","Use a variable without const or final.")
	if n.k == "name" and n.name in env:
		var local: Dictionary = env[n.name]
		if java and local.ready and local.has("slot"):
			modified[local.slot] = true
			if local.slot in captured:
				capture_error(n)
		local.ready = true


func capture_error(n: Dictionary) -> String:
	return error(n,"Lambda zachycuje prom?nnou, kter? se m?n?.","Lambda captures a variable that changes.",
		"Ulo? hodnotu do nov? prom?nn? final.","Copy the value into a final variable.")


func binary(n: Dictionary,op: String,x: String,y: String) -> String:
	if op == "+" and "string" in [x,y] and not "void" in [x,y]:
		return "string"
	if op == "??":
		var t := x.trim_suffix("?")
		require(n,t,y)
		return t
	if op in ["==","!="]:
		if java and x == "string" and y == "string" and rt._diagnostics.size() < 15:
			rt.report(n.l,n.c,2,"identity","Porovnáváš totožnost textů.","You are comparing string identities.","Pro obsah použij equals.","Use equals for content.","warning")
		if compatible(x,y) or compatible(y,x) or (java and "null" in [x,y]):
			return "bool"
	elif x == "bool" and y == "bool" and op in ["&&","||","&","|","^"]:
		return "bool"
	elif x in NUM and y in NUM:
		if op in ["<",">","<=",">="]:
			return "bool"
		if op in ["+","-","*","/","%"]:
			return promote(x,y)
		if "double" not in [x,y]:
			if op in ["<<",">>",">>>"]:
				return "long" if x == "long" else "int"
			if op in ["&","|","^"]:
				return promote(x,y)
	return error(n,"Operátor %s nespojí %s a %s." % [op,x,y],"Operator %s cannot combine %s and %s." % [op,x,y])


func field(obj: String,name: String) -> Dictionary:
	for base in classes.get(root(obj),{}).get("lineage",[]):
		var f: Dictionary = classes.get(base,{}).get("fields",{}).get(name,{})
		if not f.is_empty():
			return f
	return {}


func property_type(n: Dictionary,obj: String) -> String:
	var name: String = n.name
	n.fixed = true
	if obj in enums and name in enums[obj]:
		n.v = enums[obj].find(name) if obj in ["Element","Event"] else name
		return obj
	if obj == "System" and name == "out":
		n.static_type = true
		return "System.out"
	if obj in ["Integer","int","long","Long"] and name in (["MAX_VALUE","MIN_VALUE"] if java else ["MaxValue","MinValue"]):
		var wide := obj.to_lower() == "long"
		n.v = 9223372036854775807 if wide else 2147483647
		if name.to_lower().begins_with("min"):
			n.v = -n.v - 1
		return "long" if wide else "int"
	if obj == "Math" and name in ["PI","E"]:
		n.v = PI if name == "PI" else exp(1)
		return "double"
	if obj == "Vec2" and name in (["x","y"] if java else ["X","Y"]):
		return "double"
	if not java and name == "Message" and compatible("Exception",obj):
		return "string"
	if obj in GAME:
		var key := name if java else lower(name)
		if key in GAME[obj]:
			n.fixed = false
			n.field = key
			return GAME[obj][key]
	var f := field(obj,name)
	if not f.is_empty():
		n.fixed = "readonly" in f.mods or "final" in f.mods or "const" in f.mods
		n.field = name
		if "static" in f.mods:
			n.storage = f.owner
		if not f.get("getter",{}).is_empty():
			n.getter_owner = f.owner
		return substitute(f.ty,classes[root(obj)].generic,first(obj))
	if name == ("length" if java else "Length") and (obj.ends_with("[]") or (not java and obj in ["string","StringBuilder"])):
		return "int"
	if not java:
		if name == "Count" and root(obj) in LIST + MAP:
			return "int"
		if name in ["Keys","Values"] and root(obj) == "Dictionary" and params(obj).size() == 2:
			return "IEnumerable<" + params(obj)[int(name == "Values")] + ">"
		if root(obj) == "KeyValuePair" and name in ["Key","Value"] and params(obj).size() == 2:
			return params(obj)[int(name == "Value")]
		if obj.ends_with("?") and name in ["HasValue","Value"]:
			return "bool" if name == "HasValue" else obj.left(-1)
		if obj in EXCEPTIONS and name == "Message":
			return "string"
	return unknown(n,name,classes.get(obj,{}).get("fields",{}).keys())


func initializers(n: Dictionary,t: String,env: Dictionary) -> void:
	for item in n.items:
		if bad:
			return
		if root(t) in ["[]"] + LIST:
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
		if cl.k == "record":
			for f in cl.fields.values():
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
	elif key in EXCEPTIONS or key in ["StringBuilder","string"]:
		if not n.args.is_empty():
			types = ["string"]
	elif key in LIST and not n.args.is_empty():
		types = ["*"]
	elif key not in MAP + LIST + ["[]"]:
		error(n,"Nepodporovaný konstruktor.","Unsupported constructor.")
	check_args(n,types,env)

func method_index(obj: String,name: String,types: Array) -> int:
	for i in funcs.size():
		var f: Dictionary = funcs[i]
		if f.owner == obj and f.name == name and f.params.map(func(p): return p.ty) == types:
			return i
	return -1


func candidates(obj: String,name: String) -> Array:
	var choices := []
	for base in classes.get(root(obj),{}).get("lineage",[root(obj)]):
		for i in funcs.size():
			if funcs[i].owner == base and funcs[i].name == name:
				choices.append(i)
	return choices


func resolve(n: Dictionary,obj: String,name: String,env: Dictionary) -> String:
	var actual := []
	for a in n.args:
		actual.append("" if a.k in ["lambda","reference","out","ref"] else infer(a,env))
	var best := -1
	var score := -1
	var best_types := []
	var result := ""
	for idx in candidates(obj,name):
		var f: Dictionary = funcs[idx]
		if f.params.size() != actual.size():
			continue
		var param: String = f.generic if f.generic != "" else classes.get(root(obj),{}).get("generic","")
		var arg: String = norm(n.get("a",{}).get("generic","")) if f.generic != "" else first(obj)
		var rank := 0
		var types := []
		for i in actual.size():
			var p: Dictionary = f.params[i]
			if arg == "" and p.ty == param:
				arg = actual[i]
			var t := substitute(p.ty,param,arg)
			types.append(t)
			if p.mode != (n.args[i].k if n.args[i].k in ["ref","out"] else "") or (actual[i] != "" and not compatible(t,actual[i])):
				rank = -1
				break
			if actual[i] == t:
				rank += 1
		if rank > score:
			score = rank
			best = idx
			best_types = types
			result = substitute(f.ty,param,arg)
	if best < 0:
		return mismatch(n,name)
	n.fn = best
	n.virtual_call = java or classes.get(funcs[best].owner,{}).get("k") == "interface" or funcs[best].mods.any(func(m): return m in ["virtual","override","abstract"])
	for i in actual.size():
		if actual[i] == "":
			require(n.args[i],best_types[i],infer(n.args[i],env,best_types[i]))
	return result


func mismatch(n: Dictionary,name: String) -> String:
	return error(n,"Volání %s nesedí." % name,"No matching call to %s." % name,"Zkontroluj počet a typy argumentů.","Check the number and types of arguments.")


func check_args(n: Dictionary,types: Array,env: Dictionary) -> void:
	if n.args.size() != types.size():
		mismatch(n,n.get("method",n.s))
		return
	for i in types.size():
		var a: Dictionary = n.args[i]
		var t: String = types[i]
		if (a.k == "out") != t.begins_with("out ") or a.k == "ref":
			mismatch(n,n.s)
			return
		t = t.trim_prefix("out ")
		var actual := infer(a,env,t)
		if actual == "void" or (a.k == "out" and actual != t):
			mismatch(n,n.s)
		require(a,t,actual)


func callable_signature(t: String) -> Array:
	var parts := params(t)
	match root(t):
		"Action","Runnable","Consumer": return parts + ["void"]
		"Predicate": return parts + ["bool"]
		"Func","Function","Supplier","BiFunction": return parts
	if java and classes.get(t,{}).get("k") == "interface":
		var methods := funcs.filter(func(f): return f.owner == t)
		if methods.size() == 1:
			return methods[0].params.map(func(p): return p.ty) + [methods[0].ty]
	return []


func lambda_type(n: Dictionary,env: Dictionary,want: String) -> String:
	var types := callable_signature(want)
	if types.is_empty():
		return error(n,"Nelze určit typ lambdy.","Cannot infer the lambda type.")
	var result: String = types.pop_back()
	if n.k == "reference":
		if n.a.get("name") == "Integer" and n.name in ["sum","intValue","parseInt"]:
			n.result = "int"
		elif n.a.get("name") == "String" and n.name in ["length","toUpperCase","toLowerCase"]:
			n.result = "int" if n.name == "length" else "string"
		else:
			return error(n,"Nepodporovaný odkaz na metodu.","Unsupported method reference.")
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
	if target.k == "member":
		obj = infer(target.a,env)
		n.receiver = target.a
		n.safe = target.s == "?."
		if n.safe:
			obj = obj.trim_suffix("?")
		if java and classes.get(root(obj),{}).get("k") == "record" and name in classes[root(obj)].fields:
			check_args(n,[],env)
			n.accessor = name
			return classes[root(obj)].fields[name].ty
	elif target.k == "name" and not name in env:
		if owner != "" and not candidates(owner,name).is_empty():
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
	if not candidates(obj,name).is_empty():
		var resolved := resolve(n,obj,name,env)
		if not bad and n.get("safe",false) and resolved in NUM + ["bool"]:
			return resolved + "?"
		return resolved
	var call_sig := callable_signature(obj)
	if not call_sig.is_empty() and name == {"Func":"Invoke","Action":"Invoke","Runnable":"run","Function":"apply","BiFunction":"apply","Predicate":"test","Supplier":"get","Consumer":"accept"}.get(root(obj),""):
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
	var decl := sig.lookup(obj,name,n.args.size(),want)
	if decl.is_empty():
		return unknown(target,name,funcs.map(func(f): return f.name))
	n.op = decl[0]
	n.obj = obj
	var result: String = decl[1]
	var types: Array = decl.slice(2)
	check_args(n,types,env)
	if bad:
		return ""
	if n.op in ["sort","arrayStream"] and types.size() == 1:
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

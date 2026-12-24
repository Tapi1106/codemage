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
var in_ctor := false
var handling := 0
var allowed := []
var labels := []
var current_fn := {}
var switch_result := []
var bound := ""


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


func validate(n: Dictionary,t: String) -> void:
	if bad:
		return
	var key := root(t.trim_suffix("?"))
	if key in NUM + ["Scanner","IntBinaryOperator","Runnable","int","long","bool","string","char","double","object","Vec2","Mage","World","Enemy","Familiar","Target","StringBuilder","IDisposable","AutoCloseable","Action"] or key in GAME or key in enums or key in EXCEPTIONS:
		return
	if key in [generic,classes.get(owner,{}).get("generic","")] and key != "":
		return
	var p := params(t)
	if key in classes or key in MAP or key in LIST or key in FUNCTIONS or key in ["Tuple","Matrix","Iterator","Comparator","Optional","Entry","KeyValuePair","[]"]:
		var arity: int = 2 if key in MAP or key in ["Entry","KeyValuePair","Function"] else 1
		if key == "Tuple":
			arity = p.size()
		if key == "PriorityQueue" and not java:
			arity = 2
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
	if root(t) == "Collector" and root(actual) == "Collector":
		return first(t) == first(actual)
	if root(t) == "Collection" and root(actual) in LIST:
		return first(t) == first(actual)
	if t == actual or t == "*" or (t == "object" and actual != "void"):
		return true
	if actual == "$throw":
		return true
	if actual == "null":
		return not t in NUM + ["bool","void"]
	if t.ends_with("?"):
		return compatible(t.left(-1),actual)
	if not java and actual in ["string?","object?"] and actual.left(-1) == t:
		return true
	if t in NUM and actual in NUM:
		if t in ["byte","short","char","uint"]:
			return false
		return NUM.find(actual) <= NUM.find(t) and not (t == "decimal" and actual in ["float","double"])
	var key := root(actual)
	if t in classes.get(key,{}).get("lineage",[]):
		return true
	if t in EXCEPTIONS and exception_is(t,actual,classes,java):
		return true
	if root(t) == "IEnumerable" and key in LIST + ["[]"] and first(t) == first(actual):
		return true
	if root(t) == "Map" and key in MAP and params(actual) == params(t):
		return true
	return root(t) in {"TreeSet":["Set"],"LinkedHashSet":["Set"],"LinkedList":["List","Deque","Queue"],"PriorityQueue":["Queue"],"HashMap":["Map"],"HashSet":["Set"],"ArrayList":["List","Collection"],"ArrayDeque":["Deque","Queue"]}.get(key,[]) and params(t) == params(actual)


func require(n: Dictionary,t: String,actual: String) -> void:
	if actual == "int" and t in ["byte","short","uint"] and n.get("a",{}).get("v") is int:
		var value: int = n.a.v
		if value >= 0 and value <= {"short":32767,"byte":127 if java else 255,"uint":4294967295}[t]:
			return
	if not bad and not compatible(t,actual):
		error(n,"Typ %s nejde přiřadit do %s." % [actual,t],"Cannot assign %s to %s." % [actual,t],
			"Změň typ nebo použij přetypování (%s)." % t,"Change the type or use a cast (%s)." % t)


func declare(n: Dictionary,env: Dictionary,ready := true) -> void:
	if n.has("names"):
		var parts := params(n.ty)
		if root(n.ty) not in ["Tuple","KeyValuePair"] or parts.size() != n.names.size():
			error(n,"Nesouhlasí počet prvků n-tice.","Tuple size mismatch.")
			return
		for i in parts.size():
			if n.names[i] != "_":
				var item := n.duplicate()
				item.erase("names")
				item.name = n.names[i]
				item.ty = parts[i]
				declare(item,env)
		return
	if env.has(n.name) and not env[n.name].get("global",false):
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


func check_exception(n: Dictionary,t: String) -> void:
	require(n,"Exception",t)
	if java and not compatible("RuntimeException",t) and not allowed.any(func(base): return compatible(base,t)):
		error(n,"Neošetřená výjimka %s." % t,"Unhandled exception %s." % t,
			"Zachyť ji v catch nebo přidej throws.","Catch the exception or declare it with throws.")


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
			"yield","yield_end":
				if java:
					if switch_result.is_empty():
						error(n,"yield patří do switch.","yield requires a switch expression.")
					else:
						switch_result[-1] = infer(n.a,env)
					ended = true
				elif root(expected_return) != "IEnumerable":
					error(n,"yield vyžaduje IEnumerable.","yield requires IEnumerable.")
				else:
					current_fn.iterator = true
					if n.k == "yield":
						require(n,first(expected_return),infer(n.a,env))
			"throw":
				if n.a.is_empty():
					if java or handling == 0:
						error(n,"Doplň výjimku.","Expected an exception.")
				else:
					check_exception(n,infer(n.a,env))
				ended = true
			"break","continue":
				if n.has("label") and n.label not in labels:
					error(n,"Neznámé návěští.","Unknown label.")
				if not loops and not (switches and n.k == "break"):
					error(n,"Tady %s nejde použít." % n.k,"Cannot use %s here." % n.k)
			"block","group","checked":
				ended = statements(n.body,env.duplicate() if n.k == "block" else env)
			"decl":
				n.boxed = java and n.ty in ALIAS and n.ty not in ["boolean","String","Object"]
				n.ty = norm(n.ty)
				var val := infer(n.a,env,n.ty) if not n.a.is_empty() else ""
				if n.ty == "var":
					if val in ["","null","void"]:
						error(n,"U var doplň počáteční hodnotu.","Give var an initial value.")
					n.ty = val
				else:
					validate(n,n.ty)
					if val != "" and not (n.boxed and val == "null"):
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
					elif root(src) in classes:
						for base in classes[root(src)].lineage:
							if root(base) == "Iterable":
								item = norm(first(base))
						if item == "":
							error(n,"Typ není Iterable.","Type is not Iterable.")
					elif root(src) not in LIST + ["[]"]:
						error(n,"Cyklus potřebuje kolekci.","Expected an iterable collection.")
					n.init.ty = item if n.init.ty == "var" else norm(n.init.ty)
					require(n,n.init.ty,item)
					declare(n.init,scope)
				elif not n.a.is_empty():
					condition(n.a,scope)
				loops += 1
				labels.append(n.get("label",""))
				statements(n.body,scope)
				if n.k == "for":
					for inc in n.inc:
						infer(inc,scope)
				labels.pop_back()
				loops -= 1
			"switch":
				ended = arms(n,env,false) == "return"
			"try","using":
				var scope := env.duplicate()
				var previous := allowed.size()
				for h in n.handlers:
					allowed.append_array(h.get("types",[h.ty]))
				statements(n.resources,scope)
				for res in n.resources:
					var it := "AutoCloseable" if java else "IDisposable"
					require(res,it,res.ty)
					res.close = method_index(root(res.ty),"close" if java else "Dispose",[])
					if res.close < 0:
						error(res,"Chybí metoda pro uzavření zdroje.","Missing resource cleanup method.")
				ended = statements(n.body,scope)
				allowed.resize(previous)
				for h in n.handlers:
					var local := env.duplicate()
					local[h.name] = {"ty":h.ty,"ready":true,"fixed":false}
					for ty in h.get("types",[h.ty]):
						require(n,"Exception",ty)
					if h.has("guard"):
						condition(h.guard,local)
					handling += 1
					ended = statements(h.body,local) and ended
					handling -= 1
				ended = statements(n.cleanup,env.duplicate()) or ended
	return ended


func check_pattern(n: Dictionary,t: String,env: Dictionary) -> void:
	if bad:
		return
	match n.k:
		"and","or":
			check_pattern(n.a,t,env)
			check_pattern(n.b,t,env)
		"not":
			check_pattern(n.a,t,env.duplicate())
		"relation":
			binary(n,n.s,t,infer(n.a,env))
		"type_test":
			n.ty = t if n.ty == "var" else norm(n.ty)
			validate(n,n.ty)
			if n.has("bind"):
				n.name = n.bind
				declare(n,env)
			var fields: Array = classes.get(n.ty,{}).get("primary",[])
			for i in n.fields.size():
				var p: Dictionary = n.fields[i]
				if not p.has("field") and i < fields.size():
					p.field = fields[i].name
				var f := field(n.ty,p.get("field",""))
				if f.is_empty():
					error(p,"Neznámá složka vzoru.","Unknown pattern component.")
					return
				check_pattern(p,f.ty,env)
		_:
			if java and t in enums and n.get("name") in enums[t]:
				n.k = "literal"
				n.ty = t
				n.v = enums[t].find(n.name) if t in ["Element","Event"] else n.name
			else:
				require(n,t,infer(n,env))


func arms(n: Dictionary,env: Dictionary,expression_mode: bool,want := "") -> String:
	var test := infer(n.a,env)
	var result := ""
	var fallback := false
	var ends := true
	var remaining: Array = classes.get(test,{}).get("permits",[]).duplicate()
	switches += 1
	for arm in n.arms:
		var local := env.duplicate()
		if arm.key.is_empty():
			fallback = true
		else:
			check_pattern(arm.key,test,local)
			if arm.has("guard"):
				condition(arm.guard,local)
			elif arm.key.k == "type_test":
				remaining.erase(arm.key.ty)
		if expression_mode:
			var ty := ""
			if arm.has("a"):
				ty = infer(arm.a,local,want)
			else:
				switch_result.append("")
				if not statements(arm.body,local):
					error(n,"Ve větvi chybí yield.","Missing yield in switch arm.")
				ty = switch_result.pop_back()
			if ty == "$throw":
				continue
			if want not in ["","var","*"]:
				require(n,want,ty)
				result = want
			elif result == "" or compatible(ty,result):
				result = ty
			else:
				require(n,result,ty)
		else:
			ends = statements(arm.body,local) and ends
	switches -= 1
	if java and not classes.get(test,{}).get("permits",[]).is_empty() and remaining.is_empty():
		fallback = true
	if expression_mode and not fallback and not (test in enums and n.arms.size() == enums[test].size()):
		return error(n,"Doplň výchozí větev switch.","Add a default switch arm.")
	return result if expression_mode else ("return" if fallback and ends else "")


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

func writable(n: Dictionary,env: Dictionary) -> void:
	if n.k == "tuple":
		for item in n.args:
			writable(item,env)
		return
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
	return error(n,"Lambda zachycuje proměnnou, která se mění.","Lambda captures a variable that changes.",
		"Ulož hodnotu do nové proměnné final.","Copy the value into a final variable.")


func binary(n: Dictionary,op: String,x: String,y: String) -> String:
	if x in classes and not candidates(x,"operator"+op).is_empty():
		n.fn = method_index(x,"operator"+op,[x,y])
		if n.fn >= 0:
			return funcs[n.fn].ty
	if op in ["<",">","<=",">="] and x.trim_suffix("?") in NUM and y.trim_suffix("?") in NUM:
		return "bool"
	if op == "+" and "string" in [x.trim_suffix("?"),y.trim_suffix("?")] and not "void" in [x,y]:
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
	if root(obj) == "Tuple":
		var idx: int = rt.tuples.get(obj,[]).find(name)
		if name.begins_with("Item"):
			idx = int(name.substr(4))-1
		if idx >= 0 and idx < params(obj).size():
			n.tuple_index = idx
			return params(obj)[idx]
	if root(obj) == "Grouping" and name == "Key":
		return params(obj)[1]
	if obj == "StringComparison" and name == "OrdinalIgnoreCase":
		n.v = name
		return obj
	if obj == "System" and name == "in":
		n.v = "stdin"
		return "InputStream"
	if name == "class" and obj in classes:
		n.v = obj
		return "Class<"+obj+">"
	if obj == "Type" and name == "Name":
		return "string"
	if name == "ParamName" and compatible("ArgumentException",obj):
		return "string"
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
		var own: bool = in_ctor and owner == f.owner and (n.get("implicit",false) or n.get("a",{}).get("name") == "this")
		n.fixed = "const" in f.mods or (("readonly" in f.mods or "final" in f.mods) and (not own or not f.get("getter",{}).is_empty() or (java and not f.a.is_empty()))) or (f.get("private_set",false) and owner != f.owner)
		if f.has("setter"):
			n.setter_owner = f.owner
		n.field = name
		if "static" in f.mods:
			n.storage = f.owner
		if not f.get("getter",{}).is_empty():
			n.getter_owner = f.owner
		return substitute(f.ty,classes[root(obj)].generic,first(obj))
	if not java and name == "Length" and obj == "StringBuilder":
		n.fixed = false
		n.builder_length = true
		return "int"
	if name == "Length" and root(obj) == "Matrix":
		return "int"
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


func bind_arguments(n: Dictionary,f: Dictionary,actual: Array) -> Array:
	var result := []
	var pos := 0
	var used := {}
	for i in actual.size():
		var a: Dictionary = n.args[i]
		var at := pos
		if a.has("named"):
			at = f.params.map(func(p): return p.name).find(a.named)
		if at < 0 or at >= f.params.size() or used.has(at):
			return []
		var p: Dictionary = f.params[at]
		var spread: bool = p.get("variadic",false) and (actual[i] != p.ty or i+1 < actual.size())
		result.append([at,first(p.ty) if spread else p.ty,spread])
		if not spread:
			used[at] = true
			pos += 1
	for i in f.params.size():
		var p: Dictionary = f.params[i]
		if not used.has(i) and not p.has("optional") and not p.get("variadic",false):
			return []
	return [result]


func mismatch(n: Dictionary,name: String) -> String:
	return error(n,"Volání %s nesedí." % name,"No matching call to %s." % name,"Zkontroluj počet a typy argumentů.","Check the number and types of arguments.")


func check_args(n: Dictionary,types: Array,env: Dictionary) -> void:
	if n.args.size() != types.size():
		mismatch(n,n.get("method",n.s))
		return
	for i in types.size():
		var a: Dictionary = n.args[i]
		var t: String = types[i]
		if (a.k == "out") != t.begins_with("out ") or (a.k == "ref") != t.begins_with("ref "):
			mismatch(n,n.s)
			return
		t = t.trim_prefix("out ").trim_prefix("ref ")
		var actual := infer(a,env,t)
		if actual == "void" or (a.k == "out" and actual != t):
			mismatch(n,n.s)
		require(a,t,actual)


func callable_signature(t: String) -> Array:
	var parts := params(t)
	match root(t):
		"IntBinaryOperator": return ["int","int","int"]
		"UnaryOperator": return parts + parts
		"Comparator": return parts + parts + ["int"]
		"Action","Runnable","Consumer": return parts + ["void"]
		"Predicate": return parts + ["bool"]
		"Func","Function","Supplier","BiFunction": return parts
	if java and classes.get(t,{}).get("k") == "interface":
		var methods := funcs.filter(func(f): return f.owner == t and "abstract" in f.mods)
		if methods.size() == 1:
			return methods[0].params.map(func(p): return p.ty) + [methods[0].ty]
	return []


# Konkrétní výrazy kontroluje potomek.
func expression(n: Dictionary,_env: Dictionary,_want: String) -> String:
	return error(n,"Neplatný výraz.","Invalid expression.")

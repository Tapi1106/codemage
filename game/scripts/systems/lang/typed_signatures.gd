extends "res://scripts/systems/lang/typed_types.gd"
## Podpis vestavěné metody obsahuje operaci, výsledek a typy parametrů.
var java := false


func lookup(obj: String,name: String,count: int,want: String) -> Array:
	var key := root(obj)
	var m := name if java else lower(name)
	var args := params(obj)
	var t := first(obj)
	var any := []
	any.resize(count)
	any.fill("*")
	if java:
		match obj + "." + name:
			"System.out.println","IO.println": return ["line","void"] if count == 0 else ["line","void","*"]
			"System.out.print","IO.print": return ["print","void","*"]
			"IO.readln": return ["read","string"]
			"Integer.parseInt": return ["parse","int","string"]
			"Long.parseLong": return ["parse","long","string"]
			"Double.parseDouble": return ["parse","double","string"]
			"String.valueOf": return ["str","string","*"]
			"String.format": return ["format","string","string"] + any.slice(1)
			"String.join": return ["join","string","string","*"]
			"List.of","Arrays.asList": return ["of","infer"] + any
			"Arrays.sort","Collections.sort": return ["sort","void","*"]
			"Arrays.toString": return ["str","string","*"]
			"Arrays.stream": return ["arrayStream","infer","*"]
			"Optional.of","Optional.ofNullable": return [name,"infer","*"]
			"Optional.empty": return ["optional",want if root(want) == "Optional" else "Optional<object>"]
	else:
		match obj + "." + name:
			"Console.WriteLine": return ["line","void"] if count == 0 else ["line","void","*"]
			"Console.Write": return ["print","void","*"]
			"Console.ReadLine": return ["read","string"]
			"int.Parse","double.Parse","long.Parse": return ["parse",obj,"string"]
			"string.Join","String.Join": return ["join","string","*","*"]
			"Array.Sort": return ["sort","void","*"]
		if name != upper(name):
			return []
	if m == "toString":
		return ["text","string"]
	if m == "equals":
		return ["equals","bool","*"]
	if obj == "Vec2":
		return {"add":[m,obj,obj],"sub":[m,obj,obj],"scale":[m,obj,"double"],"length":[m,"double"],
			"normalized":[m,obj],"dot":[m,"double",obj]}.get(m,[])
	if obj == "Math":
		if m in ["min","max"]:
			return [m,"infer","double","double"]
		if m == "abs":
			return [m,"infer","double"]
		if m in ["sqrt","floor","ceiling","ceil","sin","cos","round"]:
			return [m,"long" if java and m == "round" else "double","double"]
		if m == "pow":
			return [m,"double","double","double"]
	if obj == "StringBuilder":
		if m == "append" or (not java and m == "appendLine"):
			return [m,obj,"*"]
		if java and m == "length":
			return ["length","int"]
	if obj == "string":
		if java:
			match name:
				"length": return [m,"int"]
				"charAt": return [m,"char","int"]
				"toUpperCase": return ["upper","string"]
				"toLowerCase": return ["lower","string"]
				"isEmpty": return [m,"bool"]
				"compareTo": return [m,"int","string"]
		else:
			if m in ["toUpper","toLower"]:
				return ["upper" if m == "toUpper" else "lower","string"]
		match m:
			"trim": return [m,"string"]
			"substring": return [m,"string","int"] if count == 1 else [m,"string","int","int"]
			"split": return [m,"string[]","string" if java else "*"]
			"startsWith","endsWith","contains": return [m,"bool","*"]
			"indexOf": return [m,"int","*"]
			"replace": return [m,"string","*","*"]
	if obj in EXCEPTIONS and java and name == "getMessage":
		return ["message","string"]
	if key == "Entry" and args.size() == 2:
		if m in ["getKey","getValue"]:
			return [m,args[int(m == "getValue")]]
	if key == "Optional" and java:
		match m:
			"orElse": return [m,t,t]
			"get": return ["optionalGet",t]
			"isPresent","isEmpty": return [m,"bool"]
			"map": return ["optionalMap","infer","Func<%s,*>" % t]
			"filter": return ["optionalFilter",obj,"Func<%s,bool>" % t]
	if key not in MAP + LIST + ["[]"]:
		return []
	if java and key == "[]":
		return []
	if java and key != "Stream":
		if m == "size":
			return [m,"int"]
		if m == "isEmpty":
			return [m,"bool"]
	if m == "clear" and key not in ["[]","IEnumerable","Stream"]:
		return [m,"void"]
	if key in MAP and args.size() == 2:
		var v: String = args[1]
		if m == "containsKey":
			return [m,"bool",t]
		if java:
			match m:
				"get","remove": return [m,v,t]
				"put","putIfAbsent": return [m,v,t,v]
				"merge": return [m,v,t,v,"Func<%s,%s,%s>" % [v,v,v]]
				"getOrDefault": return [m,v,t,v]
				"keySet": return [m,"Set<%s>" % t]
				"entrySet": return [m,"Set<Entry<%s,%s>>" % [t,v]]
				"values": return [m,"Collection<%s>" % v]
		else:
			match m:
				"tryGetValue": return [m,"bool",t,"out " + v]
				"add": return ["put","void",t,v]
				"remove": return [m,"bool",t]
		return []
	if t == "":
		return []
	var predicate := "Func<%s,bool>" % t
	var selector := "Func<%s,*>" % t
	if java:
		if key == "Stream" and m not in ["filter","map","mapToInt","sum","count","toList","sorted","forEach"]:
			return []
		if key != "Stream" and m in ["filter","map","mapToInt","sum","count","toList","sorted"]:
			return []
		if key not in ["ArrayList","List"] and m in ["get","set","indexOf"]:
			return []
		if key not in ["ArrayDeque","Queue","Deque"] and m in ["push","poll","peek","offer","addFirst","addLast","removeFirst","removeLast","pop"]:
			return []
		match m:
			"stream": return [m,"Stream<%s>" % t]
			"filter": return [m,obj,predicate]
			"map","mapToInt": return [m,"infer",selector if m == "map" else "Func<%s,int>" % t]
			"sum": return [m,t]
			"count": return [m,"long"]
			"toList": return [m,"List<%s>" % t]
			"sorted": return [m,obj]
			"get": return [m,t,"int"]
			"set": return [m,t,"int",t]
			"add","offer": return ["add","bool",t]
			"addLast","addFirst","push": return [m,"void",t]
			"poll","removeFirst","removeLast","peek","pop": return [m,t]
			"remove": return [m,t,"int"] if key in ["ArrayList","List"] else [m,"bool",t]
			"forEach": return [m,"void","Action<%s>" % t]
	else:
		if m in ["add","remove"] and key not in ["List","HashSet"]:
			return []
		if m in ["removeAt","sort","indexOf","reverse"] and key != "List":
			return []
		if (m in ["push","pop"] and key != "Stack") or (m in ["enqueue","dequeue"] and key != "Queue"):
			return []
		if m == "peek" and key not in ["Stack","Queue"]:
			return []
		match m:
			"add": return [m,"bool" if key == "HashSet" else "void",t]
			"push","enqueue": return ["add","void",t]
			"pop","peek","dequeue": return [m,t]
			"remove": return [m,"bool",t]
			"removeAt": return [m,"void","int"]
			"sort","reverse": return [m,"void"]
			"where": return ["filter","IEnumerable<%s>" % t,predicate]
			"select": return ["map","infer",selector]
			"orderBy","orderByDescending": return [m,"IEnumerable<%s>" % t,selector]
			"sum","min","max": return [m,t] if count == 0 else [m,"infer",selector]
			"count","any","all","first":
				var ret := t if m == "first" else ("int" if m == "count" else "bool")
				return [m,ret] if count == 0 and m != "all" else [m,ret,predicate]
			"toList": return [m,"List<%s>" % t]
			"toArray": return [m,t + "[]"]
	if m == "contains":
		return [m,"bool",t]
	if m == "indexOf":
		return [m,"int",t]
	return []


func inferred(n: Dictionary) -> String:
	var a: Array = n.args
	if a.is_empty():
		return "List<object>" if n.op == "of" else ""
	var t: String = a[0].ty
	if n.obj == "Math":
		return promote(t,a[-1].ty)
	match n.op:
		"of","ofNullable": return ("Optional" if n.obj == "Optional" else "List") + "<" + t + ">"
		"arrayStream": return "Stream<" + first(t) + ">"
	var ret: String = a[0].get("result",params(t).back() if not params(t).is_empty() else "")
	match n.op:
		"map","mapToInt": return ("Stream" if java else "IEnumerable") + "<" + ret + ">"
		"optionalMap": return "Optional<" + ret + ">"
	return ret

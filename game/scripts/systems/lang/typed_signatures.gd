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
		match obj+"."+name:
			"System.out.printf": return ["printf","PrintStream","string"] + any.slice(1)
			"Integer.valueOf": return ["valueOfInt","int","*"]
			"Integer.compare": return ["compare","int","int","int"]
			"Integer.sum": return ["sumInt","int","int","int"]
			"Integer.toString","Integer.toBinaryString": return [m+"Int","string","int"]
			"Objects.equals": return ["objectsEqual","bool","*","*"]
			"Objects.hash": return ["hash","int"]+any
			"Arrays.deepToString": return ["str","string","*"]
			"Math.floorMod","Math.addExact","Math.multiplyExact","Math.subtractExact": return [m,"int","int","int"]
			"Scanner.hasNextInt","Scanner.hasNext": return [m,"bool"]
			"Scanner.nextInt": return [m,"int"]
			"Scanner.next": return [m,"string"]
			"Scanner.close": return [m,"void"]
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
		match obj+"."+name:
			"int.TryParse","double.TryParse","long.TryParse": return ["tryParse","bool","string","out "+obj]
			"string.IsNullOrEmpty","string.IsNullOrWhiteSpace": return [m,"bool","string"]
			"string.Compare": return ["compare","int","string","string"]
			"string.Concat": return ["concat","string","*"]
			"Convert.ToInt32": return ["convertInt","int","*"]
			"Math.Round":
				if count == 2:
					return ["round","double","double","int"]
		if m == "getType":
			return ["getType","Type"]
		if obj.ends_with("?") and m == "getValueOrDefault":
			return ["nullableDefault",obj.left(-1)]
		if name != upper(name):
			return []
	if obj in ["Character","char"] and m in ["isLetter","isDigit","isLetterOrDigit","isWhiteSpace","isWhitespace","isUpper","isLower","toUpper","toLower","toUpperCase","toLowerCase","getNumericValue"]:
		return ["character","int" if m == "getNumericValue" else ("char" if m.begins_with("to") else "bool"),"char"]
	if m == "compareTo" and obj in NUM+["string"]:
		return ["compareTo","int",obj]
	if m == "toString" and not java and count == 1 and obj in NUM:
		return ["render","string","string"]
	if m == "equals" and not java and obj == "string" and count == 2:
		return ["ignoreCase","bool","string","StringComparison"]
	if m == "toString":
		return ["text","string"]
	if m == "equals":
		return ["equals","bool","*"]
	if obj == "Vec2":
		return {"add":[m,obj,obj],"sub":[m,obj,obj],"scale":[m,obj,"double"],"length":[m,"double"],
			"normalized":[m,obj],"dot":[m,"double",obj]}.get(m,[])
	if obj == "Math":
		if m == "clamp":
			return [m,"infer","double","double","double"]
		if m in ["min","max"]:
			return [m,"infer","double","double"]
		if m == "abs":
			return [m,"infer","double"]
		if m in ["sqrt","floor","ceiling","ceil","sin","cos","round"]:
			return [m,"long" if java and m == "round" else "double","double"]
		if m == "pow":
			return [m,"double","double","double"]
	if obj == "StringBuilder":
		match m:
			"insert": return [m,obj,"int","*"]
			"setLength": return [m,"void","int"]
			"setCharAt": return [m,"void","int","char"]
			"deleteCharAt": return [m,obj,"int"]
			"charAt": return [m,"char","int"]
			"reverse": return ["builderReverse",obj]
			"indexOf": return [m,"int","string"]
			"clear": return ["builderClear",obj]
		if m == "append" or (not java and m == "appendLine"):
			return [m,obj,"*"]
		if java and m == "length":
			return ["length","int"]
	if obj == "string":
		match m:
			"formatted": return ["formatted","string"] + any
			"strip","trimStart","trimEnd": return [m,"string"]
			"isBlank": return [m,"bool"]
			"lastIndexOf": return [m,"int","*"]
			"repeat": return [m,"string","int"]
			"toCharArray": return [m,"char[]"]
			"chars": return [m,"IntStream<int>"]
			"equalsIgnoreCase": return ["ignoreCase","bool","string"]
			"padLeft","padRight": return [m,"string","int"] if count == 1 else [m,"string","int","char"]
			"insert": return [m,"string","int","string"]
			"remove": return ["removeText","string","int"] if count == 1 else ["removeText","string","int","int"]
			"reverse": return ["reverseChars","IEnumerable<char>"]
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
	if key == "Iterator":
		if m == "hasNext":
			return ["iteratorNext","bool"]
		if m == "next":
			return ["iteratorGet",t]
	if key == "Matrix" and m == "getLength":
		return [m,"int","int"]
	if key == "Entry" and args.size() == 2:
		if m in ["getKey","getValue"]:
			return [m,args[int(m == "getValue")]]
	if key == "Optional" and java:
		match m:
			"orElse": return [m,t,t]
			"ifPresent": return [m,"void","Action<%s>" % t]
			"getAsInt","getAsDouble": return ["optionalGet",t]
			"get": return ["optionalGet",t]
			"isPresent","isEmpty": return [m,"bool"]
			"map": return ["optionalMap","infer","Func<%s,*>" % t]
			"filter": return ["optionalFilter",obj,"Func<%s,bool>" % t]
	if key not in MAP + LIST + ["[]"]:
		return []
	if m == "clone" and key == "[]":
		return ["clone",obj if java else "object"]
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
		if not java and m == "getValueOrDefault":
			return ["mapDefault",v,t] if count == 1 else ["getOrDefault",v,t,v]
		if java and m in ["firstKey","lastKey"] and key == "TreeMap":
			return [m,t]
		if java and m == "computeIfAbsent":
			return [m,v,t,"Func<%s,%s>" % [t,v]]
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

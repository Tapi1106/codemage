extends "res://scripts/systems/lang/typed_types.gd"
## Podpis vestavěné metody obsahuje operaci, výsledek a typy parametrů.
var java := false


func lookup(obj: String,name: String,nodes: Array,want: String) -> Array:
	var count := nodes.size()
	var key := root(obj)
	var m := name if java else lower(name)
	var args := params(obj)
	var t := first(obj)
	var any := []
	any.resize(count)
	any.fill("*")
	if java:
		if obj in ["Stream","IntStream"] and name == "of" and count:
			return ["streamOf","infer"]+any
		if obj == "IntStream" and name in ["range","rangeClosed"]:
			return [name,"IntStream<int>","int","int"]
		if obj == "Map" and name == "of" and count % 2 == 0:
			return ["mapOf","infer" if count else want]+any
		if obj == "Comparator":
			var item := first(want) if root(want) == "Comparator" else ""
			if item == "" and count and nodes[0].k == "reference":
				item = norm(nodes[0].a.get("name",""))
			if item == "" and name == "reverseOrder":
				item = "object"
			if item == "":
				return []
			var comparator := "Comparator<"+item+">"
			if name in ["reverseOrder","naturalOrder"]:
				return [m,comparator]
			if name in ["comparing","comparingInt"]:
				return [m,comparator,"Func<%s,%s>" % [item,"int" if m == "comparingInt" else "*"]]
		if key == "Comparator" and t != "":
			if name == "reversed":
				return [m,obj]
			if name == "thenComparing":
				return [m,obj,obj]
		if key == "Function" and m == "andThen" and args.size() == 2:
			return [m,"infer","Func<%s,*>" % args[1]]
		if obj == "Collectors" and root(want) == "Collector":
			return collector(name,first(want),count)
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
			"Enumerable.Range": return ["range","IEnumerable<int>","int","int"]
			"Enumerable.Repeat": return ["repeatValue","infer","*","int"]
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
		if key in ["Stream","IntStream"]:
			return stream_method(m,t,obj,count)
		if m in ["filter","map","mapToInt","sum","count","toList","sorted"]:
			return []
		if m == "iterator":
			return [m,"Iterator<%s>" % t]
		if m == "addAll":
			return [m,"bool","Collection<%s>" % t]
		if key == "TreeSet" and m in ["first","last"]:
			return ["getFirst" if m == "first" else "getLast",t]
		if key in ["List","ArrayList","LinkedList"]:
			match m:
				"sort": return [m,"void","Comparator<%s>" % t]
				"add":
					if count == 2:
						return ["insertAt","void","int",t]
				"subList": return [m,"List<%s>" % t,"int","int"]
				"removeIf": return [m,"bool",predicate]
				"getFirst","getLast": return [m,t]
				"remove":
					if t != "int" or (count == 1 and nodes[0].get("a",{}).get("name") == "valueOf"):
						return ["removeValue","bool",t]
		if key in ["Deque","ArrayDeque","LinkedList"] and m in ["pollLast","pollFirst","peekLast","peekFirst","getFirst","getLast"]:
			return [m,t]
		if key not in ["ArrayList","List"] and m in ["get","set","indexOf"]:
			return []
		if key not in ["ArrayDeque","Queue","Deque","LinkedList","PriorityQueue"] and m in ["push","poll","peek","offer","addFirst","addLast","removeFirst","removeLast","pop"]:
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
		var seq := "IEnumerable<%s>" % t
		if key == "PriorityQueue":
			if m == "enqueue" and args.size() == 2:
				return ["enqueuePriority","void",t,args[1]]
			if m in ["dequeue","peek"]:
				return [m,t]
		if m == "unionWith" and key == "HashSet":
			return [m,"void",seq]
		if key == "List":
			match m:
				"sort":
					if count == 1:
						return [m,"void","Func<%s,%s,int>" % [t,t]]
				"insert": return ["insertAt","void","int",t]
				"addRange": return ["addAll","void",seq]
				"removeAll": return [m,"int",predicate]
				"exists": return ["any","bool",predicate]
				"find": return ["firstDefault",t,predicate]
				"forEach": return [m,"void","Action<%s>" % t]
		match m:
			"thenBy","thenByDescending": return [m,seq,selector]
			"select","where":
				if count == 1 and nodes[0].get("names",[]).size() == 2:
					return ["map" if m == "select" else "filter","infer" if m == "select" else seq,"Func<%s,int,%s>" % [t,"*" if m == "select" else "bool"]]
			"toDictionary": return [m,"infer",selector] if count == 1 else [m,"infer",selector,selector]
			"groupBy","selectMany": return [m,"infer",selector]
			"average": return [m,"double"] if count == 0 else [m,"double","Func<%s,double>" % t]
			"distinct": return [m,seq]
			"concat": return ["concatSeq",seq,seq]
			"sequenceEqual": return [m,"bool",seq]
			"skip","take": return [m,seq,"int"]
			"chunk": return [m,"IEnumerable<%s[]>" % t,"int"]
			"aggregate": return ["reduce",t,"Func<%s,%s,%s>" % [t,t,t]] if count == 1 else ["reduce",t,t,"Func<%s,%s,%s>" % [t,t,t]]
			"minBy","maxBy": return [m,t,selector]
			"last","firstOrDefault","lastOrDefault":
				var op := m.replace("OrDefault","Default")
				return [op,t] if count == 0 else [op,t,predicate]
			"reverse":
				if key != "List":
					return ["reversedSeq",seq]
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
		"mapOf": return "Map<%s,%s>" % [t,a[1].ty]
		"repeatValue": return "IEnumerable<%s>" % t
		"streamOf": return n.obj+"<"+t+">"
		"of","ofNullable":
			if n.obj in ["List","Arrays"] and root(t) == "[]" and first(t) not in NUM:
				return "List<"+first(t)+">"
			return ("Optional" if n.obj == "Optional" else "List") + "<" + t + ">"
		"arrayStream": return ("IntStream" if first(t) == "int" else "Stream")+"<"+first(t)+">"
	var ret: String = a[0].get("result",params(t).back() if not params(t).is_empty() else "")
	match n.op:
		"mapToInt": return "IntStream<int>"
		"map": return ("Stream" if java else "IEnumerable") + "<" + ret + ">"
		"andThen": return "Function<%s,%s>" % [first(n.obj),ret]
		"groupBy": return "IEnumerable<Grouping<%s,%s>>" % [first(n.obj),ret]
		"toDictionary": return "Dictionary<%s,%s>" % [ret,a[1].result if a.size() == 2 else first(n.obj)]
		"selectMany","flatMap":
			return ("Stream" if java else "IEnumerable")+"<"+first(ret)+">" if root(ret) in LIST+["[]"] else ""
		"collect": return params(t)[1] if params(t).size() == 2 else ""
		"groupingBy": return "Collector<%s,Map<%s,%s>>" % [n.item,ret,"long" if a.size() == 2 else "List<"+n.item+">"]
		"toMap": return "Collector<%s,Map<%s,%s>>" % [n.item,ret,a[1].result]
		"optionalMap": return "Optional<" + ret + ">"
	return ret

func stream_method(m: String,t: String,obj: String,count: int) -> Array:
	var primitive := root(obj) == "IntStream"
	var selector := "Func<%s,*>" % t
	var predicate := "Func<%s,bool>" % t
	var comparator := "Comparator<%s>" % t
	match m:
		"filter","takeWhile": return [m,obj,predicate]
		"map","mapToObj","mapToInt":
			var numeric := m == "mapToInt" or (primitive and m == "map")
			return ["mapToInt" if numeric else "map","infer","Func<%s,int>" % t if numeric else selector]
		"flatMap": return [m,"infer",selector]
		"limit","skip": return [m,obj,"long"]
		"distinct": return [m,obj]
		"boxed": return ["boxed","Stream<%s>" % t] if primitive else []
		"sum": return [m,t] if primitive else []
		"average": return [m,"Optional<double>"] if primitive else []
		"count": return [m,"long"]
		"toList": return [m,"List<%s>" % t]
		"toArray": return [m,t+"[]"]
		"sorted": return [m,obj] if count == 0 else [m,obj,comparator]
		"forEach": return [m,"void","Action<%s>" % t]
		"findFirst": return [m,"Optional<%s>" % t]
		"anyMatch","allMatch": return ["any" if m == "anyMatch" else "all","bool",predicate]
		"max","min": return [m,"Optional<%s>" % t] if primitive else [m,"Optional<%s>" % t,comparator]
		"reduce":
			var fn := "Func<%s,%s,%s>" % [t,t,t]
			return [m,t,t,fn] if count == 2 else [m,"Optional<%s>" % t,fn]
		"collect": return [m,"infer","Collector<%s>" % t]
	return []


func collector(m: String,t: String,count: int) -> Array:
	var selector := "Func<%s,*>" % t
	match m:
		"joining": return [m,"Collector<%s,string>" % t] if count == 0 else [m,"Collector<%s,string>" % t,"string"]
		"counting": return [m,"Collector<%s,long>" % t]
		"toList": return [m,"Collector<%s,List<%s>>" % [t,t]]
		"groupingBy": return [m,"infer",selector] if count == 1 else [m,"infer",selector,"Collector<%s>" % t]
		"toMap": return [m,"infer",selector,selector]
		"partitioningBy": return [m,"Collector<%s,Map<bool,List<%s>>>" % [t,t],"Func<%s,bool>" % t]
	return []

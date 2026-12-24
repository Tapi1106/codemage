extends "res://scripts/systems/lang/typed_sequences.gd"

func builtin(n: Dictionary,obj: Variant,args: Array) -> Variant:
	var op: String = n.op
	var a: Variant = args[0] if not args.is_empty() else null
	var b: Variant = args[1] if args.size() > 1 else null
	if op.begins_with("array_"):
		return array_method(n,args)
	if n.obj == "Collectors":
		return box(n.ty,{"op":op,"args":args})
	match op:
		"streamOf": return box(n.ty,args)
		"mapOf":
			var map := {}
			for i in range(0,args.size(),2):
				map[unbox(args[i])] = args[i+1]
			return box(n.ty,map)
		"range","rangeClosed","repeatValue":
			var length: int = b if not java else maxi(0,b-a+int(op == "rangeClosed"))
			if not reserve(length):
				return null
			var data := []
			for i in length:
				data.append(copy_value(a) if op == "repeatValue" else wrap32(a+i))
			return box(n.ty,data)
		"iterate":
			var source := box(n.ty,[])
			source.extra = {"seed":a,"fn":b}
			return source
		"andThen":
			return box("$lambda",{"node":{"k":"composition","first":obj,"second":a}})
		"reverseOrder","naturalOrder","comparing","comparingInt":
			return box(n.ty,[[a,-1 if op == "reverseOrder" else 1]])
		"thenComparing": return box(n.ty,obj.d+a.d)
		"reversed": return box(n.ty,obj.d.map(func(p): return [p[0],-p[1]]))
		"iteratorNext": return obj.d.at < obj.d.data.size()
		"iteratorGet":
			if obj.d.at >= obj.d.data.size():
				rt.throw_error("NoSuchElementException","Iterátor je na konci.","No more elements.")
				return null
			obj.d.at += 1
			return obj.d.data[obj.d.at-1]
		"values":
			if n.obj in rt.enum_values:
				return box(n.ty,rt.enum_values[n.obj].duplicate())
		"name": return text(obj)
		"ordinal": return obj.d["$ordinal"]
		"valueOf":
			for value in rt.enum_values[n.obj]:
				if text(value) == text(a):
					return value
			rt.throw_error("IllegalArgumentException","Neznámá hodnota.","Unknown enum value.")
			return null
		"nullableDefault": return obj if obj != null else default_value(n.ty)
		"getType": return box("Type",{"Name":obj.t if obj is Box else n.obj})
		"tryParse":
			var x: Variant = parse_number(text(a),n.obj)
			b[0] = default_value(n.obj) if rt._failed else x
			return not rt.catch_error()
		"printf":
			rt.write(formatted(args))
			return obj
		"formatted": return string_value(formatted([obj]+args))
		"render": return string_value(render(obj,text(a),0))
		"convertInt","valueOfInt": return a if a is int else parse_number(text(a),"int")
		"toStringInt": return string_value(text(a))
		"toBinaryStringInt": return string_value(String.num_int64(a & 4294967295,2))
		"sumInt": return wrap32(a+b)
		"compare": return compare(a,b)
		"compareTo": return compare(obj,a)
		"hash":
			var h := 1
			for arg in args:
				h = wrap32(h*31+(int(arg) if arg is int else bucket(arg,65536)))
			return h
		"objectsEqual": return equal(a,b,true)
		"ignoreCase": return text(obj).to_lower() == text(a).to_lower()
		"isNullOrEmpty": return a == null or text(a).is_empty()
		"isNullOrWhiteSpace": return a == null or text(a).strip_edges().is_empty()
		"character": return character(lower(n.method),text(a))
		"concat": return concat(a)
		"getLength":
			if a in [0,1]:
				return obj.d.size() if a == 0 else obj.width
			bounds()
			return null
		"clone": return box(n.obj,obj.d.duplicate()) if reserve(obj.d.size()) else null
		"hasNextInt","hasNext","nextInt","next","close":
			var available: bool = obj.d.at < obj.d.tokens.size()
			if op == "close":
				return null
			if op in ["hasNextInt","hasNext"]:
				return available and (op == "hasNext" or obj.d.tokens[obj.d.at].is_valid_int())
			if not available:
				rt.throw_error("NoSuchElementException","Chybí vstup.","No more input.")
				return null
			obj.d.at += 1
			var token: String = obj.d.tokens[obj.d.at-1]
			return parse_number(token,"int") if op == "nextInt" else string_value(token)
		"line","print":
			rt.write((text(a) if not args.is_empty() else "") + ("\n" if op == "line" else ""))
			return null
		"read":
			var line: Variant = rt.read_line()
			return string_value(line) if line != null else null
		"str": return concat(a) if n.obj == "String" and a is Box and a.t == "char[]" else string_value(text(a))
		"text": return string_value(text(obj))
		"parse": return parse_number(text(a),n.ty)
		"format": return string_value(formatted(args))
		"equals": return equal(obj,a,true)
		"join":
			var parts := []
			var size := 0
			var delim := text(a)
			for item in items(b):
				var s := text(item)
				size += s.length()+delim.length()
				if size > 16384:
					rt.abort("Výsledek je příliš dlouhý.","Result too long.")
					return null
				parts.append(s)
			return string_value(delim.join(parts))
		"of","ofNullable","optional":
			if n.obj == "Optional":
				if op == "of" and a == null:
					null_error()
				return box(n.ty,[] if a == null else [a])
			if args.size() == 1 and a is Box and a.t.ends_with("[]") and first(a.t) not in NUM:
				return box(n.ty,a.d.duplicate())
			return box(n.ty,args)
		"arrayStream": return box(n.ty,items(a))
		"message": return string_value(obj.d.get("Message","")) if obj is Box and obj.d is Dictionary else ""
	if n.obj == "Math":
		return math_call(op,args,n.ty)
	if obj is Vector2:
		match op:
			"length": return obj.length()
			"normalized": return obj.normalized()
			"scale":
				if numeric(a):
					return obj * number(a)
		if a is Vector2:
			match op:
				"dot": return obj.dot(a)
				"add": return obj + a
				"sub": return obj - a
		null_error()
		return null
	if n.obj == "string" or n.obj == "StringBuilder":
		return string_call(op,obj,a,b)
	if op == "sort" and not obj is Box:
		obj = a
	if not obj is Box:
		null_error()
		return null
	if obj.d is Dictionary:
		return map_call(n,obj,args)
	if root(obj.t) == "Optional":
		match op:
			"ifPresent":
				if not obj.d.is_empty():
					rt.invoke_lambda(a,[obj.d[0]])
				return null
			"isPresent": return not obj.d.is_empty()
			"isEmpty": return obj.d.is_empty()
			"orElse": return a if obj.d.is_empty() else obj.d[0]
			"optionalGet":
				if not obj.d.is_empty():
					return obj.d[0]
				rt.throw_error("NoSuchElementException","Optional je prázdný.","Optional is empty.")
				return null
			"optionalMap","optionalFilter":
				if obj.d.is_empty():
					return obj
				var value: Variant = rt.invoke_lambda(a,[obj.d[0]])
				if op == "optionalFilter":
					return obj if value else box(n.ty,[])
				return box(n.ty,[value] if value != null else [])
	if obj.d is Array:
		return sequence(n,obj,args)
	rt.abort("Chybná metoda.","Invalid method.")
	return null


func map_call(n: Dictionary,obj: Box,args: Array) -> Variant:
	var d: Dictionary = obj.d
	var k: Variant = unbox(args[0]) if not args.is_empty() else null
	var old: Variant = d.get(k)
	match n.op:
		"getKey": return d.get("Key")
		"getValue": return d.get("Value")
		"get": return old
		"mapDefault": return d.get(k,default_value(n.ty))
		"firstKey","lastKey":
			var sorted := keys(obj)
			if sorted.is_empty():
				rt.throw_error("NoSuchElementException","Mapa je prázdná.","Empty map.")
				return null
			return sorted[0] if n.op == "firstKey" else sorted[-1]
		"computeIfAbsent":
			if old == null:
				old = rt.invoke_lambda(args[1],[args[0]])
				if old != null:
					d[k] = old
			return old
		"getOrDefault": return d.get(k,args[1])
		"containsKey": return d.has(k)
		"tryGetValue":
			args[1][0] = d.get(k,default_value(n.args[1].ty))
			rt.trace_value(n.args[1],n.args[1].name,args[1][0],n.args[1].get("decl",false))
			return d.has(k)
		"size": return d.size()
		"isEmpty": return d.is_empty()
		"clear": d.clear()
		"remove":
			var removed := d.erase(k)
			return old if java else removed
		"put","putIfAbsent","merge":
			if n.op == "putIfAbsent" and old != null:
				return old
			if not java and d.has(k):
				rt.throw_error("ArgumentException","Klíč už existuje.","Key already exists.")
				return null
			var v: Variant = args[1]
			if n.op == "merge" and old != null:
				v = rt.invoke_lambda(args[2],[old,v])
			if n.op == "merge" and v == null:
				d.erase(k)
			else:
				d[k] = copy_value(v)
			return v if n.op == "merge" else old
		"keySet": return box(n.ty,keys(obj))
		"values": return box(n.ty,keys(obj).map(func(key): return d[key]))
		"entrySet": return box(n.ty,items(obj))
	return null

func sequence(n: Dictionary,obj: Box,args: Array) -> Variant:
	var data: Array = obj.d
	var a: Variant = args[0] if not args.is_empty() else null
	var op: String = n.op
	if java and root(obj.t) in ["Stream","IntStream"]:
		if obj.consumed:
			rt.throw_error("IllegalStateException","Proud už byl použitý.","Stream already used.")
			return null
		obj.consumed = true
	if op in ["stream","map","mapToInt","filter","sorted","orderBy","orderByDescending","thenBy","thenByDescending","limit","take","skip","takeWhile","boxed"]:
		return query(n,obj,a)
	if obj.source != null or (obj.extra is Dictionary and obj.extra.has("seed")):
		data = materialize(obj,op in ["first","findFirst","firstDefault"] and args.is_empty())
		if rt._failed:
			return null
		obj = box(n.obj,data)
	if java and root(obj.t) == "List" and op in ["add","remove","set","clear","removeValue","insertAt","addAll","sort","removeIf"]:
		rt.throw_error("UnsupportedOperationException","Tento seznam je jen pro čtení.","This list is read-only.")
		return null
	match op:
		"size": return data.size()
		"isEmpty": return data.is_empty()
		"clear": data.clear()
		"sort": sort_data(data,a)
		"iterator": return box(n.ty,{"at":0,"data":data})
		"insertAt":
			if not a is int or a < 0 or a > data.size():
				bounds(false)
			elif reserve(1):
				data.insert(a,copy_value(args[1]))
		"addAll","unionWith":
			var extra := items(a).duplicate()
			if not reserve(extra.size()):
				return null
			var before := data.size()
			for item in extra:
				if not rt.tick():
					break
				if root(obj.t) not in ["HashSet","TreeSet","LinkedHashSet"] or index_of(data,item) == -1:
					data.append(copy_value(item))
			if root(obj.t) in ["TreeSet","PriorityQueue"]:
				sort_data(data,obj.comparator)
			return data.size() != before
		"removeAll","removeIf":
			var before := data.size()
			var keep := []
			for item in data.duplicate():
				if not rt.tick():
					return null
				if not rt.invoke_lambda(a,[item]):
					keep.append(item)
			data.assign(keep)
			return before != data.size() if java else before-data.size()
		"subList":
			if a < 0 or args[1] > data.size() or args[1] < a:
				bounds(false)
				return null
			return box(n.ty,data.slice(a,args[1])) if reserve(args[1]-a) else null
		"enqueuePriority":
			if obj.extra == null:
				obj.extra = []
			var pos := 0
			while pos < data.size() and rt.tick() and compare(obj.extra[pos],args[1]) <= 0:
				pos += 1
			obj.extra.insert(pos,args[1])
			data.insert(pos,a)
		"reverse": data.reverse()
		"add","addLast","addFirst","push":
			if root(obj.t) in ["HashSet","TreeSet","LinkedHashSet"] and index_of(data,a) >= 0:
				return false
			if not reserve(1):
				return null
			if op in ["addFirst","push"]:
				data.push_front(copy_value(a))
			else:
				data.append(copy_value(a))
			if root(obj.t) in ["TreeSet","PriorityQueue"]:
				sort_data(data,obj.comparator)
			return true
		"get","set","removeAt":
			if not a is int or a < 0 or a >= data.size():
				bounds(false)
				return null
			var prev: Variant = data[a]
			if op == "set":
				data[a] = args[1]
			if op == "removeAt":
				data.remove_at(a)
			return prev
		"pop","peek","poll","dequeue","removeFirst","removeLast","getFirst","getLast","pollFirst","pollLast","peekFirst","peekLast":
			if data.is_empty():
				if not java or not (op.begins_with("poll") or op.begins_with("peek")):
					rt.throw_error("NoSuchElementException" if java else "InvalidOperationException","Kolekce je prázdná.","Collection is empty.")
				return null
			if op in ["peek","getFirst","peekFirst","getLast","peekLast"]:
				return data[-1] if root(obj.t) == "Stack" or op.ends_with("Last") else data[0]
			if op == "pollLast":
				return data.pop_back()
			if op == "dequeue" and obj.extra is Array:
				obj.extra.pop_front()
			return data.pop_back() if op == "removeLast" or root(obj.t) == "Stack" else data.pop_front()
		"contains","indexOf","remove","removeValue":
			if op == "remove" and java and root(obj.t) in ["ArrayList","List"]:
				if a is int and a >= 0 and a < data.size():
					return data.pop_at(a)
				bounds(false)
				return null
			var i := index_of(data,a)
			if op in ["remove","removeValue"] and i >= 0:
				data.remove_at(i)
			return i if op == "indexOf" else i >= 0
		"toArray","toList":
			if reserve(data.size()):
				return box(n.ty,items(obj).duplicate())
		_:
			return terminal(n,items(obj),args)
	return null

extends "res://scripts/systems/lang/typed_values.gd"


func numeric(x: Variant) -> bool:
	var a: Variant = number(x)
	if a is int or a is float:
		return true
	null_error()
	return false


func fixed(v: Variant,digits: int) -> String:
	if not numeric(v) or digits < 0 or digits > 20:
		rt.abort("Zkontroluj formát čísla.","Check number format.")
		return ""
	var x := float(number(v))
	if not java or not is_finite(x):
		return "%.*f" % [digits,x] if is_finite(x) else text(x)
	# Java Formatter zaokrouhluje poloviny od nuly podle desítkového zápisu.
	var raw := decimal(absf(x))
	var exponent := raw.get_slice("E",1).to_int() if "E" in raw else 0
	var mantissa := raw.get_slice("E",0)
	var point := mantissa.get_slice(".",0).length() + exponent
	var positions := mantissa.replace(".","")
	if point < 1:
		positions = "0".repeat(1-point) + positions
		point = 1
	var cut := point+digits
	positions = positions.rpad(cut+1,"0")
	var rounded := positions.left(cut)
	if positions[cut] >= "5":
		var i := cut-1
		while i >= 0 and rounded[i] == "9":
			rounded[i] = "0"
			i -= 1
		if i >= 0:
			rounded[i] = str(int(rounded[i])+1)
		else:
			rounded = "1" + rounded
			point += 1
	var sign := "-" if x < 0 or (x == 0 and atan2(x,-1.0) < 0) else ""
	return sign + rounded.left(point) + ("." + rounded.substr(point) if digits else "")


func formatted(args: Array) -> String:
	var s := text(args[0])
	var i := 0
	var j := 1
	var result := ""
	while i < s.length():
		if s[i] != "%":
			result += s[i]
			i += 1
			continue
		i += 1
		var digits := 6
		if i < s.length() and s[i] == ".":
			i += 1
			var start := i
			while i < s.length() and s[i].is_valid_int():
				i += 1
			digits = s.substr(start,i-start).to_int()
		if i < s.length() and s[i] in ["%","n"]:
			result += "%" if s[i] == "%" else "\n"
		elif i < s.length() and j < args.size() and s[i] in ["s","d","f"]:
			result += fixed(args[j],digits) if s[i] == "f" else text(args[j])
			j += 1
		else:
			rt.throw_error("IllegalFormatException","Zkontroluj formát výpisu.","Check the output format.")
			return ""
		i += 1
	return result


func property(obj: Variant,name: String) -> Variant:
	if name == "HasValue":
		return obj != null
	if name == "Value" and not obj is Box:
		return obj
	if obj is Vector2:
		return obj.x if name.to_lower() == "x" else obj.y
	if obj is String:
		return unit_count(obj)
	if obj is Box:
		match name:
			"Length","length","Count": return unit_count(obj.d) if obj.d is String else obj.d.size()
			"Keys": return box("Collection",obj.d.keys())
			"Values": return box("Collection",obj.d.values())
			"Key","Value","Message": return obj.d.get(name)
	return null


func method_reference(n: Dictionary,args: Array) -> Variant:
	if args.size() == 2 and n.name == "sum":
		return binary("+",args[0],args[1],"int")
	if args.size() == 1:
		match n.name:
			"intValue": return args[0]
			"length": return unit_count(text(args[0]))
			"toUpperCase": return string_value(text(args[0]).to_upper())
			"toLowerCase": return string_value(text(args[0]).to_lower())
			"parseInt": return parse_number(text(args[0]),"int")
	rt.abort("Neplatný odkaz na metodu.","Invalid method reference.")
	return null


func parse_number(s: String,t: String) -> Variant:
	if not java:
		s = s.strip_edges()
	if t == "double" and s.is_valid_float():
		return s.to_float()
	var valid := s.is_valid_int()
	if valid:
		var digits := s.trim_prefix("-").trim_prefix("+").lstrip("0")
		var limit := "9223372036854775808" if s.begins_with("-") else "9223372036854775807"
		if digits.length() < 19 or (digits.length() == 19 and digits <= limit):
			var x := s.to_int()
			if t == "long" or (x >= -2147483648 and x <= 2147483647):
				return x
	rt.throw_error("NumberFormatException" if java else ("OverflowException" if valid else "FormatException"),"Text nelze převést na číslo.","Cannot parse this number.","Zkontroluj číslice a rozsah.","Check digits and range.")
	return null


func builtin(n: Dictionary,obj: Variant,args: Array) -> Variant:
	var op: String = n.op
	var a: Variant = args[0] if not args.is_empty() else null
	var b: Variant = args[1] if args.size() > 1 else null
	match op:
		"line","print":
			rt.write((text(a) if not args.is_empty() else "") + ("\n" if op == "line" else ""))
			return null
		"read":
			var line: Variant = rt.read_line()
			return string_value(line) if line != null else null
		"str": return string_value(text(a))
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


func math_call(op: String,args: Array,t: String) -> Variant:
	for arg in args:
		if not numeric(arg):
			return null
	var a: Variant = number(args[0])
	var b: Variant = number(args[1]) if args.size() > 1 else 0
	match op:
		"max": return coerce(max(a,b),t)
		"min": return coerce(min(a,b),t)
		"abs": return coerce(abs(a),t)
		"sqrt": return sqrt(a)
		"pow": return pow(a,b)
		"sin": return sin(a)
		"cos": return cos(a)
		"floor": return floorf(a)
		"ceil","ceiling": return ceilf(a)
		"round": return floori(a+0.5) if java else float(fixed(a,0))
	return null


func string_call(op: String,obj: Variant,a: Variant,b: Variant) -> Variant:
	var s := text(obj)
	match op:
		"length": return unit_count(s)
		"isEmpty": return s.is_empty()
		"upper": return obj if s == s.to_upper() else string_value(s.to_upper())
		"lower": return obj if s == s.to_lower() else string_value(s.to_lower())
		"trim": return obj if s == s.strip_edges() else string_value(s.strip_edges())
		"compareTo":
			var other := text(a)
			for i in mini(s.length(),other.length()):
				if s[i] != other[i]:
					return s.unicode_at(i)-other.unicode_at(i)
			return s.length()-other.length()
		"charAt":
			if a is int:
				var pos := char_offset(s,a)
				if pos >= 0 and pos < s.length() and char_offset(s,a+1) >= 0:
					return box("char",s[pos])
		"substring":
			if a is int and (b == null or b is int):
				var start := char_offset(s,a)
				var end := s.length() if b == null else char_offset(s,b if java else a+b)
				if start >= 0 and end >= start:
					return obj if start == 0 and end == s.length() else string_value(s.substr(start,end-start))
		"split":
			var sep := text(a)
			if java and sep == "\\s+":
				sep = " "
				s = s.replace("\t"," ").replace("\n"," ")
			var parts := Array(s.split(sep,not (java and text(a) == "\\s+")))
			if java and s != "":
				while not parts.is_empty() and parts.back() == "":
					parts.pop_back()
			return box("string[]",parts.map(func(p): return string_value(p)))
		"indexOf":
			var at := s.find(text(a))
			return unit_count(s.left(at)) if at >= 0 else -1
		"startsWith": return s.begins_with(text(a))
		"endsWith": return s.ends_with(text(a))
		"contains": return text(a) in s
		"replace":
			var pattern := text(a)
			var replacement := text(b)
			if pattern.is_empty() or s.count(pattern)*replacement.length() > 16384:
				rt.abort("Neplatná náhrada textu.","Invalid text replacement.")
				return null
			return string_value(s.replace(pattern,replacement))
		"append","appendLine":
			if obj is Box:
				var extra := text(a) + ("\n" if op == "appendLine" else "")
				if reserve(extra.length()):
					obj.d += extra
				return obj
	rt.throw_error("StringIndexOutOfBoundsException" if java else "ArgumentOutOfRangeException","Index je mimo text.","Index outside string.")
	return null


func map_call(n: Dictionary,obj: Box,args: Array) -> Variant:
	var d: Dictionary = obj.d
	var k: Variant = unbox(args[0]) if not args.is_empty() else null
	var old: Variant = d.get(k)
	match n.op:
		"getKey": return d.get("Key")
		"getValue": return d.get("Value")
		"get": return old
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

func index_of(data: Array,needle: Variant) -> int:
	for i in data.size():
		if equal(data[i],needle,true):
			return i
	return -1


func less(a: Variant,b: Variant) -> bool:
	a = unbox(a)
	b = unbox(b)
	if (a is int or a is float) and (b is int or b is float):
		return a < b
	if a is String and b is String:
		return a < b
	rt.abort("Tyto hodnoty nelze seřadit.","These values cannot be sorted.")
	return false


# Where/Select i mezikroky streamu čtou kolekci až při průchodu.
func query(n: Dictionary,src: Box,callback: Variant) -> Variant:
	if src.stages.size() >= 64:
		rt.abort("Příliš dlouhý řetězec metod.","Too many chained operations.")
		return null
	var next := box(n.ty,[])
	next.source = src if src.source == null else src.source
	next.stages = src.stages.duplicate()
	if n.op != "stream":
		next.stages.append([n,callback])
	return next


func items(v: Variant) -> Array:
	if v is Box and v.source != null:
		return materialize(v)
	return super.items(v)


func materialize(obj: Box,first_only := false) -> Array:
	var data := super.items(obj.source)
	var start := 0
	for end in range(obj.stages.size()+1):
		var last := end == obj.stages.size()
		if not last and obj.stages[end][0].op not in ["orderBy","orderByDescending","sorted"]:
			continue
		var stage_data := []
		for value in data:
			if not rt.tick():
				return []
			var keep := true
			for i in range(start,end):
				var stage: Array = obj.stages[i]
				var v: Variant = rt.invoke_lambda(stage[1],[value])
				if rt._failed:
					return []
				if stage[0].op == "filter":
					if not v:
						keep = false
						break
				else:
					value = v
			if keep:
				stage_data.append(value)
				if last and first_only:
					break
		if last:
			return stage_data
		var sort: Array = obj.stages[end]
		if sort[0].op == "sorted":
			stage_data.sort_custom(less)
			data = stage_data
		else:
			var sorted: Variant = pipeline(sort[0],stage_data,sort[1])
			if not sorted is Box:
				return []
			data = sorted.d
		start = end+1
	return data


func sequence(n: Dictionary,obj: Box,args: Array) -> Variant:
	var data: Array = obj.d
	var a: Variant = args[0] if not args.is_empty() else null
	var op: String = n.op
	if java and root(obj.t) == "Stream":
		if obj.consumed:
			rt.throw_error("IllegalStateException","Proud už byl použitý.","Stream already used.")
			return null
		obj.consumed = true
	if op in ["stream","map","mapToInt","filter","sorted","orderBy","orderByDescending"]:
		return query(n,obj,a)
	if obj.source != null:
		data = materialize(obj,op == "first" and args.is_empty())
		if rt._failed:
			return null
		obj = box(n.obj,data)
	if java and root(obj.t) == "List" and op in ["add","remove","set","clear"]:
		rt.throw_error("UnsupportedOperationException","Tento seznam je jen pro čtení.","This list is read-only.")
		return null
	match op:
		"size": return data.size()
		"isEmpty": return data.is_empty()
		"clear": data.clear()
		"sort": data.sort_custom(less)
		"reverse": data.reverse()
		"add","addLast","addFirst","push":
			if root(obj.t) == "HashSet" and index_of(data,a) >= 0:
				return false
			if op in ["addFirst","push"]:
				data.push_front(copy_value(a))
			else:
				data.append(copy_value(a))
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
		"pop","peek","poll","dequeue","removeFirst","removeLast":
			if data.is_empty():
				if not java or op not in ["poll","peek"]:
					rt.throw_error("NoSuchElementException" if java else "InvalidOperationException","Kolekce je prázdná.","Collection is empty.")
				return null
			if op == "peek":
				return data[-1] if root(obj.t) == "Stack" else data[0]
			return data.pop_back() if op == "removeLast" or root(obj.t) == "Stack" else data.pop_front()
		"contains","indexOf","remove":
			if op == "remove" and java and root(obj.t) in ["ArrayList","List"]:
				if a is int and a >= 0 and a < data.size():
					return data.pop_at(a)
				bounds(false)
				return null
			var i := index_of(data,a)
			if op == "remove" and i >= 0:
				data.remove_at(i)
			return i if op == "indexOf" else i >= 0
		"toArray","toList":
			if reserve(data.size()):
				return box(n.ty,items(obj).duplicate())
		_:
			return pipeline(n,items(obj),a)
	return null


func pipeline(n: Dictionary,data: Array,callback: Variant) -> Variant:
	var result := []
	var acc: Variant = 0.0 if n.ty == "double" else 0
	var op: String = n.op
	for i in data.size():
		if not rt.tick() or i >= data.size():
			return null
		var item: Variant = data[i]
		var value: Variant = rt.invoke_lambda(callback,[item]) if callback != null else item
		if rt._failed:
			return null
		match op:
			"forEach": pass
			"sum": acc = binary("+",acc,value,n.ty)
			"count":
				if callback == null or value:
					acc += 1
			"first","any":
				if callback == null or value:
					return item if op == "first" else true
			"all":
				if not value:
					return false
			"min","max":
				if i == 0 or (less(value,acc) if op == "min" else less(acc,value)):
					acc = value
			"orderBy","orderByDescending":
				result.append([value,i,item])
	match op:
		"sum","count": return acc
		"all","any": return op == "all"
		"min","max","first":
			if data.is_empty() or op == "first":
				rt.throw_error("InvalidOperationException","Žádný prvek nevyhovuje.","No matching element.")
				return null
			return acc
		"orderBy","orderByDescending":
			result.sort_custom(func(x,y):
				if equal(x[0],y[0],true):
					return x[1] < y[1]
				return less(x[0],y[0]) if op == "orderBy" else less(y[0],x[0]))
			result = result.map(func(x): return x[2])
	return box(n.ty,result)

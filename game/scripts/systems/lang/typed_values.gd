extends "res://scripts/systems/lang/typed_types.gd"
## Hodnoty s identitou mají vlastní obal. Literály textu v Javě zůstávají internované.
class Box extends RefCounted:
	var t: String
	var d: Variant
	var source: Box
	var stages := []
	var consumed := false
	var outer: Box
	var comparator: Box
	var width := 0
	var group_key: Variant
	var extra: Variant

var checked := 0
var java: bool
var rt: RefCounted
var heap: Array[Box] = []
var budget := 100000


func box(t: String,data: Variant) -> Box:
	var obj := Box.new()
	obj.t = t
	obj.d = data
	if data is Array or data is Dictionary:
		heap.append(obj)
	return obj


func release() -> void:
	# Přeruší i cykly mezi objekty nebo zachycenými proměnnými.
	for obj in heap:
		obj.d = null
		obj.source = null
		obj.outer = null
		obj.comparator = null
		obj.group_key = null
		obj.extra = null
		obj.stages.clear()
	heap.clear()
	rt = null


func reserve(count: int) -> bool:
	budget -= maxi(count,1)
	if count < 0 or count > 16384 or budget < 0:
		rt.abort("Program vytváří příliš mnoho dat.","The program creates too much data.")
		return false
	return true


func string_value(s: String) -> Variant:
	if not reserve(s.length()):
		return null
	return box("string",s) if java else s


func unbox(v: Variant) -> Variant:
	return v.d if v is Box and v.t in ["string","char"] else v


func number(v: Variant) -> Variant:
	if v is Box and v.t == "float":
		return v.d
	if v is Box and v.t == "decimal":
		return v.d[0]
	if v is Box and v.t == "char":
		return v.d.unicode_at(0) if not v.d.is_empty() else 0
	return v


func instance_of(v: Variant,t: String) -> bool:
	if v == null:
		return false
	if t == "object":
		return true
	if v is Box:
		return t == v.t or t in rt.classes.get(root(v.t),{}).get("lineage",[])
	return (v is int and t in ["int","long","short","byte","uint"]) or (v is float and t in ["float","double"]) or (v is String and t == "string") or (v is bool and t == "bool")


func null_error() -> void:
	rt.throw_error("NullPointerException" if java else "NullReferenceException","Hodnota je null.","The value is null.","Nejdřív ověř, že není null.","Check for null first.")


# Godot indexuje kódové body, C# a Java jednotky UTF-16.
func unit_count(s: String) -> int:
	return s.to_utf16_buffer().size() >> 1


func char_offset(s: String,offset: int) -> int:
	if offset < 0:
		return -1
	if unit_count(s) == s.length():
		return offset if offset <= s.length() else -1
	var pos := 0
	for i in s.length():
		if pos == offset:
			return i
		pos += 2 if s.unicode_at(i) > 65535 else 1
		if pos > offset:
			rt.abort("Index rozděluje znak na dvě části.","The index splits a surrogate pair.")
			return -1
	return s.length() if pos == offset else -1


func bounds(array := true) -> void:
	var kind := "ArrayIndexOutOfBoundsException" if java else "IndexOutOfRangeException"
	if not array:
		kind = "IndexOutOfBoundsException" if java else "ArgumentOutOfRangeException"
	rt.throw_error(kind,"Index je mimo rozsah.","Index out of range.","Indexy začínají nulou.","Indices start at zero.")


func default_value(t: String,depth := 0) -> Variant:
	match t:
		"byte","uint","short","int","long","Element","Event","Target": return 0
		"double": return 0.0
		"char": return box("char","")
		"bool": return false
	if rt.classes.get(t,{}).get("k") == "struct":
		if depth > 16 or not reserve(1):
			rt.abort("Struktura se vnořuje do sebe.","Recursive struct.")
			return null
		var data := {}
		for f in rt.classes[t].fields.values():
			if rt._failed:
				break
			data[f.name] = default_value(f.ty,depth+1)
		return box(t,data)
	return null


func copy_value(v: Variant,depth := 0) -> Variant:
	if not v is Box or rt.classes.get(v.t,{}).get("k") != "struct":
		return v
	if depth > 16 or not reserve(1):
		rt.abort("Struktura je příliš hluboká.","Struct nested too deeply.")
		return null
	var data := {}
	for key in v.d:
		data[key] = copy_value(v.d[key],depth+1)
	return box(v.t,data)


func coerce(v: Variant,t: String) -> Variant:
	if rt._failed or v == null:
		return null
	if t.ends_with("?"):
		t = t.left(-1)
	if t == "decimal" and v is Box and v.t == "decimal":
		return v
	if t in NUM:
		var x: Variant = number(v)
		if x is int or x is float:
			if checked and t == "int" and (x < -2147483648 or x > 2147483647):
				rt.throw_error("OverflowException","Přetečení celého čísla.","Integer overflow.")
				return null
			match t:
				"decimal": return box(t,[float(x),0])
				"float": return box(t,PackedFloat32Array([x])[0])
				"byte": return ((int(x)+128)&255)-128 if java else int(x)&255
				"short": return ((int(x)+32768)&65535)-32768
				"uint": return int(x)&4294967295
				"double": return float(x)
				"long": return int(x)
				"int":
					if java and x is float:
						return int(clampf(x,-2147483648,2147483647)) if not is_nan(x) else 0
					return wrap32(int(x))
				"char":
					var c := int(x) & 65535
					if c >= 55296 and c <= 57343:
						rt.abort("Neplatný znak.","Invalid character.")
						return null
					return box("char",String.chr(c) if c else "")
		rt.abort("Očekávám číslo.","Expected a number.")
		return null
	return copy_value(v)


func wrap32(x: int) -> int:
	return ((x + 2147483648) & 4294967295) - 2147483648


func from_game(v: Variant,t: String,depth := 0) -> Variant:
	if depth > 24 or rt._failed:
		rt.abort("Příliš hluboké vnoření dat.","Input nested too deeply.")
		return null
	if v == null:
		return null
	if t == "char" and v is String and v.length() == 1:
		return box("char",v)
	if t == "string" and v is String:
		return string_value(v)
	if t in GAME and v is Dictionary:
		var data := {}
		for key in GAME[t]:
			var ty: String = GAME[t][key]
			data[key] = from_game(v.get(key,default_value(ty)),ty,depth+1)
		return box(t,data)
	var p := params(t)
	if v is Array and not p.is_empty() and reserve(v.size()):
		var data := []
		for item in v:
			data.append(from_game(item,p[0],depth+1))
			if rt._failed:
				break
		return box(t,data)
	if v is Dictionary and root(t) in MAP and p.size() == 2 and reserve(v.size()):
		var data := {}
		for key in v:
			data[unbox(from_game(key,p[0],depth+1))] = from_game(v[key],p[1],depth+1)
			if rt._failed:
				break
		return box(t,data)
	if v is Dictionary and t in rt.classes:
		var data := {}
		for f in rt.classes[t].fields.values():
			data[f.name] = from_game(v.get(f.name),f.ty,depth+1)
		return box(t,data)
	if (t in ["World","Mage","Enemy","Familiar"] and (not v is Object or v.get("kind") != t)) or (t == "bool" and not v is bool) or (t == "string" and not v is String):
		rt.abort("Nesprávný typ argumentu.","Wrong argument type.")
		return null
	return coerce(v,t)


func to_game(v: Variant,depth := 0) -> Variant:
	if rt._failed:
		return null
	if not v is Box:
		return v.id if v is Object else v
	if depth > 24 or not reserve(1):
		rt.abort("Výsledek se odkazuje sám na sebe.","The result refers to itself.")
		return null
	if v.d is Array:
		var result := []
		for item in items(v):
			if rt._failed or not reserve(1):
				break
			result.append(to_game(item,depth+1))
		return result
	if v.d is Dictionary:
		if v.t == "$lambda":
			rt.abort("Funkci nelze předat hře.","Cannot return a function to the game.")
			return null
		var result := {}
		for key in v.d:
			if rt._failed or not reserve(1):
				break
			result[key] = to_game(v.d[key],depth+1)
		return result
	return v.d


func equal(a: Variant,b: Variant,content := false,depth := 0) -> bool:
	if depth > 20:
		return false
	if content or not java:
		a = unbox(a)
		b = unbox(b)
	if a is Box and b is Box and a.t == b.t:
		if a == b:
			return true
		if a.t == "char":
			return a.d == b.d
		var idx: int = rt.classes.get(root(a.t),{}).get("methods",{}).get("equals" if java else "Equals",-1)
		if content and idx >= 0 and rt.funcs[idx].params.size() == 1:
			return bool(rt.invoke(idx,[b],a))
		if (content or not java) and rt.classes.get(a.t,{}).get("k") == "record":
			for key in a.d:
				if not rt.tick() or not equal(a.d[key],b.d.get(key),true,depth+1):
					return false
			return true
	if (a is int or a is float) and (b is int or b is float):
		return a == b
	return typeof(a) == typeof(b) and a == b


# Plná přesnost JSON zachová nejkratší zápis s návratem ke stejnému double.
# Jazyky se liší v mezích pro exponent, jeho znaménku a koncovém .0.
func decimal(value: float) -> String:
	var raw := JSON.stringify(value,"",true,true).to_lower()
	var sign := "-" if raw.begins_with("-") or (value == 0 and atan2(value,-1.0) < 0) else ""
	var significand := raw.trim_prefix("-").get_slice("e",0)
	var digits := significand.replace(".","").lstrip("0").rstrip("0")
	if digits == "":
		return sign + ("0.0" if java else "0")
	var exponent := raw.get_slice("e",1).to_int() if "e" in raw else 0
	exponent += significand.get_slice(".",0).length() - 1
	var all_digits := significand.replace(".","")
	exponent -= all_digits.length() - all_digits.lstrip("0").length()
	if exponent < (-3 if java else -4) or exponent >= (7 if java else 17):
		var fraction := digits.substr(1)
		if java and fraction == "":
			fraction = "0"
		var exp_text := str(exponent) if java else ("%+03d" % exponent)
		return sign + digits[0] + ("." + fraction if fraction != "" else "") + "E" + exp_text
	var point := exponent+1
	if point <= 0:
		return sign + "0." + "0".repeat(-point) + digits
	if point >= digits.length():
		return sign + digits + "0".repeat(point-digits.length()) + (".0" if java else "")
	return sign + digits.left(point) + "." + digits.substr(point)


func text(v: Variant,depth := 0) -> String:
	if depth > 16 or rt._failed:
		return "..."
	if v == null:
		return "null" if java else ""
	if v is bool:
		return str(v) if java else ("True" if v else "False")
	if v is float:
		if is_nan(v):
			return "NaN"
		if is_inf(v):
			return "Infinity" if v > 0 else "-Infinity"
		return decimal(v)
	if v is Box:
		if v.t == "float":
			for digits in range(1,10):
				var scale := pow(10,digits-1-floor(log(absf(v.d))/log(10))) if v.d != 0 and is_finite(v.d) else 1.0
				var x := roundf(v.d*scale)/scale
				if PackedFloat32Array([x])[0] == v.d:
					return decimal(x)
			return text(v.d)
		if v.t == "decimal":
			return "%.*f" % [v.d[1],v.d[0]]
		if v.d is String:
			return v.d
		if root(v.t) == "Optional":
			return "Optional.empty" if v.d.is_empty() else "Optional["+text(v.d[0],depth+1)+"]"
		if v.d is Dictionary and v.d.has("$name"):
			return v.d["$name"]
		var idx: int = rt.classes.get(root(v.t),{}).get("methods",{}).get("toString" if java else "ToString",-1)
		if idx >= 0 and rt.funcs[idx].params.is_empty():
			return text(rt.invoke(idx,[],v),depth+1)
		if rt.classes.get(v.t,{}).get("k") == "record":
			var fields := []
			for key in v.d:
				if not rt.tick():
					break
				fields.append(key + ("=" if java else " = ") + text(v.d[key],depth+1))
			return v.t + ("[" if java else " { ") + ", ".join(fields) + ("]" if java else " }")
		if v.d is Array or root(v.t) in MAP:
			var map := root(v.t) in MAP
			var parts := []
			for item in (keys(v) if map else items(v)):
				if not rt.tick():
					break
				var part := text(item,depth+1)
				if map:
					part += "=" + text(v.d[item],depth+1)
				if not reserve(part.length()):
					break
				parts.append(part)
			return ("{" if map else "[") + ", ".join(parts) + ("}" if map else "]")
		return v.t
	return str(v)


func bucket(key: Variant,capacity: int) -> int:
	key = unbox(key)
	var h := 0
	if key is int:
		h = key
	elif key is String:
		for i in key.length():
			h = (31*h + key.unicode_at(i)) & 4294967295
	return (h ^ ((h & 4294967295) >> 16)) & (capacity-1)


func ordered(data: Array) -> Array:
	var capacity := 16
	while data.size()*4 > capacity*3:
		capacity *= 2
	var bins := {}
	for key in data:
		var i := bucket(key,capacity)
		if not i in bins:
			bins[i] = []
		bins[i].append(key)
	var indices := bins.keys()
	indices.sort()
	var result := []
	for i in indices:
		result.append_array(bins[i])
	return result


func keys(v: Box) -> Array:
	var result: Array = v.d.keys()
	if root(v.t) == "TreeMap":
		result.sort()
	elif java and root(v.t) in ["HashMap","Map"]:
		return ordered(result)
	return result


func items(v: Variant) -> Array:
	if v == null:
		null_error()
		return []
	if v is String:
		var data := []
		for s in v:
			data.append(box("char",s))
		return data
	if v is Box:
		if v.t == "string":
			return items(v.d)
		var methods: Dictionary = rt.classes.get(root(v.t),{}).get("methods",{})
		if methods.has("iterator"):
			var it: Variant = rt.invoke(methods.iterator,[],v,true)
			if not it is Box:
				return []
			var ops: Dictionary = rt.classes.get(root(it.t),{}).get("methods",{})
			if not ops.has("hasNext") or not ops.has("next"):
				rt.abort("Chybí metody iterátoru.","Missing iterator methods.")
				return []
			var result := []
			while rt.tick() and rt.invoke(ops.hasNext,[],it) and reserve(1):
				result.append(rt.invoke(ops.next,[],it))
			return result
		if root(v.t) in MAP:
			var data := []
			for k in keys(v):
				data.append(box("Entry",{"Key":k,"Value":v.d[k]}))
			return data
		if v.d is Array:
			if root(v.t) == "Stack":
				var data: Array = v.d.duplicate()
				data.reverse()
				return data
			if java and root(v.t) == "HashSet":
				return ordered(v.d)
			return v.d
	rt.abort("Očekávám kolekci.","Expected a collection.")
	return []


func binary(op: String,a: Variant,b: Variant,t: String,constant := false) -> Variant:
	if rt._failed:
		return null
	if op == "+" and t == "string":
		var s := text(a) + text(b)
		return s if constant and reserve(s.length()) else string_value(s)
	var places := 0
	if t == "decimal":
		var left: int = a.d[1] if a is Box and a.t == "decimal" else 0
		var right: int = b.d[1] if b is Box and b.t == "decimal" else 0
		places = mini(28,left+right if op == "*" else maxi(left,right))
	a = number(a)
	b = number(b)
	if op in ["==","!="]:
		return equal(a,b) == (op == "==")
	if a == null or b == null:
		if not java and op in ["<",">","<=",">="]:
			return false
		null_error()
		return null
	if a is bool and b is bool:
		match op:
			"&","&&": return a and b
			"|","||": return a or b
			"^": return a != b
	if not (a is int or a is float) or not (b is int or b is float):
		rt.abort("Neplatné operandy.","Invalid operands.")
		return null
	var value: Variant
	match op:
		"<": return a < b
		">": return a > b
		"<=": return a <= b
		">=": return a >= b
		"+": value = a+b
		"-": value = a-b
		"*": value = a*b
		"/","%":
			if a is float or b is float:
				if b == 0:
					return NAN if a == 0 or op == "%" else (INF if a > 0 else -INF)
				value = float(a)/b if op == "/" else fmod(a,b)
				return coerce(value,t)
			if b == 0:
				rt.throw_error("ArithmeticException" if java else "DivideByZeroException","/ by zero" if java else "Dělení nulou.","/ by zero" if java else "Division by zero.","Zkontroluj dělitele.","Check the divisor.")
				return null
			if b == -1 and a == (-2147483648 if t == "int" else -9223372036854775807-1):
				if not java:
					rt.throw_error("OverflowException","Přetečení při dělení.","Division overflow.")
				return a if op == "/" else 0
			value = a/b if op == "/" else a%b
		_:
			if not a is int or not b is int:
				rt.abort("Bitový operátor potřebuje celá čísla.","Bitwise operators require integers.")
				return null
			var shift: int = b & (63 if t == "long" else 31)
			match op:
				"&": value = a & b
				"|": value = a | b
				"^": value = a ^ b
				"<<": value = a << shift
				">>": value = a >> shift
				">>>": value = ((a >> 1) & 9223372036854775807) >> (shift-1) if t == "long" and shift else ((a & 4294967295) >> shift if t == "int" else a)
	return box(t,[value,places]) if t == "decimal" else coerce(value,t)

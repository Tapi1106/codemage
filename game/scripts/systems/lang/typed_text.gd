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
		var left := i < s.length() and s[i] == "-"
		if left:
			i += 1
		var zero := i < s.length() and s[i] == "0"
		var pos := i
		while i < s.length() and s[i].is_valid_int():
			i += 1
		if i-pos > 4:
			rt.abort("Příliš široký výpis.","Output too wide.")
			return ""
		var width := s.substr(pos,i-pos).to_int()
		var digits := 6
		if i < s.length() and s[i] == ".":
			i += 1
			var start := i
			while i < s.length() and s[i].is_valid_int():
				i += 1
			digits = s.substr(start,i-start).to_int()
		if i < s.length() and s[i] in ["%","n"]:
			result += "%" if s[i] == "%" else "\n"
		elif i < s.length() and j < args.size() and s[i] in ["s","d","f","b","c"]:
			var part := fixed(args[j],digits) if s[i] == "f" else text(args[j])
			if s[i] == "b":
				part = str(args[j] != null and not (args[j] is bool and not args[j]))
			if not reserve(maxi(part.length(),width)):
				return ""
			result += part.rpad(width) if left else part.lpad(width,"0" if zero else " ")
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
		if name == "Length" and root(obj.t) == "Matrix":
			return obj.width*obj.d.size()
		if name == "Key" and root(obj.t) == "Grouping":
			return obj.group_key
		match name:
			"Length","length","Count": return unit_count(obj.d) if obj.d is String else obj.d.size()
			"Keys": return box("Collection",obj.d.keys())
			"Values": return box("Collection",obj.d.values())
			"Key","Value","Message","ParamName","Name": return obj.d.get(name)
	return null


func method_reference(n: Dictionary,args: Array) -> Variant:
	if args.size() == 2 and n.name == "sum":
		return binary("+",args[0],args[1],"int")
	if args.size() == 2 and n.name == "compare":
		return compare(args[0],args[1])
	if args.size() == 1:
		match n.name:
			"println","print":
				rt.write(text(args[0])+("\n" if n.name == "println" else ""))
				return null
			"stream": return box(n.result,items(args[0]))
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
		"round":
			if java:
				return floori(a+0.5)
			if b < 0 or b > 15:
				rt.throw_error("ArgumentOutOfRangeException","Počet míst je mimo rozsah.","Digits out of range.")
				return null
			var factor := pow(10,b)
			var x := float(a)*factor
			if x-floorf(x) == 0.5:
				return (floorf(x)+fposmod(floorf(x),2.0))/factor
			return roundf(x)/factor
		"clamp": return coerce(clamp(a,b,number(args[2])),t)
		"floorMod":
			if b == 0:
				rt.throw_error("ArithmeticException","/ by zero","/ by zero")
				return null
			return ((a%b)+b)%b
		"addExact","multiplyExact","subtractExact":
			var x: int = a+b if op == "addExact" else (a*b if op == "multiplyExact" else a-b)
			if x != wrap32(x):
				rt.throw_error("ArithmeticException","integer overflow","integer overflow")
			return x
	return null


func string_call(op: String,obj: Variant,a: Variant,b: Variant) -> Variant:
	var s := text(obj)
	match op:
		"length": return unit_count(s)
		"strip": return string_value(s.strip_edges())
		"trimStart": return string_value(s.strip_edges(true,false))
		"trimEnd": return string_value(s.strip_edges(false,true))
		"isBlank": return s.strip_edges().is_empty()
		"lastIndexOf": return s.rfind(text(a))
		"repeat":
			if a is int and a >= 0 and a <= 16384 and reserve(s.length()*a):
				return string_value(s.repeat(a))
		"toCharArray","reverseChars","chars","builderReverse":
			if not reserve(s.length()):
				return null
			var chars := items(s)
			if op == "chars":
				return box("IntStream<int>",chars.map(number))
			if op != "toCharArray":
				chars.reverse()
			if op == "builderReverse":
				obj.d = text(concat(box("char[]",chars)))
				return obj
			return box("char[]",chars)
		"padLeft","padRight":
			var pad := " " if b == null else text(b)
			if a is int and reserve(a):
				return string_value(s.lpad(a,pad) if op == "padLeft" else s.rpad(a,pad))
		"insert":
			if a is int and a >= 0 and a <= s.length() and reserve(text(b).length()):
				var updated := s.insert(a,text(b))
				if obj is Box and obj.t == "StringBuilder":
					obj.d = updated
					return obj
				return string_value(updated)
		"removeText":
			if a is int and a >= 0 and a <= s.length() and (b == null or (b >= 0 and a+b <= s.length())):
				return string_value(s.left(a) if b == null else s.erase(a,b))
		"builderClear":
			obj.d = ""
			return obj
		"setLength":
			builder_length(obj,a)
			return null
		"setCharAt","deleteCharAt":
			if a is int and a >= 0 and a < s.length():
				obj.d = s.erase(a,1)
				if op == "setCharAt":
					obj.d = obj.d.insert(a,text(b))
				return obj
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


func render(v: Variant,spec: String,width: int) -> String:
	var s := text(v)
	var arg := spec.substr(1) if not spec.is_empty() else ""
	if spec.begins_with("F") or spec.begins_with("0."):
		s = fixed(v,arg.length()-1 if spec.begins_with("0.") else int(arg))
	elif spec.begins_with("D") and arg.length() <= 3:
		s = ("-" if s.begins_with("-") else "") + s.trim_prefix("-").lpad(int(arg),"0")
	return s.lpad(width) if width > 0 else s.rpad(-width)


func builder_length(obj: Box,size: int) -> void:
	if size < 0 or size > obj.d.length():
		rt.throw_error("ArgumentOutOfRangeException","Neplatná délka.","Invalid length.")
		return
	obj.d = obj.d.left(size)


func scanner() -> Box:
	return box("Scanner",{"at":0,"tokens":Array(rt._input.replace("\n"," ").replace("\t"," ").split(" ",false))})


func concat(obj: Variant) -> Variant:
	var result := ""
	for item in items(obj):
		if not rt.tick():
			return null
		result += text(item)
		if result.length() > 16384:
			rt.abort("Text je příliš dlouhý.","String too long.")
			return null
	return string_value(result)

func character(method: String,s: String) -> Variant:
	var digit := s.is_valid_int()
	var letter := s.to_upper() != s.to_lower()
	match method:
		"isDigit": return digit
		"isLetter": return letter
		"isLetterOrDigit": return digit or letter
		"isWhiteSpace","isWhitespace": return s.strip_edges().is_empty()
		"isUpper": return letter and s.to_upper() == s
		"isLower": return letter and s.to_lower() == s
		"toUpper","toUpperCase": return box("char",s.to_upper())
		"toLower","toLowerCase": return box("char",s.to_lower())
		"getNumericValue": return int(s) if digit else -1
	return null


func compare(a: Variant,b: Variant) -> int:
	if equal(a,b,true):
		return 0
	if a is Box and root(a.t) in rt.classes:
		var idx: int = rt.classes[root(a.t)].methods.get("compareTo" if java else "CompareTo",-1)
		if idx >= 0 and rt.funcs[idx].params.size() == 1:
			var result: Variant = rt.invoke(idx,[b],a)
			return result if result is int else 0
	return -1 if less(a,b) else 1


func less(a: Variant,b: Variant) -> bool:
	a = unbox(a)
	b = unbox(b)
	if (a is int or a is float) and (b is int or b is float):
		return a < b
	if a is String and b is String:
		return a < b
	rt.abort("Tyto hodnoty nelze seřadit.","These values cannot be sorted.")
	return false

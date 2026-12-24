extends "res://scripts/systems/lang/c_memory.gd"
const Format := preload("res://scripts/systems/lang/c_format.gd")
var input_bytes := PackedByteArray()

# Implementuje vyhodnocení funkcí včetně komparátoru qsort.
func invoke(_id: int, _args: Array, _node: Dictionary) -> Variant:
	return 0


func library(name: String, args: Array, node: Dictionary) -> Variant:
	var a: Variant = args[0] if args else 0
	var b: Variant = args[1] if args.size() > 1 else 0
	var c: Variant = args[2] if args.size() > 2 else 0
	match name:
		"malloc": return alloc(a,"heap")
		"calloc":
			@warning_ignore("integer_division")
			if a < 0 or b < 0 or (b and a > MAX_BYTES/b):
				rt.abort("Příliš velká alokace.","Allocation too large.")
				return 0
			return alloc(a*b,"heap",true)
		"realloc":
			if a and not a in heap:
				release(a)
				return 0
			var p := alloc(b,"heap")
			if a and p:
				copy(p,a,mini(b,blocks[a >> 32].n))
				release(a)
			return p
		"free": release(a)
		"memset":
			fill(a,b,c)
			return a
		"memcpy":
			if absi(a-b) < c and c > 0:
				rt.abort("Oblasti pro memcpy se překrývají.","Overlapping memcpy ranges.")
			else:
				copy(a,b,c)
			return a
		"qsort": sort_array(a,b,c,args[3])
		"assert":
			if not a:
				rt.abort("Podmínka assert neplatí.","Assertion failed.")
		"exit":
			exited = true
			status = a
		"abs":
			if a == -2147483648:
				overflow("int")
			return absi(a)
		"sqrt": return coerce(sqrt(a),"double")
		"pow": return coerce(pow(a,b),"double")
		"fabs": return absf(a)
		"floor": return floorf(a)
		"ceil": return ceilf(a)
		"isdigit": return int(a >= 48 and a <= 57)
		"isalpha": return int((a >= 65 and a <= 90) or (a >= 97 and a <= 122))
		"isspace": return int(a == 32 or (a >= 9 and a <= 13))
		"toupper": return a-32 if a >= 97 and a <= 122 else a
		"tolower": return a+32 if a >= 65 and a <= 90 else a
		"strlen": return c_bytes(a).size()
		"strcmp","strncmp":
			var limit: int = c if name == "strncmp" else MAX_BYTES+1
			var x := c_bytes(a,limit)
			var y := c_bytes(b,limit)
			for i in maxi(x.size(),y.size()):
				var diff := (x[i] if i < x.size() else 0)-(y[i] if i < y.size() else 0)
				if diff:
					return diff
			return 0
		"strcpy","strcat","strncpy":
			var limited := name == "strncpy"
			var bytes := c_bytes(b,c if limited else MAX_BYTES+1)
			var p: int = a + (c_bytes(a).size() if name == "strcat" else 0)
			var n: int = c if limited else bytes.size()+1
			if valid(p,n,true):
				if absi(p-b) < mini(n,bytes.size()+1):
					rt.abort("Oblasti textů se překrývají.","String buffers overlap.")
					return 0
				bytes.resize(n)
				put_bytes(p,bytes)
			return a
		"strchr","strstr":
			var bytes := c_bytes(a)
			var pos := -1
			if name == "strchr":
				bytes.append(0)
				pos = bytes.find(b & 255)
			else:
				var needle := c_bytes(b)
				pos = bytes.get_string_from_ascii().find(needle.get_string_from_ascii()) if needle else 0
			return a+pos if pos >= 0 else 0
		"atoi","strtol":
			var parsed := parse_int(c_bytes(a).get_string_from_ascii(),10 if name == "atoi" else c)
			if name == "strtol" and b:
				store_at(b,"char*",a + parsed.end)
			return checked(parsed.value,"int") if name == "atoi" else parsed.value
		"printf","snprintf":
			if not node.has("format"):
				rt.abort("Použij přímé volání printf.","Call printf directly.")
				return 0
			return output(name,args,node.format)
		"puts":
			var text := c_string(a)+"\n"
			rt.write(text)
			return text.length()
		"putchar":
			rt.write(String.chr(a & 255))
			return a & 255
		"getchar":
			if rt._input_at >= rt._input.length():
				return -1
			rt._input_at += 1
			return input_bytes[rt._input_at-1]
		"fgets":
			if c != 1:
				rt.abort("Jako vstup použij stdin.","Use stdin for input.")
				return 0
			if b < 1 or rt._input_at >= rt._input.length():
				return 0
			var start: int = rt._input_at
			while rt._input_at < input_bytes.size() and rt._input_at-start < b-1:
				rt._input_at += 1
				if input_bytes[rt._input_at-1] == 10:
					break
			var bytes := input_bytes.slice(start,rt._input_at)
			bytes.append(0)
			put_bytes(a,bytes)
			return a
		"scanf":
			if not node.has("format"):
				rt.abort("Použij přímé volání scanf.","Call scanf directly.")
				return 0
			return scan(args,node.format)
	return 0


func output(name: String, args: Array, parts: Array) -> int:
	var i := 1 if name == "printf" else 3
	var text := ""
	for part in parts:
		if "text" in part:
			text += part.text
		else:
			var v: Variant = args[i]
			i += 1
			if part.spec == "s":
				v = decode(c_bytes(v,part.prec if part.prec >= 0 else MAX_BYTES+1))
			text += Format.render(part,v)
		if text.length() > rt.MAX_OUTPUT:
			rt.abort("Výstup je příliš dlouhý.","Output too long.")
			return 0
	var bytes := text.to_utf8_buffer()
	var n := bytes.size()
	if name == "printf":
		rt.write(text)
	elif args[1]:
		if args[1] < 0:
			rt.abort("Neplatná délka textu.","Invalid buffer size.")
			return 0
		bytes.resize(mini(n,args[1]-1))
		bytes.append(0)
		put_bytes(args[0],bytes)
	return n


const SPACE := " \t\r\n\v\f"

func parse_int(s: String, base: int) -> Dictionary:
	var i := 0
	while i < s.length() and s[i] in SPACE:
		i += 1
	var negative := i < s.length() and s[i] == "-"
	if i < s.length() and s[i] in "+-":
		i += 1
	if base == 0:
		base = 8 if s.substr(i,1) == "0" else 10
		if s.substr(i,2).to_lower() == "0x":
			base = 16
	if base < 2 or base > 36:
		rt.abort("Základ musí být 0 nebo 2 až 36.","Use base 0 or 2 through 36.")
		return {"value":0,"end":0}
	if base == 16 and s.substr(i,2).to_lower() == "0x" and i+2 < s.length() and s[i+2].to_lower() in "0123456789abcdef":
		i += 2
	var start := i
	var result := 0
	while i < s.length():
		var d := "0123456789abcdefghijklmnopqrstuvwxyz".find(s[i].to_lower())
		if d < 0 or d >= base:
			break
		@warning_ignore("integer_division")
		if result < (MIN_LONG+d+int(not negative))/base:
			overflow("long")
			break
		result = result*base-d
		i += 1
	return {"value":result if negative else -result,"end":i if i > start else 0}


func skip_space() -> void:
	while rt._input_at < rt._input.length() and rt._input[rt._input_at] in SPACE:
		rt._input_at += 1


func scan(args: Array, parts: Array) -> int:
	var read := 0
	for part in parts:
		if stopped():
			break
		if "text" in part:
			for ch in part.text:
				if ch in SPACE:
					skip_space()
				elif rt._input_at >= rt._input.length():
					return read if read else -1
				elif rt._input[rt._input_at] == ch:
					rt._input_at += 1
				else:
					return read
			continue
		if part.spec != "c":
			skip_space()
		if rt._input_at >= rt._input.length():
			return read if read else -1
		var width: int = part.width if part.width else (1 if part.spec == "c" else MAX_BYTES)
		var s: String = rt._input.substr(rt._input_at,width)
		var p: int = args[read+1]
		var n := 0
		if part.spec in ["s","c"]:
			while n < s.length() and (part.spec == "c" or s[n] not in SPACE):
				n += 1
			var bytes := input_bytes.slice(rt._input_at,rt._input_at+n)
			if part.spec == "s":
				bytes.append(0)
			put_bytes(p,bytes)
		elif part.spec == "f":
			while n < s.length() and s[n] in "+-0123456789.eE":
				if n and s[n] in "+-" and s[n-1] not in "eE":
					break
				n += 1
			if not s.left(n).is_valid_float():
				return read
			store_at(p,sub(part.t),coerce(float(s.left(n)),sub(part.t)))
		else:
			var parsed := parse_int(s,{"x":16,"o":8,"i":0}.get(part.spec,10))
			n = parsed.end
			if not n:
				return read
			store_at(p,sub(part.t),checked(parsed.value,sub(part.t)))
		rt._input_at += n
		read += 1
	return read


func sort_array(p: int, count: int, stride: int, compare: int) -> void:
	if count < 0 or count > MAX_BYTES or stride < 1 or stride > MAX_BYTES:
		rt.abort("Zkontroluj rozměry pole pro qsort.","Check qsort array dimensions.")
		return
	if not valid(p,count*stride,true):
		return
	# Vkládání porovnává přímo prvky původního pole, včetně struktur.
	for i in range(1,count):
		var here := p+i*stride
		while here > p and not stopped():
			if invoke(compare,[here-stride,here],{}) <= 0 or stopped():
				break
			var tmp := snapshot(here,stride)
			copy(here,here-stride,stride)
			if tmp:
				put_bytes(here-stride,tmp.bytes,tmp.init)
			here -= stride
		if stopped():
			break

extends "res://scripts/systems/lang/c_lexer.gd"

const Format := preload("res://scripts/systems/lang/c_format.gd")
const PREC := {",":1, "=":2, "+=":2, "-=":2, "*=":2, "/=":2, "%=":2, "&=":2, "|=":2, "^=":2, "<<=":2, ">>=":2,
	"?":3, "||":4, "&&":5, "|":6, "^":7, "&":8, "==":9, "!=":9, "<":10, ">":10, "<=":10, ">=":10,
	"<<":11, ">>":11, "+":12, "-":12, "*":13, "/":13, "%":13}
const CMP := ["==","!=","<",">","<=",">="]
const TYPES := ["int","long","short","char","double","float","void","signed","unsigned","struct","enum","union","const"]
var aliases := ALIASES.duplicate()
var scopes := [{}]
var constants := {"NULL":0,"true":1,"false":0,"EOF":-1,"INT_MAX":2147483647,"INT_MIN":-2147483648,"CHAR_BIT":8}
var called := {}
var labels := {}
var slot := 0


func setup() -> void:
	for key in OPAQUE:
		aliases[key] = key
	for key in GAME_TYPES:
		aliases[key] = key
		var words: PackedStringArray = GAME_TYPES[key].split(" ")
		var fields := {}
		for i in range(0, words.size(), 2):
			fields[words[i+1]] = {"t":words[i]}
		record(key,fields)
	for i in rt.ELEMENTS.size():
		constants["ELEMENT_"+rt.ELEMENTS[i]] = i
	for event in Equipment.RingEvent:
		constants["EVENT_"+event] = Equipment.RingEvent[event]
	for h in LIB:
		for key in LIB[h]:
			builtin(key,LIB[h][key],h)
	for key in VECTORS:
		builtin(key,VECTORS[key],"codemage.h")
	for api in rt.API:
		var name := api_label(api)
		api_names[name] = api
		var parts: PackedStringArray = api.split(".")
		var spec: String = GAME_RET.get(parts[-1],"void")
		if parts.size() == 2:
			spec += " "+parts[0]+"*"
		if api == "World.enemies":
			spec += " Enemy** int"
		else:
			var optional := false
			for arg in rt.API[api]:
				match arg:
					"?": optional = true
					"v": spec += " Vec2"
					"e": spec += " int"
					"n":
						var real: bool = optional or api == "wait" or (api == "Mage.shield" and spec.ends_with(" int"))
						spec += " double" if real else " int"
		builtin(name,spec,"codemage.h")


func signature(t: String, params: Array) -> String:
	var key := "@%d" % signatures.size()
	for id in signatures:
		if signatures[id].t == t and signatures[id].params == params:
			return id
	signatures[key] = {"t":t,"params":params}
	return key


func builtin(name: String, spec: String, header: String) -> void:
	var types := Array(spec.split(" "))
	var t: String = types.pop_front()
	var variadic: bool = not types.is_empty() and types.back() == "..."
	if variadic:
		types.pop_back()
	functions[name] = {"t":t,"params":types,"header":header,"variadic":variadic,
		"sig":signature(t,types),"id":functions.size()+1}


func require_header(token: Dictionary, h: String) -> void:
	if headers.get(h,99999) > token.line:
		error(token,"Pro %s chybí hlavička." % token.s,"Missing header for %s." % token.s,
			"Přidej #include <%s>." % h,"Add #include <%s>." % h,"header")


func unknown(token: Dictionary, names: Array) -> void:
	var best := ""
	var score := 0.39
	for key in names:
		var sim: float = token.s.similarity(key)
		if sim > score:
			score = sim
			best = key
	error(token,"Neznámé jméno %s." % token.s,"Unknown name %s." % token.s,
		"Myslíš %s?" % best if best else "Nejdřív ho deklaruj.",
		"Did you mean %s?" % best if best else "Declare it first.","name")


func array_type(t: String, n: int, token: Dictionary) -> String:
	if n < 0 or n > MAX_BYTES or size(t) == 0 or size(t)*n > MAX_BYTES or t.count("[") >= 16:
		error(token,"Neplatná velikost pole.","Invalid array size.")
		return "int"
	var key := t + "[%d]" % n
	arrays[key] = {"n":n,"size":size(t)*n,"align":alignment(t)}
	return key


func literal(v: Variant, token: Dictionary, t := "int") -> Dictionary:
	return {"k":"num","t":t,"v":v,"line":token.line}


func number(token: Dictionary) -> Dictionary:
	var s: String = token.s.to_lower()
	var hex := s.begins_with("0x")
	if not hex and (s.contains(".") or s.contains("e")):
		var text := s.trim_suffix("f")
		if not text.is_valid_float() or not is_finite(float(text)):
			error(token,"Neplatné desetinné číslo.","Invalid floating point number.")
		return literal(float(text),token,"float" if s.ends_with("f") else "double")
	var raw := s.rstrip("ul")
	var suffix := s.substr(raw.length())
	var base := 16 if hex else (8 if raw.begins_with("0") else 10)
	var n := 0
	if not suffix in ["","u","l","ll","ul","lu","ull","llu"]:
		error(token,"Neplatná přípona čísla.","Invalid number suffix.")
	for c in raw.trim_prefix("0x"):
		var digit := "0123456789abcdef".find(c)
		@warning_ignore("integer_division")
		if digit < 0 or digit >= base or n < 0 or n > (0x7fffffffffffffff / base)*2 + 1 or (base == 10 and n == 1844674407370955161 and digit > 5):
			error(token,"Číslo je příliš velké nebo chybné.","Number too large or malformed.")
			break
		n = n*base+digit
	var unsigned := suffix.contains("u")
	var t := "ll" if suffix.contains("ll") else ("long" if suffix.contains("l") else "int")
	if n < 0:
		if not unsigned and base == 10:
			error(token,"Číslo se nevejde do long long.","The number does not fit in long long.")
		unsigned = true
		if t == "int":
			t = "long"
	elif t == "int" and n > 2147483647:
		if (unsigned or base != 10) and n <= 4294967295:
			unsigned = true
		else:
			t = "long"
	return literal(n,token,("u" if unsigned else "")+t)


func scalar(e: Dictionary, token: Dictionary) -> void:
	if decay(e.t) not in SIZES and not pointer(decay(e.t)):
		error(token,"Použij číslo nebo ukazatel.","Use a number or a pointer.")


func compatible(t: String, e: Dictionary, token: Dictionary, cast := false) -> void:
	t = plain(t)
	var b := decay(e.t)
	if t == "?":
		scalar(e,token)
		return
	if t == b or (t in SIZES and b in SIZES) or (cast and t == "void"):
		return
	if pointer(t):
		if e.get("v") == 0 and integer(b):
			return
		if pointer(b):
			var x := sub(t)
			var y := sub(b)
			if cast or ((x.ends_with("!") or not y.ends_with("!")) and (plain(x) == plain(y) or plain(x) == "void" or plain(y) == "void")):
				return
	if t == "bool" and pointer(b):
		return
	error(token,"Čekám typ %s, dostávám %s." % [label(t),label(b)],
		"Expected %s, got %s." % [label(t),label(b)],"Zkontroluj typ a použití & nebo *.","Check the type and the use of & or *.","type")


func writable(e: Dictionary, token: Dictionary) -> void:
	if e.t.ends_with("!") or plain(e.t) in arrays or not e.get("lv",false):
		error(token,"Sem nelze zapisovat.","Cannot write here.","Použij proměnnou bez const.","Use a variable without const.")


func binary(token: Dictionary, a: Dictionary, b: Dictionary) -> Dictionary:
	var op: String = token.s
	var x := decay(a.t)
	var y := decay(b.t)
	var n := {"k":"binary","line":token.line,"op":op,"a":a,"b":b,"t":"int","calc":common(x,y)}
	if PREC[op] == 2:
		writable(a,token)
		n.k = "assign"
		n.t = x
		if op == "=":
			compatible(x,b,token)
			return n
		op = op.left(-1)
		n.op = op
	if op == ",":
		n.t = y
	elif op in ["&&","||"]:
		scalar(a,token)
		scalar(b,token)
	elif pointer(x) or pointer(y):
		if op in CMP:
			if pointer(x):
				compatible(x,b,token)
			else:
				compatible(y,a,token)
		elif op == "-" and pointer(x) and pointer(y) and x == y and n.k != "assign" and size(sub(x)):
			n.t = "long"
			n.diff = size(sub(x))
		elif op in ["+","-"] and pointer(x) and integer(y) and size(sub(x)):
			n.t = x
			n.scale = size(sub(x))
		elif op == "+" and pointer(y) and integer(x) and size(sub(y)) and n.k != "assign":
			n.a = b
			n.b = a
			n.t = y
			n.scale = size(sub(y))
		else:
			error(token,"Tato operace s ukazatelem nejde.","Invalid pointer operation.")
	elif x not in SIZES or y not in SIZES or (op in ["<<",">>","&","|","^","%"] and (not integer(x) or not integer(y))):
		error(token,"Pro operátor %s nesedí typy." % op,"Invalid types for %s." % op)
	elif op not in CMP:
		if op in [">>","<<"]:
			n.calc = promote(x)
		n.t = x if n.k == "assign" else n.calc
	return n


func check_call(token: Dictionary, callee: Dictionary, args: Array) -> Dictionary:
	var t := decay(callee.t)
	var key := sub(t) if pointer(t) else ""
	if not key in signatures:
		error(token,"Toto není funkce.","This is not a function.")
		return literal(0,token)
	var name: String = callee.get("fn","")
	var fn: Dictionary = functions.get(name,signatures[key])
	var n := {"k":"call","line":token.line,"t":fn.t,"args":args,"a":callee,"params":fn.params}
	var count: int = fn.params.size()
	if (args.size() != count and not (fn.get("variadic",false) and args.size() >= count)
			and not (name == "mage_shoot" and args.size() == count-1)):
		error(token,"Funkce %s čeká %d argumentů." % [name,count],"Function %s expects %d arguments." % [name,count])
		return n
	for i in mini(count,args.size()):
		compatible(fn.params[i],args[i],token)
	if name in ["printf","snprintf","scanf"]:
		var fmt: Dictionary = args[count-1]
		if fmt.k != "str":
			error(token,"Formát napiš do uvozovek.","Use a quoted format string.")
			return n
		var s: String = fmt.text
		n.format = Format.parse(s,name == "scanf")
		if s and not n.format:
			error(token,"Neplatný nebo nepodporovaný formát.","Invalid or unsupported format.")
		for part in n.format:
			if not part.has("t"):
				continue
			if count >= args.size():
				break
			var actual := decay(args[count].t)
			if name != "scanf":
				actual = "double" if actual == "float" else promote(actual)
				if actual == "char!*":
					actual = "char*"
			if actual != part.t:
				error(token,"%s potřebuje typ %s." % [part.raw,label(part.t)],"%s needs type %s." % [part.raw,label(part.t)])
			count += 1
		var expected: int = fn.params.size() + n.format.filter(func(p): return p.has("t")).size()
		if expected != args.size():
			error(token,"Počet hodnot neodpovídá formátu.","Argument count does not match the format.")
	return n

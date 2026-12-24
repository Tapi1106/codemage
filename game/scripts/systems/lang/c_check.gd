extends "res://scripts/systems/lang/c_preprocessor.gd"
## Typová kontrola výrazů. Co GCC odmítne, je chyba, na co jen upozorní, je upozornění.

const Format := preload("res://scripts/systems/lang/c_format.gd")
const LangBase := preload("res://scripts/systems/lang/lang_runtime.gd")
const PREC := {",":1, "=":2, "+=":2, "-=":2, "*=":2, "/=":2, "%=":2, "&=":2, "|=":2, "^=":2, "<<=":2, ">>=":2,
	"?":3, "||":4, "&&":5, "|":6, "^":7, "&":8, "==":9, "!=":9, "<":10, ">":10, "<=":10, ">=":10,
	"<<":11, ">>":11, "+":12, "-":12, "*":13, "/":13, "%":13}
const CMP := ["==","!=","<",">","<=",">="]
## Funkce s formátem: který parametr je formát.
const PRINTERS := {"printf":0,"fprintf":1,"sprintf":1,"snprintf":2,"vprintf":0,"vfprintf":1,"vsprintf":1,"vsnprintf":2}
const SCANNERS := {"scanf":0,"fscanf":1,"sscanf":1}

static var _base := {}            ## vestavěná jména, sestaví se jen jednou
var aliases := {}
var scopes := [{}]
var constants := {}               ## hodnoty výčtů
var called := {}
var slot := 0                     ## další volné místo v rámci funkce
var statics := 0                  ## další volné místo mezi statickými proměnnými
var in_game := false              ## program používá herní typy nebo volání
var open_calls := []              ## volání funkcí, které mají zatím jen deklaraci bez parametrů: int f();
var _signature_ids := {}
var _same := {}                   ## už porovnané dvojice typů funkcí
var _same_level := 0
var _reals := {}                  ## už převedená desetinná čísla


func setup() -> void:
	if _base.is_empty():
		_build()
	records = _base.records.duplicate()
	aliases = _base.aliases.duplicate()
	constants = _base.constants.duplicate()
	functions = _base.functions.duplicate()
	signatures = _base.signatures.duplicate()
	_signature_ids = _base.ids.duplicate()
	api_names = _base.api_names


func _build() -> void:
	for key in signatures:
		_signature_ids[_signature_key(signatures[key].t,signatures[key].params,false)] = key
	for key in OPAQUE:
		aliases[key] = key
	aliases.merge(GAME_ALIASES)
	for key in Headers.TYPES:
		aliases[key] = Headers.TYPES[key][0]
	for table in [GAME_TYPES,LIB_RECORDS]:
		for key in table:
			aliases[key] = key
			var words: PackedStringArray = table[key].split(" ")
			var members := []
			for i in range(0, words.size(), 2):
				members.append({"name":words[i+1],"t":words[i]})
			record(key,members)
	for i in LangBase.ELEMENTS.size():
		constants["ELEMENT_"+LangBase.ELEMENTS[i]] = i
	for event in Equipment.RingEvent:
		constants["EVENT_"+event] = Equipment.RingEvent[event]
	for h in Headers.FUNCTIONS:
		for key in Headers.FUNCTIONS[h]:
			builtin(key,Headers.FUNCTIONS[h][key],h)
	for key in Headers.FLOAT_VARIANTS:
		builtin(key+"f",Headers.FUNCTIONS["math.h"][key].replace("double","float"),"math.h")
	for key in VECTORS:
		builtin(key,VECTORS[key],"codemage.h")
	for api in LangBase.API:
		builtin(api_label(api),_api_spec(api),"codemage.h")
		api_names[api_label(api)] = api
	_base = {"records":records,"aliases":aliases,"constants":constants,"functions":functions,"signatures":signatures,
		"ids":_signature_ids,"api_names":api_names}


func _api_spec(api: String) -> String:
	var parts: PackedStringArray = api.split(".")
	var spec: String = GAME_RET.get(parts[-1],"void")
	if parts.size() == 2:
		spec += " "+parts[0]+"*"
	if api == "World.enemies":
		return spec+" Enemy** int"
	var optional := false
	for arg in LangBase.API[api]:
		match arg:
			"?": optional = true
			"v": spec += " Vec2"
			"e": spec += " int"
			"n":
				var real: bool = optional or api == "wait" or (api == "Mage.shield" and spec.ends_with(" int"))
				spec += " double" if real else " int"
	return spec


static func _signature_key(t: String, params: Array, variadic: bool) -> String:
	return t+"("+",".join(params)+(",..." if variadic else "")+")"


## open = prázdné závorky, které o parametrech nic neříkají.
func signature(t: String, params: Array, variadic := false, open := false) -> String:
	var text := t+"(?)" if open else _signature_key(t,params,variadic)
	if text not in _signature_ids:
		var key := "@%d" % signatures.size()
		_signature_ids[text] = key
		signatures[key] = {"t":t,"params":params,"variadic":variadic}
		if open:
			signatures[key].open = true
	return _signature_ids[text]


func builtin(name: String, spec: String, header: String) -> void:
	var types := Array(spec.split(" "))
	var t: String = types.pop_front()
	var variadic: bool = not types.is_empty() and types.back() == "..."
	if variadic:
		types.pop_back()
	functions[name] = {"name":name,"t":t,"params":types,"header":header,"variadic":variadic,
		"sig":signature(t,types,variadic),"id":functions.size()+1}


func require_header(token: Dictionary, choices: Array) -> void:
	for h in choices:
		if headers.get(h,99999) <= token.line:
			return
	error(token,"Pro %s chybí hlavička." % token.s,"Missing header for %s." % token.s,
		"Přidej #include <%s>." % choices[0],"Add #include <%s>." % choices[0],"header")


## Vestavěné jméno, které si hráč smí zabrat pro sebe: herní, nebo z hlavičky, kterou nevložil.
func free_name(name: String) -> bool:
	return not name in functions or (functions[name].has("header")
		and (functions[name].header == "codemage.h" or not headers.has(functions[name].header)))


func unknown(token: Dictionary, names: Array) -> void:
	if token.s in Headers.MISSING:
		var text: Array = Headers.MISSING[token.s]
		error(token,"Neznámé jméno %s." % token.s,"Unknown name %s." % token.s,text[0],text[1],"name")
		return
	if token.s in Headers.FILES:
		error(token,"%s ve hře není." % token.s,"%s is not available in the game." % token.s,
			"Se soubory a systémem hra nepracuje.","The game does not work with files or the system.","name")
		return
	var header := Headers.header_of(token.s)
	if header and headers.get(header,99999) > token.line:
		require_header(token,[header])
		return
	if token.s in aliases:
		error(token,"%s je typ, tady čekám hodnotu." % token.s,"%s is a type, a value is expected here." % token.s,"","","type")
		return
	var best := ""
	var score := 0.39
	for key: String in names if token.s.length() < 64 else []:
		if key.length() > 64:
			continue
		var sim: float = token.s.similarity(key)
		if sim > score:
			score = sim
			best = key
	error(token,"Neznámé jméno %s." % token.s,"Unknown name %s." % token.s,
		"Myslíš %s?" % best if best else "Nejdřív ho deklaruj.",
		"Did you mean %s?" % best if best else "Declare it first.","name")


func array_type(t: String, n: int, token: Dictionary) -> String:
	if n < 0 or n > MAX_BYTES or size(t)*n > MAX_BYTES or t.count("[") >= 16:
		error(token,"Neplatná velikost pole.","Invalid array size.")
		return "int"
	var key := t + "[%d]" % n
	arrays[key] = {"n":n,"size":size(t)*n,"align":alignment(t)}
	return key


## Pole proměnné délky. Počet prvků leží za běhu na místě place v rámci funkce.
func vla_type(t: String, place: int, token := {}) -> String:
	if token and t.count("[") >= 16:
		error(token,"Neplatná velikost pole.","Invalid array size.")
		return "int"
	var key := t + "[~%d]" % place
	arrays[key] = {"n":-1,"size":-1,"align":alignment(t),"vla":place}
	return key


static func is_vla(t: String) -> bool:
	return t.contains("[~")


## Velikost typu jako výraz. U pole proměnné délky se počítá až za běhu.
func size_expr(t: String, token: Dictionary) -> Dictionary:
	t = plain(t)
	if not is_vla(t) or t.ends_with("*"):
		return literal(size(t),token,"ulong")
	var count := literal(arrays[t].n,token,"ulong")
	if arrays[t].has("vla"):
		count = {"k":"length","t":"ulong","line":token.line,"slot":arrays[t].vla}
	return {"k":"binary","line":token.line,"op":"*","a":count,"b":size_expr(sub(t),token),"t":"ulong","calc":"ulong","sized":true}


func literal(v: Variant, token: Dictionary, t := "int") -> Dictionary:
	return {"k":"num","t":t,"v":v,"line":token.line}


func number(token: Dictionary) -> Dictionary:
	var s: String = token.s.to_lower()
	if s.begins_with("0x") and s.contains("p"):
		return _hexa_real(token,s)
	if not s.begins_with("0x") and not s.begins_with("0b") and (s.contains(".") or s.contains("e")):
		var text := s.trim_suffix("f").trim_suffix("l")
		if not text.is_valid_float():
			error(token,"Číslo %s nejde přečíst." % token.s,"Cannot read the number %s." % token.s)
			return literal(0.0,token,"double")
		if not text in _reals:
			@warning_ignore("integer_division")
			toil(Format.real_work(text)/16,token)
			_reals[text] = Format.real(text)
		var v: float = _reals[text]
		return literal(PackedFloat32Array([v])[0] if s.ends_with("f") else v,token,"float" if s.ends_with("f") else "double")
	var whole := whole_number(token)
	return literal(whole.get("v",0),token,whole.get("t","int"))


## Desetinné číslo v šestnáctkové soustavě: 0x1.8p3.
func _hexa_real(token: Dictionary, s: String) -> Dictionary:
	var power := s.get_slice("p",1).trim_suffix("f").trim_suffix("l")
	var digits := s.get_slice("p",0).substr(2)
	var whole := digits.replace(".","")
	if not power.is_valid_int() or not whole.is_valid_hex_number() or digits.count(".") > 1:
		error(token,"Číslo %s nejde přečíst." % token.s,"Cannot read the number %s." % token.s)
		return literal(0.0,token,"double")
	var v := Format.hexa(digits,power.left(8).to_int())
	return literal(PackedFloat32Array([v])[0] if s.ends_with("f") else v,token,"float" if s.ends_with("f") else "double")


func scalar(e: Dictionary, token: Dictionary) -> void:
	if not arithmetic_type(decay(e.t)) and not pointer(decay(e.t)):
		error(token,"Použij číslo nebo ukazatel, tohle je %s." % label(e.t),"Use a number or a pointer, this is %s." % label(e.t),"","","type")


func null_constant(e: Dictionary) -> bool:
	return (e.k == "num" and e.v is int and e.v == 0 and integer(e.t)) or (e.k == "cast" and e.t == "void*" and null_constant(e.a))


## Stejný typ, na const uvnitř záleží. Neznámá délka pole se hodí ke každé.
func same_type(x: String, y: String) -> bool:
	if x == y:
		return true
	if x.ends_with("]") and y.ends_with("]") and x in arrays and y in arrays:
		var a: int = arrays[x].n
		var b: int = arrays[y].n
		return (a == b or a < 1 or b < 1) and same_type(sub(x),sub(y))
	if x.ends_with("*") and y.ends_with("*"):
		return same_type(sub(x),sub(y))
	if x in signatures and y in signatures:
		var key := x+"="+y
		if not key in _same:
			_same_level += 1
			_same[key] = _same_level < 40 and _same_function(signatures[x],signatures[y])
			_same_level -= 1
		return _same[key]
	return false


func _same_function(f: Dictionary, g: Dictionary) -> bool:
	if not same_type(f.t,g.t):
		return false
	if f.get("open",false) or g.get("open",false):
		return true
	if f.params.size() != g.params.size() or f.get("variadic",false) != g.get("variadic",false):
		return false
	for i in f.params.size():
		if not same_type(plain(f.params[i]),plain(g.params[i])):
			return false
	return true


static func is_const(t: String) -> bool:
	return t.ends_with("!") or (t.ends_with("]") and is_const(sub(t)))


## Bez const na nejvyšší úrovni, u pole u jeho prvků.
func bare(t: String) -> String:
	if t.ends_with("]") and t in arrays:
		return bare(sub(t))+t.substr(t.rfind("["))
	return plain(t)


func _same_bare(x: String, y: String) -> bool:
	if x.ends_with("]") and y.ends_with("]"):
		var a: int = arrays[x].n
		var b: int = arrays[y].n
		return (a == b or a < 1 or b < 1) and _same_bare(sub(x),sub(y))
	return same_type(plain(x),plain(y))


func compatible(t: String, e: Dictionary, token: Dictionary, cast := false) -> void:
	t = plain(t)
	var b := decay(e.t)
	if t == "?":
		scalar(e,token)
		return
	if t == b or (arithmetic_type(t) and arithmetic_type(b)) or (cast and t == "void"):
		return
	if t == "bool" and pointer(b):
		return
	if pointer(t):
		if null_constant(e) or (cast and (pointer(b) or integer(b))):
			return
		if pointer(b):
			var x := sub(t)
			var y := sub(b)
			var same := _same_bare(x,y) or plain(x) == "void" or plain(y) == "void"
			if not same and integer(x) and integer(y) and plain(x).trim_prefix("u") == plain(y).trim_prefix("u"):
				warn(token,"Ukazatele se liší znaménkem čísla: %s a %s." % [label(t),label(b)],"Pointers differ in signedness: %s and %s." % [label(t),label(b)])
				same = true
			if same:
				if not cast and (x in signatures) != (y in signatures):
					warn(token,"Ukazatel na funkci a void * jsou různé věci.","A function pointer and void * are different things.",
						"Pro ukazatel na funkci použij jeho vlastní typ.","Use a proper function pointer type.")
				if is_const(y) and not is_const(x):
					warn(token,"Ztrácíš const: %s ukazuje na hodnotu jen pro čtení." % label(b),"This discards const: %s points to a read-only value." % label(b),
						"Přidej const i k cílovému ukazateli.","Add const to the target pointer as well.")
				return
	elif cast and arithmetic_type(t) and pointer(b) and integer(t):
		return
	if plain(b) == "void":
		error(token,"Funkce void nevrací hodnotu, kterou by šlo použít.","A void function returns no value to use.","","","type")
	error(token,"Čekám typ %s, dostávám %s." % [label(t),label(b)],
		"Expected %s, got %s." % [label(t),label(b)],"Zkontroluj typ a použití & nebo *.","Check the type and the use of & or *.","type")


func writable(e: Dictionary, token: Dictionary) -> void:
	if not e.get("lv",false):
		error(token,"Sem nelze zapisovat.","Cannot write here.","Vlevo musí být proměnná.","The left side must be a variable.")
	elif frozen(e.t):
		error(token,"Sem nelze zapisovat, hodnota je const.","Cannot write here, the value is const.","Použij proměnnou bez const.","Use a variable without const.")
	elif plain(e.t) in arrays:
		error(token,"Do celého pole nelze přiřadit.","Cannot assign to a whole array.","Kopíruj po prvcích, text přes strcpy.","Copy element by element, text with strcpy.")


func _compare_pointers(token: Dictionary, a: Dictionary, b: Dictionary, x: String, y: String) -> void:
	if not pointer(x) or not pointer(y):
		if (integer(x) or integer(y)) and not null_constant(b if pointer(x) else a):
			warn(token,"Porovnáváš ukazatel s číslem.","You are comparing a pointer with a number.","Nechybí tu * nebo závorky volání?","Is a * or a function call missing?")
		elif not integer(x) and not integer(y):
			error(token,"Ukazatel nejde porovnat s typem %s." % label(y if pointer(x) else x),"A pointer cannot be compared with %s." % label(y if pointer(x) else x),"","","type")
		return
	if null_constant(a) or null_constant(b) or plain(sub(x)) == "void" or plain(sub(y)) == "void" or _same_bare(sub(x),sub(y)):
		return
	warn(token,"Porovnáváš různé ukazatele: %s a %s." % [label(x),label(y)],"You are comparing different pointers: %s and %s." % [label(x),label(y)])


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
			_compare_pointers(token,a,b,x,y)
			n.calc = "ulong"
		elif op == "-" and pointer(x) and pointer(y) and _same_bare(sub(x),sub(y)) and n.k != "assign" and element_size(x):
			n.t = "long"
			n.scale = size_expr(sub(x),token)
			n.k = "distance"
		elif op in ["+","-"] and pointer(x) and integer(y) and element_size(x):
			n.scale = size_expr(sub(x),token)
			n.t = x
		elif op == "+" and pointer(y) and integer(x) and element_size(y) and n.k != "assign":
			n.a = b
			n.b = a
			n.t = y
			n.scale = size_expr(sub(y),token)
		else:
			error(token,"Operace %s nejde s typy %s a %s." % [op,label(x),label(y)],"The operation %s does not work with %s and %s." % [op,label(x),label(y)],"","","type")
	elif not arithmetic_type(x) or not arithmetic_type(y) or (op in ["<<",">>","&","|","^","%"] and (not integer(x) or not integer(y))):
		error(token,"Pro operátor %s nesedí typy %s a %s." % [op,label(x),label(y)],"Invalid types for %s: %s and %s." % [op,label(x),label(y)],"","","type")
	elif op not in CMP:
		if op in [">>","<<"]:
			n.calc = promote(x)
		n.t = x if n.k == "assign" else n.calc
	return n


## Velikost prvku, na který ukazatel míří. Nula = neúplný typ, void nebo funkce.
func element_size(t: String) -> int:
	return size(sub(t))


func check_call(token: Dictionary, callee: Dictionary, args: Array) -> Dictionary:
	var t := decay(callee.t)
	var key := sub(t) if pointer(t) else ""
	if not key in signatures:
		error(token,"%s není funkce, nejde zavolat." % callee.get("name","Tohle"),"%s is not a function and cannot be called." % callee.get("name","This"))
		return literal(0,token)
	var name: String = callee.get("fn","")
	var fn: Dictionary = functions[name] if name else signatures[key]
	var builtin_call: bool = name != "" and fn.has("header")
	var n := {"k":"call","line":token.line,"t":fn.t,"args":args,"a":callee,"params":fn.params}
	var count: int = fn.params.size()
	if fn.get("open",false):
		for arg in args:
			if decay(arg.t) == "void":
				error(token,"Funkce void nevrací hodnotu, kterou by šlo použít.","A void function returns no value to use.")
		n.open = true
		if name:
			open_calls.append([token,n,name])
		return n
	if (args.size() != count and not (fn.get("variadic",false) and args.size() >= count)
			and not (name == "mage_shoot" and args.size() == count-1)):
		error(token,"%s čeká argumentů: %d, dostává: %d." % ["Funkce "+name if name else "Volaná funkce",count,args.size()],
			"%s expects %d arguments, got %d." % ["Function "+name if name else "The called function",count,args.size()])
		return n
	for i in args.size():
		if builtin_call and header_macro(name):
			scalar(args[i],token)
			if name.begins_with("is") and not decay(args[i].t) in ["float","double"]:
				error(token,"%s čeká desetinné číslo." % name,"%s expects a floating point number." % name)
		elif i < count:
			compatible(fn.params[i],args[i],args[i].get("token",token))
		elif decay(args[i].t) == "void":
			error(token,"Funkce void nevrací hodnotu, kterou by šlo použít.","A void function returns no value to use.")
	if builtin_call and not bad:
		if name in PRINTERS:
			_check_format(token,n,args,PRINTERS[name],false,not name.begins_with("v"))
		elif name in SCANNERS:
			_check_format(token,n,args,SCANNERS[name],true,true)
	return n


## Volání, u kterých až definice na konci programu řekla, jaké parametry funkce má.
func check_open_calls() -> void:
	for call in open_calls:
		var fn: Dictionary = functions[call[2]]
		var n: Dictionary = call[1]
		if fn.get("open",false) or bad:
			return
		if n.args.size() < fn.params.size() or (n.args.size() > fn.params.size() and not fn.variadic):
			error(call[0],"Funkce %s čeká argumentů: %d, dostává: %d." % [call[2],fn.params.size(),n.args.size()],
				"Function %s expects %d arguments, got %d." % [call[2],fn.params.size(),n.args.size()])
			return
		n.erase("open")
		n.params = fn.params
		for i in fn.params.size():
			var t := plain(fn.params[i])
			var actual := decay(n.args[i].t)
			if actual == "float":
				actual = "double"
			if not (promote(t) == promote(actual) or (pointer(t) and pointer(actual)) or (integer(t) and integer(actual) and size(promote(t)) == size(promote(actual)))):
				error(call[0],"Funkce %s čeká %s, dostává %s." % [call[2],label(t),label(actual)],"Function %s expects %s, got %s." % [call[2],label(t),label(actual)],
					"Před voláním napiš celou hlavičku funkce i s parametry.","Write the full function prototype with parameters before the call.","type")
				return


## Makra z math.h, která berou float i double.
static func header_macro(name: String) -> bool:
	return name in ["isnan","isinf","isfinite","signbit"]


func _check_format(token: Dictionary, n: Dictionary, args: Array, place: int, scanning: bool, direct: bool) -> void:
	var fmt: Dictionary = args[place]
	if fmt.k != "str":
		if args.size() == place+1 and direct and not scanning and fmt.k != "cond":
			warn(token,"Text není pevný formát. Znak % v něm se vyloží jako formát.","The text is not a fixed format. A % inside it will be read as a format.",
				"Napiš printf(\"%s\", text).","Write printf(\"%s\", text).")
		return
	n.format = Format.parse(fmt.bytes.slice(0,fmt.bytes.find(0)),scanning)
	if n.format.has("error"):
		error(token,"Formát %s hra nezná." % n.format.error,"Unknown format %s." % n.format.error)
		return
	if not direct:
		return
	var wants: Array = n.format.wants
	var at_arg := place+1
	for want in wants:
		if at_arg >= args.size():
			error(token,"Počet hodnot neodpovídá formátu: chybí hodnota pro %s." % want.raw,"Argument count does not match the format: no value for %s." % want.raw,"","","format")
			return
		var actual := decay(args[at_arg].t)
		match Format.fits(want.t,actual,scanning):
			1: warn(token,"%s čeká %s, dostává %s." % [want.raw,label(want.t),label(actual)],"%s expects %s, got %s." % [want.raw,label(want.t),label(actual)],"","","format")
			2:
				var scan_hint := scanning and not pointer(actual)
				error(token,"%s potřebuje typ %s, dostává %s." % [want.raw,label(want.t),label(actual)],"%s needs type %s, got %s." % [want.raw,label(want.t),label(actual)],
					"Před proměnnou patří &." if scan_hint else "","Put & before the variable." if scan_hint else "","format")
		at_arg += 1
	if at_arg < args.size():
		warn(token,"Formát nepoužije všechny hodnoty.","The format does not use all the values.","Přidej do formátu %d nebo jiné místo pro hodnotu.","Add %d or another placeholder to the format.")

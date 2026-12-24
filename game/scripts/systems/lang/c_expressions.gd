extends "res://scripts/systems/lang/c_declarator.gd"
## Výrazy. Uzel stromu je slovník: k druh, t typ, line řádek, lv = jde do něj zapsat.

const MAX_OPERATORS := 200        ## v jednom výrazu, drží na uzdě výšku stromu
const BUILTIN_WORDS := ["offsetof","va_start","va_arg","va_end","va_copy","__builtin_inff","__builtin_inf","__builtin_nanf"]
var current := {}                 ## právě překládaná funkce
var summons := false              ## program volá world_summon
var _operators := 0
var _in_expression := 0


# Doplní potomek.
func initializer(_t: String) -> Dictionary:
	return {}


func expr(minimum := 2) -> Dictionary:
	if not enter():
		return literal(0,tok())
	if _in_expression == 0:
		_operators = 0
	_in_expression += 1
	var start := tok()
	var a := prefix()
	while not bad and PREC.get(peek(),0) >= minimum:
		var token := take()
		var p: int = PREC[token.s]
		if not _count_operator(token):
			break
		if p == 3:
			a = _conditional(token,a)
		else:
			a = binary(token,a,expr(p if p == 2 else p+1))
	a.token = start
	_in_expression -= 1
	depth -= 1
	return a


func _count_operator(token: Dictionary) -> bool:
	_operators += 1
	if _operators > MAX_OPERATORS:
		error(token,"Rozděl dlouhý výraz.","Split this long expression.")
		return false
	return true


func _conditional(token: Dictionary, a: Dictionary) -> Dictionary:
	scalar(a,token)
	var yes := expr(1)
	expect(":")
	var no := expr(3)
	var x := decay(yes.t)
	var y := decay(no.t)
	var t := x
	if arithmetic_type(x) and arithmetic_type(y):
		t = common(x,y)
	elif x != y or pointer(x):
		if pointer(y) and (not pointer(x) or null_constant(yes) or plain(sub(y)) == "void"):
			t = y
			compatible(t,yes,token)
		elif pointer(x):
			if not is_const(sub(x)) and pointer(y) and is_const(sub(y)) and _same_bare(sub(x),sub(y)):
				t = y
			else:
				compatible(t,no,token)
		else:
			error(token,"Větve ?: mají různé typy: %s a %s." % [label(x),label(y)],"The branches of ?: have different types: %s and %s." % [label(x),label(y)],"","","type")
	return {"k":"cond","t":t,"a":a,"yes":yes,"no":no,"line":token.line}


func prefix() -> Dictionary:
	var token := tok()
	if eat("sizeof") or eat("_Alignof"):
		return _sizeof(token)
	if peek() in ["!","+","-","~","*","&","++","--"]:
		at += 1
		if not _count_operator(token):
			return literal(0,token)
		return _unary(token,expr(14))
	var a: Dictionary
	if peek() == "(" and type_start(peek(1)):
		at += 1
		var before := lengths
		lengths = []
		var t: String = declarator(base_type(),true).t
		var own := lengths
		lengths = before
		expect(")")
		if peek() != "{":
			return _measured(_cast(t,expr(14),token),own,token)
		if is_vla(t):
			error(token,"Pole proměnné délky nejde takhle vytvořit.","A variable length array cannot be created this way.")
		a = _compound(t,token)
	else:
		a = primary()
	return _postfix(a)


## Složený literál: (struct Bod){1,2}.
func _compound(t: String, token: Dictionary) -> Dictionary:
	var a := initializer(t)
	if a.k != "init":
		a = {"k":"init","line":token.line,"t":t,"items":[{"offset":0,"t":t,"e":a}]}
	a.lv = true
	return a


## Typ s polem proměnné délky uvnitř výrazu: délky se spočítají těsně před výrazem.
func _measured(e: Dictionary, own: Array, token: Dictionary) -> Dictionary:
	return {"k":"measure","t":e.t,"a":e,"lengths":own,"line":token.line} if own else e


## Typ na místě, kde pole proměnné délky nedává smysl.
func _fixed_type(token: Dictionary) -> String:
	var before := lengths
	lengths = []
	var t: String = declarator(base_type(),true).t
	if lengths:
		error(token,"Tady musí mít pole konstantní délku.","The array needs a constant size here.")
	lengths = before
	return t


func _postfix(a: Dictionary) -> Dictionary:
	while not bad:
		var op := tok()
		if op.s in ["(","[",".","->","++","--"] and not _count_operator(op):
			break
		if eat("("):
			var args := []
			if peek() != ")":
				args.append(expr())
				while eat(","):
					args.append(expr())
			expect(")")
			a = check_call(op,a,args)
		elif eat("["):
			var index := expr(1)
			expect("]")
			a = _index(op,a,index)
		elif eat(".") or eat("->"):
			a = _member(op,a)
		elif eat("++") or eat("--"):
			a = increment(a,op,true)
		else:
			break
	return a


func _sizeof(token: Dictionary) -> Dictionary:
	var t: String
	var own := []
	var e := {}
	if peek() == "(" and type_start(peek(1)):
		at += 1
		var before := lengths
		lengths = []
		var named := declarator(base_type(),true)
		own = lengths
		lengths = before
		if named.name or named.has("args"):
			error(named.token,"V sizeof napiš jen typ nebo výraz.","Use just a type or an expression in sizeof.")
		t = named.t
		expect(")")
		if peek() == "{":
			e = _postfix(_compound(t,token))
	else:
		e = expr(14)
	if e:
		t = e.t
		if token.s == "_Alignof":
			warn(token,"_Alignof má dostat typ, ne výraz.","_Alignof expects a type, not an expression.","Napiš _Alignof(int).","Write _Alignof(int).")
		if e.has("bits"):
			error(token,"Bitové pole nemá velikost v bajtech.","A bit-field has no size in bytes.")
	if t in signatures or not size(t):
		error(token,"Velikost typu %s není známá." % label(t),"The size of %s is not known." % label(t))
	return literal(alignment(t),token,"ulong") if token.s == "_Alignof" else _measured(size_expr(t,token),own,token)


func _cast(t: String, value: Dictionary, token: Dictionary) -> Dictionary:
	if plain(t) in records or t in arrays or t in signatures:
		error(token,"Na typ %s nejde přetypovat." % label(t),"Cannot cast to %s." % label(t),"","","type")
	compatible(t,value,token,true)
	return {"k":"cast","a":value,"line":token.line,"t":plain(t)}


func _unary(token: Dictionary, a: Dictionary) -> Dictionary:
	var t := decay(a.t)
	var n := {"k":"unary","op":token.s,"a":a,"line":token.line,"t":promote(t)}
	match token.s:
		"*":
			if pointer(t) and sub(t) in signatures:
				return a
			if not pointer(t) or not size(sub(t)):
				error(token,"Za * potřebuješ ukazatel na úplný typ, tohle je %s." % label(t),"Use a pointer to a complete type after *, this is %s." % label(t),"","","type")
			n.k = "deref"
			n.t = sub(t)
			n.lv = true
		"&":
			if a.k == "fn":
				return a
			if a.has("bits"):
				error(token,"Bitové pole nemá adresu.","A bit-field has no address.")
			elif a.get("register",false):
				error(token,"Proměnná register nemá adresu.","A register variable has no address.")
			elif not a.get("lv",false):
				error(token,"& potřebuje adresovatelný objekt.","& needs an addressable object.","Ulož hodnotu nejdřív do proměnné.","Store the value in a variable first.")
			if a.k == "var":
				a.d.mem = true
			n.k = "addr"
			n.t = a.t+"*"
		"!":
			scalar(a,token)
			n.t = "int"
		"++","--":
			return increment(a,token,false)
		_:
			if not arithmetic_type(t) or (token.s == "~" and not integer(t)):
				error(token,"Operátor %s nejde s typem %s." % [token.s,label(t)],"The operator %s does not work with %s." % [token.s,label(t)],"","","type")
			elif token.s == "-" and a.k == "num":
				return literal(-a.v if a.v is float else fit(-int(a.v),n.t),token,n.t)
	return n


func _index(op: Dictionary, a: Dictionary, index: Dictionary) -> Dictionary:
	if integer(decay(a.t)) and pointer(decay(index.t)):
		var swap := a
		a = index
		index = swap
	var t := decay(a.t)
	if not pointer(t) or not integer(index.t) or not size(sub(t)):
		error(op,"Hranaté závorky potřebují pole a celočíselný index.","Square brackets need an array and an integer index.","","","type")
		return literal(0,op)
	return {"k":"index","line":op.line,"t":sub(t),"a":a,"b":index,"lv":true,"scale":size_expr(sub(t),op)}


func _member(op: Dictionary, a: Dictionary) -> Dictionary:
	var through: bool = op.s == "->"
	var key := take()
	var t: String = sub(decay(a.t)) if through and pointer(decay(a.t)) else a.t
	if (through and not pointer(decay(a.t))) or plain(t) not in records:
		if not through and pointer(a.t) and plain(sub(a.t)) in records:
			error(op,"Přes ukazatel se na člen ptej pomocí ->.","Use -> to reach a member through a pointer.")
		elif through and plain(a.t) in records:
			error(op,"Tohle je struktura, ne ukazatel. Použij tečku.","This is a struct, not a pointer. Use a dot.")
		elif nicknames.has(plain(t)) or plain(t).begins_with("struct ") or plain(t).begins_with("union "):
			error(op,"Struktura %s tu není definovaná." % label(t),"The struct %s is not defined here." % label(t))
		else:
			error(op,"Typ %s nemá členy." % label(t),"The type %s has no members." % label(t),"","","type")
		return literal(0,op)
	var fields: Dictionary = records[plain(t)].fields
	if not fields.has(key.s):
		unknown(key,fields.keys())
		return literal(0,op)
	var f: Dictionary = fields[key.s]
	var n := {"k":"field","line":key.line,"t":qualify(f.t,key) if t.ends_with("!") else f.t,"a":a,"through":through,
		"offset":f.offset,"lv":through or a.get("lv",false),"name":key.s}
	if "bits" in f:
		n.bits = f.bits
		n.shift = f.shift
		n.signed = not plain(f.t).begins_with("u") and plain(f.t) != "bool"
		# Úzké bitové pole se ve výrazu chová jako int.
		if f.bits < 32 and plain(f.t) != "bool":
			n.t = "int!" if n.t.ends_with("!") else "int"
	return n


func increment(a: Dictionary, token: Dictionary, post: bool) -> Dictionary:
	writable(a,token)
	scalar(a,token)
	var t := decay(a.t)
	var step := size(sub(t)) if pointer(t) else 1
	if not step:
		error(token,"Velikost prvku není známá.","Unknown element size.")
	return {"k":"inc","a":a,"line":token.line,"post":post,"t":t,"scale":size_expr(sub(t),token) if pointer(t) else literal(1,token),"down":token.s == "--"}


# ---------------------------------------------------------------- jména a konstanty

func primary() -> Dictionary:
	var token := take()
	var s: String = token.s
	if not s or bad:
		error(token,"Chybí výraz.","Missing expression.")
		return literal(0,token)
	match token.k:
		TEXT: return _text(token)
		LETTER: return _letter(token)
		NUMBER: return number(token)
	if s == "(":
		var e := expr(1)
		expect(")")
		e.paren = true
		return e
	if s == "_Generic":
		return _generic(token)
	if s in BUILTIN_WORDS and not _declared(s):
		return _builtin_word(token)
	for i in range(scopes.size()-1,-1,-1):
		if s in scopes[i]:
			return _variable(scopes[i][s],token)
	if s in constants:
		in_game = in_game or s.begins_with("ELEMENT_") or s.begins_with("EVENT_")
		return literal(constants[s],token,"int" if constants[s] == fit(constants[s],"int") else "long")
	if s == "NULL" and in_game:
		return {"k":"cast","a":literal(0,token),"line":token.line,"t":"void*"}
	if s == "errno":
		require_header(token,["errno.h"])
		return {"k":"deref","t":"int","line":token.line,"lv":true,"name":"errno","a":{"k":"errno","t":"int*","line":token.line}}
	if s in ["stdin","stdout","stderr"]:
		require_header(token,["stdio.h"])
		return literal({"stdin":1,"stdout":2,"stderr":3}[s],token,"FILE*")
	if s in functions:
		return _function_name(token)
	if s == "__func__" and current:
		var name: PackedByteArray = current.name.to_utf8_buffer()
		name.append(0)
		return {"k":"str","t":array_type("char!",name.size(),token),"bytes":name,"line":token.line,"lv":true}
	if ident(s):
		var names := []
		for scope in scopes:
			names.append_array(scope.keys().filter(func(key): return not " " in key))
		unknown(token,names+_reachable_functions()+constants.keys())
	else:
		error(token,"Tady čekám výraz.","Expected an expression here.")
	return literal(0,token)


## Návrhy oprav nabízejí jen funkce, které program vidí.
func _reachable_functions() -> Array:
	return functions.keys().filter(func(f): return not functions[f].has("header") or headers.has(functions[f].header))


func _declared(name: String) -> bool:
	return scopes.any(func(scope): return name in scope)


func _variable(d: Dictionary, token: Dictionary) -> Dictionary:
	return {"k":"var","t":d.t,"line":token.line,"d":d,"name":d.name,"register":d.get("register",false),"lv":true}


func _function_name(token: Dictionary) -> Dictionary:
	var s: String = token.s
	var fn: Dictionary = functions[s]
	if fn.has("header"):
		require_header(token,[fn.header])
		summons = summons or s == "world_summon"
		if fn.header == "codemage.h":
			in_game = true
			if s in api_names and not rt.api_available(api_names[s]):
				error(token,"Volání %s ještě nemáš odemčené." % s,"You have not unlocked %s yet." % s)
	else:
		called[s] = token
	return {"k":"fn","t":fn.sig+"*","fn":s,"v":fn.id,"name":s,"line":token.line}


func _text(token: Dictionary) -> Dictionary:
	var bytes := unescape(token)
	while tok().k == TEXT and not bad:
		bytes.append_array(unescape(take()))
	bytes.append(0)
	return {"k":"str","t":array_type("char",bytes.size(),token),"bytes":bytes,"line":token.line,"lv":true}


func _letter(token: Dictionary) -> Dictionary:
	var bytes := unescape(token)
	if bytes.is_empty():
		error(token,"Mezi apostrofy chybí znak.","Missing character between the apostrophes.")
		return literal(0,token)
	if bytes.size() == 1:
		return literal(fit(bytes[0],"char"),token)
	warn(token,"Znak má mít jeden bajt, tohle jich má %d." % bytes.size(),"A character should be one byte, this one has %d." % bytes.size(),
		"Text patří do uvozovek \"…\". Písmena s háčky a čárkami jsou v C delší než jeden char.",
		"Text belongs in double quotes. Accented letters are longer than one char in C.")
	var v := 0
	for b in bytes:
		v = (v << 8) | b
	return literal(fit(v,"int"),token)


func _builtin_word(token: Dictionary) -> Dictionary:
	match token.s:
		"__builtin_inff": 
			expect("(")
			expect(")")
			return literal(INF,token,"float")
		"__builtin_inf":
			expect("(")
			expect(")")
			return literal(INF,token,"double")
		"__builtin_nanf":
			expect("(")
			expect(")")
			return literal(NAN,token,"float")
		"offsetof":
			require_header(token,["stddef.h"])
			expect("(")
			var t := _fixed_type(token)
			expect(",")
			var fake := {"k":"deref","t":t,"line":token.line,"lv":true,"a":literal(0,token)}
			var offset := 0
			var member := _member({"s":".","line":token.line,"col":token.col},fake)
			offset += member.get("offset",0)
			while peek() in [".","["] and not bad:
				var op := take()
				if op.s == ".":
					member = _member(op,member)
					offset += member.get("offset",0)
					continue
				var i := const_int(expr(),op)
				expect("]")
				member = _index(op,member,literal(i,op))
				if absi(i) > MAX_BYTES:
					error(op,"Index %d je mimo pole." % i,"Index %d is outside the array." % i)
				offset += i*size(member.t)
			expect(")")
			return literal(offset,token,"ulong")
	require_header(token,["stdarg.h"])
	expect("(")
	var list := expr()
	if plain(list.t) != "va_list" or not list.get("lv",false):
		error(token,"První argument má být proměnná typu va_list.","The first argument must be a va_list variable.")
	var n := {"k":"va","op":token.s,"t":"void","a":list,"line":token.line}
	if token.s != "va_end":
		expect(",")
	match token.s:
		"va_start":
			n.b = expr()
			if not current.get("variadic",false):
				error(token,"va_start patří do funkce s parametry ... .","va_start belongs in a function with ... parameters.")
		"va_copy":
			n.b = expr()
		"va_arg":
			n.t = _fixed_type(token)
			if plain(n.t) != "bool" and not size(n.t) or promote(n.t) != plain(n.t) or plain(n.t) == "float":
				error(token,"Menší čísla se předávají jako int nebo double.","Smaller numbers are passed as int or double.")
	expect(")")
	return n


func _generic(token: Dictionary) -> Dictionary:
	expect("(")
	var t := decay(expr().t)
	var chosen := {}
	var fallback := {}
	var options := []
	while eat(","):
		if eat("default"):
			if fallback:
				error(tok(-1),"_Generic má dvě větve default.","_Generic has two default branches.")
			expect(":")
			fallback = expr()
			continue
		var option := _fixed_type(token)
		if not toil(2*options.size(),token):
			break
		for other in options:
			if same_type(option,other):
				error(tok(-1),"Typ %s je v _Generic dvakrát." % label(option),"The type %s appears twice in _Generic." % label(option))
		options.append(option)
		expect(":")
		var e := expr()
		if chosen.is_empty() and same_type(t,option):
			chosen = e
	expect(")")
	if chosen.is_empty() and fallback.is_empty():
		error(token,"_Generic nemá větev pro typ %s." % label(t),"_Generic has no branch for %s." % label(t))
		return literal(0,token)
	return chosen if chosen else fallback


# ---------------------------------------------------------------- konstantní výrazy

func const_int(e: Dictionary, token: Dictionary) -> int:
	_overflowed = false
	var v: Variant = fold(e) if not bad and integer(e.t) else null
	if v is int:
		if _overflowed:
			warn(token,"Výpočet konstanty přetekl.","The constant expression overflows.","Výsledek se nevejde do typu int.","The result does not fit in int.")
		return v
	error(token,"Použij celočíselnou konstantu.","Use an integer constant.")
	return 0


var _overflowed := false


## Hodnota konstantního výrazu, nebo null.
func fold(e: Dictionary) -> Variant:
	if bad:
		return null
	match e.k:
		"num": return e.v
		"cast": return _fold_as(e.a,e.t)
		"cond":
			var c: Variant = fold(e.a)
			return null if c == null else _fold_as(e.yes if c else e.no,e.t)
		"unary":
			if e.op == "!":
				var c: Variant = fold(e.a)
				return null if c == null else int(not c)
			var a: Variant = _fold_as(e.a,e.t)
			if a == null:
				return null
			match e.op:
				"-": return -a if a is float else fit(-a,e.t)
				"+": return a
				"~": return fit(~a,e.t)
		"binary": return _fold_binary(e)
	return null


## Hodnota převedená na typ t. null = není konstantní, nebo se do typu nevejde.
func _fold_as(e: Dictionary, t: String) -> Variant:
	var v: Variant = fold(e) if arithmetic_type(t) and arithmetic_type(decay(e.t)) else null
	if v == null:
		return null
	if integer(t):
		if v is float:
			if plain(t) == "bool":
				return int(v != 0.0)
			if not absf(v) < 9.2e18:
				return null
		return fit(int(v),plain(t))
	var x := float(v)
	if v is int and v < 0 and plain(e.t).begins_with("u"):
		x = float((v >> 1) & 0x7fffffffffffffff | (v & 1))*2.0
	return PackedFloat32Array([x])[0] if plain(t) == "float" else x


func _fold_binary(e: Dictionary) -> Variant:
	var op: String = e.op
	if not arithmetic_type(decay(e.a.t)) or not arithmetic_type(decay(e.b.t)) or op == ",":
		return null
	if op in ["&&","||"]:
		var a: Variant = fold(e.a)
		if a == null or bool(a) == (op == "||"):
			return null if a == null else int(op == "||")
		var b: Variant = fold(e.b)
		return null if b == null else int(bool(b))
	var x: Variant = _fold_as(e.a,e.calc)
	var y: Variant = fold(e.b) if op in ["<<",">>"] else _fold_as(e.b,e.calc)
	if x == null or y == null:
		return null
	if (op in ["/","%"] and y == 0) or (op in ["<<",">>"] and (y < 0 or y >= size(e.calc)*8)):
		return null
	var unsigned: bool = plain(e.calc).begins_with("u")
	if op in CMP and unsigned and x is int:
		x ^= 1 << 63
		y ^= 1 << 63
	var v: Variant = 0
	match op:
		"+": v = x+y
		"-": v = x-y
		"*": v = x*y
		"/": v = x/y if x is float else (unsigned_div(x,y) if unsigned else signed_div(x,y))
		"%": v = x-(unsigned_div(x,y) if unsigned else signed_div(x,y))*y
		"&": v = x & y
		"|": v = x | y
		"^": v = x ^ y
		"<<": v = x << y
		">>": v = x >> y if not unsigned or x >= 0 or y == 0 else (x >> y) & (0x7fffffffffffffff >> (y-1))
		"==": return int(x == y)
		"!=": return int(x != y)
		"<": return int(x < y)
		">": return int(x > y)
		"<=": return int(x <= y)
		">=": return int(x >= y)
	if v is float:
		return PackedFloat32Array([v])[0] if plain(e.calc) == "float" else v
	var kept := fit(v,plain(e.calc))
	if not unsigned and (kept != v or (op in ["+","-","*"] and size(e.calc) == 8 and absf(_real_result(op,x,y)) > 9.3e18)):
		_overflowed = true
	return kept


static func _real_result(op: String, x: int, y: int) -> float:
	return float(x)+float(y) if op == "+" else (float(x)-float(y) if op == "-" else float(x)*float(y))

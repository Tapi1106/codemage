extends "res://scripts/systems/lang/c_check.gd"
## Rekurzivní sestup. Jména vážeme už při překladu na čísla proměnných.
var current := ""
var loops := 0
var switches := 0
var tags := {}
var record_id := 0
var counts := {}


func parse(source: String, runtime: RefCounted) -> void:
	rt = runtime
	setup()
	lex(source)
	while peek():
		declaration(true)
	for name in called:
		if not functions[name].has("body"):
			error(called[name],"Chybí tělo funkce %s." % name,"Missing definition of %s." % name)
	rt = null


func type_start(s: String) -> bool:
	return s in TYPES or s in aliases or s == "bool"


func base_type() -> String:
	if not enter():
		return "int"
	var token := tok()
	var constant := eat("const")
	var t := "int"
	if peek() in ["struct","enum"]:
		t = tag_type(take().s)
	elif eat("union"):
		error(token,"Místo union použij struct.","Use struct instead of union.")
	elif peek() in aliases or peek() == "bool":
		var name: String = take().s
		if name == "bool":
			require_header(token,"stdbool.h")
		elif name.ends_with("_t") and name not in ["size_t","ptrdiff_t"]:
			require_header(token,"stdint.h")
		t = aliases.get(name,name)
	elif peek() in ["float","double","void"]:
		t = take().s
	else:
		var words := []
		while peek() in ["long","unsigned","short","int","char","signed","const"]:
			var word: String = take().s
			if word == "const":
				constant = true
			else:
				words.append(word)
		if words.is_empty() or words.count("long") > 2 or ("signed" in words and "unsigned" in words) or ("short" in words and "long" in words) or ("char" in words and ("int" in words or "short" in words or "long" in words)):
			error(token,"Zkontroluj typ deklarace.","Check the declaration type.")
		for w in ["char","int","short","signed","unsigned"]:
			if words.count(w) > 1:
				error(token,"Typ je zadaný dvakrát.","Repeated type.")
		if "char" in words:
			t = "char"
		elif "short" in words:
			t = "short"
		elif "long" in words:
			t = "ll" if words.count("long") == 2 else "long"
		if "unsigned" in words:
			t = "u"+t
	if eat("const"):
		constant = true
	depth -= 1
	return qualify(t,token) if constant else t


func qualify(t: String, token: Dictionary) -> String:
	if t in arrays:
		return array_type(qualify(sub(t),token),arrays[t].n,token)
	return plain(t)+"!"


func tag_type(kind: String) -> String:
	var name: String = take().s if ident(peek()) else ""
	var key := kind+" "+name
	if kind == "enum":
		if eat("{"):
			var value := 0
			while peek() and peek() != "}":
				var token := take()
				if not ident(token.s) or token.s in constants:
					error(token,"Zadej nové jméno hodnoty.","Give the value a new name.")
				if eat("="):
					value = const_int(expr(),token)
				constants[token.s] = value
				value += 1
				if not eat(","):
					break
			expect("}")
			tags[key] = "int"
		elif not key in tags:
			unknown(tok(-1),tags.keys())
		return "int"
	if not name or not key in tags:
		record_id += 1
		tags[key] = "struct "+(name if name else str(record_id))
	var t: String = tags[key]
	if eat("{"):
		var fields := {}
		if t in records:
			error(tok(-1),"Strukturu už máš definovanou.","This struct is already defined.")
		while peek() and peek() != "}":
			var base := base_type()
			while not bad:
				var d := declarator(base)
				if d.name in fields or not size(d.t):
					error(d.token,"Neplatné pole struktury. Pro odkaz na sebe použij ukazatel.","Invalid field. Use a pointer for self-reference.")
				fields[d.name] = {"t":d.t}
				if not eat(","):
					break
			expect(";")
		expect("}")
		record(t,fields)
		if fields.is_empty() or size(t) > MAX_BYTES:
			error(tok(-1),"Zkontroluj velikost struktury.","Check the struct size.")
	return t


func stars(t: String) -> String:
	while eat("*"):
		t += "*!" if eat("const") else "*"
		if t.length() > 256:
			error(tok(),"Příliš složitý typ.","Type too complex.")
	return t


func declarator(base: String, optional := false) -> Dictionary:
	if not enter():
		return {"name":"","t":"int","token":tok()}
	var t := stars(base)
	var fp := peek() == "(" and peek(1) == "*"
	if fp:
		at += 2
	var token := tok()
	var name := ""
	if ident(peek()):
		name = take().s
	elif not optional:
		error(token,"Chybí jméno proměnné nebo funkce.","Missing variable or function name.")
	var d := {"name":name,"token":token,"t":t}
	if fp:
		expect(")")
		expect("(")
		var args := parameters()
		d.t = signature(t,args.map(func(p): return p.t))+"*"
	elif eat("("):
		d.args = parameters()
	else:
		var dims := []
		while eat("["):
			var n := 0 if peek() == "]" else const_int(expr(),tok())
			if n < 0 or (n == 0 and (dims or tok(-1).s != "[")):
				error(tok(),"Velikost pole musí být kladná.","Array size must be positive.")
			dims.push_front(n)
			expect("]")
		for n in dims:
			d.t = array_type(d.t,n,token)
	depth -= 1
	return d


func parameters() -> Array:
	var args := []
	if peek() == "void" and peek(1) == ")":
		at += 1
	while peek() and peek() != ")":
		var d := declarator(base_type(),true)
		if d.has("args"):
			error(d.token,"Použij ukazatel na funkci.","Use a function pointer.")
		if plain(d.t) in arrays:
			d.t = decay(d.t)
		if not size(d.t):
			error(d.token,"Neplatný typ parametru.","Invalid parameter type.")
		args.append(d)
		if not eat(","):
			break
		if peek() == ")":
			error(tok(),"Za čárkou chybí parametr.","Missing parameter after comma.")
	expect(")")
	return args


func bind(d: Dictionary, persistent: bool) -> void:
	if d.name in scopes.back() or d.name in constants or (scopes.size() == 1 and d.name in functions):
		error(d.token,"Jméno %s už používáš." % d.name,"Name %s is already in use." % d.name)
	slot += 1
	d.slot = slot
	d.persistent = persistent
	scopes.back()[d.name] = d


func declaration(global := false) -> Dictionary:
	var token := tok()
	var alias := eat("typedef")
	var persistent := eat("static") or global
	var base := base_type()
	var node := {"k":"decl","line":token.line,"items":[]}
	if eat(";"):
		return node
	while not bad:
		var d := declarator(base)
		if alias:
			if d.has("args") or d.name in aliases:
				error(d.token,"Neplatný typedef.","Invalid typedef.")
			aliases[d.name] = d.t
		elif d.has("args"):
			if not global:
				error(d.token,"Funkci definuj mimo tělo jiné funkce.","Define the function outside other functions.")
			function_decl(d)
			return node
		else:
			bind(d,persistent)
			if eat("="):
				d.init = initializer(d.t)
				if persistent and not bad and not static_initializer(d.init):
					error(d.token,"Statická nebo globální proměnná potřebuje konstantní inicializaci.",
						"Static and global variables need constant initializers.",
						"Výpočet přesuň do těla funkce.","Move the calculation into the function body.")
				if d.t.ends_with("[0]"):
					d.t = d.init.t
			if not size(d.t):
				error(d.token,"Chybí úplný typ nebo velikost pole.","Incomplete type or missing array size.")
			node.items.append(d)
		if not eat(","):
			break
	expect(";")
	if global:
		globals.append(node)
	elif node.items:
		rt._statements += 1
	return node


func static_initializer(root: Dictionary) -> bool:
	var pending := [root]
	while pending:
		var e: Dictionary = pending.pop_back()
		match e.k:
			"num","fn","str","text": pass
			"var":
				if not e.persistent or plain(e.t) not in arrays:
					return false
			"init":
				for item in e.items:
					pending.append(item.e)
			"unary":
				if e.op == "&":
					var v: Dictionary = e.a
					while v.k in ["index","field"]:
						if v.k == "index":
							pending.append(v.b)
						elif v.through:
							return false
						v = v.a
					if v.k != "str" and not v.get("persistent",false):
						return false
				elif e.op == "*":
					return false
				else:
					pending.append(e.a)
			"cast": pending.append(e.a)
			"binary":
				if e.op == ",":
					return false
				pending.append_array([e.a,e.b])
			"cond": pending.append_array([e.a,e.yes,e.no])
			_: return false
	return true


func function_decl(d: Dictionary) -> void:
	var params: Array = d.args.map(func(p): return plain(p.t))
	var sig := signature(plain(d.t),params)
	var fn: Dictionary = functions.get(d.name,{"sig":sig,"id":functions.size()+1,"t":plain(d.t),"params":params})
	if fn.sig != sig or fn.has("header") or d.name in scopes[0] or (d.t != "void" and not size(d.t)):
		error(d.token,"Deklarace funkce nesouhlasí.","Conflicting function declaration.")
		return
	functions[d.name] = fn
	if eat(";"):
		return
	if fn.has("body"):
		error(d.token,"Funkci už máš definovanou.","Function already defined.")
		return
	current = d.name
	fn.args = d.args
	scopes.append({})
	for arg in d.args:
		if not arg.name:
			error(arg.token,"Pojmenuj parametr funkce.","Name the parameter.")
		bind(arg,false)
	var before: int = rt._statements
	fn.body = block(false)
	counts[current] = rt._statements-before
	if d.t != "void" and current != "main" and not returns(fn.body):
		error(tok(-1),"Funkce %s nevrací vždy hodnotu." % current,"Function %s does not always return a value." % current,
			"Doplň return s hodnotou.","Add return with a value.","return")
	scopes.pop_back()
	current = ""


func returns(n: Dictionary) -> bool:
	match n.k:
		"return": return true
		"block":
			for child in n.body:
				if returns(child):
					return true
		"if": return not n.no.is_empty() and returns(n.yes) and returns(n.no)
		"switch":
			if not n.cases.has("default"):
				return false
			var ends := false
			for i in range(n.body.size()-1,-1,-1):
				if n.body[i].k == "break":
					ends = false
				elif returns(n.body[i]):
					ends = true
				if i in n.cases.values() and not ends:
					return false
			return ends and not n.body.size() in n.cases.values()
		"expr": return n.e.k == "call" and n.e.a.get("fn","") == "exit"
	return false


func block(scope := true, selection := false) -> Dictionary:
	var n := {"k":"block","body":[],"cases":{},"line":tok().line}
	expect("{")
	var local_aliases := aliases.duplicate()
	var local_tags := tags.duplicate()
	var local_constants := constants.duplicate()
	if scope:
		scopes.append({})
	while peek() and peek() != "}":
		if selection and peek() in ["case","default"]:
			var token := take()
			var key: Variant = "default" if token.s == "default" else const_int(expr(),token)
			if n.cases.has(key):
				error(token,"Hodnota case se opakuje.","Duplicate case label.")
			n.cases[key] = n.body.size()
			expect(":")
		elif type_start(peek()) or peek() in ["static","typedef"]:
			var d := declaration()
			if d.items:
				n.body.append(d)
		else:
			n.body.append(statement())
	expect("}")
	if scope:
		scopes.pop_back()
	aliases = local_aliases
	tags = local_tags
	constants = local_constants
	return n


func condition() -> Dictionary:
	var token := tok()
	var e := expr(1)
	scalar(e,token)
	if e.k == "assign" and e.op == "=":
		rt.report(token.line,token.col,1,"assignment","V podmínce přiřazuješ hodnotu.","You are assigning in a condition.",
			"Pro porovnání použij ==.","Use == to compare.","warning")
	return e


func statement() -> Dictionary:
	if not enter():
		return {"k":"empty","line":tok().line}
	var n := _statement()
	depth -= 1
	return n


func _statement() -> Dictionary:
	var token := tok()
	if peek() == "{":
		return block()
	var n := {"k":token.s,"line":token.line}
	rt._statements += 1
	match token.s:
		"if","while","switch":
			at += 1
			expect("(")
			n.cond = condition()
			expect(")")
			if n.k == "if":
				n.yes = statement()
				n.no = statement() if eat("else") else {}
			elif n.k == "switch":
				if not integer(n.cond.t):
					error(token,"switch potřebuje celé číslo.","switch needs an integer.")
				switches += 1
				var b := block(true,true)
				n.body = b.body
				n.cases = b.cases
				switches -= 1
			else:
				loops += 1
				n.body = statement()
				loops -= 1
		"do","for":
			at += 1
			scopes.append({})
			if n.k == "for":
				expect("(")
				if type_start(peek()):
					n.init = declaration()
				elif not eat(";"):
					n.init = {"k":"expr","e":expr(1),"line":token.line}
					expect(";")
				if peek() != ";":
					n.cond = condition()
				expect(";")
				if peek() != ")":
					n.next = expr(1)
				expect(")")
			loops += 1
			n.body = statement()
			loops -= 1
			if n.k == "do":
				expect("while")
				expect("(")
				n.cond = condition()
				expect(")")
				expect(";")
			scopes.pop_back()
		"break","continue":
			at += 1
			if not loops and (not switches or n.k == "continue"):
				error(token,"Tady %s nedává smysl." % n.k,"Misplaced %s." % n.k)
			expect(";")
		"return":
			at += 1
			var t: String = functions[current].t
			if peek() != ";":
				n.e = expr(1)
				if t == "void":
					error(token,"Funkce void nevrací hodnotu.","A void function cannot return a value.")
				compatible(t,n.e,token)
			elif t != "void":
				error(token,"Za return doplň hodnotu.","Add a value after return.")
			expect(";")
		";":
			at += 1
			n.k = "empty"
		_:
			n.k = "expr"
			n.e = expr(1)
			expect(";")
	return n


func initializer(t: String) -> Dictionary:
	if not enter():
		return literal(0,tok())
	var n := _initializer(t)
	depth -= 1
	return n


func _initializer(t: String) -> Dictionary:
	var token := tok()
	var a := plain(t)
	var arr := a in arrays
	if not eat("{"):
		var e := expr()
		if arr and e.k == "str" and plain(sub(a)) == "char":
			if arrays[a].n > 0 and arrays[a].n < e.bytes.size()-1:
				error(token,"Text se nevejde do pole.","The string does not fit in the array.")
			return {"k":"text","line":token.line,"t":e.t if not arrays[a].n else t,"bytes":e.bytes}
		if arr:
			error(token,"Pole inicializuj ve složených závorkách.","Use braces for the array initializer.")
		compatible(t,e,token)
		return e
	var fields: Dictionary = records[a].fields if a in records else {}
	var limit: int = arrays[a].n if arr else maxi(1,fields.size())
	var n := {"k":"init","line":token.line,"t":t,"items":[]}
	var i := 0
	if peek() == "}":
		error(token,"Pro nulovou inicializaci napiš {0}.","Use {0} for zero initialization.")
	while peek() and peek() != "}":
		if eat("."):
			var field := take()
			i = fields.keys().find(field.s)
			if i < 0:
				unknown(field,fields.keys())
				break
			expect("=")
		elif arr and eat("["):
			i = const_int(expr(),tok())
			expect("]")
			expect("=")
		if i < 0 or i >= MAX_BYTES or (limit and i >= limit):
			error(tok(),"Příliš mnoho hodnot pro tento typ.","Too many initializers for this type.")
			break
		var field: Dictionary = fields[fields.keys()[i]] if fields else {}
		var typ: String = sub(a) if arr else field.get("t",t)
		var offset: int = i*size(typ) if arr else field.get("offset",0)
		if peek() == "0" and peek(1) == "}" and i == 0 and (plain(typ) in arrays or plain(typ) in records):
			at += 1
		else:
			n.items.append({"offset":offset,"t":typ,"e":initializer(typ)})
		i += 1
		if not eat(","):
			break
	expect("}")
	if arr and not limit:
		n.t = array_type(sub(a),i,token)
	return n


func const_int(e: Dictionary, token: Dictionary) -> int:
	if not enter():
		return 0
	var n := constant_value(e,token)
	depth -= 1
	return n


func constant_value(e: Dictionary, token: Dictionary) -> int:
	if not bad and integer(e.t):
		if e.k == "num":
			return e.v
		if e.k == "unary" and e.op in ["-","+","~","!"]:
			var v := const_int(e.a,token)
			match e.op:
				"-": return -v
				"+": return v
				"~": return ~v
				"!": return int(not v)
		if e.k == "binary":
			var x := const_int(e.a,token)
			var y := const_int(e.b,token)
			match e.op:
				"+": return x+y
				"-": return x-y
				"*": return x*y
				"<<":
					if y >= 0 and y < 63:
						return x << y
				"/":
					if y != 0 and not (y == -1 and x == -9223372036854775807-1):
						@warning_ignore("integer_division")
						return x/y
	error(token,"Použij celočíselnou konstantu.","Use an integer constant.")
	return 0


func expr(minimum := 2) -> Dictionary:
	if not enter():
		return literal(0,tok())
	var a := prefix()
	var count := 0
	while not bad and PREC.get(peek(),0) >= minimum:
		var token := take()
		var p: int = PREC[token.s]
		count += 1
		if count > 64:
			error(token,"Rozděl dlouhý výraz.","Split this long expression.")
			break
		if p == 3:
			scalar(a,token)
			var yes := expr(1)
			expect(":")
			var no := expr(3)
			var t := decay(yes.t)
			if t in SIZES and decay(no.t) in SIZES:
				t = common(t,no.t)
			elif pointer(decay(no.t)):
				t = decay(no.t)
				compatible(t,yes,token)
			else:
				compatible(t,no,token)
			a = {"k":"cond","t":t,"a":a,"yes":yes,"no":no,"line":token.line}
		else:
			a = binary(token,a,expr(p if p == 2 else p+1))
	depth -= 1
	return a


func prefix() -> Dictionary:
	var token := tok()
	if eat("sizeof"):
		var t: String
		if peek() == "(" and type_start(peek(1)):
			at += 1
			var abstract_type := declarator(base_type(),true)
			if abstract_type.name or abstract_type.has("args"):
				error(abstract_type.token,"V sizeof napiš jen typ nebo výraz.","Use just a type or an expression in sizeof.")
			t = abstract_type.t
			expect(")")
		else:
			t = expr(14).t
		if not size(t):
			error(token,"Neznámá velikost typu.","Unknown type size.")
		return literal(size(t),token,"ulong")
	if peek() in ["!","+","-","~","*","&","++","--"]:
		at += 1
		var a := expr(14)
		var t := decay(a.t)
		var n := {"k":"unary","op":token.s,"a":a,"line":token.line,"t":promote(t)}
		match token.s:
			"*":
				if not pointer(t) or (not size(sub(t)) and not sub(t) in signatures):
					error(token,"Za * potřebuješ ukazatel na úplný typ.","Use a pointer to a complete type after *.")
				elif sub(t) in signatures:
					return a
				n.t = sub(t)
				n.lv = true
			"&":
				if a.k == "fn":
					return a
				if not a.get("lv",false):
					error(token,"& potřebuje adresovatelný objekt.","& needs an addressable object.")
				n.t = a.t+"*"
			"!":
				scalar(a,token)
				n.t = "int"
			"++","--":
				return increment(a,token,false)
			_:
				if not t in SIZES or (token.s == "~" and not integer(t)):
					error(token,"Zkontroluj typ operandu.","Check the operand type.")
		return n
	var a: Dictionary
	if peek() == "(" and type_start(peek(1)):
		at += 1
		var t := stars(base_type())
		expect(")")
		if peek() == "{":
			a = initializer(t)
			a.lv = true
		else:
			var value := expr(14)
			if plain(t) in records or plain(t) in arrays:
				error(token,"Tento typ nelze přetypovat.","Invalid cast.")
			compatible(t,value,token,true)
			return {"k":"cast","a":value,"line":token.line,"t":t}
	else:
		a = primary()
	var count := 0
	while not bad:
		count += 1
		if count > 64:
			error(tok(),"Rozděl dlouhý výraz.","Split this long expression.")
			break
		var op := tok()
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
			var t := sub(decay(a.t))
			if not pointer(decay(a.t)) or not integer(index.t) or not size(t):
				error(op,"Použij pole a celočíselný index.","Use an array and an integer index.")
			a = {"k":"index","line":op.line,"t":t,"a":a,"b":index,"lv":true}
		elif eat(".") or eat("->"):
			var through: bool = op.s == "->"
			var t: String = sub(decay(a.t)) if through else a.t
			var key := take()
			if (through and not pointer(decay(a.t))) or plain(t) not in records:
				error(op,"Pro strukturu použij tečku, pro ukazatel ->.","Use . on a struct and -> on a pointer.")
				break
			var fields: Dictionary = records[plain(t)].fields
			if not fields.has(key.s):
				unknown(key,fields.keys())
				break
			var f: Dictionary = fields[key.s]
			var ft: String = f.t
			if t.ends_with("!"):
				ft = qualify(ft,key)
			a = {"k":"field","line":key.line,"t":ft,"a":a,"through":through,
				"offset":f.offset,"lv":through or a.get("lv",false),"name":key.s}
		elif eat("++") or eat("--"):
			a = increment(a,op,true)
		else:
			break
	return a


func increment(a: Dictionary, token: Dictionary, post: bool) -> Dictionary:
	writable(a,token)
	scalar(a,token)
	var t := decay(a.t)
	var step := size(sub(t)) if pointer(t) else 1
	if not step:
		error(token,"Velikost prvku není známá.","Unknown element size.")
	return {"k":"inc","a":a,"line":token.line,"post":post,"t":t,"step":step if token.s == "++" else -step}


func primary() -> Dictionary:
	var token := take()
	var s: String = token.s
	if not s or bad:
		error(token,"Chybí výraz.","Missing expression.")
		return literal(0,token)
	if s == "(":
		var e := expr(1)
		expect(")")
		return e
	if s.begins_with('"'):
		var bytes := unescape(token)
		while peek().begins_with('"'):
			bytes.append_array(unescape(take()))
		var end := bytes.find(0)
		var text := decode(bytes.slice(0,end) if end >= 0 else bytes)
		bytes.append(0)
		return {"k":"str","t":array_type("char",bytes.size(),token),"bytes":bytes,
			"text":text,"line":token.line,"id":at,"lv":true}
	if s.begins_with("'"):
		var bytes := unescape(token)
		if bytes.size() != 1:
			error(token,"Znak musí mít jeden bajt.","A character must be one byte.")
			return literal(0,token)
		return literal(fit(bytes[0],"char"),token)
	if s[0] in "0123456789.":
		return number(token)
	if s in ["true","false"]:
		require_header(token,"stdbool.h")
	if s in ["EOF","stdin"]:
		require_header(token,"stdio.h")
	if s == "stdin":
		return literal(1,token,"FILE*")
	if s in ["INT_MIN","INT_MAX","CHAR_BIT"]:
		require_header(token,"limits.h")
	if s in constants:
		return literal(constants[s],token)
	var names := []
	for i in range(scopes.size()-1,-1,-1):
		if s in scopes[i]:
			var d: Dictionary = scopes[i][s]
			return {"k":"var","t":d.t,"line":token.line,"slot":d.slot,"name":s,"persistent":d.persistent,"lv":true}
		names.append_array(scopes[i].keys())
	if s in functions:
		var fn: Dictionary = functions[s]
		if fn.has("header"):
			require_header(token,fn.header)
			if s in api_names and not rt.api_available(api_names[s]):
				error(token,"Volání %s ještě nemáš odemčené." % s,"You have not unlocked %s yet." % s)
		else:
			called[s] = token
		return {"k":"fn","t":fn.sig+"*","fn":s,"v":fn.id,"line":token.line}
	if ident(s):
		unknown(token,names+functions.keys()+constants.keys())
	else:
		error(token,"Tady čekám výraz.","Expected an expression here.")
	return literal(0,token)

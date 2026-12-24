extends "res://scripts/systems/lang/typed_lexer.gd"

const PREC := {"=":1, "+=":1, "-=":1, "*=":1, "/=":1, "%=":1, "|=":1, "&=":1, "^=":1,
	"?":2, "??":3, "||":4, "&&":5, "|":6, "^":7, "&":8, "==":9, "!=":9,
	"<":10, ">":10, "<=":10, ">=":10, "<<":11, ">>":11, ">>>":11, "+":12, "-":12, "*":13, "/":13, "%":13}
const MODS := ["public","private","protected","internal","static","final","abstract","virtual","override","readonly","const","sealed"]
const TYPES := ["int","long","double","char","string","String","bool","boolean","void","var"]
var classes := {}
var funcs: Array = []
var top: Array = []
var arrow: String


func parse(runtime: RefCounted, code: String) -> void:
	rt = runtime
	java = rt.dialect == "java"
	arrow = "->" if java else "=>"
	lex(code)
	while peek() != "":
		var start := index
		if peek() == ("import" if java else "using") and peek(1) != "(" and peek(2) in [".",";"]:
			take()
			eat("static")
			ident()
			while eat(".") and not eat("*"):
				ident()
			need(";")
			continue
		var mods := modifiers()
		if peek() in ["record","class","struct","interface","enum"]:
			read_class(mods)
		elif looks_like_decl(true) or (java and peek() == "<"):
			member("", mods)
		else:
			index = start
			if java:
				fail(here(), "Příkaz patří do funkce.", "Put statements inside a method.")
			else:
				top.append(statement())
		if start == index:
			fail(here(), "Chybí příkaz.", "Expected a statement.")
	if not bad and not java:
		fold_using(top)


# Životnost „using var“ končí s právě rozebraným blokem, i při return nebo výjimce.
func fold_using(nodes: Array) -> void:
	var count := 0
	for i in range(nodes.size()-1,-1,-1):
		if nodes[i].get("deferred_dispose",false):
			count += 1
			if count > 32:
				fail(nodes[i],"Příliš mnoho vnořených zdrojů.","Too many nested resources.")
				return
			nodes[i].body = nodes.slice(i+1)
			nodes.resize(i+1)


func modifiers() -> Array:
	var result := []
	while peek() in MODS:
		result.append(take())
	return result


func read_class(mods: Array) -> void:
	var t := here().duplicate()
	t.k = take()
	t.name = ident()
	t.generic = type_param()
	t.fields = {}
	t.bases = []
	t.mods = mods
	t.constants = []
	if classes.has(t.name) or (java and t.k == "struct"):
		fail(t, "Neplatná definice typu.", "Invalid type declaration.")
	classes[t.name] = t
	if t.k == "record":
		for f in parameters():
			f.mods = ["readonly"]
			f.a = {}
			t.fields[f.name] = f
		if not java and eat(";"):
			return
	while eat("extends" if java else ":") or (java and eat("implements")):
		t.bases.append(type_name())
		while eat(","):
			t.bases.append(type_name())
	need("{")
	if t.k == "enum":
		while peek() != "}" and not bad:
			t.constants.append(ident())
			if not eat(","):
				break
		eat(";")
	while peek() != "" and peek() != "}":
		if java and eat("@"):
			need("Override")
		member(t.name, modifiers())
	need("}")


func type_param() -> String:
	if not eat("<"):
		return ""
	var name := ident()
	need(">")
	return name


func type_name() -> String:
	if not descend():
		return ""
	var s := ident()
	if (java and s in ["bool","string","object","Dictionary","Func","Action"]) or (not java and s in ["boolean","Integer","ArrayList","HashMap","ArrayDeque"]):
		fail(here(-1),"Tento typ pat?? do jin?ho jazyka.","This type belongs to another language.")
	if java and s == "Map" and eat("."):
		need("Entry")
		s = "Entry"
	if eat("<"):
		var parts := []
		if peek() != ">":
			parts.append(type_name())
			while eat(","):
				parts.append(type_name())
		need(">")
		s += "<" + ",".join(parts) + ">"
	while peek() == "[" and peek(1) == "]":
		if s.count("[]") >= 10:
			fail(here(), "Příliš mnoho rozměrů pole.", "Too many array dimensions.")
			break
		index += 2
		s += "[]"
	if not java and eat("?"):
		s += "?"
	depth -= 1
	return s


func looks_like_decl(function := false) -> bool:
	if not peek().is_valid_unicode_identifier() or peek() in ["new","return","throw","case","else","do","break","continue","yield"]:
		return false
	var i := 1
	if java and peek() == "Map" and peek(1) == "." and peek(2) == "Entry":
		i = 3
	if peek(i) == "<":
		var level := 1
		i += 1
		while level and peek(i) != "":
			if peek(i) == "<":
				level += 1
			elif peek(i) == ">":
				level -= 1
			elif peek(i) not in [",","[","]","?"] and not peek(i).is_valid_unicode_identifier():
				return false
			i += 1
	while peek(i) == "[" and peek(i+1) == "]":
		i += 2
	if not java and peek(i) == "?":
		i += 1
	return peek(i).is_valid_unicode_identifier() and (not function or peek(i+1) in ["(","<"])


func parameters() -> Array:
	need("(")
	var args := []
	while not bad and peek() != ")":
		var p := here().duplicate()
		p.mode = take() if not java and peek() in ["ref","out"] else ""
		if java:
			eat("final")
		p.ty = type_name()
		p.name = ident()
		args.append(p)
		if not eat(","):
			break
	need(")")
	return args


func member(owner: String, mods: Array) -> void:
	var n := here().duplicate()
	n.owner = owner
	n.mods = mods
	n.generic = type_param() if java else ""
	n.ctor = owner != "" and peek() == owner and peek(1) == "("
	n.ty = "void" if n.ctor else type_name()
	n.name = ident()
	if not java:
		n.generic = type_param()
	if peek() != "(":
		if owner == "":
			fail(n, "Chybí hlavička funkce.", "Expected a function header.")
			return
		n.a = {}
		n.getter = {}
		if not java and eat("{"):
			need("get")
			need(";")
			if eat("set") or eat("init"):
				need(";")
			else:
				n.mods.append("readonly")
			need("}")
			if peek() != "=":
				classes[owner].fields[n.name] = n
				return
		if not java and eat("=>"):
			n.getter = expr()
			n.mods.append("readonly")
		elif eat("="):
			n.a = expr()
		need(";")
		classes[owner].fields[n.name] = n
		return
	n.params = parameters()
	if java and eat("throws"):
		type_name()
		while eat(","):
			type_name()
	n.base_args = []
	if n.ctor and not java and eat(":"):
		need("base")
		need("(")
		n.base_args = arguments()
	var before: int = rt._statements
	n.body = []
	if eat(";"):
		n.mods.append("abstract")
	elif not java and eat("=>"):
		var st := here().duplicate()
		st.k = "expr" if n.ty == "void" else "return"
		st.a = expr()
		n.body.append(st)
		rt._statements += 1
		need(";")
	else:
		need("{")
		if java and n.ctor and eat("super"):
			need("(")
			n.base_args = arguments()
			need(";")
		n.body = block()
	n.count = rt._statements - before
	funcs.append(n)


func block() -> Array:
	var body := []
	while peek() not in ["}", ""]:
		body.append(statement())
	need("}")
	if not java and not bad:
		fold_using(body)
	return body


func body() -> Array:
	return block() if eat("{") else [statement()]


func statement() -> Dictionary:
	if not descend():
		return {}
	var n := read_statement()
	depth -= 1
	return n


func parens() -> Dictionary:
	need("(")
	var n := expr()
	need(")")
	return n


func read_statement() -> Dictionary:
	var n := here().duplicate()
	n.k = peek()
	if eat("{"):
		n.k = "block"
		n.body = block()
		return n
	rt._statements += 1
	if eat("if"):
		n.a = parens()
		n.body = body()
		n.other = body() if eat("else") else []
	elif eat("while") or eat("do"):
		if n.k == "while":
			n.a = parens()
		n.body = body()
		if n.k == "do":
			need("while")
			n.a = parens()
			need(";")
	elif eat("for") or (not java and eat("foreach")):
		need("(")
		n.init = simple() if peek() != ";" else {}
		if n.k == "foreach" or (java and peek() == ":"):
			need(":" if java else "in")
			n.k = "each"
			if n.init.get("k") != "decl" or not n.init.get("a", {}).is_empty():
				fail(n, "Doplň typ a jméno.", "Supply a type and name.")
			n.a = expr()
		else:
			need(";")
			n.a = expr() if peek() != ";" else {}
			need(";")
			n.inc = expr() if peek() != ")" else {}
		need(")")
		n.body = body()
	elif eat("switch"):
		n.a = parens()
		n.arms = switch_arms(false)
	elif eat("try") or (not java and eat("using")):
		n.resources = []
		n.handlers = []
		n.cleanup = []
		if n.k == "using" and peek() != "(":
			var resource := simple()
			if resource.get("k") != "decl":
				fail(n,"Dopl? deklaraci zdroje.","Declare the resource.")
			need(";")
			n.resources.append(resource)
			n.deferred_dispose = true
			n.body = []
			return n
		if (java or n.k == "using") and eat("("):
			while not bad and peek() != ")":
				var res := simple()
				if res.get("k") != "decl":
					fail(n, "Doplň deklaraci zdroje.", "Declare the resource.")
				n.resources.append(res)
				if not java or not eat(";"):
					break
			need(")")
		n.body = body()
		while eat("catch"):
			var h := {"ty":"Exception","name":""}
			if eat("("):
				h.ty = type_name()
				if peek() != ")":
					h.name = ident()
				need(")")
			h.body = body()
			n.handlers.append(h)
		if eat("finally"):
			n.cleanup = body()
		elif n.handlers.is_empty() and n.resources.is_empty():
			fail(n, "Doplň catch nebo finally.", "Add catch or finally.")
	elif eat("return") or eat("throw"):
		n.a = expr() if peek() != ";" else {}
		need(";")
	elif eat("break") or eat("continue"):
		need(";")
	elif eat(";"):
		n.k = "empty"
	else:
		n = simple()
		need(";")
	return n


func simple() -> Dictionary:
	var n := here().duplicate()
	n.fixed = eat("final" if java else "const")
	if looks_like_decl():
		n.k = "decl"
		n.ty = type_name()
		n.name = ident()
		n.a = expr() if eat("=") else {}
		if eat(","):
			var items := [n]
			while not bad:
				var item := here().duplicate()
				item.merge({"k":"decl","ty":n.ty,"fixed":n.fixed,"name":ident()})
				item.a = expr() if eat("=") else {}
				items.append(item)
				if not eat(","):
					break
			return {"k":"group","l":n.l,"c":n.c,"s":n.s,"body":items}
	else:
		n.k = "expr"
		n.a = expr()
	return n


func switch_arms(expression: bool) -> Array:
	need("{")
	var arms := []
	while not bad and peek() != "}":
		var arm := {"key":{}, "body":[], "stop":true}
		if not java and expression:
			if not eat("_"):
				arm.key = expr(2)
			need("=>")
			arm.a = expr()
			eat(",")
		else:
			if not eat("default"):
				need("case")
				arm.key = expr(2)
			if java and eat("->"):
				if expression:
					arm.a = expr()
					need(";")
				else:
					arm.body = body()
			else:
				need(":")
				if expression:
					fail(here(), "Použij ->.", "Use ->.")
				arm.stop = false
				while peek() not in ["", "case","default","}"]:
					arm.body.append(statement())
		arms.append(arm)
	need("}")
	return arms


func arguments(end := ")") -> Array:
	var args := []
	while peek() != end and not bad:
		if not java and peek() in ["ref","out"]:
			var n := here().duplicate()
			n.k = take()
			n.ty = type_name() if n.k == "out" and looks_like_decl() else ""
			n.name = ident()
			args.append(n)
		else:
			args.append(expr())
		if not eat(","):
			break
	need(end)
	return args


func expr(minimum := 1) -> Dictionary:
	if not descend():
		return {}
	var left := atom(minimum)
	var chain := 0
	while not bad:
		chain += 1
		if chain > 64:
			fail(here(), "Výraz je příliš dlouhý.", "The expression is too long.")
			break
		var n := here().duplicate()
		n.a = left
		if eat("("):
			n.k = "call"
			n.args = arguments()
		elif eat(".") or (not java and eat("?.")):
			n.k = "member"
			n.name = ident()
		elif java and eat("::"):
			n.k = "reference"
			n.name = ident()
		elif eat("["):
			n.k = "index"
			n.b = expr()
			need("]")
		elif eat("++") or eat("--"):
			n.k = "post"
		elif not java and eat("with"):
			n.k = "with"
			need("{")
			n.items = arguments("}")
		elif not java and eat("switch"):
			n.k = "choose"
			n.arms = switch_arms(true)
		elif not java and peek() == "<" and peek(1).is_valid_unicode_identifier() and peek(2) == ">" and peek(3) == "(":
			left.generic = type_param()
			continue
		else:
			var op := peek()
			if op in ["<",">"] and peek(1) == op and here(1).c == n.c + 1:
				op += op
				if op == ">>" and peek(2) == ">":
					op += ">"
			var prec: int = PREC.get(op, 0)
			if prec < minimum or (java and op == "??"):
				break
			index += op.length() if op in [">>>",">>","<<"] else 1
			n.s = op
			if op == "?":
				n.k = "ternary"
				n.b = expr()
				need(":")
				n.other = expr(2)
			else:
				n.k = "assign" if prec == 1 else "binary"
				n.b = expr(prec if prec in [1,3] else prec + 1)
		left = n
	depth -= 1
	return left


func atom(minimum: int) -> Dictionary:
	var n := here().duplicate()
	var s := take()
	n.k = "literal"
	if s in ["!","+","-","~","++","--"]:
		n.k = "unary"
		n.a = expr(14)
	elif s == "(":
		var j := 0
		while peek(j).is_valid_unicode_identifier() or peek(j) == ",":
			j += 1
		if minimum == 1 and peek(j) == ")" and peek(j+1) == arrow:
			n.k = "lambda"
			n.names = []
			while peek() != ")" and not bad:
				n.names.append(ident())
				if not eat(","):
					break
			need(")")
			need(arrow)
			lambda_body(n)
		elif peek() in TYPES and peek(1) == ")":
			n.k = "convert"
			n.ty = take()
			need(")")
			n.a = expr(14)
		else:
			n = expr()
			need(")")
	elif s == "new" or s == "{":
		n.k = "new"
		n.args = []
		n.items = []
		n.size_expr = {}
		n.ty = ""
		if s == "new":
			if peek() == "[":
				need("[")
				need("]")
				n.ty = "var[]"
			elif peek() != "(":
				n.ty = type_name()
			if eat("["):
				n.size_expr = expr()
				n.ty += "[]"
				need("]")
			elif eat("("):
				n.args = arguments()
			elif peek() != "{":
				need("(")
		if s == "{" or eat("{"):
			n.items = arguments("}")
	elif s == "[" and not java:
		n.k = "new"
		n.merge({"args":[],"size_expr":{},"ty":"","items":arguments("]")})
		if peek() == "=" and n.items.size() == 1:
			n.k = "key"
			n.a = n.items[0]
	elif java and s == "switch":
		n.k = "choose"
		n.a = parens()
		n.arms = switch_arms(true)
	elif s == "$" and not java:
		n.k = "format"
		n.args = []
		while not bad and not eat("$end"):
			if eat("{"):
				var part := expr()
				if eat(":"):
					var spec := take()
					if not spec.begins_with("F") or not spec.substr(1).is_valid_int() or spec.substr(1).length() > 2:
						fail(n, "Použij formát F2.", "Use a format like F2.")
					part.digits = int(spec.substr(1))
				need("}")
				n.args.append(part)
			elif peek().begins_with('"'):
				n.args.append(atom(1))
			else:
				fail(n, "Neplatná interpolace.", "Invalid interpolation.")
	elif s in ["true","false","null"]:
		n.ty = "null" if s == "null" else "bool"
		n.v = null if s == "null" else s == "true"
	elif s.begins_with('"') or s.begins_with("'"):
		n.ty = "char" if s[0] == "'" else "string"
		n.v = s.substr(1,s.length()-2).c_unescape()
		if n.ty == "char" and n.v.length() != 1:
			fail(n, "Mezi apostrofy patří jeden znak.", "Put one character between single quotes.")
	elif s != "" and (s[0].is_valid_int() or s.begins_with(".")):
		number(n, s.to_lower().replace("_",""))
	elif s.is_valid_unicode_identifier():
		if minimum == 1 and eat(arrow):
			n.k = "lambda"
			n.names = [s]
			lambda_body(n)
		else:
			n.k = "name"
			n.name = s
	else:
		fail(n, "Chybí výraz.", "Expected an expression.", "Doplň hodnotu nebo jméno.", "Add a value or name.")
	return n


func lambda_body(n: Dictionary) -> void:
	if eat("{"):
		n.body = block()
	else:
		n.a = expr()


func number(n: Dictionary, s: String) -> void:
	var wide := s.ends_with("l")
	s = s.trim_suffix("l")
	n.ty = "long" if wide else "int"
	if s.begins_with("0x") or s.begins_with("0b"):
		if s.length() > (18 if s[1] == "x" else 66):
			fail(n, "Příliš velké číslo.", "Number too large.")
			return
		n.v = s.hex_to_int() if s[1] == "x" else s.bin_to_int()
		if java and not wide and n.v >= 2147483648 and n.v <= 4294967295:
			n.v -= 4294967296
	elif s.is_valid_int():
		if s.length() > 19 or (s.length() == 19 and s > "9223372036854775807"):
			fail(n, "Číslo je mimo rozsah long.", "Number outside the long range.")
			return
		n.v = s.to_int()
	else:
		n.ty = "double"
		n.v = s.trim_suffix("d").to_float()
		if not is_finite(n.v):
			fail(n, "Číslo je mimo rozsah double.", "Number outside the double range.")
		return
	if n.v > 2147483647:
		if java and not wide and not (n.v == 2147483648 and here(-2).s == "-"):
			fail(n, "Pro long přidej L.", "Append L for long.")
		n.ty = "long"

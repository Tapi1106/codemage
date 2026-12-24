extends "res://scripts/systems/lang/typed_lexer.gd"

const PREC := {"??=":1,"=":1, "+=":1, "-=":1, "*=":1, "/=":1, "%=":1, "|=":1, "&=":1, "^=":1,
	"?":2, "??":3, "||":4, "&&":5, "|":6, "^":7, "&":8, "==":9, "!=":9,
	"<":10, ">":10, "<=":10, ">=":10, "<<":11, ">>":11, ">>>":11, "+":12, "-":12, "*":13, "/":13, "%":13}
const MODS := ["public","private","protected","internal","static","final","abstract","virtual","override","readonly","const","sealed"]
const TYPES := ["byte","short","uint","float","decimal","Integer","Double","Object","int","long","double","char","string","String","bool","boolean","void","var"]
var classes := {}
var funcs: Array = []
var top: Array = []
var arrow: String
var current_class := ""
var constraint := ""
var anonymous := 0
var tuples := {}
var type_names := {}


func parse(runtime: RefCounted, code: String) -> void:
	rt = runtime
	java = rt.dialect == "java"
	arrow = "->" if java else "=>"
	lex(code)
	for i in tokens.size()-1:
		if tokens[i].s in ["class","enum","struct","record","interface"]:
			type_names[tokens[i+1].s] = true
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
	while peek() in MODS or (java and peek() == "default") or (not java and peek() == "new" and peek(1) in MODS):
		result.append(take())
	return result


func read_class(mods: Array) -> void:
	var t := here().duplicate()
	t.k = take()
	t.name = ident()
	t.generic = type_param()
	t.fields = {}
	t.primary = []
	t.permits = []
	t.entries = []
	t.outer = current_class
	t.bases = []
	t.mods = mods
	t.constants = []
	if classes.has(t.name) or (java and t.k == "struct"):
		fail(t, "Neplatná definice typu.", "Invalid type declaration.")
	classes[t.name] = t
	if t.k == "record" or (not java and peek() == "("):
		t.primary = parameters()
		for f in t.primary:
			f.owner = t.name
			f.mods = ["readonly"]
			f.a = {}
			t.fields[f.name] = f
		if not java and eat(";"):
			return
	while eat("extends" if java else ":") or (java and eat("implements")):
		t.bases.append(type_name())
		while eat(","):
			t.bases.append(type_name())
	if java and eat("permits"):
		t.permits.append(ident())
		while eat(","):
			t.permits.append(ident())
	class_body(t)


func class_body(t: Dictionary) -> void:
	if not descend():
		return
	var prior := current_class
	current_class = t.name
	need("{")
	if t.k == "enum":
		while peek() != "}" and not bad:
			var entry := here().duplicate()
			t.constants.append(ident())
			entry.args = arguments() if java and eat("(") else []
			t.entries.append(entry)
			if not eat(","):
				break
		eat(";")
	while peek() != "" and peek() != "}":
		if java and eat("@"):
			need("Override")
		var mods := modifiers()
		if peek() in ["record","class","interface","enum"]:
			read_class(mods)
		else:
			member(t.name,mods)
	need("}")
	current_class = prior
	depth -= 1


func type_param() -> String:
	if not eat("<"):
		return ""
	var name := ident()
	constraint = type_name() if java and eat("extends") else ""
	need(">")
	return name


func type_name() -> String:
	if not descend():
		return ""
	if not java and eat("("):
		var parts := []
		var names := []
		while not bad:
			parts.append(type_name())
			names.append(ident() if peek().is_valid_unicode_identifier() else "")
			if not eat(","):
				break
		need(")")
		var tuple := "Tuple<" + ",".join(parts) + ">"
		tuples[tuple] = names
		depth -= 1
		return tuple
	var s := ident()
	if s == "System" and eat("."):
		if eat("Text"):
			need(".")
		s = ident()
	elif s in classes and peek() == "." and peek(1) in classes:
		take()
		s = ident()
	if (java and s in ["bool","string","object","Dictionary","Func","Action"]) or (not java and s in ["boolean","Integer","ArrayList","HashMap","ArrayDeque"]):
		fail(here(-1),"Tento typ patří do jiného jazyka.","This type belongs to another language.")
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
	if not java and peek() == "[" and peek(1) == "," and peek(2) == "]":
		index += 3
		s = "Matrix<" + s + ">"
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
	if not java and peek() == "(":
		var j := 1
		while peek(j).is_valid_unicode_identifier() or peek(j) == ",":
			j += 1
		return peek(j) == ")" and peek(j+1).is_valid_unicode_identifier() and (not function or peek(j+2) == "(")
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
	if not java and peek(i) == "[" and peek(i+1) == "," and peek(i+2) == "]":
		i += 3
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
		p.fixed = java and eat("final")
		p.variadic = not java and eat("params")
		p.ty = type_name()
		if java and eat("..."):
			p.ty += "[]"
			p.variadic = true
		p.name = ident()
		if not java and eat("="):
			p.optional = expr()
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
	n.constraint = constraint if n.generic != "" else ""
	n.throws = []
	n.ctor = owner != "" and peek() == owner and peek(1) in ["(","{"]
	n.ty = "void" if n.ctor else type_name()
	n.name = ident()
	if not java:
		if n.name == "operator":
			n.name += take()
		n.generic = type_param()
	if n.ctor and java and peek() == "{":
		n.compact = true
		n.params = classes[owner].primary.duplicate(true)
	elif peek() != "(":
		read_field(n)
		return
	else:
		n.params = parameters()
	if not java and eat("where"):
		need(n.generic)
		need(":")
		n.constraint = type_name()
	if java and eat("throws"):
		n.throws.append(type_name())
		while eat(","):
			n.throws.append(type_name())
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


func read_field(n: Dictionary) -> void:
	if n.owner == "":
		fail(n,"Chybí hlavička funkce.","Expected a function header.")
		return
	var fields: Dictionary = classes[n.owner].fields
	n.a = {}
	n.getter = {}
	if "const" in n.mods:
		n.mods.append("static")
	if not java and n.name == "this" and eat("["):
		n.index_ty = type_name()
		n.index_name = ident()
		need("]")
	if not java and eat("{"):
		need("get")
		if eat("=>"):
			n.getter = expr()
		need(";")
		n.private_set = eat("private")
		if eat("set") or eat("init"):
			if eat("=>"):
				n.setter = expr()
			need(";")
		else:
			n.mods.append("readonly")
		need("}")
		if peek() != "=":
			fields[n.name] = n
			return
	while not bad:
		if not java and eat("=>"):
			n.getter = expr()
			n.mods.append("readonly")
		elif eat("="):
			n.a = expr()
		fields[n.name] = n
		if not eat(","):
			break
		n = n.duplicate()
		n.a = {}
		n.name = ident()
	need(";")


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
	if java and peek().is_valid_unicode_identifier() and peek(1) == ":":
		var label := take()
		take()
		n = statement()
		n.label = label
	elif not java and eat("checked"):
		n.body = body()
	elif eat("yield"):
		if not java and eat("break"):
			n.k = "yield_end"
		else:
			if not java:
				need("return")
			n.a = expr()
		need(";")
	elif eat("if"):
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
			n.inc = []
			if peek() != ")":
				n.inc.append(expr())
				while eat(","):
					n.inc.append(expr())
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
				fail(n,"Doplň deklaraci zdroje.","Declare the resource.")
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
				h.types = [h.ty]
				while java and eat("|"):
					h.types.append(type_name())
				if peek() != ")":
					h.name = ident()
				need(")")
			if not java and eat("when"):
				h.guard = parens()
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
		if java and peek() != ";":
			n.label = ident()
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
	if not java and peek() == "var" and peek(1) == "(":
		n.k = "decl"
		n.ty = take()
		n.name = "$tuple"
		take()
		n.names = [ident()]
		while eat(","):
			n.names.append(ident())
		need(")")
		n.a = expr() if eat("=") else {}
	elif looks_like_decl():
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


func pattern(minimum := 1) -> Dictionary:
	if not descend():
		return {}
	var n := here().duplicate()
	if not java and eat("not"):
		n.k = "not"
		n.a = pattern(3)
	elif not java and peek() in [">","<",">=","<="]:
		n.k = "relation"
		take()
		n.a = expr(11)
	elif peek() in TYPES or (peek() in type_names and peek(1) != ".") or (peek().is_valid_unicode_identifier() and peek() not in ["true","false","null"] and (peek(1) in ["(","{"] or peek(1).is_valid_unicode_identifier())):
		n.k = "type_test"
		n.ty = type_name()
		n.fields = []
		if eat("("):
			while not bad and peek() != ")":
				n.fields.append(pattern())
				if not eat(","):
					break
			need(")")
		elif not java and eat("{"):
			while not bad and peek() != "}":
				var key := ident()
				need(":")
				var subpattern := pattern()
				subpattern.field = key
				n.fields.append(subpattern)
				if not eat(","):
					break
			need("}")
		elif peek().is_valid_unicode_identifier() and peek() not in ["when","and","or"]:
			n.bind = ident()
	else:
		n = expr(2)
	while not java and peek() in ["and","or"]:
		var prec := 2 if peek() == "and" else 1
		if prec < minimum:
			break
		var join := here().duplicate()
		join.k = take()
		join.a = n
		join.b = pattern(prec+1)
		n = join
	depth -= 1
	return n


func switch_arms(expression: bool) -> Array:
	need("{")
	var arms := []
	while not bad and peek() != "}":
		var arm := {"key":{}, "body":[], "stop":true}
		if not java and expression:
			if not eat("_"):
				arm.key = pattern()
			if eat("when"):
				arm.guard = expr(2)
			need("=>")
			arm.a = expr()
			eat(",")
		else:
			if not eat("default"):
				need("case")
				arm.key = pattern()
				while java and eat(","):
					var join := here().duplicate()
					join.merge({"k":"or","a":arm.key,"b":pattern()})
					arm.key = join
				if eat("when"):
					arm.guard = expr(2)
			if java and eat("->"):
				if expression and peek() != "{":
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


# Výrazy zpracuje navazující část parseru.
func arguments(_end := ")") -> Array:
	return []


func expr(_minimum := 1) -> Dictionary:
	return {}

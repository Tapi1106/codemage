extends "res://scripts/systems/lang/typed_declarations.gd"

func arguments(end := ")") -> Array:
	var args := []
	while peek() != end and not bad:
		if not java and peek().is_valid_unicode_identifier() and peek(1) == ":":
			var key := take()
			take()
			var arg := expr()
			arg.named = key
			args.append(arg)
		elif not java and peek() in ["ref","out"]:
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
			if not java and peek() == "..":
				n.b = {}
			else:
				n.b = expr()
			if not java and eat(".."):
				n.k = "slice"
				n.end = expr() if peek() != "]" else {}
			elif not java and eat(","):
				n.column = expr()
			need("]")
		elif eat("++") or eat("--"):
			n.k = "post"
		elif minimum <= 10 and eat("instanceof" if java else "is"):
			n.k = "matches"
			n.b = pattern()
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
	if not java and s in ["^","..","throw"]:
		n.k = {"^":"from_end","..":"spread","throw":"raise"}[s]
		n.a = expr(14)
	elif not java and s == "from" and peek(1) == "in":
		n = query(n)
	elif s in ["!","+","-","~","++","--"]:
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
		elif (peek() in TYPES or peek() in type_names or (peek().is_valid_unicode_identifier() and peek()[0] == peek()[0].to_upper() and peek(2).is_valid_unicode_identifier())) and (peek(1) == ")" or (peek(1) == "[" and peek(2) == "]" and peek(3) == ")")):
			n.k = "convert"
			n.ty = type_name()
			need(")")
			n.a = expr(14)
		else:
			var head := expr()
			if not java and eat(","):
				n.k = "tuple"
				n.args = [head,expr()]
				while eat(","):
					n.args.append(expr())
			else:
				n = head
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
				if not java and eat(","):
					n.ty = "Matrix<" + n.ty + ">"
					n.width = expr()
				else:
					n.ty += "[]"
				need("]")
				if java and eat("["):
					n.width = expr() if peek() != "]" else {}
					n.ty += "[]"
					need("]")
			elif eat("("):
				n.args = arguments()
			elif peek() != "{":
				need("(")
		if java and peek() == "{" and not n.ty.ends_with("[]") and s == "new":
			anonymous += 1
			var cl := here().duplicate()
			cl.merge({"name":"$anonymous"+str(anonymous),"k":"class","outer":current_class,"bases":[n.ty],"fields":{},"generic":"","mods":[],"primary":[],"permits":[]})
			classes[cl.name] = cl
			n.ty = cl.name
			class_body(cl)
		elif s == "{" or eat("{"):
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
				if eat(","):
					var sign := -1 if eat("-") else 1
					if not peek().is_valid_int() or peek().length() > 4:
						fail(n,"Neplatná šířka.","Invalid width.")
					part.width_format = sign * int(take())
				if eat(":"):
					part.spec = take()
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
		n.v = n.get("raw",unescape(s.substr(1,s.length()-2)))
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
		n.ty = "float" if s.ends_with("f") else ("decimal" if s.ends_with("m") and not java else "double")
		n.v = s.rstrip("dfm").to_float()
		if not is_finite(n.v):
			fail(n, "Číslo je mimo rozsah double.", "Number outside the double range.")
		return
	if n.v > 2147483647:
		if java and not wide and not (n.v == 2147483648 and here(-2).s == "-"):
			fail(n, "Pro long přidej L.", "Append L for long.")
		n.ty = "long"

func unescape(value: String) -> String:
	if not "\\u" in value:
		return value.c_unescape()
	var result := ""
	var i := 0
	while i < value.length():
		if value.substr(i,2) == "\\u" and i+6 <= value.length() and value.substr(i+2,4).is_valid_hex_number():
			result += String.chr(value.substr(i+2,4).hex_to_int())
			i += 6
		elif value[i] == "\\":
			result += value.substr(i,2).c_unescape()
			i += 2
		else:
			result += value[i]
			i += 1
	return result


# Dotaz má stejný strom jako řetězec Where/OrderBy/Select.
func query(n: Dictionary) -> Dictionary:
	var name := ident()
	need("in")
	var src := expr()
	while not bad:
		var op := take()
		if op not in ["where","orderby","select"]:
			fail(n,"Doplň select.","Expected select.")
			break
		var fn := n.duplicate()
		fn.merge({"k":"lambda","names":[name],"a":expr()},true)
		var method: String = {"where":"Where","orderby":"OrderBy","select":"Select"}[op]
		if op == "orderby" and eat("descending"):
			method += "Descending"
		var target := n.duplicate()
		target.merge({"k":"member","name":method,"a":src},true)
		src = n.duplicate()
		src.merge({"k":"call","a":target,"args":[fn]},true)
		if op == "select":
			break
	return src

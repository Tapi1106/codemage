extends "res://scripts/systems/lang/typed_lexer.gd"
## Typy a výrazy C# a Javy. Výsledek je strom slovníků {k: druh, l: řádek, c: sloupec, n: délka, …}.

const PRIMITIVES := {
	true: {"int": 1, "long": 1, "short": 1, "byte": 1, "char": 1, "float": 1, "double": 1, "boolean": 1},
	false: {"int": 1, "long": 1, "short": 1, "byte": 1, "sbyte": 1, "ushort": 1, "uint": 1, "ulong": 1, "char": 1, "float": 1,
		"double": 1, "decimal": 1, "bool": 1, "string": 1, "object": 1}}
const LEVELS := {"??": 1, "||": 2, "&&": 3, "|": 4, "^": 5, "&": 6, "==": 7, "!=": 7, "<": 8, ">": 8, "<=": 8, ">=": 8, "is": 8, "as": 8,
	"instanceof": 8, "<<": 9, ">>": 9, ">>>": 9, "+": 10, "-": 10, "*": 11, "/": 11, "%": 11}
const ASSIGNMENTS := {"=": 1, "+=": 1, "-=": 1, "*=": 1, "/=": 1, "%=": 1, "&=": 1, "|=": 1, "^=": 1, "<<=": 1, ">>=": 1, ">>>=": 1, "??=": 1}
## Za přetypováním na třídu musí být začátek hodnoty, jinak je závorka obyčejný výraz.
const AFTER_CAST := ["(", "!", "~", "this", "base", "super", "new", "null", "true", "false", "typeof", "default", "\"", "switch", "stackalloc"]
const AFTER_GENERIC := ["(", ")", "]", "}", ":", ";", ",", ".", "?", "==", "!=", "::", "[", "?."]

var deepest := 0                ## nejhlubší vnoření výrazů, podle něj kontrola pozná, jestli jí stačí zásobník
var _depth := 0
var _no_lambda := false         ## ve vzoru switch patří šipka větvi, ne lambdě


func node(k: String, t: Token) -> Dictionary:
	return {"k": k, "l": t.l, "c": t.c, "n": maxi(t.s.length(), 1)}


func _deeper() -> void:
	_depth += 1
	deepest = maxi(deepest, _depth)
	if _depth > MAX_NESTING:
		fail(here(), "Kód je příliš vnořený.", "The code is nested too deeply.", "Rozděl ho na menší části.", "Split it into smaller parts.")


# ---------------------------------------------------------------- typy

var _type_depth := 0


## Index za typem, který začíná na pozici i, nebo -1. decl: za typem má být jméno, takže otazník patří k typu.
func skip_type(i: int, decl := true) -> int:
	var t := here(i)
	if t.s == "(" and not java:
		var count := 0
		i += 1
		while true:
			i = skip_type(i)
			if i < 0:
				return -1
			if here(i).kind == WORD:
				i += 1
			count += 1
			if here(i).s == ",":
				i += 1
			elif here(i).s == ")" and count > 1:
				i += 1
				break
			else:
				return -1
	elif t.kind == KEYWORD and PRIMITIVES[java].has(t.s):
		i += 1
	elif t.kind == WORD:
		i += 1
		if here(i).s == "::" and not java:
			i += 2
		while true:
			if here(i).s == "<":
				i = _skip_arguments(i)
				if i < 0:
					return -1
			if here(i).s == "." and here(i + 1).kind == WORD:
				i += 2
			else:
				break
	else:
		return -1
	while true:
		var s := here(i).s
		if s == "[" and here(i).kind == MARK:
			var j := i + 1
			while here(j).s == ",":
				j += 1
			if here(j).s != "]" or (java and j > i + 1):
				return i
			i = j + 1
		elif s == "?" and not java:
			var next := here(i + 1)
			if next.s in [")", "]", ",", ">", ";", "=", "[", "??", "?"] or (decl and next.kind in [WORD, KEYWORD]):
				i += 1
			else:
				return i
		else:
			return i
	return i


func _skip_arguments(i: int) -> int:
	_type_depth += 1
	var out := _skip_list(i + 1) if _type_depth < 30 else -1
	_type_depth -= 1
	return out


func _skip_list(i: int) -> int:
	if here(i).s == ">":
		return i + 1
	while true:
		if java:
			while here(i).s == "@":
				i += 2
			if here(i).s == "?":
				i += 1
				if here(i).s in ["extends", "super"]:
					i = skip_type(i + 1)
			else:
				i = skip_type(i)
		else:
			while here(i).s == ",":              # typeof(List<,>)
				i += 1
			i = skip_type(i)
		if i < 0:
			return -1
		if here(i).s == ",":
			i += 1
		elif here(i).s == ">":
			return i + 1
		else:
			return -1
	return -1


func type() -> Dictionary:
	var t := here()
	var out: Dictionary
	_deeper()
	if t.s == "(" and not java:
		out = node("tup_ty", take())
		out.items = []
		out.names = []
		while not bad:
			out.items.append(type())
			out.names.append(take().s if is_word() else "")
			if not eat(","):
				break
		need(")")
	else:
		out = node("ty", t)
		if t.kind == KEYWORD and PRIMITIVES[java].has(t.s):
			take()
			out.s = t.s
		elif t.kind == KEYWORD and t.s == "void":
			fail(t, "Typ void smí mít jen metoda.", "Only a method can be void.", "Napiš skutečný typ, například int.", "Write an actual type, for example int.")
			out.s = ""
		elif t.s == "ref" and not java:
			fail(t, "Odkazy ref na proměnnou nebo výsledek hra nemá.", "References with ref to a variable or a result are not in the game.", "Použij parametr ref, nebo pracuj přímo s polem a indexem.", "Use a ref parameter or work with the array and an index.")
			out.s = ""
		elif t.kind == KEYWORD:
			fail(t, "Slovo %s tady typem být nemůže." % t.s, "The word %s cannot be a type here." % t.s, "Napiš typ, například int.", "Write a type, for example int.")
			out.s = ""
		else:
			if t.kind != WORD:
				fail(t, "Tady chybí typ.", "A type is missing here.", "Napiš typ, například int.", "Write a type, for example int.")
			out.s = take().s
			if not java and eat("::"):
				out.s = ident()
		out.args = []
		while not bad and t.kind == WORD:
			if peek() == "<" and not java and here(1).s in [",", ">"]:
				take()
				out.unbound = 1                # typeof(Dictionary<,>)
				while eat(","):
					out.unbound += 1
				need(">")
				break
			if peek() == "<":
				out.args = out.args + type_arguments()     # Sklad<int>.Uzel<string>
				out.generic = true
			if peek() == "." and here(1).kind == WORD:
				take()
				out.s += "." + take().s
				out.n = out.s.length()
			else:
				break
	while not bad:
		if peek() == "[" and (here(1).s == "]" or here(1).s == "," and not java):
			var a := node("arr_ty", take())
			a.l = out.l
			a.c = out.c
			a.rank = 1
			while eat(","):
				a.rank += 1
			need("]")
			# int[][,] je pole dvourozměrných polí: další závorka patří dovnitř.
			var last := out
			var above := {}
			while last.k == "arr_ty":
				above = last
				last = last.a
			a.a = last
			if above.is_empty():
				out = a
			else:
				above.a = a
		elif peek() == "?" and not java:
			var q := node("null_ty", take())
			q.l = out.l
			q.c = out.c
			q.a = out
			out = q
		else:
			break
	_depth -= 1
	return out


func type_arguments() -> Array:
	need("<")
	var out := []
	if eat(">"):
		return out
	while not bad:
		annotations()
		if java and peek() == "?":
			var w := node("wild", take())
			w.v = ""
			if peek() in ["extends", "super"]:
				w.v = "+" if take().s == "extends" else "-"
				w.a = type()
			out.append(w)
		else:
			out.append(type())
		if not eat(","):
			break
	need(">")
	return out


## Anotace Javy a atributy C#. @Override se vrací, ostatní se jen přeskočí.
func annotations() -> Array:
	var out := []
	while not bad:
		if java and peek() == "@" and here(1).s != "interface":
			take()
			var name := ident()
			while eat("."):
				name = ident()
			out.append(name)
			if peek() == "(":
				_skip_brackets("(", ")")
		elif not java and peek() == "[" and (is_word(1) or here(1).s == "return"):
			if here(1).s == "Flags":
				out.append("Flags")
			_skip_brackets("[", "]")
		else:
			break
	return out


func _skip_brackets(open: String, close: String) -> void:
	var depth := 0
	while not bad:
		var s := peek()
		if here().kind == END:
			missing(close)
			return
		take()
		if s == open:
			depth += 1
		elif s == close:
			depth -= 1
			if depth == 0:
				return


# ---------------------------------------------------------------- výrazy

func expression() -> Dictionary:
	if bad:
		return node("bad", here())
	_deeper()
	var out: Dictionary
	if not _no_lambda and _is_lambda():
		out = _lambda()
	elif not java and peek() == "from" and _is_query():
		out = _query()
	else:
		out = _binary(1)
		if peek() == "?" and not bad:
			var n := node("tern", take())
			var saved := _no_lambda
			_no_lambda = false
			n.a = out
			n.b = expression()
			need(":")
			_no_lambda = saved
			n.d = expression()
			out = n
		elif not bad:
			var op := peek()
			if op == ">" and here(1).s == ">=" and _touch(0):
				op = ">>="
			if ASSIGNMENTS.has(op):
				if op == "??=" and java:
					fail(here(), "Java operátor ??= nemá.", "Java has no ??= operator.")
				var n := node("set", take())
				if op == ">>=":
					take()
				n.s = op
				n.a = out
				n.b = expression()
				out = n
	_depth -= 1
	return out


## Tokeny na offset a offset + 1 se dotýkají.
func _touch(offset: int) -> bool:
	return here(offset).stop == here(offset + 1).stop - here(offset + 1).s.length()


func _operator() -> String:
	var t := here()
	if t.kind == MARK or t.kind == KEYWORD:
		if t.s == ">" and here(1).s == ">" and _touch(0):
			if here(2).s == ">=" and _touch(1):
				return ""
			if here(2).s == ">" and _touch(1):
				return ">>>"
			return ">>"
		if t.s == ">" and here(1).s == ">=" and _touch(0):
			return ""
		return t.s
	return ""


func _binary(least: int) -> Dictionary:
	var left := _unary()
	while not bad:
		var op := _operator()
		var level: int = LEVELS.get(op, 0)
		if level < least:
			break
		if op == "??" and java:
			fail(here(), "Java operátor ?? nemá.", "Java has no ?? operator.", "Použij podmínku ?: nebo if.", "Use ?: or if.")
		var n := node("bin", here())
		n.s = op
		n.n = op.length()
		index += op.length() if op in [">>", ">>>"] else 1
		n.a = left
		if op == "is" or op == "instanceof":
			n.k = "is"
			n.p = pattern() if op == "is" else java_pattern(true)
		elif op == "as":
			n.k = "as"
			n.ty = type()
		else:
			n.b = _binary(level if op == "??" else level + 1)
		left = n
	return left


func _unary() -> Dictionary:
	return _range(_prefixed())


## Znaménka a přetypování vážou víc než rozsah .., switch a with.
func _prefixed() -> Dictionary:
	if not java and peek() == "await" and is_word(1):
		take()
	var t := here()
	var s := peek()
	if t.kind in [MARK, KEYWORD]:
		match s:
			"-", "+", "!", "~", "++", "--":
				_deeper()
				take()
				if s == "-" and here().kind == NUMBER and here().type.begins_with("min_"):
					here().type = here().type.trim_prefix("min_")
					_depth -= 1
					return _postfix(_literal())
				var n := node("pre" if s in ["++", "--"] else "un", t)
				n.s = s
				n.a = _prefixed()
				_depth -= 1
				return n
			"^":
				if not java:
					var n := node("from_end", take())
					n.a = _prefixed()
					return n
			"..":
				if not java:
					var n := node("range", take())
					if peek() not in ["]", ")", ",", ";"]:
						n.b = _prefixed()
					return n
			"(":
				if _is_cast():
					var n := node("cast", take())
					n.ty = type()
					while eat("&"):
						type()
					need(")")
					_deeper()
					n.a = _lambda() if not _no_lambda and _is_lambda() else _prefixed()
					_depth -= 1
					return n
	return _postfix(_primary())


func _range(left: Dictionary) -> Dictionary:
	if java:
		return left
	while not bad:
		if peek() == "..":
			var n := node("range", take())
			n.a = left
			if peek() not in ["]", ")", ",", ";"]:
				n.b = _prefixed()
			left = n
		elif peek() == "switch" and here(1).s == "{":
			left = switch_expression(left)
		elif peek() == "with" and here(1).s == "{":
			var n := node("with", take())
			n.a = left
			n.items = initializer()
			left = n
		else:
			break
	return left


func _is_cast() -> bool:
	var end := skip_type(1, false)
	if end < 0:
		return false
	while java and here(end).s == "&":
		end = skip_type(end + 1)
		if end < 0:
			return false
	if here(end).s != ")":
		return false
	if here(1).kind == KEYWORD:
		return true
	var next := here(end + 1)
	if next.kind in [WORD, NUMBER, TEXT, CHAR, HOLES]:
		return not (next.kind == WORD and next.s in ["when", "and", "or", "with"] and not java)
	return next.kind != END and next.s in AFTER_CAST or (next.kind == KEYWORD and PRIMITIVES[java].has(next.s))


func _is_lambda() -> bool:
	var arrow := "->" if java else "=>"
	var i := 0
	if not java and peek() in ["async", "static"] and here(1).s != "=>":
		i = 1
	if here(i).kind == WORD or here(i).s == "_":
		return here(i + 1).s == arrow
	if here(i).s != "(" or here(i).kind != MARK:
		return false
	var depth := 0
	while here(i).kind != END:
		var s := here(i).s
		if here(i).kind == MARK:
			if s == "(":
				depth += 1
			elif s == ")":
				depth -= 1
				if depth == 0:
					return here(i + 1).s == arrow
			elif s in [";", "{", "}"]:
				return false
		i += 1
	return false


func _lambda() -> Dictionary:
	if not java:
		while peek() in ["async", "static"]:
			take()
	var n := node("lambda", here())
	n.params = []
	if eat("("):
		while not bad and peek() != ")":
			n.params.append(_lambda_parameter())
			if not eat(","):
				break
			if peek() == ")":
				_after_comma()
		need(")")
	else:
		var p := node("param", here())
		p.name = take().s
		n.params.append(p)
	n.l = here().l
	n.c = here().c
	n.n = 2
	need("->" if java else "=>")
	var saved := _no_lambda
	_no_lambda = false
	if peek() == "{":
		n.body = call("block")
	else:
		n.e = expression()
	_no_lambda = saved
	return n


## delegate (int x) { … } je starší zápis lambdy. Bez závorek na parametrech nezáleží.
func _anonymous_method() -> Dictionary:
	var n := node("lambda", take())
	n.params = []
	if eat("("):
		while not bad and peek() != ")":
			n.params.append(_lambda_parameter())
			if not eat(","):
				break
		need(")")
	else:
		n.loose = true
	if peek() == "{":
		n.body = call("block")
	else:
		missing("{")
	return n


func _lambda_parameter() -> Dictionary:
	annotations()
	var p := node("param", here())
	eat("final")
	if peek() in ["ref", "out", "in"] and not java:
		p.mode = take().s
	var end := skip_type(0)
	if end > 0 and (here(end).kind == WORD or here(end).s == "_"):
		p.ty = type()
	p.name = "_" if eat("_") else ident()
	return p


func _after_comma() -> void:
	fail(here(-1), "Za čárkou nic není.", "Nothing follows the comma.", "Smaž čárku, nebo za ni doplň další hodnotu.", "Remove the comma or add another value.")


# ---------------------------------------------------------------- základní výrazy

func _literal() -> Dictionary:
	var t := take()
	var n := node("lit", t)
	n.t = t.type
	n.v = t.value
	return n


func _primary() -> Dictionary:
	var t := here()
	if bad:
		return node("bad", t)
	match t.kind:
		NUMBER:
			if t.type.begins_with("min_"):
				fail(t, "Číslo je mimo rozsah typu.", "The number is out of range.", "Pro long přidej L." if java else "", "Add L for long." if java else "")
			return _literal()
		TEXT, CHAR:
			var n := node("text" if t.kind == TEXT else "char", take())
			n.v = t.value
			return n
		HOLES:
			return _holes(take())
		WORD:
			return _name()
		KEYWORD:
			return _keyword(t)
	match t.s:
		"(":
			return _parenthesized()
		"[":
			if not java:
				var n := node("list", take())
				n.items = []
				while not bad and peek() != "]":
					if peek() == "..":
						var spread := node("spread", take())
						spread.a = expression()
						n.items.append(spread)
					else:
						n.items.append(expression())
					if not eat(","):
						break
				need("]")
				return n
		"{":
			fail(t, "Složená závorka sem nepatří.", "A curly bracket does not belong here.", "Hodnoty pole piš jako new int[] { 1, 2 }.", "Write array values as new int[] { 1, 2 }.")
			return node("bad", t)
	_missing_value(t)
	return node("bad", t)


func _missing_value(t: Token) -> void:
	if index > 0 and (t.kind == END or here(-1).l < t.l):
		var last := here(-1)
		fail(last, "Za „%s“ chybí hodnota." % last.s.left(20), "A value is missing after '%s'." % last.s.left(20), "Doplň číslo, proměnnou nebo jiný výraz.", "Add a number, a variable or another expression.")
	elif t.s in [")", ";", ",", "]", "}"]:
		fail(t, "Před „%s“ chybí hodnota." % t.s, "A value is missing before '%s'." % t.s, "Doplň číslo, proměnnou nebo jiný výraz.", "Add a number, a variable or another expression.")
	else:
		fail(t, "Tady má být hodnota, ne „%s“." % t.s, "A value belongs here, not '%s'." % t.s, "Zkontroluj, jestli tu něco nechybí nebo nepřebývá.", "Check whether something is missing or extra here.")


func _name() -> Dictionary:
	if not java and here(1).s == "(":
		if peek() == "nameof":
			return _keyword(here())
		if peek() == "var" and _closing(1) > 0 and here(_closing(1) + 1).s == "=":
			return _declared_tuple(take())
	var t := take()
	var n := node("name", t)
	n.s = t.s
	if peek() == "<" and not java:
		var end := _skip_arguments(0)
		if end > 0 and here(end).s in AFTER_GENERIC and here(end).kind == MARK:
			n.targs = type_arguments()
	elif java and (peek() == "<" or (peek() == "[" and here(1).s == "]") or peek() == "."):
		# List<String>::new, String[]::new, String[].class
		var end := skip_type(-1)
		if end > 0 and here(end).s == "::" and here(end - 1).s in [">", "]"] or end > 0 and here(end).s == "." and here(end + 1).s == "class":
			index -= 1
			return _type_value()
	return n


## Kde končí závorka, která začíná na pozici i, nebo -1.
func _closing(i: int) -> int:
	var depth := 0
	while here(i).kind != END:
		if here(i).kind == MARK:
			depth += int(here(i).s == "(") - int(here(i).s == ")")
			if depth == 0:
				return i
		i += 1
	return -1


func _type_value() -> Dictionary:
	var n := node("type_e", here())
	n.ty = type()
	return n


func _keyword(t: Token) -> Dictionary:
	if PRIMITIVES[java].has(t.s):
		return _type_value()
	match t.s:
		"true", "false":
			var n := node("bool", take())
			n.v = t.s == "true"
			return n
		"null":
			return node("null", take())
		"delegate" when not java:
			return _anonymous_method()
		"this":
			return node("this", take())
		"base", "super":
			var n := node("base", take())
			if peek() not in ([".", "::", "("] if java else [".", "["]) or t.s != ("super" if java else "base"):
				fail(t, "Za %s patří tečka a jméno." % t.s, "%s must be followed by a dot and a name." % t.s)
			return n
		"new":
			return creation()
		"switch":
			if java:
				take()
				need("(")
				var subject := expression()
				need(")")
				return switch_expression(subject, t)
		"typeof", "sizeof", "default", "nameof":
			if not java:
				var n := node(t.s, take())
				if t.s == "default" and peek() != "(":
					return n
				need("(")
				n.ty = _void_type() if peek() == "void" else type()
				if t.s == "typeof" and n.ty.has("unbound"):
					n.ty.generic_open = true
				need(")")
				return n
		"checked", "unchecked":
			if not java:
				var n := node("checked", take())
				n.on = t.s == "checked"
				need("(")
				n.a = expression()
				need(")")
				return n
		"throw":
			if not java:
				if not here(-1).s in ["?", ":", "??", "=>"]:
					fail(t, "Slovo throw tu být nemůže.", "throw cannot be used here.", "Napiš ho na začátek příkazu, za ??, za => nebo do větve ? :.", "Put it at the start of a statement, after ??, after => or in a branch of ? :.")
				var n := node("throw_e", take())
				n.a = expression()
				return n
		"void":
			if java and here(1).s == ".":
				return _type_value()
		"else":
			fail(t, "Slovo else nemá svůj if.", "This else has no matching if.", "Zkontroluj závorky a středník před else.", "Check the brackets and the semicolon before else.")
			return node("bad", t)
		"case", "default":
			fail(t, "Slovo %s patří jen do switch." % t.s, "The word %s belongs only inside switch." % t.s)
			return node("bad", t)
	if here(1).s in ["=", ";", ")", ",", "+", "-", "*", "/", "<", ">", "==", "+=", "++", "--", "."]:
		fail(t, "Slovo %s patří jazyku, hodnotou být nemůže." % t.s, "%s is a reserved word, it cannot be a value." % t.s, "Zvol jiné jméno.", "Choose another name.")
	else:
		_missing_value(t)
	return node("bad", t)


func _void_type() -> Dictionary:
	var n := node("ty", take())
	n.s = "void"
	n.args = []
	return n


func _parenthesized() -> Dictionary:
	var open := take()
	var saved := _no_lambda
	_no_lambda = false
	var items := []
	var names := []
	while not bad:
		if peek() == ")":
			if not items.is_empty():
				_after_comma()
			else:
				_missing_value(here())
			break
		var name := ""
		if not java and is_word() and here(1).s == ":":
			name = take().s
			take()
		names.append(name)
		items.append(_declared() if _is_declared() else expression())
		if java or not eat(","):
			break
	need(")")
	_no_lambda = saved
	if items.size() == 1:
		var inner: Dictionary = items[0]
		if inner.k != "decl_e":
			inner.paren = true
			return inner
	var n := node("tuple", open)
	n.items = items
	n.names = names
	return n


## Proměnná založená uvnitř výrazu: out int x, (int a, var b) = …
func _is_declared() -> bool:
	if java:
		return false
	var end := skip_type(0)
	return end > 0 and here(end).kind == WORD and here(end + 1).s in [",", ")"] and (here().kind in [WORD, KEYWORD] or here().s == "(")


func _declared() -> Dictionary:
	var n := node("decl_e", here())
	if peek() == "var" and here(1).s == "(":
		return _declared_tuple(take())
	n.ty = type()
	n.l = here().l
	n.c = here().c
	n.n = here().s.length()
	n.name = ident()
	return n


## var (a, b)
func _declared_tuple(t: Token) -> Dictionary:
	var out := node("tuple", take())
	out.items = []
	out.names = []
	while not bad:
		if peek() == "(":
			out.items.append(_declared_tuple(t))
		else:
			var d := node("decl_e", here())
			d.ty = node("ty", t)
			d.ty.s = "var"
			d.ty.args = []
			d.name = ident()
			out.items.append(d)
		out.names.append("")
		if not eat(","):
			break
	need(")")
	return out


## $"…{výraz,šířka:formát}…"
func _holes(t: Token) -> Dictionary:
	var n := node("holes", t)
	n.parts = []
	for part in t.value:
		if part is String:
			if part != "":
				n.parts.append(part)
			continue
		var outside := tokens
		var at := index
		tokens = part.tokens
		index = 0
		var hole := {"format": part.format}
		hole.e = expression()
		if eat(","):
			hole.width = expression()
		if here().kind != END and not bad:
			fail(here(), "Vloženému výrazu chybí }.", "The inserted expression is missing }.", "Doplň }.", "Add }.")
		tokens = outside
		index = at
		n.parts.append(hole)
	return n


# ---------------------------------------------------------------- tečky, závorky a indexy za výrazem

func _after_question(first: Dictionary) -> Dictionary:
	_deeper()
	var out := _postfix(first)
	_depth -= 1
	return out


func _postfix(out: Dictionary) -> Dictionary:
	while not bad:
		var t := here()
		if t.kind != MARK:
			break
		match t.s:
			".":
				take()
				out = _member(out, t)
			"?.":
				if java:
					fail(t, "Java operátor ?. nemá.", "Java has no ?. operator.", "Napiš podmínku != null.", "Write a != null condition.")
				take()
				var n := node("cond", t)
				n.a = out
				n.b = _after_question(_member(node("it", t), t))
				return n
			"?":
				if java or here(1).s != "[" or not _touch(0) or not _is_safe_index():
					break
				take()
				var n := node("cond", t)
				n.a = out
				n.b = _after_question(_index_of(node("it", t)))
				return n
			"[":
				out = _index_of(out)
			"(":
				var n := node("call", t)
				n.a = out
				n.args = arguments()
				if out.has("l"):
					n.l = out.l
					n.c = out.c
					n.n = out.n
				out = n
			"++", "--":
				if out.k in ["post", "pre"]:
					fail(t, "Operátor %s chce proměnnou." % t.s, "The operator %s needs a variable." % t.s)
				var n := node("post", take())
				n.s = t.s
				n.a = out
				out = n
			"!":
				if java or here(1).kind in [WORD, NUMBER] or here(1).s in ["(", "="]:
					break
				take()
			"::":
				if not java:
					break
				var n := node("mref", take())
				n.a = out
				if peek() == "<":
					type_arguments()
				n.s = "new" if eat("new") else ident()
				out = n
			_:
				break
	return out


func _is_safe_index() -> bool:
	var i := 1
	var depth := 0
	while here(i).kind != END:
		if here(i).s == "[":
			depth += 1
		elif here(i).s == "]":
			depth -= 1
			if depth == 0:
				return here(i + 1).s != ":"
		elif here(i).s == ";":
			break
		i += 1
	return true


func _member(from: Dictionary, dot: Token) -> Dictionary:
	if java and peek() == "class":
		var n := node("class_e", take())
		n.a = from
		return n
	if java and peek() == "new":
		var n := creation()
		n.outer = from
		return n
	if java and peek() == "this":
		var n := node("outer_this", take())
		n.a = from
		return n
	if java and peek() == "super" and here(1).s in [".", "::"]:
		var n := node("base", take())
		n.of = from
		return n
	var targs := type_arguments() if java and peek() == "<" else []
	var t := here()
	var n := node("member", t)
	n.a = from
	if t.kind == END or t.l > dot.l and t.kind != WORD:
		fail(dot, "Za tečkou chybí jméno.", "A name is missing after the dot.", "Doplň název metody nebo vlastnosti.", "Add the name of a method or property.")
	n.s = ident()
	if not java and peek() == "<":
		var end := _skip_arguments(0)
		if end > 0 and here(end).s in AFTER_GENERIC and here(end).kind == MARK:
			targs = type_arguments()
	if not targs.is_empty():
		n.targs = targs
	return n


func _index_of(from: Dictionary) -> Dictionary:
	var n := node("index", here())
	need("[")
	n.a = from
	n.args = []
	if peek() == "]":
		fail(here(), "V hranatých závorkách chybí index.", "The index is missing in the square brackets.", "Doplň číslo prvku, první má index 0.", "Add the element number, the first one is 0.")
	while not bad:
		n.args.append(expression())
		if java or not eat(","):
			break
	need("]")
	return n


func arguments() -> Array:
	need("(")
	var out := []
	var saved := _no_lambda
	_no_lambda = false
	while not bad and peek() != ")":
		var a := node("arg", here())
		if not java:
			if is_word() and here(1).s == ":" and here(1).kind == MARK:
				a.name = take().s
				take()
			if peek() in ["out", "ref", "in"]:
				a.mode = take().s
				if a.mode == "out":
					a.e = _declared() if _is_declared() else expression()
					out.append(a)
					if not eat(","):
						break
					continue
		a.e = expression()
		out.append(a)
		if peek() == ")":
			break
		if not eat(","):
			if not bad:
				_missing_separator()
			break
		if peek() == ")":
			_after_comma()
	need(")")
	_no_lambda = saved
	return out


func _missing_separator() -> void:
	var t := here()
	if t.kind in [WORD, NUMBER, TEXT, CHAR, HOLES] and t.l == here(-1).l:
		fail(t, "Mezi hodnotami chybí čárka nebo operátor.", "A comma or an operator is missing between the values.", "Hodnoty v závorce odděl čárkou.", "Separate the values with commas.")
	else:
		missing(")")


# ---------------------------------------------------------------- new

func creation() -> Dictionary:
	var n := node("new", take())
	annotations()
	if not java:
		var tuple := skip_type(0) if peek() == "(" else -1
		if peek() == "(" and not (tuple > 0 and (here(tuple).s == "[" or here(tuple - 1).s == "]")):
			n.args = arguments()
			if peek() == "{":
				n.items = initializer()
			return n
		if peek() == "{":
			n.k = "anon"
			n.items = initializer()
			return n
		if peek() == "[":
			n.k = "new_array"
			take()
			n.rank = 1
			while eat(","):
				n.rank += 1
			need("]")
			n.items = _array_values()
			return n
	if java and peek() == "(":
		fail(here(-1), "Za new chybí název třídy.", "The class name is missing after new.", "Napiš například new Kniha(…).", "Write for example new Book(…).")
	var t := here()
	# Rozměry pole se čtou zvlášť, protože v nich smí být výrazy.
	var element := _element_type()
	if peek() == "[":
		n.k = "new_array"
		n.sizes = []
		n.rank = 1
		take()
		if peek() == "]" or peek() == ",":
			while eat(","):
				n.rank += 1
			need("]")
		else:
			n.sizes.append(expression())
			while not java and eat(","):
				n.sizes.append(expression())
			n.rank = n.sizes.size() if not java else 1
			need("]")
		var ranks: Array[int] = []
		while peek() == "[":
			take()
			if java and peek() != "]" and not n.sizes.is_empty():
				n.sizes.append(expression())
				need("]")
				ranks.append(-1)
			else:
				var rank := 1
				while eat(","):
					rank += 1
				if peek() != "]":
					fail(here(), "Délku má jen první rozměr.", "Only the first dimension has a length.", "Řádky pole založ zvlášť v cyklu.", "Create the rows separately in a loop.")
				need("]")
				ranks.append(rank)
		ranks.reverse()
		for rank in ranks:
			var a := node("arr_ty", t)
			a.rank = absi(rank)
			a.a = element
			element = a
		n.ty = element
		if peek() == "{":
			if not n.sizes.is_empty() and java:
				fail(here(), "Pole má mít délku, nebo hodnoty, ne obojí.", "An array needs a length or values, not both.", "Smaž délku v hranatých závorkách.", "Remove the length in the square brackets.")
			n.items = _array_values()
		elif n.sizes.is_empty():
			fail(here(-1), "Poli chybí délka.", "The array length is missing.", "Napiš new int[5], nebo za závorky doplň { … }.", "Write new int[5] or add { … } after the brackets.")
		return n
	n.ty = element
	if peek() == "(":
		n.args = arguments()
	elif java or peek() != "{":
		fail(here(-1), "Za názvem třídy chybí závorky.", "The brackets after the class name are missing.", "Napiš například new %s()." % t.s, "Write for example new %s()." % t.s)
	else:
		n.args = []
	if peek() == "{":
		if java:
			n.body = call("class_body", {"kind": "class", "name": ""})
		else:
			n.items = initializer()
	return n


func _element_type() -> Dictionary:
	var t := here()
	if t.kind == KEYWORD and PRIMITIVES[java].has(t.s):
		var n := node("ty", take())
		n.s = t.s
		n.args = []
		if not java and peek() == "?":
			var q := node("null_ty", take())
			q.a = n
			return q
		return n
	if t.kind != WORD and not (t.s == "(" and not java):
		fail(t, "Za new patří název typu.", "A type name belongs after new.", "Napiš například new List<int>()." if not java else "Napiš například new ArrayList<>().", "Write for example new List<int>()." if not java else "Write for example new ArrayList<>().")
		return node("bad", t)
	var end := index
	# Typ bez hranatých závorek na konci.
	var stop := skip_type(0, false)
	if stop < 0:
		return type()
	while stop > 0 and here(stop - 1).s in ["]", ","] and here(stop - 1).kind == MARK:
		stop -= 1
		while here(stop).s != "[":
			stop -= 1
	var saved := here(stop)
	var hidden := saved.s
	if hidden == "[":
		saved.s = "\u0001["
	index = end
	var out := type()
	saved.s = hidden
	return out


func _array_values() -> Array:
	need("{")
	var out := []
	while not bad and peek() != "}":
		if peek() == "{":
			var n := node("values", here())
			n.items = _array_values()
			out.append(n)
		else:
			out.append(expression())
		if not eat(","):
			if peek() != "}" and not bad:
				_missing_separator_in_braces()
			break
	need("}")
	return out


func _missing_separator_in_braces() -> void:
	if here().kind in [WORD, NUMBER, TEXT, CHAR]:
		fail(here(), "Mezi hodnotami chybí čárka.", "A comma is missing between the values.", "Hodnoty odděl čárkou.", "Separate the values with commas.")


## Hodnoty za new Typ { … }: X = 1, [klíč] = 1, {klíč, hodnota} nebo prvek kolekce.
func initializer() -> Array:
	need("{")
	var out := []
	while not bad and peek() != "}":
		var t := here()
		if peek() == "{":
			var n := node("group", t)
			n.items = _array_values()
			out.append(n)
		elif peek() == "[" and not java and _is_index_start():
			var n := node("init_at", take())
			n.args = [expression()]
			while eat(","):
				n.args.append(expression())
			need("]")
			need("=")
			n.b = expression()
			out.append(n)
		elif is_word() and here(1).s == "=":
			var n := node("init", take())
			n.s = t.s
			take()
			if peek() == "{":
				n.items = initializer()
			else:
				n.b = expression()
			out.append(n)
		else:
			out.append(expression())
		if not eat(","):
			if peek() == ";":
				fail(here(), "Mezi hodnotami patří čárka, ne středník.", "Use a comma between the values, not a semicolon.", "Nahraď středník čárkou.", "Replace the semicolon with a comma.")
			elif peek() != "}" and not bad:
				_missing_separator_in_braces()
			break
	need("}")
	return out


func _is_index_start() -> bool:
	var depth := 0
	var i := 0
	while here(i).kind != END:
		if here(i).s == "[":
			depth += 1
		elif here(i).s == "]":
			depth -= 1
			if depth == 0:
				return here(i + 1).s == "="
		i += 1
	return false


# ---------------------------------------------------------------- dotazy C#: from x in xs where … select …

func _is_query() -> bool:
	if is_word(1) and here(2).s == "in":
		return true
	var end := skip_type(1)
	return end > 1 and here(end).kind == WORD and here(end + 1).s == "in"


func _call_on(from: Dictionary, name: String, args: Array, t: Token) -> Dictionary:
	var m := node("member", t)
	m.a = from
	m.s = name
	var n := node("call", t)
	n.a = m
	n.args = args.map(func(e): return {"k": "arg", "l": e.l, "c": e.c, "n": e.n, "e": e})
	return n


func _on_row(names: Array, body: Dictionary, second := "") -> Dictionary:
	var n := {"k": "lambda", "l": body.l, "c": body.c, "n": body.n, "e": body}
	var p := {"k": "param", "l": body.l, "c": body.c, "n": 1, "name": names[0]}
	if names.size() > 1:
		p.name = "$q"
		p.parts = names
	n.params = [p]
	if second != "":
		n.params.append({"k": "param", "l": body.l, "c": body.c, "n": 1, "name": second})
	return n


func _row(names: Array, t: Token) -> Dictionary:
	if names.size() == 1:
		var only := node("name", t)
		only.s = names[0]
		return only
	var n := node("tuple", t)
	n.names = names.duplicate()
	n.items = names.map(func(name): var x := node("name", t); x.s = name; return x)
	return n


func _source() -> Array:
	var ty := {}
	if not (is_word() and here(1).s == "in"):
		ty = type()
	var name := ident()
	need("in")
	return [name, expression(), ty]


func _query() -> Dictionary:
	var first := take()
	var start := _source()
	var names := [start[0]]
	var out: Dictionary = start[1]
	while not bad:
		var t := here()
		match peek():
			"where":
				take()
				out = _call_on(out, "Where", [_on_row(names, expression())], t)
			"let":
				take()
				var name := ident()
				need("=")
				var value := expression()
				var row := _row(names, t)
				if names.size() == 1:
					row = node("tuple", t)
					row.names = names.duplicate()
					var x := node("name", t)
					x.s = names[0]
					row.items = [x]
				row.names.append(name)
				row.items.append(value)
				out = _call_on(out, "Select", [_on_row(names, row)], t)
				names = names + [name]
			"from":
				take()
				var next := _source()
				out = _call_on(out, "SelectMany", [_on_row(names, next[1]), _on_row(names, _row(names + [next[0]], t), next[0])], t)
				names = names + [next[0]]
			"join":
				take()
				var next := _source()
				need("on")
				var left := expression()
				need("equals")
				var right := expression()
				var into := ident() if eat("into") else ""
				var added: String = into if into != "" else next[0]
				out = _call_on(out, "GroupJoin" if into != "" else "Join", [next[1], _on_row(names, left), _on_row([next[0]], right),
					_on_row(names, _row(names + [added], t), added)], t)
				names = names + [added]
			"orderby":
				take()
				var method := "OrderBy"
				while not bad:
					var key := expression()
					var suffix := ""
					if peek() in ["ascending", "descending"]:
						suffix = "Descending" if take().s == "descending" else ""
					out = _call_on(out, method + suffix, [_on_row(names, key)], t)
					method = "ThenBy"
					if not eat(","):
						break
			"select":
				take()
				var value := expression()
				if not (names.size() == 1 and value.k == "name" and value.s == names[0]) or out == start[1]:
					out = _call_on(out, "Select", [_on_row(names, value)], t)
				if not eat("into"):
					return out
				names = [ident()]
			"group":
				take()
				var value := expression()
				need("by")
				var key := expression()
				var args := [_on_row(names, key)]
				if not (names.size() == 1 and value.k == "name" and value.s == names[0]):
					args.append(_on_row(names, value))
				out = _call_on(out, "GroupBy", args, t)
				if not eat("into"):
					return out
				names = [ident()]
			_:
				fail(t, "Dotaz musí končit select nebo group.", "A query must end with select or group.", "Doplň například select %s." % names[0], "Add for example select %s." % names[0])
	return node("bad", first)


# ---------------------------------------------------------------- vzory

## Vzor C# za is, case a ve výrazu switch.
func pattern() -> Dictionary:
	_deeper()
	var left := _pattern_and()
	while not bad and peek() == "or":
		var n := node("p_or", take())
		n.a = left
		n.b = _pattern_and()
		left = n
	_depth -= 1
	return left


func _pattern_and() -> Dictionary:
	var left := _pattern_not()
	while not bad and peek() == "and":
		var n := node("p_and", take())
		n.a = left
		n.b = _pattern_not()
		left = n
	return left


func _pattern_not() -> Dictionary:
	if peek() == "not":
		var n := node("p_not", take())
		_deeper()
		n.a = _pattern_not()
		_depth -= 1
		return n
	return _pattern_simple()


func _pattern_value() -> Dictionary:
	var saved := _no_lambda
	_no_lambda = true
	var out := _binary(9)
	_no_lambda = saved
	return out


func _pattern_simple() -> Dictionary:
	var t := here()
	var s := peek()
	if s in ["<", ">", "<=", ">="]:
		var n := node("p_rel", take())
		n.s = s
		n.a = _pattern_value()
		return n
	if s == "_" and here(1).s not in [".", "("]:
		return node("p_any", take())
	if s == "var" and (is_word(1) or here(1).s == "("):
		take()
		if peek() == "(":
			var n := node("p_rec", take())
			n.pos = []
			while not bad:
				var item := node("p_var", here())
				item.name = ident()
				n.pos.append(item)
				if not eat(","):
					break
			need(")")
			n.name = ""
			return n
		var n := node("p_var", here())
		n.name = ident()
		return n
	if s == "[":
		return _pattern_list()
	if s == "{" or s == "(" and not _is_cast() and _is_positional():
		return _pattern_parts(node("p_rec", t))
	var end := skip_type(0, false)
	if end > 0 and here(end).kind == WORD and here(end).s not in ["and", "or", "when"]:
		var n := node("p_type", t)
		n.ty = type()
		n.n = n.ty.n
		n.name = _pattern_name()
		return n
	if end > 0 and here(end).s in ["{", "("]:
		var n := node("p_rec", t)
		n.ty = type()
		return _pattern_parts(n)
	if end > 0 and (here().kind == KEYWORD and here(1).s != "." or here(end - 1).s in ["]", ">"]):
		var n := node("p_type", t)
		n.ty = type()
		n.name = ""
		return n
	if s == "(":
		take()
		var inner := pattern()
		need(")")
		return inner
	var n := node("p_const", t)
	if end > 0 and here(end).s in ["=>", ")", ",", ";", "}", "]", ":", "and", "or", "when", "&&", "||", "?", ""]:
		var at := index
		n.ty = type()
		index = at
		n.k = "p_name"
	n.a = _pattern_value()
	n.n = maxi(n.n, n.a.n)
	return n


func _pattern_name() -> String:
	return take().s if is_word() and peek() not in ["and", "or", "when"] else ""


## Závorka po sobě má čárku, takže jde o rozklad, ne o vzor v závorkách.
func _is_positional() -> bool:
	var depth := 0
	var i := 0
	while here(i).kind != END:
		var s := here(i).s
		if s in ["(", "[", "{"]:
			depth += 1
		elif s in [")", "]", "}"]:
			depth -= 1
			if depth == 0:
				return false
		elif s == "," and depth == 1:
			return true
		i += 1
	return false


func _pattern_parts(n: Dictionary) -> Dictionary:
	if eat("("):
		n.pos = []
		while not bad and peek() != ")":
			if is_word() and here(1).s == ":":
				take()
				take()
			n.pos.append(pattern())
			if not eat(","):
				break
		need(")")
	if eat("{"):
		n.props = []
		while not bad and peek() != "}":
			var p := node("prop", here())
			p.path = [ident()]
			while eat("."):
				p.path.append(ident())
			need(":")
			p.p = pattern()
			n.props.append(p)
			if not eat(","):
				break
		need("}")
	n.name = _pattern_name()
	return n


func _pattern_list() -> Dictionary:
	var n := node("p_list", take())
	n.items = []
	while not bad and peek() != "]":
		if peek() == "..":
			var slice := node("p_slice", take())
			if peek() not in [",", "]"]:
				slice.a = pattern()
			n.items.append(slice)
		else:
			n.items.append(pattern())
		if not eat(","):
			break
	need("]")
	n.name = _pattern_name()
	return n


## Vzor Javy: Typ jméno, Záznam(vzor, …), v instanceof i samotný typ.
func java_pattern(test := false) -> Dictionary:
	annotations()
	eat("final")
	var n := node("p_type", here())
	_deeper()
	n.ty = type()
	n.n = n.ty.n
	if peek() == "(":
		take()
		n.k = "p_rec"
		n.pos = []
		while not bad and peek() != ")":
			n.pos.append(java_pattern())
			if not eat(","):
				break
		need(")")
		n.name = ""
	elif test and not is_word():
		n.name = ""
	else:
		n.name = "_" if eat("_") else ident()
	_depth -= 1
	return n


# ---------------------------------------------------------------- výraz switch

func switch_expression(subject: Dictionary, start: Token = null) -> Dictionary:
	var n := node("switch_e", here() if start == null else start)
	if not java:
		take()
	n.a = subject
	if java:
		return switch_body(n, true)
	n.arms = []
	need("{")
	while not bad and peek() != "}":
		var arm := node("arm", here())
		arm.labels = [pattern()]
		if eat("when"):
			var saved := _no_lambda
			_no_lambda = true
			arm.guard = expression()
			_no_lambda = saved
		need("=>")
		var saved := _no_lambda
		_no_lambda = false
		arm.e = expression()
		_no_lambda = saved
		n.arms.append(arm)
		if not eat(","):
			if peek() == ";":
				fail(here(), "Větve výrazu switch odděluje čárka.", "Arms of a switch expression are separated by commas.", "Nahraď středník čárkou.", "Replace the semicolon with a comma.")
			break
	need("}")
	return n


## Tělo switch Javy a příkazu switch C#: větve se šipkou nebo s dvojtečkou.
func switch_body(n: Dictionary, value := false) -> Dictionary:
	n.arms = []
	need("{")
	while not bad and peek() != "}":
		var arm := node("arm", here())
		arm.labels = []
		while not bad and peek() in ["case", "default"]:
			if take().s == "default":
				arm.default = true
			else:
				while not bad:
					_label(arm)
					if not java or not eat(","):
						break
			if java and peek() == "->":
				break
			if java and here(1).s == ">" and peek() == "-":
				break
			need(":")
		if arm.labels.is_empty() and not arm.has("default") and not bad:
			fail(here(), "Ve switch patří příkazy až za case.", "Statements in a switch belong after a case.", "Doplň case nebo default.", "Add case or default.")
			break
		if java and eat("->"):
			arm.arrow = true
			if peek() == "{":
				arm.body = call("block")
			elif peek() == "throw":
				arm.body = [call("statement")]
			else:
				arm.e = expression()
				need(";")
		else:
			arm.body = []
			while not bad and peek() not in ["case", "default", "}"]:
				if here().kind == END:
					break
				arm.body.append_array(call("statement_list"))
		n.arms.append(arm)
	need("}")
	var arrows: int = n.arms.reduce(func(count, a): return count + int(a.has("arrow")), 0)
	if arrows > 0 and arrows < n.arms.size() and not bad:
		fail_node(n, "Ve switch nejde míchat case s dvojtečkou a se šipkou.", "A switch cannot mix case with a colon and with an arrow.")
	n.value = value
	return n


func _label(arm: Dictionary) -> void:
	var t := here()
	if java and peek() == "default":
		take()
		arm.default = true
		return
	if java:
		var end := skip_type(0)
		if end > 0 and (here(end).kind == WORD or here(end).s in ["(", "_"]) or peek() == "final":
			arm.labels.append(java_pattern())
		else:
			var n := node("p_const", t)
			var saved := _no_lambda
			_no_lambda = true
			n.a = _binary(1)
			_no_lambda = saved
			n.n = n.a.n
			arm.labels.append(n)
	else:
		arm.labels.append(pattern())
	if eat("when"):
		var saved := _no_lambda
		_no_lambda = true
		arm.guard = expression()
		_no_lambda = saved


func fail_node(n: Dictionary, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	var t := Token.new()
	t.l = n.l
	t.c = n.c
	t.s = "x".repeat(n.n)
	fail(t, cs, en, hint_cs, hint_en)

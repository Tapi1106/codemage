extends RefCounted
## Tokeny zachovávají fyzický řádek i uvnitř víceřádkového výrazu.
## AST: t je druh uzlu, l řádek, a/b/c operandy podle druhu uzlu.

const PRIORITY := {
	":=": 1,
	"if": 2,
	"or": 3,
	"and": 4,
	"in": 6,
	"not in": 6,
	"is": 6,
	"is not": 6,
	"==": 6,
	"!=": 6,
	"<": 6,
	">": 6,
	"<=": 6,
	">=": 6,
	"|": 7,
	"^": 8,
	"&": 9,
	"<<": 10,
	">>": 10,
	"+": 11,
	"-": 11,
	"*": 12,
	"/": 12,
	"//": 12,
	"%": 12,
	"@": 12,
	"**": 14
}
const PAIRS := {"(": ")", "[": "]", "{": "}"}
const END := ["", "\n", ";", ")", "]", "}", ":"]
const ASSIGN := ["=", "+=", "-=", "*=", "/=", "//=", "%=", "**=", "&=", "|=", "^=", "<<=", ">>="]
const LIMIT := 64
var rt
var file: String
var tokens := []
var at := 0
var failed := false
var depth := 0
var blocks := 0
var function := {}
var loops := 0
var count := 0
var explanations := {}


func _init(runtime, filename):
	rt = runtime
	file = filename


func error(cs, en, hint_cs = "Zkontroluj zápis na tomto řádku.", hint_en = "Check the syntax on this line.", kind = "SyntaxError"):
	if not failed:
		var tok = tokens[at]
		rt.report(tok[1], tok[2], max(1, tok[0].length()), kind, kind + ": " + cs, kind + ": " + en, hint_cs, hint_en)
		rt._diagnostics.back().file = file
		failed = true


func lex_error(line, col, cs, en, hint, advice, kind = "SyntaxError"):
	at = tokens.size()
	tokens.append(["", line, col])
	error(cs, en, hint, advice, kind)


func lex(src: String, line = 1):
	var indents = [0]
	var brackets = []
	var i = 0
	var bol = 0
	var new_line = true
	var size = src.length()
	var number = RegEx.create_from_string(
		"^(?:0[xX][a-fA-F0-9_]+|0[bB][01_]+|0[oO][0-7_]+|(?:[0-9][0-9_]*(?:\\.[0-9_]*)?|\\.[0-9][0-9_]*)(?:[eE][+-]?[0-9_]+)?)"
	)
	while i < size:
		var ch = src[i]
		var col = i - bol + 1
		if ch == "\t":
			return lex_error(
				line, col, "Tabulátor v kódu.", "Tab in code.", "Nahraď ho čtyřmi mezerami.", "Use four spaces instead.", "TabError"
			)
		if ch == " " or ch == "\r":
			i += 1
			continue
		if ch == "#":
			i = src.find("\n", i)
			if i < 0:
				break
			continue
		if ch == "\n" or src.substr(i, 2) == "\\\n":
			if ch == "\n" and brackets.is_empty():
				if not new_line:
					tokens.append(["\n", line, col])
				new_line = true
			i += 1 if ch == "\n" else 2
			bol = i
			line += 1
			continue
		if new_line:
			new_line = false
			if col - 1 > indents.back():
				indents.append(col - 1)
				tokens.append(["INDENT!", line, col])
			else:
				while col - 1 < indents.back():
					indents.pop_back()
					tokens.append(["DEDENT!", line, col])
				if col - 1 != indents.back():
					return lex_error(
						line,
						col,
						"Odsazení nesouhlasí.",
						"Inconsistent indentation.",
						"Zarovnej začátek řádku s předchozím blokem.",
						"Align with the previous block.",
						"IndentationError"
					)
		var start = i
		var prefix = ""
		while i < size and i - start < 2 and src[i] in "fFrRuU":
			i += 1
		if i < size and src[i] in "'\"":
			prefix = src.substr(start, i - start).to_lower()
			var q = src[i]
			if src.substr(i, 3) == q.repeat(3):
				q = q.repeat(3)
			i += q.length()
			var first = line
			var s = ""
			var braces = 0
			while i < size and (braces > 0 or src.substr(i, q.length()) != q):
				var c = src[i]
				if c == "\n" and q.length() == 1:
					break
				if "f" in prefix:
					if c == "{":
						braces += 1
					if c == "}":
						braces = max(0, braces - 1)
				if c == "\\" and i + 1 < size:
					i += 1
					c = src[i]
					if "r" in prefix:
						s += "\\"
					elif c == "\n":
						line += 1
						i += 1
						bol = i
						continue
					elif c in "uxU":
						var n = 2 if c == "x" else (4 if c == "u" else 8)
						var hex = src.substr(i + 1, n)
						if (
							hex.length() != n
							or not hex.is_valid_hex_number()
							or hex.hex_to_int() > 0x10ffff
							or hex.hex_to_int() <= 0
							or (hex.hex_to_int() >= 0xd800 and hex.hex_to_int() <= 0xdfff)
						):
							return lex_error(
								line,
								col,
								"Chybný znak.",
								"Invalid escape.",
								"Ověř šestnáctkové číslice.",
								"Check the hexadecimal digits."
							)
						c = String.chr(hex.hex_to_int())
						i += n
					else:
						c = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", "'": "'", '"': '"', "b": "\b", "f": "\f"}.get(c, "\\" + c)
				elif c == "\n":
					line += 1
					bol = i + 1
				s += c
				i += 1
			if i >= size or src.substr(i, q.length()) != q:
				return lex_error(
					first,
					col,
					"Neukončený text.",
					"Unterminated string.",
					"Doplň uzavírací uvozovky a zkontroluj závorky {}.",
					"Close the quotes and check the braces {}."
				)
			i += q.length()
			tokens.append(["F!" if "f" in prefix else "S!", first, col, s])
			continue
		i = start
		if ch in "0123456789" or (ch == "." and i + 1 < size and src[i + 1] in "0123456789"):
			var m = number.search(src.substr(i, 1024))
			var digits = m.get_string()
			tokens.append(["N!", line, col, digits.replace("_", "")])
			i += digits.length()
			continue
		if ch.is_valid_identifier() or ch.unicode_at(0) > 127:
			i += 1
			while i < size and (src[i].is_valid_identifier() or src[i] in "0123456789" or src.unicode_at(i) > 127):
				i += 1
			tokens.append([src.substr(start, i - start), line, col])
			continue
		if ch in PAIRS:
			brackets.append([PAIRS[ch], line, col])
		elif ch in ")]}":
			if brackets.is_empty() or brackets.pop_back()[0] != ch:
				return lex_error(
					line, col, "Nesprávná závorka.", "Mismatched bracket.", "Zkontroluj páry závorek.", "Check bracket pairs."
				)
		var op = src.substr(i, 3)
		if op not in ASSIGN and op != "...":
			op = src.substr(i, 2)
			if op not in ASSIGN and op not in PRIORITY and op != "->":
				op = ch
		tokens.append([op, line, col])
		i += op.length()
	if not brackets.is_empty():
		var b = brackets.back()
		return lex_error(b[1], b[2], "Neuzavřená závorka.", "Unclosed bracket.", "Doplň " + b[0], "Add " + b[0])
	if not new_line:
		tokens.append(["\n", line, 1])
	for j in indents.size() - 1:
		tokens.append(["DEDENT!", line, 1])
	tokens.append(["", line, 1])


func peek(offset = 0):
	return "" if failed or at + offset >= tokens.size() else tokens[at + offset][0]


func take():
	var t = peek()
	if t != "":
		at += 1
	return t


func eat(t):
	if t != peek() or failed:
		return false
	take()
	return true


func need(t):
	if eat(t):
		return
	if peek() == "=":
		error("Přiřazení místo porovnání.", "Assignment instead of comparison.", "Pro porovnání použij ==.", "Use == to compare.")
	elif t == ":":
		error("Chybí dvojtečka.", "Missing colon.", "Na konec hlavičky doplň :", "End the header with :")
	else:
		error("Očekávám " + t, "Expected " + t)


func name():
	var v = peek()
	if not v.is_valid_identifier() and not (v.length() and v.unicode_at(0) > 127):
		error("Chybí jméno.", "Expected a name.")
	return take()


func node(t, a = null, b = null, c = null):
	return {"t": t, "l": tokens[at][1], "a": a, "b": b, "c": c}


func parse(src):
	lex(src)
	return [] if failed else block()


func block():
	blocks += 1
	if blocks > 40:
		error("Příliš vnořený blok.", "Too many nested blocks.")
	var items = []
	while peek() not in ["", "DEDENT!"]:
		var dec = []
		while eat("@"):
			dec.append(expr())
			need("\n")
		var t = peek()
		if t in ["def", "class", "if", "while", "for", "try", "with"] or (t == "match" and is_match_header()):
			items.append(compound(dec))
		elif t == "INDENT!":
			indent_error()
		elif dec.size():
			error("Za dekorátorem chybí definice.", "Expected a definition after a decorator.")
		else:
			simple_line(items)
	blocks -= 1
	return items


func is_match_header():
	var i = 1
	while peek(i) not in ["", "\n"]:
		if peek(i) == ":" and peek(i + 1) == "\n":
			return true
		i += 1
	return false


func indent_error():
	error(
		"Nesprávné odsazení.",
		"Incorrect indentation.",
		"Uvnitř bloku přidej čtyři mezery, na konci se vrať zpět.",
		"Indent the block by four spaces, then dedent.",
		"IndentationError"
	)


func suite():
	need(":")
	if not eat("\n"):
		var items = []
		simple_line(items)
		return items
	if not eat("INDENT!"):
		indent_error()
		return []
	var items = block()
	need("DEDENT!")
	return items


func params(end):
	var out = []
	var kwonly = false
	var seen = {}
	while peek() not in ["", end]:
		if eat("/"):
			for p in out:
				p.pos = true
		else:
			var star = take() if peek() in ["*", "**"] else ""
			if star == "*" and eat(","):
				kwonly = true
				continue
			var key = name()
			if key in seen:
				error("Opakovaný parametr.", "Duplicate parameter.")
			seen[key] = 1
			if end == ")" and eat(":"):
				expr()
			out.append({"name": key, "star": star, "kw": kwonly, "pos": false, "default": expr() if eat("=") else null})
			if star == "*":
				kwonly = true
		if not eat(","):
			break
	need(end)
	return out


func compound(dec):
	var n = node(peek())
	take()
	if n.t in ["def", "class"]:
		n.a = name()
		n.dec = dec
		n.gen = false
		n.b = []
		if n.t == "def":
			need("(")
			n.b = params(")")
			if eat("->"):
				expr()
		elif eat("("):
			n.b = arguments()
		var old = function
		var old_loops = loops
		var before = count
		function = n if n.t == "def" else {}
		loops = 0
		n.c = suite()
		n.count = count - before
		function = old
		loops = old_loops
		return n
	count += 1
	match n.t:
		"if":
			n.a = []
			while not failed:
				n.a.append([expr(), suite()])
				if not eat("elif"):
					break
			n.b = suite() if eat("else") else []
		"for", "while":
			if n.t == "for":
				n.target = series(7)
				need("in")
			n.a = series()
			loops += 1
			n.b = suite()
			loops -= 1
			n.c = suite() if eat("else") else []
		"with":
			n.a = []
			var paren = eat("(")
			while not failed:
				n.a.append([expr(), expr(7) if eat("as") else null])
				if not eat(",") or peek() == ")":
					break
			if paren:
				need(")")
			n.b = suite()
		"try":
			n.a = suite()
			n.b = []
			while eat("except"):
				n.b.append([null if peek() == ":" else expr(), name() if eat("as") else "", suite()])
			n.c = suite() if eat("else") else []
			n.final = suite() if eat("finally") else []
			if not n.b and not n.final:
				error("Za try chybí except nebo finally.", "Expected except or finally.")
		"match":
			n.a = series()
			need(":")
			need("\n")
			need("INDENT!")
			n.b = []
			while eat("case"):
				n.b.append([series(3), expr() if eat("if") else null, suite()])
			need("DEDENT!")
	return n


func simple_line(items):
	while not failed:
		var n = node(peek())
		count += 1
		match n.t:
			"break", "continue", "pass":
				take()
				if not loops and n.t != "pass":
					error("Příkaz patří do cyklu.", "This statement belongs in a loop.")
			"return", "yield":
				take()
				if function.is_empty():
					error(n.t + " mimo funkci.", n.t + " outside function.", "Odsadíš ho pod def?", "Indent it under def.")
				elif n.t == "yield":
					function.gen = true
					n.b = eat("from")
				if peek() not in END:
					n.a = series()
			"del":
				take()
				n.a = series()
			"global", "nonlocal":
				take()
				n.a = [name()]
				while eat(","):
					n.a.append(name())
			"from", "import":
				take()
				n.a = ""
				if n.t == "from":
					n.a = dotted()
					need("import")
				var paren = eat("(")
				n.b = []
				while not failed:
					var key = "*" if eat("*") else dotted()
					n.b.append([key, name() if eat("as") else ""])
					if not eat(",") or peek() == ")":
						break
				if paren:
					need(")")
			"assert", "raise":
				take()
				if peek() not in END:
					n.a = expr()
				if eat("," if n.t == "assert" else "from"):
					n.b = expr()
			_:
				n.t = "expr"
				n.a = series()
				if eat(":"):
					n.annotation = expr()
					n.t = "annotation"
				if peek() in ASSIGN:
					n.t = "assign"
					n.b = take()
					n.targets = [n.a]
					n.c = series()
					while n.b == "=" and eat("="):
						n.targets.append(n.c)
						n.c = series()
					for target in n.targets:
						if target.t not in ["name", "attr", "index", "list", "tuple"]:
							error("Sem nelze přiřadit.", "Invalid assignment target.")
		items.append(n)
		explanations[n.l] = n.t
		if not eat(";") or peek() == "\n":
			break
	need("\n")


func dotted():
	var key = name()
	while eat("."):
		key += "." + name()
	return key


func series(minimum = 1):
	var first = expr(minimum)
	if not eat(","):
		return first
	var parts = [first]
	while peek() not in END and peek() not in ["in", "="]:
		parts.append(expr(minimum))
		if not eat(","):
			break
	return node("tuple", parts)


func expr(minimum = 1):
	depth += 1
	if depth > LIMIT:
		error("Příliš hluboký výraz.", "Expression nested too deeply.")
	var line = tokens[at][1]
	var left = atom()
	var chain = 0
	while not failed:
		chain += 1
		if chain > LIMIT:
			error("Příliš dlouhý výraz.", "Expression too long.")
			break
		if eat("."):
			left = node("attr", left, name())
		elif eat("("):
			left = node("call", left, arguments())
		elif eat("["):
			var start = null if peek() == ":" else series()
			if eat(":"):
				var stop = null if peek() in [":", "]"] else expr()
				var step = expr() if eat(":") and peek() != "]" else null
				start = node("slice", start, stop, step)
			need("]")
			left = node("index", left, start)
		else:
			var op = peek()
			if op == "not" and peek(1) == "in":
				op = "not in"
			if op == "is" and peek(1) == "not":
				op = "is not"
			var p = PRIORITY.get(op, 0)
			if p < minimum:
				break
			take()
			if " " in op:
				take()
			if op == "if":
				var cond = expr(3)
				need("else")
				left = node("if", cond, left, expr(2))
			elif p == 6:
				if left.t != "compare":
					left = node("compare", left, [])
				left.b.append([op, expr(7)])
			else:
				left = node("binary", op, left, expr(p if op in ["**", ":="] else p + 1))
	depth -= 1
	left.l = line
	return left


func atom():
	var tok = tokens[at]
	var op = take()
	match op:
		"N!":
			return node("number", tok[3])
		"S!", "F!":
			var pieces = []
			while true:
				if tok[0] == "F!":
					pieces.append_array(formatted(tok[3], tok[1]))
				else:
					pieces.append(node("lit", tok[3]))
				if peek() not in ["S!", "F!"]:
					break
				tok = tokens[at]
				take()
			return pieces[0] if pieces.size() == 1 else node("join", pieces)
		"True", "False", "None", "...":
			return node("lit", {"True": true, "False": false}.get(op))
		"-", "+", "~", "not", "*", "**":
			return node("unary", op, expr(5 if op == "not" else 13))
		"lambda":
			return node("lambda", params(":"), expr())
		"(", "[", "{":
			var end = PAIRS[op]
			var kind = {"(": "tuple", "[": "list", "{": "dict"}[op]
			var entries = []
			while not failed and peek() != end:
				var x = expr()
				if op == "{":
					if eat(":"):
						x = node("pair", x, expr())
					elif x.t != "unary" or x.a != "**":
						kind = "set"
				if peek() == "for":
					var comp = comprehension(kind, x)
					need(end)
					return comp
				entries.append(x)
				if not eat(","):
					if entries.size() == 1 and op == "(":
						need(end)
						return node("group", x)
					break
			need(end)
			return node(kind, entries)
		_:
			if (
				not failed
				and (
					op == ""
					or (not op.is_valid_identifier() and op.unicode_at(0) < 128)
					or op in ["in", "and", "or", "else", "def", "class", "return", "if", "for"]
				)
			):
				at = max(0, at - 1)
				error("Chybí výraz.", "Expected an expression.")
			return node("name", op)


func comprehension(kind, x):
	var parts = []
	while eat("for"):
		var target = series(7)
		need("in")
		var seq = expr(3)
		var filters = []
		while eat("if"):
			filters.append(expr(3))
		parts.append([target, seq, filters])
	return node("comp", kind, x, parts)


func arguments():
	var args = []
	while not failed and peek() != ")":
		var key = ""
		if peek(1) == "=":
			key = name()
			take()
		elif peek() in ["*", "**"]:
			key = take()
		var x = expr()
		if peek() == "for":
			x = comprehension("tuple", x)
		args.append([key, x])
		if not eat(","):
			break
	need(")")
	return args


func formatted(s, line):
	var out = []
	var i = 0
	var text = ""
	while i < s.length() and not failed:
		if s.substr(i, 2) in ["{{", "}}"]:
			text += s[i]
			i += 2
		elif s[i] != "{":
			text += s[i]
			i += 1
		else:
			var start = i + 1
			i = start
			var level = 0
			var quote = ""
			while i < s.length():
				var ch = s[i]
				if quote != "":
					if ch == quote:
						quote = ""
				elif ch in "'\"":
					quote = ch
				elif ch in "([{":
					level += 1
				elif ch in ")]}":
					if level == 0:
						break
					level -= 1
				elif level == 0 and (ch == ":" or (ch == "!" and s.substr(i, 2) != "!=")):
					break
				i += 1
			var raw = s.substr(start, i - start)
			var debug = raw.strip_edges().ends_with("=")
			if debug:
				text += raw
			out.append(node("lit", text))
			text = ""
			var parser = get_script().new(rt, file)
			parser.depth = depth + 1
			parser.lex(raw.strip_edges().trim_suffix("=").strip_edges(), line)
			var x = parser.expr()
			parser.need("\n")
			failed = parser.failed
			var end = s.find("}", i)
			if end < 0:
				error("Chybí }.", "Missing }.")
				break
			var fmt = s.substr(i, end - i)
			out.append(node("format", x, fmt if fmt != "" or not debug else "!r"))
			i = end + 1
	if text != "":
		out.append(node("lit", text))
	return out

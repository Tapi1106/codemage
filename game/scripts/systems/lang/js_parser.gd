extends "res://scripts/systems/lang/js_class_parser.gd"
## Příkazy JavaScriptu a dokončení překladu. Výrazy čte js_syntax.gd, funkce a třídy js_class_parser.gd. Po chybě stavby
## (chybějící závorka, nečekané slovo) překlad skončí, chyby ve jménech najde všechny najednou na konci.


const Modules := preload("res://scripts/systems/lang/js_modules.gd")

## Vrátí program jako funkci bez parametrů, nebo null po chybě.
var _var_seen := false


func parse(code: String, rt) -> Defs.FunctionNode:
	_rt = rt
	if code.contains("// ===== soubor: "):
		var project := Modules.new()
		if not project.read(code, rt):
			return null
		for module in project.order.slice(0, -1):
			if get_script().new()._parse_tokens(project.alone(module), rt) == null:
				return null
		rt._diagnostics = []        # upozornění se najdou znovu
		return _parse_tokens(project.whole(), rt)
	var tokens := Lexer.new().scan(code, rt)
	return null if rt.has_errors() else _parse_tokens(tokens, rt)


func _parse_tokens(tokens: Array[Lexer.Token], rt) -> Defs.FunctionNode:
	_rt = rt
	_tokens = tokens
	_token = _tokens[0]
	var program := Defs.FunctionNode.new()
	var context := _open_function(program, "program")
	while _token.type != Lexer.END:
		_add_statement(program.body)
	_close_function(context)
	if _broken:
		return null
	_finish()
	return null if rt.has_errors() else program


# ---------------------------------------------------------------- příkazy

func _add_statement(body: Array) -> void:
	var statement := _statement()
	if statement != null:
		body.append(statement)


## Vrátí null u prázdného příkazu a u funkce, která platí od začátku bloku.
func _statement(single := false) -> St.Statement:
	if _depth >= _fresh_at:
		return _with_room(_statement.bind(single))
	var out: St.Statement = null
	if _dive():
		var token := _token
		out = _any_statement(single)
		if out != null:
			out.line = token.line
			if out.height > MAX_HEIGHT and not _broken:
				_too_deep(token)
	_depth -= 1
	return out


func _any_statement(single: bool) -> St.Statement:
	var token := _token
	if token.type == Lexer.KEYWORD:
		if single and token.text in ["let", "const", "class", "function"]:
			_fail(token, "syntax", "Za podmínkou nebo cyklem patří tahle deklarace do složených závorek.", "Here this declaration must be inside curly braces.",
				"Napiš { … }.", "Write { … }.")
			return null
		match token.text:
			"let", "const", "var":
				if token.text == "var":
					_warn_var(token)
				var declaration := _declaration()
				_end_statement()
				return declaration
			"function":
				_function_declaration()
				return null
			"class":
				return _class_declaration()
			"if":
				return _if()
			"while":
				return _while()
			"do":
				return _do_while()
			"for":
				return _for()
			"return":
				return _return()
			"break", "continue":
				return _jump()
			"throw":
				return _throw()
			"try":
				return _try()
			"switch":
				return _switch()
			"import", "export":
				_unsupported(token, "Moduly (%s)" % token.text, "Modules (%s)" % token.text, "import a export patří na začátek řádku mimo funkce a fungují v projektu z více souborů.", "import and export belong outside functions and work in a project with several files.")
				return null
			"with", "debugger", "enum", "interface":
				_unsupported(token, "Slovo %s" % token.text, "The word %s" % token.text)
				return null
			"else":
				_fail(token, "syntax", "Tohle else nemá své if.", "This else has no if.",
					"Zkontroluj závorky { } a středník za if (…).", "Check the braces { } and any semicolon after if (…).")
				return null
			"catch", "finally":
				_fail(token, "syntax", "Tohle %s nemá své try." % token.text, "This %s has no try." % token.text)
				return null
			"case", "default":
				_fail(token, "syntax", "%s patří jen dovnitř switch." % token.text, "%s belongs inside a switch." % token.text)
				return null
	elif token.type == Lexer.MARK:
		if token.text == "{":
			return _block()
		if token.text == ";":
			_next()
			return null
	elif token.type == Lexer.WORD and _peek().type == Lexer.MARK and _peek().text == ":":
		return _labeled()
	elif token.type == Lexer.WORD and token.text == "async" and _peek().text == "function" and _peek().type == Lexer.KEYWORD and not _peek().newline:
		_next()
		_function_declaration(true)
		return null
	return _expression_statement()


## Jméno před cyklem nebo blokem, na které se odkazuje break a continue.
func _labeled() -> St.Statement:
	var token := _token
	var context: Context = _contexts.back()
	var names := []
	while _token.type == Lexer.WORD and _peek().type == Lexer.MARK and _peek().text == ":":
		if context.labels.any(func(item): return item[0] == _token.text) or _token.text in names:
			_error(_token, "duplicate", "Jméno cyklu %s už je použité." % _token.text, "The label %s is already used." % _token.text)
		names.append(_next().text)
		_next()
	var is_loop := _is("for") or _is("while") or _is("do")
	if context.kind == "arrow" and not is_loop and not _is("{"):
		_fail(token, "syntax", "Tohle vypadá jako objekt, ale { za => začíná tělo funkce.", "This looks like an object, but { after => starts the body of the function.",
			"Objekt vrácený z funkce => patří do závorek: => ({ … }).", "Put an object returned from => into parentheses: => ({ … }).")
		return null
	for name in names:
		context.labels.append([name, is_loop])
	var statement := _statement(true)
	context.labels.resize(context.labels.size() - names.size())
	if statement is St.Loop and not statement is St.Labeled:
		statement.labels = names
		return statement
	return St.Labeled.new(statement, names) if statement != null else null


func _warn_var(token: Lexer.Token) -> void:
	if not _var_seen:
		_var_seen = true
		_warn(token, "var", "Slovo var už se nepoužívá, proměnná z něj uniká z bloku.", "var is outdated: its variable leaks out of the block.",
			"Napiš let, nebo const pro hodnotu, která se nemění.", "Write let, or const for a value that never changes.")


func _expression_statement() -> St.Statement:
	var token := _token
	_count()
	if token.text in ["elif", "elseif", "elsif"] and token.type == Lexer.WORD and _peek().text == "(":
		_fail(token, "syntax", "Slovo %s JavaScript nezná." % token.text, "JavaScript has no word %s." % token.text, Hints.FOREIGN.elif[0], Hints.FOREIGN.elif[1])
	if token.type == Lexer.WORD and _peek().type == Lexer.WORD and not _peek().newline:
		var name := _peek().text
		if token.text in Hints.TYPES:
			_fail(token, "syntax", "Proměnná v JavaScriptu nemá před jménem typ.", "A JavaScript variable has no type before its name.",
				"Napiš let %s." % name, "Write let %s." % name)
		elif token.text in ["def", "func", "fn", "fun"]:
			_fail(token, "syntax", "Funkce v JavaScriptu začíná slovem function.", "A JavaScript function starts with the word function.",
				"Napiš function %s(…) { … }." % name, "Write function %s(…) { … }." % name)
	var value := _expression()
	_end_statement()
	if _broken:
		return null
	_check_useless(value, token)
	return St.ExpressionStatement.new(value)


func _check_useless(value: Nodes.Expr, token: Lexer.Token) -> void:
	if value is Nodes.Literal and value.value is String and value.value == "use strict":
		return
	if value is Nodes.Binary and value.op in [V.Op.SAME, V.Op.EQUAL]:
		_warn(token, "useless", "Porovnání samo nic nezmění.", "A comparison alone changes nothing.", "Chceš přiřadit? Napiš jedno =.", "Do you want to assign? Write a single =.")
	elif value is Nodes.Binary or value is Nodes.Literal or value is Nodes.Name or value is Nodes.Access or value is Nodes.Template \
			or value is Nodes.ArrayLiteral:
		var inside: bool = _contexts.back().kind != "program"
		_warn(token, "useless", "Tenhle řádek hodnotu spočítá a zahodí.", "This line computes a value and throws it away.",
			"Nechybí tu return nebo závorky volání ()?" if inside else "Nechybí tu console.log, přiřazení nebo závorky volání ()?",
			"Is a return or the call brackets () missing?" if inside else "Is console.log, an assignment or the call brackets () missing?")


## Středník, konec řádku, } nebo konec programu.
func _end_statement() -> void:
	if _accept(";") or _broken or _token.newline or _token.type == Lexer.END or _is("}"):
		return
	var hints := ["Chybí středník, čárka, operátor nebo závorka?", "Is a semicolon, comma, operator or bracket missing?"]
	for word in [_tokens[_i - 1], _token]:
		if word.type == Lexer.WORD and Hints.FOREIGN.has(word.text):
			hints = Hints.FOREIGN[word.text]
	_fail(_token, "syntax", "Před %s měl příkaz skončit." % _shown(_token, "cs"), "The statement should end before %s." % _shown(_token, "en"), hints[0], hints[1])


func _declaration(in_loop := false) -> St.Declaration:
	var keyword := _next()
	var parts := []
	var functions_only := true
	while not _broken:
		var token := _token
		var before := _names.current.bindings.size()
		var target := _pattern(keyword.text)
		var declared := _names.current.bindings.keys().slice(before)
		if in_loop and (_is("in") or (_token.type == Lexer.WORD and _token.text == "of")):
			if not parts.is_empty():
				_fail(token, "syntax", "Cyklus for (… of …) a for (… in …) má jen jednu proměnnou.", "A for (… of …) or for (… in …) loop has only one variable.",
					"Víc hodnot najednou vezmeš rozkladem: for (const [a, b] of pole).", "Take several values with a pattern: for (const [a, b] of list).")
			return St.Declaration.new([[target, null]])
		var value: Nodes.Expr = null
		if _accept("="):
			value = _assignment()
			_name_value(value, target)
			if target is Nodes.Name and value is Defs.FunctionNode:
				_declared_function(target.name, value)
			functions_only = functions_only and (value is Defs.FunctionNode or value is Defs.ClassNode)
		else:
			functions_only = false
			if keyword.text == "const" and not _broken:
				_fail(token, "const", "Konstanta %s nemá hodnotu." % token.text, "The constant %s has no value." % token.text,
					"Napiš const %s = …, nebo použij let." % token.text, "Write const %s = …, or use let." % token.text)
			elif not target is Nodes.Name:
				_expect("=", "Za rozkladem chybí = a hodnota, ze které se bere.", "After the pattern, = and a value are missing.")
		parts.append([target, value])
		_ready_names(declared)
		if not _accept(","):
			break
	if not functions_only and not _broken:
		_count()
	var out := St.Declaration.new(parts if not _broken else [])
	out.is_var = keyword.text == "var"
	return out


## const f = () => … je pro hráče funkce f stejně jako function f.
func _declared_function(name: String, node: Defs.FunctionNode) -> void:
	var binding: Names.Binding = _names.current.bindings.get(name)
	if binding == null:
		binding = _contexts.back().home.bindings.get(name)
	if binding == null:
		return
	if binding.kind != "var":
		binding.function = node
	if _contexts.size() == 1 and _names.current == _names.root:
		functions[name] = node
	if node.expression != null:
		_count()
		node.statements += 1


func _block() -> St.Block:
	_expect("{")
	var scope := _names.enter(false)
	var body := []
	while not _is("}") and _token.type != Lexer.END:
		_add_statement(body)
	_names.leave()
	_expect("}")
	return St.Block.new(body, scope.data)


## Tělo if nebo cyklu: blok nebo jeden příkaz.
func _body(after: String) -> St.Statement:
	if _is(";"):
		_warn(_token, "empty_body", "Za %s stojí středník, takže se nic neprovede." % after, "The semicolon after %s means nothing is done." % after, "Smaž středník.", "Delete the semicolon.")
		_next()
		return St.Statement.new()
	var statement := _statement(true)
	return statement if statement != null else St.Statement.new()


func _condition(word: String) -> Nodes.Expr:
	if not _expect("(", "Podmínka za %s patří do závorek." % word, "The condition after %s must be in parentheses." % word,
			"Napiš %s (…) { … }." % word, "Write %s (…) { … }." % word):
		return _nothing()
	var token := _token
	var value := _expression()
	_check_condition(value, token)
	_expect(")", "", "", "Závorka podmínky končí až před {.", "The condition ends just before {.")
	return value


func _if() -> St.Statement:
	_count()
	var branches := []
	var other: St.Statement = null
	_next()
	while not _broken:
		var condition := _condition("if")
		branches.append([condition, _body("if (…)")])
		if not _accept("else"):
			break
		if not _accept("if"):
			other = _body("else")
			break
	return null if _broken else St.If.new(branches, other)


func _while() -> St.Statement:
	_count()
	_next()
	var condition := _condition("while")
	return _loop(func(body): return St.While.new(condition, body, false), "while (…)")


## Přečte tělo cyklu a předá ho make.
func _loop(make: Callable, after: String) -> St.Statement:
	_contexts.back().loops += 1
	var body := _body(after)
	_contexts.back().loops -= 1
	return null if _broken else make.call(body)


func _do_while() -> St.Statement:
	_count()
	_next()
	_contexts.back().loops += 1
	var body := _body("do")
	_contexts.back().loops -= 1
	if not _expect("while", "Cyklus do { … } musí končit podmínkou while (…).", "A do { … } loop must end with while (…)."):
		return null
	var condition := _condition("while")
	_accept(";")
	return null if _broken else St.While.new(condition, body, true)


func _for() -> St.Statement:
	_count()
	_next()
	var awaits := _is("await") and _can_await(_next())
	if not _expect("(", "Za for patří závorky.", "for needs parentheses.", "Napiš for (let i = 0; i < 5; i++) { … }.", "Write for (let i = 0; i < 5; i++) { … }."):
		return null
	var scope := _names.enter(false)
	var out := _for_rest(scope)
	if awaits and not _broken:
		if out is St.ForEach and not out.by_key:
			out.awaits = true
			out.height += 6
		else:
			_fail(_token, "syntax", "for await patří jen k for (… of …).", "for await only works with for (… of …).")
	_names.leave()
	return out


func _for_rest(scope: Names.NameScope) -> St.Statement:
	var start: St.Statement = null
	var target: RefCounted = null
	var first := _token
	var counted := statements
	var declares := _is("let") or _is("const") or _is("var")
	if _is("var"):
		_warn_var(_token)
	_no_in = true
	if declares:
		start = _declaration(true)
		target = start.parts[0][0] if start.parts.size() == 1 and start.parts[0][1] == null else null
	elif (_is("[") or _is("{")) and _token.match >= 0 and _tokens[_token.match + 1].text == "of":
		target = _pattern("")
	elif not _is(";"):
		var value := _expression()
		target = value if value is Nodes.Name or value is Nodes.Access else null
		start = St.ExpressionStatement.new(value)
	_no_in = false
	_count(counted - statements)
	if _broken:
		return null
	var each := _token.type == Lexer.WORD and _token.text == "of"
	if target != null and (each or _is("in")):
		_next()
		var source := _assignment()
		if declares:
			_ready_names(scope.bindings.keys())
		elif target is Nodes.Expr:
			_note_assignment(target, first)
		_expect(")")
		return _loop(func(body): return St.ForEach.new(target, declares, not each, source, body, scope.data), "for (…)")
	if start != null:
		start.line = first.line
	_expect_part()
	var token := _token
	var condition: Nodes.Expr = null if _is(";") else _expression()
	_check_condition(condition, token)
	_expect_part()
	var update: Nodes.Expr = null if _is(")") else _expression()
	_expect(")")
	return _loop(func(body): return St.For.new(start, condition, update, body, scope.data), "for (…)")


func _expect_part() -> void:
	_expect(";", "Části cyklu for odděl středníkem.", "Separate the parts of for with semicolons.",
		"Napiš for (let i = 0; i < 5; i++).", "Write for (let i = 0; i < 5; i++).")


func _return() -> St.Statement:
	_count()
	var token := _next()
	if _contexts.back().kind == "program":
		_fail(token, "syntax", "return patří jen do funkce.", "return belongs inside a function.", "Neukončuje závorka } funkci moc brzy?", "Does a } end the function too early?")
		return null
	var node: Defs.FunctionNode = _contexts.back().node
	if _accept(";") or _is("}") or _token.type == Lexer.END:
		return St.Return.new(null)
	if _token.newline:
		if _token.type != Lexer.KEYWORD or _token.text in ["this", "new", "function", "typeof", "true", "false", "null"]:
			_warn(token, "return_newline", "return na konci řádku nevrátí nic, hodnota pod ním se ignoruje.", "return at the end of a line returns nothing; the value below is ignored.",
				"Hodnotu začni psát na stejném řádku.", "Start the value on the same line.")
		return St.Return.new(null)
	var value := _expression()
	_end_statement()
	if _broken:
		return null
	var out := St.Return.new(value)
	if node.is_async and node.is_generator:
		out.awaits = true
		node.pauses = true
	return out


func _jump() -> St.Statement:
	_count()
	var token := _next()
	var context: Context = _contexts.back()
	var code := St.BREAK if token.text == "break" else St.CONTINUE
	if _token.type == Lexer.WORD and not _token.newline:
		var jump := St.Jump.new(code)
		var name := _next()
		jump.label = name.text
		var known := context.labels.filter(func(item): return item[0] == name.text)
		if known.is_empty():
			_error(name, "label", "Žádný cyklus okolo se nejmenuje %s." % name.text, "No loop around here is called %s." % name.text,
				"Jméno patří před cyklus: %s: for (…) { … }." % name.text, "Put the name before the loop: %s: for (…) { … }." % name.text)
		elif code == St.CONTINUE and not known[0][1]:
			_error(name, "label", "continue potřebuje jméno cyklu, %s je blok." % name.text, "continue needs the name of a loop, and %s is a block." % name.text)
		_end_statement()
		return jump
	if context.loops == 0 and (token.text == "continue" or context.switches == 0):
		_error(token, "syntax", "%s patří jen do cyklu." % token.text, "%s belongs inside a loop." % token.text,
			"Z funkce, třeba uvnitř forEach, odejdi přes return.", "Leave a function, for example inside forEach, with return.")
	_end_statement()
	return St.Jump.new(code)


func _throw() -> St.Statement:
	_count()
	var token := _next()
	if _token.newline or _is(";") or _is("}"):
		_fail(token, "syntax", "Za throw chybí chyba, kterou máš vyhodit.", "throw needs an error to throw.", "Napiš throw new Error(\"…\").", "Write throw new Error(\"…\").")
		return null
	var value := _expression()
	_end_statement()
	return null if _broken else St.Throw.new(value)


func _try() -> St.Statement:
	_count()
	_next()
	var body := _named_block("try")
	var target: RefCounted = null
	var handler: St.Block = null
	var cleanup: St.Block = null
	var scope := _names.enter(false)
	if _accept("catch"):
		if _accept("("):
			target = _pattern("catch")
			_expect(")")
		handler = _named_block("catch (e)")
	_names.leave()
	if _accept("finally"):
		cleanup = _named_block("finally")
	if handler == null and cleanup == null:
		_fail(_token, "syntax", "Za try { … } chybí catch nebo finally.", "try { … } needs catch or finally.", "Doplň catch (e) { … }.", "Add catch (e) { … }.")
	return null if _broken else St.Try.new(body, target, handler, scope.data, cleanup)


func _named_block(after: String) -> St.Block:
	if _is("{"):
		return _block()
	_expect("{", "Za %s patří blok { … }." % after, "%s needs a block { … }." % after)
	return null


func _switch() -> St.Statement:
	_count()
	_next()
	var value := _condition("switch")
	_expect("{")
	var scope := _names.enter(false)
	scope.is_switch = true
	_contexts.back().switches += 1
	var cases := []
	var has_default := false
	while not _is("}") and not _broken:
		var token := _token
		var option: Nodes.Expr = null
		if _accept("case"):
			option = _expression()
		elif _accept("default"):
			if has_default:
				_fail(token, "syntax", "switch může mít jen jedno default.", "A switch can have only one default.")
			has_default = true
		else:
			_fail(token, "syntax", "Uvnitř switch čekám case nebo default, ne %s." % _shown(token, "cs"), "Expected case or default inside switch, not %s." % _shown(token, "en"))
		_expect(":", "Za case a default patří dvojtečka.", "case and default need a colon.")
		var body := []
		while not _is("case") and not _is("default") and not _is("}") and _token.type != Lexer.END:
			_add_statement(body)
		cases.append([option, body])
	_contexts.back().switches -= 1
	_names.leave()
	_expect("}")
	return null if _broken else St.Switch.new(value, cases, scope.data)


# ---------------------------------------------------------------- dokončení

func _finish() -> void:
	var unknown := _names.resolve()
	for item in _finished:
		var node: Defs.FunctionNode = item[0]
		var bindings: Dictionary = item[1].bindings
		if bindings.has("this"):
			node.this_slot = bindings["this"].slot
		if bindings.has("arguments") and bindings["arguments"].kind == "hidden":
			node.arguments_slot = bindings["arguments"].slot
		if bindings.has("%target"):
			node.target_slot = bindings["%target"].slot
		if bindings.has(node.name) and bindings[node.name].kind == "inner":
			node.name_slot = bindings[node.name].slot
	for item in _finished_classes:
		var node: Defs.ClassNode = item[0]
		node.class_slot = item[1].bindings["%class"].slot
		if item[1].bindings.has(node.name):
			node.name_slot = item[1].bindings[node.name].slot
	for name in functions:
		if _names.root.bindings.has(name):
			functions[name].slot = _names.root.bindings[name].slot
	_check_unknown(unknown)
	_check_assignments()
	_check_members()
	_check_calls()
	var main: Names.Binding = _names.root.bindings.get("main")
	if main != null and main.kind == "function" and not main.used:
		_rt.report(main.line, 1, 1, "main", "Funkci main nikdo nevolá, sama se nespustí.", "Nobody calls the function main, and it does not run by itself.",
			"Na konec programu přidej main();", "Add main(); at the end of the program.", "warning")


func _check_unknown(unknown: Array) -> void:
	var reported := {}
	for reference in unknown:
		var node: Nodes.Name = reference[0]
		if node.name == "this":
			continue
		var value: Variant = Builtins.value(node.name)
		if not (value is Vector2i and value == V.MISSING):
			node.constant = value
		elif not _maybe_missing.has(node) and not reported.has(node.name):
			reported[node.name] = true
			_unknown_name(node, _names.visible_from(reference[1]))


func _unknown_name(node: Nodes.Name, visible: Array) -> void:
	var name := node.name
	if name in Hints.UNSUPPORTED:
		_rt.report(node.line, node.col, name.length(), "unsupported", "%s tady neumím." % name, "%s is not supported here." % name)
		return
	var hints := ["Vytvoř ji přes let %s = …, nebo zkontroluj, jestli není v jiném bloku { }." % name,
		"Create it with let %s = …, or check that it is not inside another block { }." % name]
	var near := _closest(name, visible + Builtins.names())
	if Hints.FOREIGN.has(name) and not near in visible:
		hints = Hints.FOREIGN[name]
	elif not near.is_empty():
		hints = ["Nemyslíš %s?" % near, "Did you mean %s?" % near]
	_rt.report(node.line, node.col, name.length(), "unknown_name", "Jméno %s neznám." % name, "The name %s is unknown." % name, hints[0], hints[1])


func _check_assignments() -> void:
	for item in _assigned:
		var node: Nodes.Name = item[0]
		if node.kind in ["const", "inner"]:
			_error(item[1], "const", "%s je konstanta, její hodnotu změnit nejde." % node.name, "%s is a constant, its value cannot change." % node.name,
				"Pokud se má měnit, vytvoř ji přes let.", "Create it with let if it has to change.")
		elif node.hops < 0 and (node.constant != null or node.name == "undefined") or node.kind == "hidden":
			_error(item[1], "const", "%s je vestavěné jméno, přepsat ho nejde." % node.name, "%s is a built-in name and cannot be changed." % node.name,
				"Zvol pro proměnnou jiné jméno.", "Choose another name for the variable.")


## Překlep v console.lgo nebo Math.flor jde poznat už při překladu.
func _check_members() -> void:
	for item in _members:
		var node: Nodes.Member = item[0]
		var base: Nodes.Name = node.object
		if base.hops >= 0 or not base.constant is V.JsObject or Builtins.has(base.constant, node.key):
			continue
		if Builtins.lacks(base.constant, node.key):
			var hint: Array = Builtins.INSTEAD.get(node.key, ["", ""])
			_unsupported(item[1], "%s.%s" % [base.name, node.key], "%s.%s" % [base.name, node.key], hint[0], hint[1])
			continue
		var near := _closest(node.key, Builtins.keys(base.constant))
		_error(item[1], "unknown_member", "%s.%s neznám." % [base.name, node.key], "%s.%s is unknown." % [base.name, node.key],
			"Nemyslíš %s.%s?" % [base.name, near] if not near.is_empty() else "", "Did you mean %s.%s?" % [base.name, near] if not near.is_empty() else "")


func _check_calls() -> void:
	for item in _calls:
		var binding: Names.Binding = _names.found.get(item[0])
		if binding == null or binding.function == null or binding.kind == "let":
			continue
		var node: Defs.FunctionNode = binding.function
		var count: int = item[1]
		if count < node.arity or (count > node.params.size() and not node.has_rest):
			_warn(item[2], "argument_count", "Funkce %s má parametrů: %d, dostala hodnot: %d." % [node.name, node.params.size(), count],
				"The function %s has %d parameters and got %d values." % [node.name, node.params.size(), count],
				"Chybějící parametr je undefined, přebytečná hodnota se ztratí.", "A missing parameter is undefined, an extra value is lost.")

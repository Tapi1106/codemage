extends "res://scripts/systems/lang/js_syntax.gd"
## Příkazy, funkce a třídy JavaScriptu. Výrazy čte js_syntax.gd. Po chybě stavby (chybějící závorka, nečekané slovo) překlad
## skončí, chyby ve jménech najde všechny najednou na konci.


## Vrátí program jako funkci bez parametrů, nebo null po chybě.
func parse(code: String, rt) -> Nodes.FunctionNode:
	_rt = rt
	_tokens = Lexer.new().scan(code, rt)
	_token = _tokens[0]
	if rt.has_errors():
		return null
	var program := Nodes.FunctionNode.new()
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
			"let", "const":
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
			"var":
				_fail(token, "var", "Slovo var už se nepoužívá, proměnná z něj uniká z bloku.", "var is outdated: its variable leaks out of the block.",
					"Napiš let, nebo const pro hodnotu, která se nemění.", "Write let, or const for a value that never changes.")
				return null
			"import", "export":
				_unsupported(token, "Moduly (%s)" % token.text, "Modules (%s)" % token.text, "Všechno napiš do jednoho programu.", "Write everything in one program.")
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
		var arrow: bool = _contexts.back().kind == "arrow"
		_unsupported(token, "Návěští (%s:)" % token.text, "Labels (%s:)" % token.text,
			"Objekt vrácený z funkce => patří do závorek: => ({ … })." if arrow else "Cyklus ukonči přes break, nebo ho dej do funkce s return.",
			"Put an object returned from => into parentheses: => ({ … })." if arrow else "End the loop with break, or put it in a function with return.")
		return null
	return _expression_statement()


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
			return St.Declaration.new([[target, null]])
		var value: Nodes.Expr = null
		if _accept("="):
			value = _assignment()
			_name_value(value, target)
			if target is Nodes.Name and value is Nodes.FunctionNode:
				_declared_function(target.name, value)
			functions_only = functions_only and (value is Nodes.FunctionNode or value is Nodes.ClassNode)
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
	return St.Declaration.new(parts if not _broken else [])


## const f = () => … je pro hráče funkce f stejně jako function f.
func _declared_function(name: String, node: Nodes.FunctionNode) -> void:
	_names.current.bindings[name].function = node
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
	if _is("await"):
		_unsupported(_token, "for await", "for await")
	if not _expect("(", "Za for patří závorky.", "for needs parentheses.", "Napiš for (let i = 0; i < 5; i++) { … }.", "Write for (let i = 0; i < 5; i++) { … }."):
		return null
	var scope := _names.enter(false)
	var out := _for_rest(scope)
	_names.leave()
	return out


func _for_rest(scope: Names.NameScope) -> St.Statement:
	var start: St.Statement = null
	var target: RefCounted = null
	var first := _token
	var counted := statements
	var declares := _is("let") or _is("const")
	_no_in = true
	if declares:
		start = _declaration(true)
		target = start.parts[0][0] if start.parts.size() == 1 and start.parts[0][1] == null else null
	elif _is("var"):
		_any_statement(false)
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
	if _accept(";") or _is("}") or _token.type == Lexer.END:
		return St.Return.new(null)
	if _token.newline:
		if _token.type != Lexer.KEYWORD or _token.text in ["this", "new", "function", "typeof", "true", "false", "null"]:
			_warn(token, "return_newline", "return na konci řádku nevrátí nic, hodnota pod ním se ignoruje.", "return at the end of a line returns nothing; the value below is ignored.",
				"Hodnotu začni psát na stejném řádku.", "Start the value on the same line.")
		return St.Return.new(null)
	var value := _expression()
	_end_statement()
	return null if _broken else St.Return.new(value)


func _jump() -> St.Statement:
	_count()
	var token := _next()
	var context: Context = _contexts.back()
	if _token.type == Lexer.WORD and not _token.newline:
		_unsupported(_token, "Návěští za %s" % token.text, "A label after %s" % token.text, "Cyklus dej do funkce a ukonči ho přes return.", "Put the loop in a function and end it with return.")
		return null
	if context.loops == 0 and (token.text == "continue" or context.switches == 0):
		_error(token, "syntax", "%s patří jen do cyklu." % token.text, "%s belongs inside a loop." % token.text,
			"Z funkce, třeba uvnitř forEach, odejdi přes return.", "Leave a function, for example inside forEach, with return.")
	_end_statement()
	return St.Jump.new(St.BREAK if token.text == "break" else St.CONTINUE)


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


# ---------------------------------------------------------------- funkce

func _open_function(node: Nodes.FunctionNode, kind: String, is_static := false) -> Context:
	var context := Context.new()
	context.node = node
	context.kind = kind
	context.is_static = is_static
	context.names = _names.enter(true)
	node.data = context.names.data
	node.is_arrow = kind == "arrow"
	node.is_method = kind != "function"
	if kind != "arrow" and kind != "program":
		_names.declare("this", "hidden", 0, 0)
	if kind == "constructor":
		_names.declare("%target", "hidden", 0, 0)
	_contexts.append(context)
	return context


func _close_function(context: Context) -> void:
	_contexts.pop_back()
	_names.leave()
	_finished.append([context.node, context.names])
	var node := context.node
	node.to = _tokens[maxi(_i - 1, 0)].to
	for part in node.params + node.body + [node.expression]:
		if part != null:
			node.body_height = maxi(node.body_height, part.height + 1)


func _no_generator() -> bool:
	if not _is("*"):
		return true
	_unsupported(_token, "Generátory (function*)", "Generators (function*)", "Vrať pole hodnot.", "Return an array of values.")
	return false


func _function_declaration() -> void:
	var token := _next()
	if not _no_generator():
		return
	var name := _word("jméno funkce", "a function name")
	if name == null:
		return
	var node := Nodes.FunctionNode.new()
	node.name = name.text
	node.label = name.text
	var binding := _names.declare(name.text, "function", name.line, 0)
	if binding == null:
		_duplicate(name)
	else:
		binding.node = node
		binding.function = node
	if _contexts.size() == 1 and _names.current == _names.root:
		functions[name.text] = node
	_put(node, token)
	node.from = token.from
	_function_rest(node, "function")


func _function_expression(token: Lexer.Token) -> Nodes.Expr:
	if not _no_generator():
		return _nothing()
	var node := Nodes.FunctionNode.new()
	node.label = "(%d:%d)" % [token.line, token.col]
	node.from = token.from
	var own: Lexer.Token = null
	if _token.type == Lexer.WORD:
		own = _next()
		node.name = own.text
		node.label = own.text
	_put(node, token)
	_function_rest(node, "function", own)
	return node


func _method(name: String, kind: String, token: Lexer.Token, owner := "", is_static := false) -> Nodes.FunctionNode:
	var node := Nodes.FunctionNode.new()
	node.name = name
	node.label = (owner + "." if not owner.is_empty() else "") + (name if not name.is_empty() else "(%d:%d)" % [token.line, token.col])
	node.from = token.from
	_put(node, token)
	_function_rest(node, kind, null, is_static)
	return node


func _function_rest(node: Nodes.FunctionNode, kind: String, own: Lexer.Token = null, is_static := false) -> void:
	var context := _open_function(node, kind, is_static)
	var in_for := _no_in
	_no_in = false
	_parameters(node)
	if own != null and not context.names.bindings.has(own.text):
		_names.declare(own.text, "inner", own.line, 0)
	if _is("{"):
		_function_body(node)
	else:
		_expect("{", "Tělo funkce patří do složených závorek { … }.", "The body of a function belongs in curly braces { … }.")
	_no_in = in_for
	_close_function(context)


func _function_body(node: Nodes.FunctionNode) -> void:
	_expect("{")
	while not _is("}") and _token.type != Lexer.END:
		_add_statement(node.body)
	_expect("}")


func _parameters(node: Nodes.FunctionNode) -> void:
	if not _expect("(", "Za jménem funkce patří závorky s parametry.", "Parentheses with parameters belong after the function name.",
			"Napiš třeba function soucet(a, b) { … }.", "Write for example function sum(a, b) { … }."):
		return
	var optional := false
	while not _is(")") and not _broken:
		if _accept("..."):
			node.params.append(_pattern("param"))
			node.simple = false
			node.has_rest = true
			if not _is(")"):
				_expect(")", "Zbytkový parametr (...) musí být poslední.", "The rest parameter (...) must come last.")
			break
		var token := _token
		var param := _with_default("param")
		if token.text in Hints.TYPES and _token.type == Lexer.WORD:
			_fail(token, "syntax", "Parametry v JavaScriptu nemají typ.", "JavaScript parameters have no type.", "Nech jen jméno: %s." % _token.text, "Keep only the name: %s." % _token.text)
		optional = optional or param is Nodes.WithDefault
		if not optional:
			node.arity += 1
		node.simple = node.simple and param is Nodes.Name
		node.params.append(param)
		if not _accept(","):
			break
	_expect(")", "Mezi parametry chybí čárka nebo na konci závorka ), je tu %s." % _shown(_token, "cs"),
		"A comma between the parameters or a closing ) is missing, found %s." % _shown(_token, "en"))


func _arrow() -> Nodes.Expr:
	var token := _token
	var node := Nodes.FunctionNode.new()
	node.label = "(%d:%d)" % [token.line, token.col]
	node.from = token.from
	_put(node, token)
	var context := _open_function(node, "arrow")
	if token.type == Lexer.WORD:
		_next()
		node.params.append(_declare(token, "param", 0))
		node.arity = 1
	else:
		_parameters(node)
	_expect("=>")
	if _is("{"):
		var in_for := _no_in
		_no_in = false
		_function_body(node)
		_no_in = in_for
	else:
		node.expression = _assignment()
	_close_function(context)
	return node


# ---------------------------------------------------------------- třídy

func _super(token: Lexer.Token) -> Nodes.Expr:
	var owner: Context = null
	for i in range(_contexts.size() - 1, -1, -1):
		if _contexts[i].kind != "arrow":
			owner = _contexts[i]
			break
	if _classes.is_empty() or not owner.kind in ["method", "constructor", "fields"]:
		_fail(token, "super", "super jde použít jen v metodě třídy.", "super can only be used in a class method.")
		return _nothing()
	if _is("("):
		if owner.kind != "constructor" or not _classes.back().derived:
			_fail(token, "super", "super(…) patří jen do konstruktoru třídy s extends.", "super(…) belongs in the constructor of a class with extends.",
				"Metodu předka zavolej jako super.metoda(…).", "Call a parent method as super.method(…).")
			return _nothing()
		return _put(Nodes.SuperCall.new(_arguments(), _use(token, "%class"), _use(token, "this"), _use(token, "%target")), token)
	if not _expect(".", "Za super patří závorky, nebo tečka a jméno metody.", "super needs parentheses, or a dot and a method name."):
		return _nothing()
	var name := _next()
	if name.type != Lexer.WORD and name.type != Lexer.KEYWORD:
		_fail(name, "syntax", "Za super. chybí jméno metody.", "A method name is missing after super.")
		return _nothing()
	return _put(Nodes.SuperMember.new(name.text, _use(token, "%class"), _use(token, "this"), owner.is_static), token)


func _class_declaration() -> St.Statement:
	var token := _next()
	var name := _word("jméno třídy", "a class name")
	if name == null:
		return null
	var target := _declare(name, "class")
	var node := _class(token, name)
	_ready_names([name.text])
	return null if _broken else St.ClassDeclaration.new(target, node)


func _class(token: Lexer.Token, name: Lexer.Token) -> Nodes.ClassNode:
	var node := Nodes.ClassNode.new()
	if name == null and _token.type == Lexer.WORD:
		name = _next()
	node.name = name.text if name != null else ""
	node.from = token.from
	_put(node, token)
	var context := ClassContext.new()
	_class_count += 1
	context.id = _class_count
	var scope := _names.enter(false)
	node.data = scope.data
	if name != null:
		_names.declare(name.text, "inner", name.line, 0)
	_names.declare("%class", "hidden", 0, 0)
	if _accept("extends"):
		context.derived = true
		node.parent = _postfix()
		node.over([node.parent], 2)
	_classes.append(context)
	if _expect("{", "Tělo třídy patří do složených závorek { … }.", "The body of a class belongs in curly braces { … }."):
		while not _is("}") and _token.type != Lexer.END:
			if not _accept(";"):
				_class_member(node, context)
		_expect("}")
	node.to = _tokens[maxi(_i - 1, 0)].to
	_classes.pop_back()
	_settle_privates(context)
	_names.leave()
	_finished_classes.append([node, scope])
	return node


func _class_member(node: Nodes.ClassNode, context: ClassContext) -> void:
	var token := _token
	var member := Nodes.ClassMember.new()
	if _is("static") and not _peek().text in ["(", "=", ";", "}"]:
		member.is_static = true
		_next()
		if _is("{"):
			_unsupported(token, "Blok static { … }", "A static { … } block", "Napiš static jméno = hodnota.", "Write static name = value.")
			return
	if _is("*") or (_token.type == Lexer.WORD and _token.text == "async" and not _peek().newline and not _peek().text in ["(", "=", ";", "}"]):
		_unsupported(_token, "Generátory a async metody", "Generators and async methods")
		return
	if _is("function") or _is("let") or _is("const"):
		_fail(_token, "syntax", "Ve třídě se %s nepíše." % _token.text, "Do not write %s inside a class." % _token.text,
			"Metoda je jen jméno(…) { … }, pole jen jméno = hodnota.", "A method is just name(…) { … }, a field just name = value.")
		return
	if _token.type == Lexer.WORD and _token.text in ["get", "set"] and not _peek().newline and not (_peek().type == Lexer.MARK and _peek().text in ["(", "=", ";", "}"]):
		member.kind = _next().text
	var name := _token
	if name.type == Lexer.PRIVATE:
		_next()
		member.key = name.text
		member.private_key = "%s %d" % [name.text, context.id]
		_declare_private(context, member, name)
	else:
		var key := _property_key()
		member.key = key[0]
		member.computed = key[1]
	if _broken:
		return
	if _is("("):
		_class_method(node, context, member, name)
	elif member.computed != null or member.kind != "method":
		_fail(name, "syntax", "Za jménem metody patří závorky ().", "Parentheses () belong after a method name.")
	else:
		_class_field(node, member, name)
		_end_statement()


func _class_method(node: Nodes.ClassNode, context: ClassContext, member: Nodes.ClassMember, name: Lexer.Token) -> void:
	if not member.private_key.is_empty():
		_class_field(node, member, name)
		return
	if member.key == "constructor" and member.kind == "method" and not member.is_static:
		var counted := _i
		var built := _method("constructor", "constructor", name, node.name)
		if node.constructor != null:
			_error(name, "duplicate", "Třída může mít jen jeden constructor.", "A class can have only one constructor.",
				"Volitelné hodnoty zapiš jako výchozí parametry.", "Use default parameters for optional values.")
		node.constructor = built
		if context.derived and not _broken and not _calls_super(counted):
			_error(name, "super", "Konstruktor potomka nevolá super(…).", "The constructor of a child class never calls super(…).",
				"Na začátek přidej super(…) s hodnotami pro předka.", "Start it with super(…) and the values for the parent.")
		return
	member.value = _method(member.key, "method", name, node.name, member.is_static)
	if member.kind != "method":
		_check_accessor(member.kind, member.value, name)
	node.members.append(member)


## super(…) smí být i v podmínce nebo šipkové funkci, stačí ho tedy najít mezi tokeny konstruktoru.
func _calls_super(from: int) -> bool:
	for i in range(from, _i):
		if _tokens[i].type == Lexer.KEYWORD and _tokens[i].text == "super" and _tokens[i + 1].text == "(":
			return true
	return false


## Pole i soukromé metody plní jedna skrytá funkce třídy, aby měly this a pořadí ze zápisu. Soukromé metody jdou první.
func _class_field(node: Nodes.ClassNode, member: Nodes.ClassMember, name: Lexer.Token) -> void:
	var filler := node.static_fields if member.is_static else node.fields
	if filler == null:
		filler = Nodes.FunctionNode.new()
		filler.label = node.name + " {}"
		_put(filler, name)
		_fillers[filler] = _open_function(filler, "fields", member.is_static)
		_close_function(_fillers[filler])
		if member.is_static:
			node.static_fields = filler
		else:
			node.fields = filler
	var context: Context = _fillers[filler]
	_names.current = context.names
	_contexts.append(context)
	var statement := Nodes.FieldInit.new()
	statement.line = name.line
	statement.key = member.key
	statement.private_key = member.private_key
	statement.self_name = _use(name, "this")
	var at := filler.body.size()
	if _is("("):
		statement.kind = member.kind
		statement.value = _method(member.key, "method", name, node.name, member.is_static)
		if member.kind != "method":
			_check_accessor(member.kind, statement.value, name)
		at = 0
		while at < filler.body.size() and filler.body[at].kind != "field":
			at += 1
	elif _accept("="):
		statement.value = _assignment()
		_give_name(statement.value, member.key)
	if statement.value != null:
		statement.height = statement.value.height + 2
	_contexts.pop_back()
	_names.current = context.names.parent
	filler.body_height = maxi(filler.body_height, statement.height + 1)
	filler.body.insert(at, statement)


func _declare_private(context: ClassContext, member: Nodes.ClassMember, token: Lexer.Token) -> void:
	var kinds: Array = context.privates.get_or_add(member.key, [])
	if not kinds.is_empty() and not (kinds.size() == 1 and [kinds[0], member.kind] in [["get", "set"], ["set", "get"]]):
		_error(token, "duplicate", "Soukromé pole %s je ve třídě dvakrát." % member.key, "The private field %s is in the class twice." % member.key)
	kinds.append(member.kind)


## Soukromé pole patří nejbližší třídě, která ho deklaruje.
func _settle_privates(context: ClassContext) -> void:
	for item in context.waiting:
		var token: Lexer.Token = item[1]
		if context.privates.has(token.text):
			item[0].key = "%s %d" % [token.text, context.id]
		elif not _classes.is_empty():
			_classes.back().waiting.append(item)
		elif not _broken:
			var near := Hints.closest(token.text, context.privates.keys())
			_error(token, "private", "Třída nemá soukromé pole %s." % token.text, "The class has no private field %s." % token.text,
				"Nemyslíš %s?" % near if not near.is_empty() else "Přidej na začátek třídy řádek %s;" % token.text,
				"Did you mean %s?" % near if not near.is_empty() else "Add the line %s; at the start of the class." % token.text)


# ---------------------------------------------------------------- dokončení

func _finish() -> void:
	var unknown := _names.resolve()
	for item in _finished:
		var node: Nodes.FunctionNode = item[0]
		var bindings: Dictionary = item[1].bindings
		if bindings.has("this"):
			node.this_slot = bindings["this"].slot
		if bindings.has("%target"):
			node.target_slot = bindings["%target"].slot
		if bindings.has(node.name) and bindings[node.name].kind == "inner":
			node.name_slot = bindings[node.name].slot
	for item in _finished_classes:
		var node: Nodes.ClassNode = item[0]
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
	var near := Hints.closest(name, visible + Builtins.names())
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
		elif node.hops < 0 and (node.constant != null or node.name == "undefined"):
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
		var near := Hints.closest(node.key, Builtins.keys(base.constant))
		_error(item[1], "unknown_member", "%s.%s neznám." % [base.name, node.key], "%s.%s is unknown." % [base.name, node.key],
			"Nemyslíš %s.%s?" % [base.name, near] if not near.is_empty() else "", "Did you mean %s.%s?" % [base.name, near] if not near.is_empty() else "")


func _check_calls() -> void:
	for item in _calls:
		var binding: Names.Binding = _names.found.get(item[0])
		if binding == null or binding.function == null or binding.kind == "let":
			continue
		var node: Nodes.FunctionNode = binding.function
		var count: int = item[1]
		if count < node.arity or (count > node.params.size() and not node.has_rest):
			_warn(item[2], "argument_count", "Funkce %s má parametrů: %d, dostala hodnot: %d." % [node.name, node.params.size(), count],
				"The function %s has %d parameters and got %d values." % [node.name, node.params.size(), count],
				"Chybějící parametr je undefined, přebytečná hodnota se ztratí.", "A missing parameter is undefined, an extra value is lost.")

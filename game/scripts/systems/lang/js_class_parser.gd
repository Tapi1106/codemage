extends "res://scripts/systems/lang/js_syntax.gd"
## Funkce a třídy JavaScriptu. Příkazy v jejich těle čte potomek js_parser.gd.


func _add_statement(_body: Array) -> void:
	pass


func _end_statement() -> void:
	pass


# ---------------------------------------------------------------- funkce

func _open_function(node: Defs.FunctionNode, kind: String, is_static := false, mode := [false, false]) -> Context:
	var context := Context.new()
	context.node = node
	context.kind = kind
	context.is_static = is_static
	context.names = _names.enter(true)
	context.home = context.names
	node.data = context.names.data
	node.is_arrow = kind == "arrow"
	node.is_async = mode[0]
	node.is_generator = mode[1]
	node.special = mode[0] or mode[1]
	node.is_method = kind != "function" or node.special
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


func _function_declaration(is_async := false) -> void:
	var token := _next()
	var mode := [is_async, _accept("*")]
	var name := _word("jméno funkce", "a function name")
	if name == null:
		return
	var node := Defs.FunctionNode.new()
	node.name = name.text
	node.label = name.text
	_check_own_name(name)
	var binding := _names.declare(name.text, "function", name.line, 0)
	if binding == null:
		binding = _repeated_function(name)
	if binding != null:
		binding.node = node
		binding.function = node
	if _contexts.size() == 1 and _names.current == _names.root:
		functions[name.text] = node
	_put(node, token)
	node.from = token.from
	_function_rest(node, "function", mode)


## Druhá funkce se stejným jménem na začátku funkce nebo programu nahradí první. V bloku je to chyba.
func _repeated_function(name: Lexer.Token) -> Names.Binding:
	var old: Names.Binding = _names.current.bindings[name.text]
	if not old.kind in ["function", "var", "param"] or _names.current != _contexts.back().home:
		_duplicate(name)
		return null
	if old.kind == "function":
		_warn(name, "duplicate", "Funkce %s už existuje (řádek %d), platí jen tahle druhá." % [name.text, old.line], "The function %s already exists (line %d); only this second one is used." % [name.text, old.line],
			"Jednu z nich přejmenuj nebo smaž.", "Rename or delete one of them.")
	return old


func _function_expression(token: Lexer.Token, is_async := false) -> Nodes.Expr:
	var mode := [is_async, _accept("*")]
	var node := Defs.FunctionNode.new()
	node.label = "(%d:%d)" % [token.line, token.col]
	node.from = token.from
	var own: Lexer.Token = null
	if _token.type == Lexer.WORD:
		own = _next()
		node.name = own.text
		node.label = own.text
	_put(node, token)
	_function_rest(node, "function", mode, own)
	return node


func _method(name: String, kind: String, token: Lexer.Token, mode: Array, owner := "", is_static := false) -> Defs.FunctionNode:
	var node := Defs.FunctionNode.new()
	node.name = name
	node.label = (owner + "." if not owner.is_empty() else "") + (name if not name.is_empty() else "(%d:%d)" % [token.line, token.col])
	node.from = token.from
	_put(node, token)
	_function_rest(node, kind, mode, null, is_static)
	return node


func _function_rest(node: Defs.FunctionNode, kind: String, mode: Array, own: Lexer.Token = null, is_static := false) -> void:
	var context := _open_function(node, kind, is_static, mode)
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


## Výchozí hodnoty parametrů nevidí proměnné z těla, takže tělo za nimi má vlastní jména.
func _function_body(node: Defs.FunctionNode) -> void:
	var context: Context = _contexts.back()
	if not node.simple:
		_check_directives()
		context.home = _names.enter(false)
	_expect("{")
	while not _is("}") and _token.type != Lexer.END:
		_add_statement(node.body)
	_expect("}")
	if context.home != context.names:
		_names.leave()
		if not context.home.bindings.is_empty():
			var copies := context.copies.filter(func(pair: Array) -> bool: return context.home.bindings[pair[0].name].node == null)
			node.body = [St.FunctionBody.new(node.body, context.home.data, copies)]


func _check_directives() -> void:
	var at := _i + 1
	while at < _tokens.size() and _tokens[at].type == Lexer.TEXT:
		if _tokens[at].text == "use strict":
			_error(_tokens[at], "syntax", "\"use strict\" nesmí být ve funkci s výchozími hodnotami, rozkladem nebo ... v parametrech.",
				"\"use strict\" is not allowed in a function with default values, destructuring or ... in its parameters.", "Řádek smaž, přísný režim platí vždy.", "Delete the line, strict mode is always on.")
		at += 2 if _tokens[at + 1].text == ";" else 1


func _parameters(node: Defs.FunctionNode) -> void:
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
		optional = optional or param is Defs.WithDefault
		if not optional:
			node.arity += 1
		node.simple = node.simple and param is Nodes.Name
		node.params.append(param)
		if not _accept(","):
			break
	_expect(")", "Mezi parametry chybí čárka nebo na konci závorka ), je tu %s." % _shown(_token, "cs"),
		"A comma between the parameters or a closing ) is missing, found %s." % _shown(_token, "en"))


func _arrow(is_async := false) -> Nodes.Expr:
	var token := _token
	var node := Defs.FunctionNode.new()
	node.label = "(%d:%d)" % [token.line, token.col]
	node.from = token.from
	_put(node, token)
	var context := _open_function(node, "arrow", false, [is_async, false])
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


func _class(token: Lexer.Token, name: Lexer.Token) -> Defs.ClassNode:
	var node := Defs.ClassNode.new()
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


func _class_member(node: Defs.ClassNode, context: ClassContext) -> void:
	var token := _token
	var member := Defs.ClassMember.new()
	if _is("static") and not _peek().text in ["(", "=", ";", "}"]:
		member.is_static = true
		_next()
		if _is("{"):
			member.kind = "block"
			_class_field(node, member, token)
			return
	var mode := _method_mode()
	if (_is("function") or _is("let") or _is("const")) and _peek().text != "(":
		_fail(_token, "syntax", "Ve třídě se %s nepíše." % _token.text, "Do not write %s inside a class." % _token.text,
			"Metoda je jen jméno(…) { … }, pole jen jméno = hodnota.", "A method is just name(…) { … }, a field just name = value.")
		return
	if not mode[0] and not mode[1] and _token.type == Lexer.WORD and _token.text in ["get", "set"] and not _peek().newline and not (_peek().type == Lexer.MARK and _peek().text in ["(", "=", ";", "}"]):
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
	_check_member_name(member, name, mode)
	if _is("("):
		_class_method(node, context, member, name, mode)
	elif member.computed != null or member.kind != "method":
		_fail(name, "syntax", "Za jménem metody patří závorky ().", "Parentheses () belong after a method name.")
	else:
		_class_field(node, member, name)
		_end_statement()


## Jména constructor a prototype mají ve třídě pevný význam.
func _check_member_name(member: Defs.ClassMember, token: Lexer.Token, mode: Array) -> void:
	if member.computed != null:
		return
	if member.key == "#constructor" or (member.key == "constructor" and not _is("(")):
		_error(token, "syntax", "Pole se nemůže jmenovat constructor.", "A field cannot be named constructor.", "Konstruktor se píše constructor(…) { … }.", "Write a constructor as constructor(…) { … }.")
	elif member.key == "constructor" and not member.is_static and (mode[0] or mode[1] or member.kind != "method"):
		_error(token, "syntax", "constructor nemůže být async, generátor, get ani set.", "constructor cannot be async, a generator, get or set.")
	elif member.key == "prototype" and member.is_static:
		_error(token, "syntax", "Statický člen třídy se nemůže jmenovat prototype.", "A static class member cannot be named prototype.", "Zvol jiné jméno.", "Choose another name.")


func _class_method(node: Defs.ClassNode, context: ClassContext, member: Defs.ClassMember, name: Lexer.Token, mode: Array) -> void:
	if not member.private_key.is_empty():
		_class_field(node, member, name, mode)
		return
	if member.key == "constructor" and member.kind == "method" and not member.is_static:
		var counted := _i
		var built := _method("constructor", "constructor", name, mode, node.name)
		if node.constructor != null:
			_error(name, "duplicate", "Třída může mít jen jeden constructor.", "A class can have only one constructor.",
				"Volitelné hodnoty zapiš jako výchozí parametry.", "Use default parameters for optional values.")
		node.constructor = built
		if context.derived and not _broken and not _calls_super(counted):
			_error(name, "super", "Konstruktor potomka nevolá super(…).", "The constructor of a child class never calls super(…).",
				"Na začátek přidej super(…) s hodnotami pro předka.", "Start it with super(…) and the values for the parent.")
		return
	member.value = _method(member.key, "method", name, mode, node.name, member.is_static)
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
func _class_field(node: Defs.ClassNode, member: Defs.ClassMember, name: Lexer.Token, mode := [false, false]) -> void:
	var filler := node.static_fields if member.is_static else node.fields
	if filler == null:
		filler = Defs.FunctionNode.new()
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
	var statement := Defs.FieldInit.new()
	statement.line = name.line
	statement.key = member.key
	statement.private_key = member.private_key
	statement.self_name = _use(name, "this")
	var at := filler.body.size()
	if member.kind == "block":
		statement.kind = "block"
		statement.value = _static_block(name, node.name)
	elif _is("("):
		statement.kind = member.kind
		statement.value = _method(member.key, "method", name, mode, node.name, member.is_static)
		if member.kind != "method":
			_check_accessor(member.kind, statement.value, name)
		at = 0
		while at < filler.body.size() and not filler.body[at].kind in ["field", "block"]:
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


func _static_block(token: Lexer.Token, owner: String) -> Defs.FunctionNode:
	var block := Defs.FunctionNode.new()
	block.label = owner + " static {}"
	_put(block, token)
	var context := _open_function(block, "method", true)
	_function_body(block)
	_close_function(context)
	return block


func _declare_private(context: ClassContext, member: Defs.ClassMember, token: Lexer.Token) -> void:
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

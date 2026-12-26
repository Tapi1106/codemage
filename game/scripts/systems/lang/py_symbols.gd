extends RefCounted
## Komu patří které jméno. Projde strom programu dřív než překladač a pro každou funkci, třídu, comprehension a modul
## založí Scope. Proměnná, do které se ve funkci kdekoli přiřazuje, je místní v celé funkci, stejně jako v Pythonu.

const Parser := preload("res://scripts/systems/lang/py_parser.gd")
const Ast := Parser.Ast


class Scope extends RefCounted:
	var kind := ""                  ## module, def, lambda, comp, class
	var parent: Scope = null
	var node: Ast = null
	var bound := {}                 ## jména, do kterých se tu přiřazuje
	var uses := {}                  ## jméno -> uzel prvního použití
	var globals := {}
	var nonlocals := {}
	var children: Array[Scope] = []
	var cells := {}                 ## vlastní jména, která používá i vnitřní funkce
	var free := {}                  ## jména z okolních funkcí
	var deleted := {}               ## jména, která může smazat del nebo konec except
	var walrus := false
	var generator := false
	var params: Array[String] = []

	func is_function() -> bool:
		return kind == "def" or kind == "lambda" or kind == "comp"

	## Má jméno jako vlastní místní proměnnou?
	func owns(name: String) -> bool:
		return bound.has(name) and not globals.has(name) and not nonlocals.has(name)


var parser: Parser                  ## přijímá chyby
var scopes := {}                    ## uzel -> Scope
var _scope: Scope


func _init(owner: Parser) -> void:
	parser = owner


## Vrátí Scope modulu.
func read(body: Array) -> Scope:
	var module := _open("module", null)
	_walk(body)
	_resolve(module)
	return module


func _open(kind: String, node: Ast) -> Scope:
	var out := Scope.new()
	out.kind = kind
	out.node = node
	out.parent = _scope
	if _scope != null:
		_scope.children.append(out)
	if node != null:
		scopes[node] = out
	_scope = out
	return out


func _close() -> void:
	_scope = _scope.parent


func _bind(name: String) -> void:
	_scope.bound[name] = true


func _use(name: String, node: Ast) -> void:
	if not _scope.uses.has(name):
		_scope.uses[name] = node


func _walk(part: Variant) -> void:
	if part is Ast:
		_visit(part)
	elif part is Array:
		for item: Variant in part:
			if item is Ast or item is Array:
				_walk(item)


func _visit(n: Ast) -> void:
	match n.t:
		"name":
			_use(n.a, n)
		"const", "pass", "break", "continue":
			pass
		"bin":
			var left := n
			while left.t == "bin":
				_walk(left.c)
				left = left.b
			_visit(left)
		"attr", "field", "index":
			_walk(n.a)
			_walk(n.b)
			_walk(n.c)
		"call":
			_call(n)
		"assign":
			_walk(n.b)
			for target: Ast in n.a:
				_target(target)
		"aug":
			_walk(n.c)
			if n.a.t == "name":
				_use(n.a.a, n.a)
			_target(n.a)
		"ann":
			if not _scope.is_function():
				_walk(n.b)
			_walk(n.c)
			if n.a.t == "name":
				_bind(n.a.a)
			else:
				_walk(n.a)
		"del":
			for target: Ast in n.a:
				_delete(target)
		"for":
			_walk(n.b)
			_target(n.a)
			_walk(n.c)
			_walk(n.d)
		"with":
			for item: Array in n.a:
				_walk(item[0])
				if item[1] != null:
					_target(item[1])
			_walk(n.b)
		"try":
			_walk(n.a)
			for arm: Array in n.b:
				_walk(arm[0])
				if arm[1] != "":
					_bind(arm[1])
					_scope.deleted[arm[1]] = true
				_walk(arm[2])
			_walk(n.c)
			_walk(n.d)
		"import":
			for pair: Array in n.a:
				_bind(pair[1] if pair[1] != "" else pair[0].get_slice(".", 0))
		"from":
			for pair: Array in n.b:
				if pair[0] != "*":
					_bind(pair[1] if pair[1] != "" else pair[0])
		"global", "nonlocal":
			_declare(n)
		"def":
			_function(n)
		"lambda":
			_parameters(n.a)
			var inner := _open("lambda", n)
			_own_parameters(inner, n.a)
			_walk(n.b)
			_close()
		"class":
			_walk(n.d[0])
			for argument: Array in n.b:
				_walk(argument[2])
			_bind(n.a)
			_open("class", n)
			_walk(n.c)
			_close()
		"comp":
			_comprehension(n)
		"walrus":
			_walk(n.b)
			var owner := _scope
			while owner.kind == "comp":
				if owner.bound.has(n.a):
					parser.error_at(n, "%s je proměnná toho for, := ji měnit nesmí." % n.a, "assignment expression cannot rebind comprehension iteration variable '%s'" % n.a, "Zvol jiné jméno.", "Choose another name.")
				owner.nonlocals[n.a] = n
				owner.walrus = true
				owner = owner.parent
			owner.walrus = true
			owner.bound[n.a] = true
			if _scope.kind == "comp" and owner.kind == "module":
				var inner := _scope
				while inner != owner:
					inner.nonlocals.erase(n.a)
					inner.globals[n.a] = true
					inner = inner.parent
		"yield", "yield_from":
			if _scope.kind == "comp" or _scope.kind == "class":
				parser.error_at(n, "yield sem nepatří.", "'yield' inside %s" % ("list comprehension" if _scope.kind == "comp" else "class body"), "Přesuň ho do funkce.", "Move it into a function.")
			_scope.generator = true
			_walk(n.a)
		"type":
			_bind(n.a)
			_walk(n.b)
		"p_name", "p_star":
			if n.a != null:
				_bind(n.a)
		"p_as", "p_map":
			_walk(n.a)
			if n.b != null:
				_bind(n.b)
		_:
			_walk(n.a)
			_walk(n.b)
			_walk(n.c)
			_walk(n.d)


## super() bez argumentů potřebuje třídu a první parametr metody, i když je v comprehension.
func _call(n: Ast) -> void:
	_walk(n.a)
	for argument: Array in n.b:
		_walk(argument[2])
	if n.a.t == "name" and n.a.a == "super" and n.b.is_empty():
		var owner := _scope
		while owner.kind == "comp":
			owner = owner.parent
		if owner.is_function() and not owner.params.is_empty():
			_use("__class__", n)
			_use(owner.params[0], n)


func _function(n: Ast) -> void:
	_walk(n.d[0])
	_parameters(n.b)
	for p: Dictionary in n.b:
		_walk(p.annotation)
	_walk(n.d[1])
	_bind(n.a)
	var inner := _open("def", n)
	_own_parameters(inner, n.b)
	_walk(n.c)
	_close()


func _parameters(params: Array) -> void:
	for p: Dictionary in params:
		_walk(p.default)


func _own_parameters(inner: Scope, params: Array) -> void:
	for p: Dictionary in params:
		inner.bound[p.name] = true
		inner.params.append(p.name)


func _comprehension(n: Ast) -> void:
	_walk(n.c[0][1])
	_open("comp", n)
	for i in n.c.size():
		var part: Array = n.c[i]
		if i > 0:
			_walk(part[1])
		_target(part[0])
		_walk(part[2])
	_walk(n.b)
	_close()


func _target(n: Ast) -> void:
	match n.t:
		"name":
			_bind(n.a)
		"tuple", "list":
			for part: Ast in n.a:
				_target(part)
		"star":
			_target(n.a)
		_:
			_visit(n)


func _delete(n: Ast) -> void:
	if n.t == "name":
		_bind(n.a)
		_scope.deleted[n.a] = true
	elif n.t == "tuple" or n.t == "list":
		for part: Ast in n.a:
			_delete(part)
	else:
		_visit(n)


func _declare(n: Ast) -> void:
	for name: String in n.a:
		if name in _scope.params:
			parser.error_at(n, "%s je parametr funkce." % name, "name '%s' is parameter and %s" % [name, n.t], "Smaž řádek %s, nebo přejmenuj parametr." % n.t, "Remove the %s line or rename the parameter." % n.t)
		elif _scope.bound.has(name) or _scope.uses.has(name):
			parser.error_at(n, "%s %s musí být před prvním použitím." % [n.t, name], "name '%s' is %s prior to %s declaration" % [name, "used" if _scope.uses.has(name) else "assigned to", n.t],
				"Přesuň %s na začátek funkce." % n.t, "Move %s to the start of the function." % n.t)
		if n.t == "global":
			_scope.globals[name] = true
		else:
			_scope.nonlocals[name] = n


func _resolve(scope: Scope) -> void:
	for name: String in scope.uses:
		if not scope.owns(name) and not scope.globals.has(name):
			_capture(scope, name)
	for name: String in scope.nonlocals:
		if not _capture(scope, name):
			var n: Ast = scope.nonlocals[name]
			parser.error_at(n, "Okolní funkce proměnnou %s nemá." % name, "no binding for nonlocal '%s' found" % name, "Přiřaď ji nejdřív ve vnější funkci, nebo použij global.", "Assign it in the outer function first, or use global.")
	for child in scope.children:
		_resolve(child)
	scope.children.clear()           # rodič a potomek by se jinak drželi v paměti navzájem


## Najde jméno v okolních funkcích a zařídí, aby se jeho buňka dostala až sem.
func _capture(scope: Scope, name: String) -> bool:
	var path: Array[Scope] = [scope]
	var outer := scope.parent
	while outer != null:
		if outer.is_function() and outer.owns(name) or outer.kind == "class" and name == "__class__":
			outer.cells[name] = true
			for step in path:
				step.free[name] = true
			return true
		if outer.is_function() and outer.globals.has(name):
			return false
		path.append(outer)
		outer = outer.parent
	return false

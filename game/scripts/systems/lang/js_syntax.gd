extends RefCounted
## Výrazy a rozklady JavaScriptu a společné zázemí překladu. Funkce a třídy přidává js_class_parser.gd, příkazy js_parser.gd.

const V := preload("res://scripts/systems/lang/js_values.gd")
const Lexer := preload("res://scripts/systems/lang/js_lexer.gd")
const Names := preload("res://scripts/systems/lang/js_scope.gd")
const Nodes := preload("res://scripts/systems/lang/js_nodes.gd")
const Defs := preload("res://scripts/systems/lang/js_definitions.gd")
const St := preload("res://scripts/systems/lang/js_statements.gd")
const Hints := preload("res://scripts/systems/lang/js_hints.gd")
const Builtins := preload("res://scripts/systems/lang/js_builtins.gd")

const MAX_DEPTH := 400              ## vnoření příkazů a výrazů při překladu
const MAX_HEIGHT := 600             ## vnoření výrazu při běhu
const FRESH := 40                   ## po kolika vnořeních pokračuje překlad na novém vlákně, viz on_fresh_stack
const LATER := 1 << 40              ## proměnná ještě nemá hodnotu
const ASSIGNMENTS := ["=", "+=", "-=", "*=", "/=", "%=", "**=", "<<=", ">>=", ">>>=", "&=", "|=", "^=", "&&=", "||=", "??="]
const PRIORITY := {"??": 1, "||": 2, "&&": 3, "|": 4, "^": 5, "&": 6, "==": 7, "!=": 7, "===": 7, "!==": 7, "<": 8, ">": 8,
	"<=": 8, ">=": 8, "in": 8, "instanceof": 8, "<<": 9, ">>": 9, ">>>": 9, "+": 10, "-": 10, "*": 11, "/": 11, "%": 11, "**": 12}


## Funkce, kterou parser právě čte.
class Context extends RefCounted:
	var node: Defs.FunctionNode
	var kind := "function"          ## program, function, arrow, method, constructor nebo fields
	var is_static := false
	var loops := 0
	var switches := 0
	var labels: Array = []          ## [jméno, patří cyklu] okolo právě čteného místa
	var names: Names.NameScope      ## parametry, u jednoduchých i celé tělo
	var home: Names.NameScope       ## tělo funkce, sem patří var
	var copies: Array = []          ## [jméno v těle, parametr] u var se jménem parametru


class ClassContext extends RefCounted:
	var id: int
	var derived := false
	var privates := {}              ## jméno -> druhy (method, get, set)
	var waiting: Array = []         ## [uzel Private, token]


var functions := {}                 ## funkce na nejvyšší úrovni programu podle jména
var statements := 0
var _rt
var _tokens: Array[Lexer.Token] = []
var _i := 0
var _token: Lexer.Token
var _broken := false
var _depth := 0
var _fresh_at := FRESH
var _no_in := false
var _names := Names.new()
var _contexts: Array[Context] = []
var _classes: Array[ClassContext] = []
var _class_count := 0
var _parens := {}                   ## výrazy, které hráč uzavřel do závorek
var _finished: Array = []           ## [FunctionNode, NameScope]
var _finished_classes: Array = []   ## [ClassNode, NameScope]
var _fillers := {}                  ## skrytá funkce s poli třídy -> Context
var _assigned: Array = []           ## [Name, token] v přiřazení
var _maybe_missing := {}            ## jména za typeof, která existovat nemusí
var _members: Array = []            ## [Member, token] nad jménem
var _calls: Array = []              ## [Name, počet hodnot, token]


# ---------------------------------------------------------------- doplní potomek

func _arrow(_is_async := false) -> Nodes.Expr:
	return null


func _function_expression(_first: Lexer.Token, _is_async := false) -> Nodes.Expr:
	return null


func _method(_name: String, _kind: String, _first: Lexer.Token, _mode: Array, _owner := "", _is_static := false) -> Defs.FunctionNode:
	return null


func _class(_first: Lexer.Token, _name: Lexer.Token) -> Defs.ClassNode:
	return null


func _super(_first: Lexer.Token) -> Nodes.Expr:
	return null


# ---------------------------------------------------------------- tokeny a hlášky

func _next() -> Lexer.Token:
	var token := _token
	if _i < _tokens.size() - 1:
		_i += 1
		_token = _tokens[_i]
	return token


func _peek() -> Lexer.Token:
	return _tokens[mini(_i + 1, _tokens.size() - 1)]


func _is(text: String) -> bool:
	return _token.text == text and (_token.type == Lexer.MARK or _token.type == Lexer.KEYWORD)


func _accept(text: String) -> bool:
	if not _is(text):
		return false
	_next()
	return true


func _expect(text: String, cs := "", en := "", hint_cs := "", hint_en := "") -> bool:
	if _accept(text):
		return true
	if cs.is_empty():
		cs = "Tady chybí %s, místo toho je tu %s." % [text, _shown(_token, "cs")]
		en = "%s is missing here, found %s instead." % [text, _shown(_token, "en")]
	if _token.type == Lexer.WORD and _token.text in ["and", "or", "not"]:
		hint_cs = Hints.FOREIGN[_token.text][0]
		hint_en = Hints.FOREIGN[_token.text][1]
	_fail(_token, "syntax", cs, en, hint_cs, hint_en)
	return false


func _shown(token: Lexer.Token, language: String) -> String:
	match token.type:
		Lexer.END:
			return "koncem programu" if language == "cs" else "the end of the program"
		Lexer.TEXT:
			return "\"%s\"" % token.text.left(20)
		Lexer.TEMPLATE:
			return "`%s`" % token.text.left(20)
		Lexer.REGEX:
			return "/%s/" % token.text.left(20)
	return token.text


## Chyba stavby: další čtení by jen hádalo, takže zbytek programu přeskočí.
func _fail(token: Lexer.Token, code: String, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	if not _broken:
		_broken = true
		_error(token, code, cs, en, hint_cs, hint_en)
	_i = _tokens.size() - 1
	_token = _tokens[_i]


func _error(token: Lexer.Token, code: String, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	_rt.report(token.line, token.col, maxi(token.to - token.from, 1), code, cs, en, hint_cs, hint_en)


func _warn(token: Lexer.Token, code: String, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	if not _broken:
		_rt.report(token.line, token.col, maxi(token.to - token.from, 1), code, cs, en, hint_cs, hint_en, "warning")


func _unsupported(token: Lexer.Token, what_cs: String, what_en: String, hint_cs := "", hint_en := "") -> void:
	_fail(token, "unsupported", "%s tady neumím." % what_cs, "%s: not supported here." % what_en, hint_cs, hint_en)


## Doplní výrazu místo v kódu a ohlídá, že není pro běh příliš hluboký.
func _put(node: Nodes.Expr, token: Lexer.Token) -> Nodes.Expr:
	node.line = token.line
	node.col = token.col
	if node.height > MAX_HEIGHT and not _broken:
		_too_deep(token)
	return node


func _too_deep(token: Lexer.Token) -> void:
	_fail(token, "nesting", "Tenhle kus kódu je příliš složitý.", "This piece of code is too complex.",
		"Rozděl ho do několika proměnných nebo funkcí.", "Split it into several variables or functions.")


func _dive() -> bool:
	_depth += 1
	if _depth > MAX_DEPTH and not _broken:
		_too_deep(_token)
	return not _broken


## Hluboko vnořený kód by překladu vyčerpal zásobník volání, proto po čase pokračuje s prázdným.
func _with_room(work: Callable) -> Variant:
	var before := _fresh_at
	_fresh_at = _depth + FRESH
	var out: Variant = _rt.on_fresh_stack(work)
	_fresh_at = before
	return out


func _nothing() -> Nodes.Expr:
	return Nodes.Literal.new(null)


func _count(by := 1) -> void:
	statements += by
	for context in _contexts:
		context.node.statements += by


# ---------------------------------------------------------------- jména

func _word(what_cs: String, what_en: String) -> Lexer.Token:
	if _token.type == Lexer.WORD:
		return _next()
	if _token.type == Lexer.KEYWORD:
		_fail(_token, "name", "Slovo %s je v JavaScriptu vyhrazené, jako jméno použít nejde." % _token.text, "%s is a reserved word and cannot be used as a name." % _token.text,
			"Zvol jiné jméno.", "Choose another name.")
	else:
		_fail(_token, "name", "Tady chybí %s, je tu %s." % [what_cs, _shown(_token, "cs")], "Expected %s here, found %s." % [what_en, _shown(_token, "en")])
	return null


## Použití jména na místě tokenu; name nahradí jeho text u this a skrytých jmen.
func _use(token: Lexer.Token, name := "") -> Nodes.Name:
	var node := Nodes.Name.new(token.text if name.is_empty() else name)
	_names.refer(node, token.from)
	_put(node, token)
	return node


func _check_own_name(token: Lexer.Token) -> void:
	if token.text in ["arguments", "eval"]:
		_error(token, "name", "Jméno %s má v JavaScriptu pevný význam, jako vlastní ho použít nejde." % token.text, "%s has a fixed meaning in JavaScript and cannot be your own name." % token.text,
			"Zvol jiné jméno.", "Choose another name.")


## Nová proměnná v tomto bloku.
func _declare(token: Lexer.Token, kind: String, ready_at := LATER) -> Nodes.Name:
	_check_own_name(token)
	var context: Context = _contexts.back()
	if kind == "var":
		_declare_var(token)
	elif _names.current == context.home and _hides_parameter(context, token.text):
		_duplicate(token, context.names.bindings[token.text].line)
	elif _names.declare(token.text, kind, token.line, ready_at) == null:
		_duplicate(token)
	var node := Nodes.Name.new(token.text)
	_names.refer(node, LATER)
	_put(node, token)
	return node


## var patří celé funkci, ne bloku, a smí se opakovat.
func _declare_var(token: Lexer.Token) -> void:
	var context: Context = _contexts.back()
	var home := context.home
	var at := _names.current
	while true:
		var old: Names.Binding = at.bindings.get(token.text)
		if old != null and old.kind in ["let", "const", "class"]:
			_duplicate(token, old.line)
			return
		if at == home:
			break
		at = at.parent
	if home.bindings.has(token.text) and not home.bindings[token.text].kind in ["inner", "hidden"]:
		return
	_names.declare_in(home, token.text, "var", token.line)
	if _hides_parameter(context, token.text):
		var before := _names.current
		_names.current = home
		context.copies.append([_put(Nodes.Name.new(token.text), token), _put(Nodes.Name.new(token.text), token)])
		_names.refer(context.copies[-1][0], LATER)
		_names.current = context.names
		_names.refer(context.copies[-1][1], LATER)
		_names.current = before


func _hides_parameter(context: Context, name: String) -> bool:
	return context.home != context.names and context.names.bindings.has(name) and context.names.bindings[name].kind == "param"


func _duplicate(token: Lexer.Token, old := 0) -> void:
	if old == 0:
		old = _names.current.bindings[token.text].line
	_error(token, "duplicate", "Jméno %s už v tomto bloku existuje (řádek %d)." % [token.text, old], "The name %s already exists in this block (line %d)." % [token.text, old],
		"Novou hodnotu přiřaď bez let, nebo zvol jiné jméno.", "Assign a new value without let, or choose another name.")


## Od tohoto místa mají proměnné z deklarace hodnotu.
func _ready_names(names: Array) -> void:
	for name in names:
		var binding: Names.Binding = _names.current.bindings.get(name)
		if binding != null and binding.ready_at == LATER:
			binding.ready_at = _token.from


## const f = () => … dostane jméno f.
func _name_value(value: Nodes.Expr, target: RefCounted) -> void:
	if target is Nodes.Name:
		_give_name(value, target.name)


func _give_name(value: Nodes.Expr, name: String) -> void:
	if value is Defs.FunctionNode and value.name.is_empty():
		value.name = name
		value.label = name
	elif value is Defs.ClassNode and value.name.is_empty():
		value.name = name


# ---------------------------------------------------------------- rozklad

## Cíl deklarace nebo přiřazení. kind je druh nové proměnné, prázdný znamená přiřazení do existujících.
func _pattern(kind: String) -> RefCounted:
	if _depth >= _fresh_at:
		return _with_room(_pattern.bind(kind))
	var out: RefCounted = null
	if _dive():
		if _is("["):
			out = _array_pattern(kind)
		elif _is("{"):
			out = _object_pattern(kind)
		elif kind.is_empty():
			var token := _token
			out = _postfix()
			_note_assignment(out, token)
		else:
			var token := _word("jméno proměnné", "a variable name")
			if token != null:
				out = _declare(token, kind, _ready_for(kind))
	_depth -= 1
	return out if out != null else _nothing()


func _ready_for(kind: String) -> int:
	return 0 if kind in ["param", "catch", "var"] else LATER


func _array_pattern(kind: String) -> RefCounted:
	_next()
	var items := []
	var rest: RefCounted = null
	while not _is("]") and not _broken:
		if _accept(","):
			items.append(null)
			continue
		if _accept("..."):
			rest = _pattern(kind)
			break
		items.append(_with_default(kind))
		if not _accept(","):
			break
	_expect("]", "", "", "Zbytek (…) musí být poslední.", "The rest (…) must come last.")
	return Defs.ArrayPattern.new(items, rest)


func _object_pattern(kind: String) -> RefCounted:
	_next()
	var entries := []
	var rest: RefCounted = null
	while not _is("}") and not _broken:
		if _accept("..."):
			rest = _pattern(kind)
			break
		var token := _token
		var key := _property_key()
		if _accept(":"):
			entries.append([key[0], key[1], _with_default(kind)])
		elif token.type != Lexer.WORD:
			_fail(token, "syntax", "Tady má být jméno vlastnosti, ne %s." % _shown(token, "cs"), "Expected a property name here, not %s." % _shown(token, "en"))
		else:
			var target: Nodes.Name = _use(token) if kind.is_empty() else _declare(token, kind, _ready_for(kind))
			if kind.is_empty():
				_note_assignment(target, token)
			entries.append([token.text, null, _default_of(target)])
		if not _accept(","):
			break
	_expect("}")
	return Defs.ObjectPattern.new(entries, rest)


func _with_default(kind: String) -> RefCounted:
	return _default_of(_pattern(kind))


func _default_of(target: RefCounted) -> RefCounted:
	if not _accept("="):
		return target
	var value := _assignment()
	_name_value(value, target)
	return Defs.WithDefault.new(target, value)


func _note_assignment(target: RefCounted, token: Lexer.Token) -> void:
	if target is Nodes.Name:
		_assigned.append([target, token])
	elif not (target is Nodes.Access or target is Defs.ArrayPattern or target is Defs.ObjectPattern) and not _broken:
		_error(token, "assign_target", "Do tohohle výrazu nejde nic uložit.", "You cannot assign to this expression.",
			"Vlevo od = patří proměnná, prvek pole nebo vlastnost. Porovnání se píše ===.", "Put a variable, an array item or a property left of =. Compare with ===.")


# ---------------------------------------------------------------- výrazy

func _expression() -> Nodes.Expr:
	var token := _token
	var first := _assignment()
	if not _is(","):
		return first
	var items := [first]
	while _accept(","):
		items.append(_assignment())
	return _put(Nodes.Sequence.new(items), token)


func _assignment() -> Nodes.Expr:
	if _depth >= _fresh_at:
		return _with_room(_assignment)
	var out: Nodes.Expr = _any_assignment() if _dive() else _nothing()
	_depth -= 1
	return out


func _any_assignment() -> Nodes.Expr:
	var token := _token
	if token.type == Lexer.WORD:
		if _peek().type == Lexer.MARK and _peek().text == "=>":
			return _arrow()
		if token.text == "async" and not _peek().newline and (_peek().type == Lexer.WORD or (_peek().text == "(" and _peek().type == Lexer.MARK and _arrow_after(_i + 1))):
			_next()
			return _arrow(true)
	elif token.type == Lexer.KEYWORD and token.text == "yield":
		return _yield()
	elif token.type == Lexer.MARK and token.match >= 0:
		if token.text == "(" and _arrow_after(_i):
			return _arrow()
		if token.text != "(" and _tokens[token.match + 1].type == Lexer.MARK and _tokens[token.match + 1].text == "=":
			var pattern := _pattern("")
			_expect("=")
			return _put(Nodes.AssignPattern.new(pattern, _assignment()), token)
	var left := _conditional()
	if _token.type != Lexer.MARK or not _token.text in ASSIGNMENTS or _broken:
		return left
	var op := _next()
	var assignable := left is Nodes.Name or left is Nodes.Access
	_note_assignment(left if assignable else _nothing(), token)
	var value := _assignment()
	if op.text == "=":
		_name_value(value, left)
	return _put(Nodes.Assign.new(left, op.text.left(-1), value), op) if assignable and not _broken else left


func _yield() -> Nodes.Expr:
	var token := _next()
	var node: Defs.FunctionNode = _contexts.back().node
	if not node.is_generator:
		_fail(token, "syntax", "yield patří jen do generátoru.", "yield belongs inside a generator.", "Generátor má za function hvězdičku: function* jmeno() { … }.",
			"A generator has a star after function: function* name() { … }.")
		return _nothing()
	node.pauses = true
	var all := not _token.newline and _accept("*")
	var value: Nodes.Expr = null
	if all or not (_token.newline or _token.type == Lexer.END or (_token.type == Lexer.MARK and _token.text in [")", "]", "}", ",", ";", ":"]) or _is("in")):
		value = _assignment()
	return _put(Nodes.Yield.new(value, all, node.is_async), token)


func _await() -> Nodes.Expr:
	var token := _next()
	if _can_await(token):
		var value: Nodes.Expr = _unary() if _dive() else _nothing()
		_depth -= 1
		return _put(Nodes.Await.new(value), token)
	return _nothing()


## await smí být jen přímo v async funkci.
func _can_await(token: Lexer.Token) -> bool:
	var context: Context = _contexts.back()
	context.node.pauses = true
	if context.node.is_async:
		return true
	if context.kind == "program":
		_fail(token, "syntax", "await patří jen do async funkce.", "await belongs inside an async function.", "Obal kód do async function main() { … } a na konci zavolej main();",
			"Wrap the code in async function main() { … } and call main(); at the end.")
	else:
		_fail(token, "syntax", "await patří jen do async funkce.", "await belongs inside an async function.", "Napiš před tuhle funkci slovo async.", "Write the word async before this function.")
	return false


func _arrow_after(index: int) -> bool:
	var end := _tokens[index].match
	return end >= 0 and _tokens[end + 1].type == Lexer.MARK and _tokens[end + 1].text == "=>"


func _check_condition(value: Nodes.Expr, token: Lexer.Token) -> void:
	if value is Nodes.Assign and value.op.is_empty() and not _parens.has(value) and not _broken:
		_error(token, "assign_in_condition", "V podmínce je jedno =, které přiřazuje.", "The condition has a single =, which assigns.",
			"Porovnání se píše ===.", "Compare with ===.")


func _conditional() -> Nodes.Expr:
	var token := _token
	var condition := _binary(1)
	if not _accept("?"):
		return condition
	var in_for := _no_in
	_no_in = false
	var yes := _assignment()
	_no_in = in_for
	_expect(":", "Výraz podmínka ? a : b potřebuje i část za dvojtečkou.", "condition ? a : b needs the part after the colon.")
	return _put(Nodes.Conditional.new(condition, yes, _assignment()), token)


func _binary(minimum: int) -> Nodes.Expr:
	var first := _token
	var left := _unary()
	while not _broken:
		var token := _token
		var priority: int = PRIORITY.get(token.text, 0) if token.type == Lexer.MARK or token.type == Lexer.KEYWORD else 0
		if priority < minimum or priority == 0 or (token.text == "in" and _no_in):
			break
		_next()
		_check_operator(token, left, first)
		var right := _binary(priority if token.text == "**" else priority + 1) if _dive() else _nothing()
		_depth -= 1
		if token.text in ["&&", "||", "??"]:
			for side in [left, right]:
				if side is Nodes.Logical and not _parens.has(side) and (side.op == "??") != (token.text == "??"):
					_fail(token, "syntax", "?? nejde bez závorek míchat s && a ||.", "?? cannot be mixed with && and || without parentheses.",
						"Doplň závorky: (a ?? b) || c.", "Add parentheses: (a ?? b) || c.")
			left = _put(Nodes.Logical.new(token.text, left, right), token)
		else:
			left = _put(Nodes.Binary.new(token.text, left, right), token)
	return left


func _check_operator(token: Lexer.Token, left: Nodes.Expr, first: Lexer.Token) -> void:
	if token.text == "**" and (left is Nodes.Unary or left is Nodes.Delete) and not _parens.has(left):
		_fail(first, "syntax", "Před ** nejde napsat znaménko bez závorek.", "A sign before ** needs parentheses.", "Napiš (-2) ** 2, nebo -(2 ** 2).", "Write (-2) ** 2 or -(2 ** 2).")
	elif token.text == "==" or token.text == "!=":
		_warn(token, "loose_equal", "%s před porovnáním převádí typy, takže třeba 0 == \"\" platí." % token.text, "%s converts types first, so 0 == \"\" is true." % token.text,
			"Piš %s=." % token.text, "Write %s=." % token.text)
	elif PRIORITY[token.text] == 8 and token.type == Lexer.MARK and left is Nodes.Binary and not _parens.has(left) \
			and left.op in [V.Op.LESS, V.Op.GREATER, V.Op.LESS_EQUAL, V.Op.GREATER_EQUAL]:
		_warn(token, "chained", "a < b < c porovná výsledek true nebo false, ne prostřední číslo.", "a < b < c compares true or false, not the middle number.",
			"Napiš a < b && b < c.", "Write a < b && b < c.")


func _unary() -> Nodes.Expr:
	var token := _token
	if token.type == Lexer.KEYWORD and token.text == "await":
		return _await()
	if token.type == Lexer.MARK and token.text in ["!", "-", "+", "~", "++", "--"] or token.type == Lexer.KEYWORD and token.text in ["typeof", "void", "delete"]:
		_next()
		var value: Nodes.Expr = _unary() if _dive() else _nothing()
		_depth -= 1
		return _prefix(token, value) if not _broken else value
	var value := _postfix()
	if (_is("++") or _is("--")) and not _token.newline:
		return _update(value, _next(), false)
	return value


func _prefix(token: Lexer.Token, value: Nodes.Expr) -> Nodes.Expr:
	match token.text:
		"++", "--":
			return _update(value, token, true)
		"delete":
			var target: Nodes.Expr = value.value if value is Nodes.Chain else value
			if target is Nodes.Access and not target is Nodes.Private:
				return _put(Nodes.Delete.new(target), token)
			_error(token, "syntax", "delete umí smazat jen vlastnost objektu.", "delete can only remove a property of an object.", "Napiš delete objekt.vlastnost.", "Write delete object.property.")
			return value
		"typeof":
			if value is Nodes.Name:
				_maybe_missing[value] = true
		"-":
			if value is Nodes.Literal and (value.value is float or value.value is PackedInt32Array) and not _is("**"):
				value.value = -value.value if value.value is float else Lexer.Big.negate(value.value)
				return value
	return _put(Nodes.Unary.new(token.text, value), token)


func _update(target: Nodes.Expr, token: Lexer.Token, prefix: bool) -> Nodes.Expr:
	if not (target is Nodes.Name or target is Nodes.Access):
		if not _broken:
			_error(token, "assign_target", "%s umí změnit jen proměnnou, prvek pole nebo vlastnost." % token.text, "%s can only change a variable, an array item or a property." % token.text)
		return target
	_note_assignment(target, token)
	return _put(Nodes.Update.new(target, 1.0 if token.text == "++" else -1.0, prefix), token)


func _postfix() -> Nodes.Expr:
	var start := _token
	var in_for := _no_in
	var value: Nodes.Expr = _new() if _is("new") else _primary()
	var chained := false
	while not _broken:
		var token := _token
		if token.type == Lexer.TEMPLATE and token.opens and not token.newline:
			var from := _i
			var template := _template(_next())
			if not _broken:
				value = _put(Nodes.Tagged.new(value, template, _raw_parts(from)), token)
			continue
		if token.type != Lexer.MARK or not token.text in [".", "?.", "[", "("]:
			break
		if token.newline and token.text in ["[", "("]:
			_warn(token, "joined_line", "Řádek začíná závorkou, takže ho JavaScript připojil k předchozímu.", "This line starts with a bracket, so JavaScript joined it to the line before.",
				"Předchozí řádek ukonči středníkem.", "End the line before with a semicolon.")
		var optional := token.text == "?."
		chained = chained or optional
		_no_in = false
		if optional or token.text == ".":
			_next()
		if _is("(") and token.text != ".":
			value = _call(value, token)
		elif _is("[") and token.text != ".":
			_next()
			value = _put(Nodes.Index.new(value, _expression()), token)
			_expect("]")
		else:
			value = _member(value)
		if optional and (value is Nodes.Access or value is Nodes.Call):
			value.optional = true
		_no_in = in_for
	return _put(Nodes.Chain.new(value), start) if chained and not _broken else value


## Kusy šablony začínající tokenem from tak, jak jsou napsané v kódu.
func _raw_parts(from: int) -> Array:
	var out := [_tokens[from].raw]
	while not _tokens[from].last:
		from = _tokens[from].match
		out.append(_tokens[from].raw)
	return out


## Soukromé pole najde svou třídu, až se přečte celá.
func _wait_for_class(node: Nodes.Expr, token: Lexer.Token) -> void:
	if _classes.is_empty():
		_fail(token, "private", "Soukromé pole %s jde použít jen uvnitř třídy." % token.text, "The private field %s can only be used inside a class." % token.text)
	else:
		_classes.back().waiting.append([node, token])


func _member(value: Nodes.Expr) -> Nodes.Expr:
	var token := _next()
	if token.type == Lexer.PRIVATE:
		var private := Nodes.Private.new(value, token.text)
		_wait_for_class(private, token)
		return _put(private, token)
	if token.type != Lexer.WORD and token.type != Lexer.KEYWORD:
		_fail(token, "syntax", "Za tečkou chybí jméno vlastnosti.", "A property name is missing after the dot.")
		return value
	if token.text in Hints.LENGTH_TYPOS:
		_warn(token, "typo", "Vlastnost %s nejspíš neexistuje, takže vyjde undefined." % token.text, "The property %s probably does not exist and gives undefined." % token.text,
			"Délka se píše length.", "The length is spelled length.")
	var node := Nodes.Member.new(value, token.text)
	if value is Nodes.Name:
		_members.append([node, token])
	return _put(node, token)


func _call(function: Nodes.Expr, token: Lexer.Token) -> Nodes.Expr:
	var args := _arguments()
	if function is Nodes.Name and not args.any(func(arg): return arg is Nodes.Spread):
		_calls.append([function, args.size(), token])
	return _put(Nodes.Call.new(function, args), token)


func _arguments() -> Array:
	_expect("(")
	var args := []
	while not _is(")") and not _broken:
		var token := _token
		args.append(_put(Nodes.Spread.new(_assignment()), token) if _accept("...") else _assignment())
		if not _accept(","):
			break
	_expect(")", "Mezi hodnotami chybí čárka nebo na konci závorka ), je tu %s." % _shown(_token, "cs"),
		"A comma between the values or a closing ) is missing, found %s." % _shown(_token, "en"))
	return args


func _new() -> Nodes.Expr:
	var token := _next()
	if _accept("."):
		return _new_target(token)
	var callee := _nothing()
	if _dive():
		callee = _new() if _is("new") else _primary()
	_depth -= 1
	while not _broken and (_is(".") or _is("[")):
		var mark := _next()
		if mark.text == ".":
			callee = _member(callee)
		else:
			callee = _put(Nodes.Index.new(callee, _expression()), mark)
			_expect("]")
	if _is("?."):
		_fail(_token, "syntax", "Za new nejde použít ?.", "?. cannot be used after new.", "Napiš new objekt.Trida(…).", "Write new object.Name(…).")
	var args := _arguments() if _is("(") else []
	return _put(Nodes.New.new(callee, args), token)


## Funkce, které patří this, arguments a new.target; šipkové si je berou odjinud.
func _own_context() -> Context:
	var at := _contexts.size() - 1
	while at > 0 and _contexts[at].kind == "arrow":
		at -= 1
	return _contexts[at]


func _new_target(token: Lexer.Token) -> Nodes.Expr:
	var owner := _own_context()
	if not (_token.type == Lexer.WORD and _token.text == "target") or owner.kind == "program":
		_fail(token, "syntax", "new.target patří jen do funkce nebo konstruktoru.", "new.target belongs inside a function or a constructor.")
		return _nothing()
	_next()
	if not owner.names.bindings.has("%target"):
		_names.declare_in(owner.names, "%target", "hidden", 0)
	return _use(token, "%target")


func _primary() -> Nodes.Expr:
	var token := _next()
	match token.type:
		Lexer.NUMBER:
			return _put(Nodes.Literal.new(token.number), token)
		Lexer.TEXT:
			return _put(Nodes.Literal.new(token.text), token)
		Lexer.TEMPLATE:
			if token.opens:
				return _template(token)
			_fail(token, "syntax", "V ${ } chybí hodnota.", "The ${ } is missing a value.")
			return _nothing()
		Lexer.WORD:
			if token.text == "async" and _is("function") and not _token.newline:
				return _function_expression(_next(), true)
			if token.text == "arguments" and _own_context().kind != "program" and not _own_context().names.bindings.has("arguments"):
				_names.declare_in(_own_context().names, "arguments", "hidden", 0)
			return _use(token)
		Lexer.REGEX:
			return _put(Nodes.RegexLiteral.new(token.text, token.raw), token)
		Lexer.PRIVATE:
			if _is("in"):
				_next()
				var node := Nodes.PrivateIn.new(token.text, _binary(9))
				_wait_for_class(node, token)
				return _put(node, token)
			_unsupported(token, "Zápis %s bez objektu" % token.text, "%s without an object" % token.text, "Napiš this.%s." % token.text, "Write this.%s." % token.text)
			return _nothing()
		Lexer.KEYWORD:
			match token.text:
				"true", "false":
					return _put(Nodes.Literal.new(token.text == "true"), token)
				"null":
					return _put(Nodes.Literal.new(V.NULL), token)
				"this":
					return _use(token)
				"super":
					return _super(token)
				"function":
					return _function_expression(token)
				"class":
					return _class(token, null)
		Lexer.MARK:
			match token.text:
				"(":
					return _in_parentheses()
				"[":
					return _array(token)
				"{":
					return _object(token)
	_missing_value(token)
	return _nothing()


func _in_parentheses() -> Nodes.Expr:
	var in_for := _no_in
	_no_in = false
	var value := _expression()
	_no_in = in_for
	_expect(")")
	_parens[value] = true
	return value


func _missing_value(token: Lexer.Token) -> void:
	if _broken:
		return
	var before := _tokens[maxi(_tokens.find(token) - 1, 0)]
	if token.type == Lexer.KEYWORD:
		_fail(token, "syntax", "Slovo %s tady nemůže být." % token.text, "The word %s cannot be here." % token.text,
			"Čekám hodnotu, proměnnou nebo volání funkce.", "A value, a variable or a function call is expected.")
	elif before.type == Lexer.MARK and before != token and not before.text in [";", "}"]:
		_fail(token if token.type != Lexer.END else before, "syntax", "Za %s chybí hodnota." % before.text, "A value is missing after %s." % before.text,
			"Doplň číslo, text, proměnnou nebo volání funkce.", "Add a number, a text, a variable or a function call.")
	else:
		_fail(token, "syntax", "Tady má být hodnota, ne %s." % _shown(token, "cs"), "Expected a value here, not %s." % _shown(token, "en"), "Není tu znak navíc?", "Is there an extra character?")


func _template(first: Lexer.Token) -> Nodes.Expr:
	var texts := [first.text]
	var values := []
	var part := first
	var in_for := _no_in
	_no_in = false
	while not part.last and not _broken:
		values.append(_expression())
		if _broken:
			break
		if _token.type != Lexer.TEMPLATE or _token.opens:
			_expect("}", "V ${…} smí být jen jeden výraz.", "${…} can hold only one expression.")
			break
		part = _next()
		texts.append(part.text)
	_no_in = in_for
	return _put(Nodes.Template.new(texts, values), first)


func _array(token: Lexer.Token) -> Nodes.Expr:
	var in_for := _no_in
	_no_in = false
	var items := []
	while not _is("]") and not _broken:
		var item := _token
		if _accept(","):
			items.append(null)
			continue
		items.append(_put(Nodes.Spread.new(_assignment()), item) if _accept("...") else _assignment())
		if not _accept(","):
			break
	_no_in = in_for
	_expect("]", "V poli chybí mezi prvky čárka nebo na konci závorka ], je tu %s." % _shown(_token, "cs"),
		"A comma between the items or a closing ] is missing, found %s." % _shown(_token, "en"))
	return _put(Nodes.ArrayLiteral.new(items), token)


## [klíč, výraz nebo null]
func _property_key() -> Array:
	var token := _next()
	match token.type:
		Lexer.WORD, Lexer.KEYWORD, Lexer.TEXT:
			return [token.text, null]
		Lexer.NUMBER:
			return [V.Num.to_text(token.number) if token.number is float else Lexer.Big.to_text(token.number), null]
	if token.type == Lexer.MARK and token.text == "[":
		var key := _assignment()
		_expect("]")
		return ["", key]
	_fail(token, "syntax", "Tady má být jméno vlastnosti, ne %s." % _shown(token, "cs"), "Expected a property name here, not %s." % _shown(token, "en"),
		"Vlastnosti se píšou jméno: hodnota a oddělují čárkou.", "Write properties as name: value, separated by commas.")
	return ["", null]


func _object(token: Lexer.Token) -> Nodes.Expr:
	var in_for := _no_in
	_no_in = false
	var entries := []
	var protos := 0
	while not _is("}") and not _broken:
		var start := _token
		entries.append(_object_entry())
		protos += int(entries[-1].kind == "proto")
		if protos == 2 and entries[-1].kind == "proto" and not _broken:
			_error(start, "duplicate", "__proto__ smí být v objektu jen jednou.", "__proto__ can be in an object only once.")
		if not _accept(","):
			break
	_no_in = in_for
	_expect("}", "V objektu chybí mezi vlastnostmi čárka nebo na konci závorka }, je tu %s." % _shown(_token, "cs"),
		"A comma between the properties or a closing } is missing, found %s." % _shown(_token, "en"))
	return _put(Nodes.ObjectLiteral.new(entries), token)


func _object_entry() -> Nodes.Property:
	var entry := Nodes.Property.new()
	var token := _token
	if _accept("..."):
		entry.kind = "spread"
		entry.value = _assignment()
	else:
		var mode := _method_mode()
		if not mode[0] and not mode[1] and token.type == Lexer.WORD and token.text in ["get", "set"] and not (_peek().type == Lexer.MARK and _peek().text in [",", ":", "(", "}", "="]):
			entry.kind = _next().text
		var key := _property_key()
		entry.key = key[0]
		entry.computed = key[1]
		if _is("("):
			entry.value = _method(entry.key, "object", token, mode)
			if entry.kind != "value":
				_check_accessor(entry.kind, entry.value, token)
		elif entry.kind != "value":
			_expect("(")
		elif _accept(":"):
			if entry.key == "__proto__" and entry.computed == null:
				entry.kind = "proto"
			entry.value = _assignment()
			_give_name(entry.value, entry.key)
		elif token.type == Lexer.WORD:
			if _is("="):
				_fail(_token, "syntax", "Vlastnost objektu se píše s dvojtečkou, ne s =.", "Object properties use a colon, not =.",
					"Napiš %s: hodnota." % token.text, "Write %s: value." % token.text)
			entry.value = _use(token)
		else:
			_expect(":", "Za jménem vlastnosti chybí dvojtečka a hodnota.", "A colon and a value are missing after the property name.")
	if entry.value == null:
		entry.value = _nothing()
	entry.height = entry.value.height + 1
	return entry


## [je async, je generátor] podle slov před jménem metody, která rovnou přečte.
func _method_mode() -> Array:
	var is_async := _token.type == Lexer.WORD and _token.text == "async" and not _peek().newline and not (_peek().type == Lexer.MARK and _peek().text in [",", ":", "(", "}", "=", ";"])
	if is_async:
		_next()
	return [is_async, _accept("*")]


func _check_accessor(kind: String, node: Defs.FunctionNode, token: Lexer.Token) -> void:
	if node.params.size() != (0 if kind == "get" else 1) and not _broken:
		_error(token, "syntax", "get nemá žádný parametr." if kind == "get" else "set má právě jeden parametr.", "get takes no parameters." if kind == "get" else "set takes exactly one parameter.")

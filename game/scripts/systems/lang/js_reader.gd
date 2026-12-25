extends RefCounted
## Společné zázemí překladu JavaScriptu: tokeny, hlášky a jména proměnných. Výrazy přidává js_syntax.gd.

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


## Nejbližší jméno pro radu. Hledání něco stojí, takže když se další hlášky už nevypíšou, nehledá.
func _closest(name: String, candidates: Array) -> String:
	return Hints.closest(name, candidates) if _rt.has_room_for_reports() else ""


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

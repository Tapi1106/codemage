extends RefCounted
## Čtení slov skriptu a hlášení chyb zápisu. Nad ním stojí výrazy, dotazy a příkazy (sql_parser.gd).

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Lexer = preload("res://scripts/systems/lang/sql_lexer.gd")
const Token = Lexer.Token
const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Errors = preload("res://scripts/systems/lang/sql_errors.gd")

const RESERVED := ["ADD", "ALL", "ALTER", "AND", "AS", "AUTOINCREMENT", "BETWEEN", "CASE", "CHECK", "COLLATE", "COMMIT", "CONSTRAINT", "CREATE",
	"DEFAULT", "DEFERRABLE", "DELETE", "DISTINCT", "DROP", "ELSE", "ESCAPE", "EXCEPT", "EXISTS", "FOREIGN", "FROM", "GROUP", "HAVING", "IN",
	"INDEX", "INSERT", "INTERSECT", "INTO", "IS", "ISNULL", "JOIN", "LIMIT", "NOT", "NOTHING", "NOTNULL", "NULL", "ON", "OR", "ORDER",
	"PRIMARY", "REFERENCES", "RETURNING", "SELECT", "SET", "TABLE", "THEN", "TO", "TRANSACTION", "UNION", "UNIQUE", "UPDATE", "USING",
	"VALUES", "WHEN", "WHERE"]
## Slova, která za tabulkou nebo sloupcem nejsou přezdívka.
const NOT_ALIAS := ["LEFT", "RIGHT", "FULL", "INNER", "CROSS", "NATURAL", "OUTER", "WINDOW", "OFFSET", "INDEXED"]
const CLAUSES := ["SELECT", "FROM", "WHERE", "GROUP", "HAVING", "ORDER", "LIMIT", "JOIN", "VALUES", "SET", "UNION", "BETWEEN", "LIKE", "OFFSET"]
const CLAUSE_ORDER := ["Pořadí je SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT.",
	"The order is SELECT, FROM, WHERE, GROUP BY, HAVING, ORDER BY, LIMIT."]
## Příkazy, které mažou. Podle podobnosti jmen je rada nikdy nenabídne.
const DESTRUCTIVE := ["DROP", "DELETE"]
const COLLATIONS := ["BINARY", "NOCASE", "RTRIM"]

var rt: Runtime
var token: Token
var previous: Token
var failed := false                ## v tomto příkazu už je chyba
var errors := 0                    ## chyby v celém skriptu
var _code := ""
var _tokens: Array[Token] = []
var _at := 0
var _opened: Array = []            ## otevřené závorky


func setup(runtime: Runtime, code: String, tokens: Array[Token]) -> void:
	rt = runtime
	_code = code
	_tokens = tokens
	token = tokens[0]
	previous = token


# ---------------------------------------------------------------- hlášení

func error(where: Token, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	error_at(where.place(), cs, en, hint_cs, hint_en)


func error_at(place: Dictionary, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	if not failed:
		failed = true
		errors += 1
		_make_room()
		rt.report(place.line, place.col, place.len, "syntax", cs, en, hint_cs, hint_en)


## Hlášení je nejvýš MAX_DIAGNOSTICS. Chyba se tam vejde vždy, protože vytlačí poslední varování.
func _make_room() -> void:
	if rt._diagnostics.size() < Runtime.MAX_DIAGNOSTICS:
		return
	for i in range(rt._diagnostics.size() - 1, -1, -1):
		if rt._diagnostics[i].severity == "warning":
			rt._diagnostics.remove_at(i)
			return


func warning(place: Dictionary, code: String, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	if not failed:
		rt.report(place.line, place.col, place.len, code, cs, en, hint_cs, hint_en, "warning")


func unsupported(cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	error(token, "%s tu nefunguje." % cs, "%s is not supported here." % en, hint_cs, hint_en)


func _shown() -> Array:
	if token.kind == Lexer.END:
		return ["skript skončil", "the script ended"]
	return ["je tu „%s“" % token.text.left(24), "found \"%s\"" % token.text.left(24)]


## Na místě slova mělo být něco jiného. words jsou slova, jejichž překlep se dá poznat.
func expected(cs: String, en: String, words: Array = []) -> void:
	if failed or _unclosed() or _misspelled(words if not words.is_empty() else [cs]):
		return
	var shown := _shown()
	error(token, "Čekám %s, ale %s." % [cs, shown[0]], "Expected %s but %s." % [en, shown[1]])


func _misspelled(words: Array) -> bool:
	if token.kind != Lexer.WORD or token.upper in RESERVED:
		return false
	var best := Errors.nearest(token.text, words.filter(func(w): return w == w.to_upper() and not " " in w))
	if best.is_empty() or best == token.upper or best in DESTRUCTIVE:
		return false
	_typo(token, best)
	return true


func _typo(where: Token, best: String) -> void:
	error(where, "„%s“ je překlep." % where.text, "\"%s\" is a typo." % where.text, "Piš %s." % best, "Write %s." % best)


## Závorka, která se do konce příkazu neuzavřela.
func _unclosed() -> bool:
	if _opened.is_empty() or not (token.kind == Lexer.END or is_operator(";")):
		return false
	error(_opened.back(), "Závorka ( nemá konec.", "The parenthesis ( is never closed.", "Doplň ).", "Add ).")
	return true


## Za hotovým příkazem ještě něco zbylo.
func unexpected() -> void:
	if failed or _unclosed():
		return
	if is_operator(")"):
		error(token, "Zavírací závorka ) je navíc.", "There is an extra closing parenthesis ).")
		return
	for word: Token in [previous, token]:
		if word.kind == Lexer.WORD and not word.upper in RESERVED and not word.upper in CLAUSES:
			var best := Errors.nearest(word.text, CLAUSES)
			if not best.is_empty():
				_typo(word, best)
				return
	var shown := _shown()
	if is_word("DISTINCT"):
		_misplaced_distinct()
	elif token.kind == Lexer.WORD and token.upper in RESERVED:
		error(token, "Tady nemá být %s." % token.upper, "%s does not belong here." % token.upper, CLAUSE_ORDER[0], CLAUSE_ORDER[1])
	elif token.kind == Lexer.OPERATOR or token.kind == Lexer.END:
		error(token, "Příkaz měl skončit, ale %s." % shown[0], "The statement should have ended but %s." % shown[1])
	else:
		error(token, "Před „%s“ něco chybí." % token.text.left(24), "Something is missing before \"%s\"." % token.text.left(24),
			"Chybí čárka, AND, nebo středník?", "Is a comma, AND or a semicolon missing?")


func _misplaced_distinct() -> void:
	error(token, "DISTINCT patří hned za SELECT.", "DISTINCT belongs right after SELECT.",
		"Piš SELECT DISTINCT a, b – platí pro celý řádek. V agregaci stojí první v závorce: COUNT(DISTINCT a).",
		"Write SELECT DISTINCT a, b – it applies to the whole row. In an aggregate it comes first in the parentheses: COUNT(DISTINCT a).")


# ---------------------------------------------------------------- slova

func advance() -> void:
	previous = token
	if _at < _tokens.size() - 1:
		_at += 1
	token = _tokens[_at]


func ahead(count := 1) -> Token:
	return _tokens[mini(_at + count, _tokens.size() - 1)]


func is_word(word: String) -> bool:
	return token.kind == Lexer.WORD and token.upper == word


func is_operator(operator: String) -> bool:
	return token.kind == Lexer.OPERATOR and token.text == operator


func accept(word: String) -> bool:
	if not is_word(word):
		return false
	advance()
	return true


func accept_operator(operator: String) -> bool:
	if not is_operator(operator):
		return false
	advance()
	return true


func expect(word: String) -> void:
	if not accept(word):
		expected(word, word)


func peek_word() -> String:
	return ahead().upper if ahead().kind == Lexer.WORD else ""


func peek_operator(operator: String) -> bool:
	return ahead().kind == Lexer.OPERATOR and ahead().text == operator


func open(operator: String) -> void:
	if is_operator(operator):
		_opened.append(token)
		advance()
	else:
		expected(operator, operator)


func close(operator: String) -> void:
	if failed:
		return
	if is_operator(operator):
		_opened.pop_back()
		advance()
	elif token.kind == Lexer.WORD and token.upper in ["FROM", "WHERE", "SELECT", "GROUP", "ORDER", "HAVING", "LIMIT", "VALUES", "SET"]:
		error(_opened.back(), "Závorka ( nemá konec.", "The parenthesis ( is never closed.", "Doplň ) před %s." % token.upper, "Add ) before %s." % token.upper)
	else:
		expected(operator, operator)


## Zdrojový text od slova first po poslední přečtené.
func source_text(first: Token) -> String:
	return _code.substr(first.start, previous.end - first.start)


func name(cs := "jméno", en := "a name") -> String:
	if token.kind == Lexer.NAME or (token.kind == Lexer.WORD and not token.upper in RESERVED):
		var text: String = token.value if token.kind == Lexer.NAME else token.text
		advance()
		return text
	if token.kind == Lexer.TEXT:
		error(token, "Jméno nepatří do apostrofů.", "A name does not belong in apostrophes.", "Piš jen %s." % token.value, "Write just %s." % token.value)
	elif token.kind == Lexer.WORD:
		error(token, "Čekám %s, ale %s je vyhrazené slovo." % [cs, token.upper], "Expected %s but %s is a reserved word." % [en, token.upper],
			"Chceš-li ho jako jméno, dej ho do uvozovek: \"%s\"." % token.text, "To use it as a name, quote it: \"%s\"." % token.text)
	else:
		expected(cs, en)
	return ""


func named_place() -> Dictionary:
	var node := token.place()
	node.name = name("jméno sloupce", "a column name")
	return node


## Jména v závorce oddělená čárkou.
func name_list() -> Array:
	var out: Array = []
	open("(")
	while not failed:
		out.append(named_place())
		if not accept_operator(","):
			break
	close(")")
	return out


func table_name(node: Dictionary) -> void:
	node.place = token.place()
	node.table = name("jméno", "a name")
	if is_operator("."):
		unsupported("Jméno databáze před tečkou", "A database name before the dot")


func optional_alias(excluded: Array = []) -> String:
	if accept("AS"):
		return name("přezdívku", "an alias")
	if token.kind == Lexer.NAME or (token.kind == Lexer.WORD and not token.upper in RESERVED and not token.upper in NOT_ALIAS and not token.upper in excluded):
		return name("přezdívku", "an alias")
	return ""


## Typ sloupce. SQLite přijme jakákoli slova, rozhoduje jen jejich část (INT, CHAR, TEXT, REAL…).
func type_name(stops: Array = []) -> String:
	var words: Array = []
	while token.kind == Lexer.WORD and not token.upper in stops and not token.upper in RESERVED:
		if not words.is_empty():
			var best := Errors.nearest(token.text, ["UNIQUE", "PRIMARY", "DEFAULT", "CHECK", "REFERENCES"])
			if not best.is_empty():
				warning(token.place(), "typo", "„%s“ SQLite bere jako část typu." % token.text, "SQLite takes \"%s\" as part of the type." % token.text,
					"Nemyslíš %s?" % best, "Did you mean %s?" % best)
		words.append(token.text)
		advance()
	if not words.is_empty() and is_operator("("):
		open("(")
		while not failed:
			if not accept_operator("-"):
				accept_operator("+")
			if token.kind != Lexer.NUMBER:
				expected("číslo", "a number")
			advance()
			if not accept_operator(","):
				break
		close(")")
	return " ".join(words)


func collation() -> String:
	var place := token
	var text := name("NOCASE, BINARY nebo RTRIM", "NOCASE, BINARY or RTRIM").to_upper()
	if not failed and not text in COLLATIONS:
		error(place, "Porovnávání %s neznám." % text, "Unknown collation %s." % text, "Umím NOCASE, BINARY a RTRIM.", "Use NOCASE, BINARY or RTRIM.")
	return text

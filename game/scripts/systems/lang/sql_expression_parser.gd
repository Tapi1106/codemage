extends "res://scripts/systems/lang/sql_token_reader.gd"
## Výrazy. Strom je slovník s klíčem "k" (druh), místem ve skriptu a "depth" (hloubka vnoření).

const Numbers = preload("res://scripts/systems/lang/sql_numbers.gd")
const Functions = preload("res://scripts/systems/lang/sql_functions.gd")

enum { LOWEST, OR, AND, NOT, EQUALITY, ORDERING, BITS, SUM, PRODUCT, CONCAT, COLLATE, UNARY }

const BINARY := {"||": CONCAT, "*": PRODUCT, "/": PRODUCT, "%": PRODUCT, "+": SUM, "-": SUM, "&": BITS, "|": BITS, "<<": BITS, ">>": BITS,
	"<": ORDERING, "<=": ORDERING, ">": ORDERING, ">=": ORDERING, "=": EQUALITY, "==": EQUALITY, "<>": EQUALITY, "!=": EQUALITY}
const FRAME_ORDER := ["UNBOUNDED PRECEDING", "PRECEDING", "CURRENT", "FOLLOWING", "UNBOUNDED FOLLOWING"]
const MAX_NEST := 48               ## závorky a dotazy v sobě; víc by přeteklo zásobník GDScriptu
const MAX_DEPTH := 150             ## hloubka stromu, třeba délka řetězu a + b + c …

var _nest := 0
var _clause := ""                  ## kde výraz stojí; podle toho smí obsahovat agregace a okna
var _aggregates := 0               ## kolik agregací už je v právě čteném dotazu
var _windows := 0                  ## kolik okenních funkcí už je v právě čteném dotazu
var _in_window := false            ## uvnitř popisu okna
var _peak := 0                     ## nejhlubší výraz právě čteného dotazu
var _in_values := false            ## seznam VALUES příkazu INSERT, kde žádné sloupce nejsou
var _in_trigger := false
var _loose: Array = []             ## sloupce čteného dotazu, pro hlášku o chybějícím FROM


## Vnořený dotaz doplní sql_select_parser.gd.
func select(_with: Array = []) -> Dictionary:
	return {}


func reset_statement() -> void:
	failed = false
	_opened.clear()
	_nest = 0
	_clause = ""
	_aggregates = 0
	_windows = 0
	_in_window = false
	_peak = 0
	_in_values = false
	_in_trigger = false
	_loose = []


func _node(kind: String, place: Token, fields: Dictionary, children: Array = []) -> Dictionary:
	var depth := 0
	for child: Variant in children:
		if child != null:
			depth = maxi(depth, child.depth)
			if child.k == "row" and not kind.begins_with("row"):
				row_misused(child)
	var node := place.place()
	node.k = kind
	node.depth = depth + 1
	node.merge(fields)
	if depth >= MAX_DEPTH:
		error(place, "Výraz je příliš složitý.", "The expression is too complex.", "Rozděl ho na víc dotazů.", "Split it into several queries.")
	return node


## Dvojice (a, b) smí jen do porovnání, IN a SET.
func row_misused(node: Dictionary) -> void:
	error_at(node, "Dvojice hodnot (a, b) tu být nemůže.", "A pair of values (a, b) cannot be used here.",
		"Jde jen porovnat: (a, b) = (1, 2) nebo (a, b) IN (SELECT …).", "It can only be compared: (a, b) = (1, 2) or (a, b) IN (SELECT …).")


func _none() -> Dictionary:
	return {"k": "lit", "v": null, "depth": 0, "line": token.line, "col": token.col, "len": token.len}


func enter() -> bool:
	_nest += 1
	if _nest > MAX_NEST:
		error(token, "Příliš mnoho závorek v sobě.", "Too many nested parentheses.")
	return not failed


func expression(clause: String, minimum := OR) -> Dictionary:
	var outer := _clause
	_clause = clause
	var node := _binary(minimum)
	_clause = outer
	_peak = maxi(_peak, node.depth)
	if node.k == "row" and clause != "SET":
		row_misused(node)
	return node


func expression_list(clause: String) -> Array:
	var outer := _clause
	_clause = clause
	var out := _list()
	_clause = outer
	for node in out:
		_peak = maxi(_peak, node.depth)
	return out


func _list(with_rows := false) -> Array:
	var out: Array = []
	while not failed:
		out.append(_binary(OR))
		if out.back().k == "row" and not with_rows:
			row_misused(out.back())
		if not accept_operator(","):
			break
		if is_operator(")"):
			error(previous, "Před ) je čárka navíc.", "There is an extra comma before ).")
	return out


# ---------------------------------------------------------------- operátory

func _binary(minimum: int) -> Dictionary:
	if not enter():
		return _none()
	var left := _prefix()
	while not failed:
		var operator := token
		var next := {}
		if token.kind == Lexer.OPERATOR and BINARY.has(token.text):
			var level: int = BINARY[token.text]
			if level < minimum:
				break
			advance()
			var right := _binary(level + 1)
			_check_comparison(operator, left, right)
			var op: String = {"==": "=", "!=": "<>"}.get(operator.text, operator.text)
			next = _compared(operator, op, left, right) if level in [EQUALITY, ORDERING] else _node("bin", operator, {"op": op, "a": left, "b": right}, [left, right])
		elif token.kind == Lexer.WORD:
			match token.upper:
				"AND", "OR":
					next = _logic(left, minimum)
				"COLLATE":
					if COLLATE >= minimum:
						advance()
						next = _node("collate", operator, {"a": left, "name": collation()}, [left])
				_:
					if EQUALITY >= minimum:
						next = _word_operator(left)
		if next.is_empty():
			break
		left = next
	_nest -= 1
	return left


## Porovnání dvou hodnot nebo dvou dvojic.
func _compared(operator: Token, op: String, left: Dictionary, right: Dictionary) -> Dictionary:
	_value_place(right)
	if left.k != "row" and right.k != "row":
		return _node("bin", operator, {"op": op, "a": left, "b": right}, [left, right])
	for side in [left, right]:
		if not side.k in ["row", "sub"] or (side.k == "row" and left.k == right.k and left.items.size() != right.items.size()):
			error(operator, "Na obou stranách musí být stejně hodnot.", "Both sides need the same number of values.", "Piš třeba (a, b) = (1, 2).", "Write for example (a, b) = (1, 2).")
	return _node("rowcompare", operator, {"op": op, "a": left, "b": right}, [left, right])


## Na místě hodnoty bývá jméno bez apostrofů omylem. Když takový sloupec není, rada je připomene.
func _value_place(node: Dictionary) -> void:
	while node.k == "collate":
		node = node.a
	if node.k == "col" and node.table.is_empty():
		node.as_value = true


func _logic(left: Dictionary, minimum: int) -> Dictionary:
	var operator := token
	var level := AND if token.upper == "AND" else OR
	if level < minimum:
		return {}
	advance()
	if token.kind == Lexer.OPERATOR and token.text in ["=", "<", ">", "<=", ">=", "<>", "!="]:
		error(token, "Za %s chybí sloupec." % operator.upper, "A column is missing after %s." % operator.upper,
			"Zopakuj ho: a > 1 AND a < 5.", "Repeat it: a > 1 AND a < 5.")
	var right := _binary(level + 1)
	for side in [left, right]:
		if side.k == "lit" and side.v is String:
			warning(side, "text_condition", "Samotný text není podmínka.", "A text on its own is not a condition.",
				"Piš a = 'x' %s a = 'y', nebo a IN ('x', 'y')." % operator.upper, "Write a = 'x' %s a = 'y', or a IN ('x', 'y')." % operator.upper)
	return _node("logic", operator, {"and": level == AND, "a": left, "b": right}, [left, right])


func _check_comparison(operator: Token, left: Dictionary, right: Dictionary) -> void:
	if operator.text in ["=", "==", "<>", "!="] and (_is_null(left) or _is_null(right)):
		var instead := "IS NULL" if operator.text in ["=", "=="] else "IS NOT NULL"
		warning(operator.place(), "null_comparison", "Porovnání s NULL přes %s nikdy neplatí." % operator.text,
			"Comparing with NULL using %s is never true." % operator.text, "Piš %s." % instead, "Write %s." % instead)


static func _is_null(node: Dictionary) -> bool:
	return node.k == "lit" and node.v == null


## IS, IN, LIKE, BETWEEN a podobné. Prázdný slovník = žádný takový operátor tu není.
func _word_operator(left: Dictionary) -> Dictionary:
	var operator := token
	var negated := is_word("NOT") and peek_word() in ["IN", "LIKE", "GLOB", "BETWEEN", "NULL", "REGEXP", "MATCH"]
	if negated:
		advance()
	match token.upper:
		"ISNULL", "NOTNULL":
			advance()
			return _node("isnull", operator, {"a": left, "neg": operator.upper == "NOTNULL"}, [left])
		"NULL":
			if negated:
				advance()
				return _node("isnull", operator, {"a": left, "neg": true}, [left])
		"IS":
			advance()
			return _is_operator(operator, left)
		"IN":
			advance()
			return _in_operator(operator, left, negated)
		"LIKE", "GLOB":
			var is_glob := token.upper == "GLOB"
			advance()
			var pattern := _binary(EQUALITY + 1)
			_value_place(pattern)
			var escape: Variant = null
			if accept("ESCAPE"):
				if is_glob:
					error(previous, "GLOB nemá ESCAPE.", "GLOB has no ESCAPE.")
				escape = _binary(ORDERING + 1)
			return _node("like", operator, {"a": left, "b": pattern, "esc": escape, "glob": is_glob, "neg": negated}, [left, pattern, escape])
		"BETWEEN":
			advance()
			var low := _binary(EQUALITY + 1)
			if is_operator(",") or is_word("TO"):
				error(token, "BETWEEN spojuje hranice slovem AND.", "BETWEEN joins its limits with AND.", "Piš a BETWEEN 1 AND 5.", "Write a BETWEEN 1 AND 5.")
			expect("AND")
			var high := _binary(EQUALITY + 1)
			if left.k == "row":
				var inside := _node("logic", operator, {"and": true, "a": _compared(operator, ">=", left, low), "b": _compared(operator, "<=", left, high)})
				inside.depth = maxi(left.depth, maxi(low.depth, high.depth)) + 3
				return _node("un", operator, {"op": "not", "a": inside}, [inside]) if negated else inside
			return _node("between", operator, {"a": left, "low": low, "high": high, "neg": negated}, [left, low, high])
		"REGEXP", "MATCH":
			unsupported(token.upper, token.upper, "Použij LIKE.", "Use LIKE.")
	return {}


func _is_operator(operator: Token, left: Dictionary) -> Dictionary:
	var negated := accept("NOT")
	if accept("DISTINCT"):
		expect("FROM")
		negated = not negated
	elif is_word("TRUE") or is_word("FALSE"):
		var wanted := int(is_word("TRUE"))
		advance()
		return _node("istruth", operator, {"a": left, "wanted": wanted, "neg": negated}, [left])
	var right := _binary(EQUALITY + 1)
	if _is_null(right):
		return _node("isnull", operator, {"a": left, "neg": negated}, [left])
	return _compared(operator, "isnot" if negated else "is", left, right)


func _in_operator(operator: Token, left: Dictionary, negated: bool) -> Dictionary:
	if not is_operator("("):
		error(token, "Za IN patří závorka.", "IN needs parentheses.", "Piš a IN (1, 2) nebo a IN (SELECT …).", "Write a IN (1, 2) or a IN (SELECT …).")
		return left
	open("(")
	if _starts_query():
		var query := select()
		close(")")
		return _node("in" if left.k != "row" else "rowin", operator, {"a": left, "select": query, "neg": negated}, [left, query])
	var items: Array = [] if is_operator(")") else _list(left.k == "row")
	close(")")
	for item in items:
		_value_place(item)
	if left.k == "row":
		for item in items:
			if item.k != "row" or item.items.size() != left.items.size():
				error_at(item, "Za IN tu patří dvojice se stejným počtem hodnot.", "IN needs pairs with the same number of values here.", "Piš (a, b) IN ((1, 2), (3, 4)).", "Write (a, b) IN ((1, 2), (3, 4)).")
		return _node("rowin", operator, {"a": left, "list": items, "neg": negated}, [left] + items)
	return _node("in", operator, {"a": left, "list": items, "neg": negated}, [left] + items)


func _starts_query() -> bool:
	return is_word("SELECT") or is_word("WITH") or is_word("VALUES")


# ---------------------------------------------------------------- začátek výrazu

func _prefix() -> Dictionary:
	var first := token
	match token.kind:
		Lexer.NUMBER, Lexer.TEXT:
			advance()
			return _node("lit", first, {"v": first.value})
		Lexer.NAME:
			return _column()
		Lexer.END:
			expected("hodnotu nebo sloupec", "a value or a column")
			return _none()
		Lexer.OPERATOR:
			return _operator_prefix()
	match token.upper:
		"NULL":
			advance()
			return _node("lit", first, {"v": null})
		"TRUE", "FALSE":
			if not peek_operator("."):
				advance()
				return _node("lit", first, {"v": int(first.upper == "TRUE"), "word": true})
		"NOT":
			advance()
			var inner := _binary(NOT)
			return _node("un", first, {"op": "not", "a": inner}, [inner])
		"CASE":
			return _case()
		"CAST":
			if peek_operator("("):
				return _cast()
		"EXISTS":
			advance()
			open("(")
			var query := select()
			close(")")
			return _node("exists", first, {"select": query}, [query])
		"RAISE":
			if peek_operator("("):
				return _raise()
		"SELECT":
			error(token, "Vnořený dotaz patří do závorek.", "A subquery belongs in parentheses.", "Piš (SELECT …).", "Write (SELECT …).")
			return _none()
	if token.upper == "DISTINCT":
		_misplaced_distinct()
		return _none()
	if token.upper in RESERVED:
		if previous.kind == Lexer.OPERATOR and previous.text == ",":
			error(previous, "Před %s je čárka navíc." % token.upper, "There is an extra comma before %s." % token.upper)
		else:
			error(token, "Před %s chybí hodnota nebo sloupec." % token.upper, "A value or a column is missing before %s." % token.upper)
		return _none()
	if peek_operator("("):
		return _call()
	if token.upper in ["CURRENT_DATE", "CURRENT_TIME", "CURRENT_TIMESTAMP"]:
		_no_dates()
		return _none()
	return _column()


func _operator_prefix() -> Dictionary:
	var first := token
	if token.text in ["-", "+", "~"]:
		advance()
		if first.text == "-" and token.kind == Lexer.NUMBER and token.text == "9223372036854775808":
			advance()
			return _node("lit", first, {"v": Numbers.INT_MIN})
		var inner := _binary(UNARY)
		return _node("un", first, {"op": first.text, "a": inner}, [inner])
	if token.text == "(":
		open("(")
		if _starts_query():
			var query := select()
			close(")")
			return _node("sub", first, {"select": query}, [query])
		var inner := _binary(OR)
		if accept_operator(","):
			var items: Array = [inner] + _list()
			close(")")
			return _node("row", first, {"items": items}, items)
		close(")")
		return inner
	if token.text == "*":
		error(token, "Hvězdička patří jen do SELECT * a COUNT(*).", "The star only belongs in SELECT * and COUNT(*).")
	elif token.text == ")" and previous.kind == Lexer.OPERATOR and previous.text == ",":
		error(previous, "Před ) je čárka navíc.", "There is an extra comma before ).")
	else:
		expected("hodnotu nebo sloupec", "a value or a column")
	return _none()


func _column() -> Dictionary:
	var first := token
	var quoted := token.kind == Lexer.NAME
	var column := name("sloupec", "a column")
	var table := ""
	if accept_operator("."):
		table = column
		if is_operator("*"):
			error(token, "%s.* patří jen do seznamu za SELECT." % table, "%s.* only belongs in the list after SELECT." % table)
		column = name("jméno sloupce", "a column name")
		if is_operator("."):
			unsupported("Jméno databáze před tečkou", "A database name before the dot")
	var node := _node("col", first, {"table": table, "name": column, "quoted": quoted and table.is_empty()})
	if previous.line == first.line:
		node.len = previous.end - first.start
	if _in_values and table.is_empty():
		_text_expected(node)
	_loose.append(node)
	return node


## Jméno tam, kde žádné sloupce nejsou.
func _text_expected(node: Dictionary) -> void:
	error_at(node, "Jméno %s tu nic neznamená." % node.name, "The name %s means nothing here." % node.name,
		"Text piš do apostrofů: '%s'." % node.name, "Write text in apostrophes: '%s'." % node.name)


func _case() -> Dictionary:
	var first := token
	advance()
	var base: Variant = null
	if not is_word("WHEN"):
		base = _binary(OR)
	var whens: Array = []
	var places: Array = []
	if not is_word("WHEN"):
		expected("WHEN", "WHEN")
	while not failed and is_word("WHEN"):
		places.append(token)
		advance()
		var condition := _binary(OR)
		if base != null:
			_value_place(condition)
		expect("THEN")
		whens.append([condition, _binary(OR)])
	var otherwise: Variant = null
	if is_word("ELSE") or token.upper in ["ELSEIF", "ELSIF", "ELIF"]:
		_check_else_if()
		advance()
		otherwise = _binary(OR)
	if not accept("END") and not failed:
		error(first, "CASE nemá konec.", "CASE has no end.", "Ukonči ho slovem END.", "Close it with END.")
	# CASE (a, b) WHEN (1, 2) je porovnání dvojic v každé větvi.
	if base != null and (base.k == "row" or whens.any(func(pair): return pair[0].k == "row")):
		for i in whens.size():
			whens[i][0] = _compared(places[i], "=", base, whens[i][0])
		base = null
	var children: Array = [base, otherwise]
	for pair in whens:
		children.append_array(pair)
	return _node("case", first, {"base": base, "whens": whens, "else": otherwise}, children)


## ELSE IF podmínka THEN z jiných jazyků. ELSE IF(a, b, c) je volání funkce.
func _check_else_if() -> void:
	var found := token.upper != "ELSE"
	if not found and peek_word() == "IF":
		var nested := 0
		var count := 2
		while ahead(count).kind != Lexer.END and not found:
			var next := ahead(count)
			if next.kind == Lexer.OPERATOR:
				nested += int(next.text == "(") - int(next.text == ")")
			if nested < 0 or next.text == ";" or next.upper in ["CASE", "WHEN", "END"]:
				break
			found = next.upper == "THEN"
			count += 1
	if found:
		var shown := "ELSE IF" if token.upper == "ELSE" else token.upper
		error(token, "%s v CASE není." % shown, "CASE has no %s." % shown, "Přidej další větev WHEN podmínka THEN hodnota. ELSE je až poslední.",
			"Add another WHEN condition THEN value branch. ELSE comes last.")


func _cast() -> Dictionary:
	var first := token
	advance()
	open("(")
	var inner := _binary(OR)
	expect("AS")
	var place := token.place()
	var type := type_name()
	close(")")
	if type.is_empty() or Values.affinity_of(type) == Values.AFF_BLOB:
		error_at(place, "CAST potřebuje typ INTEGER, REAL, TEXT nebo NUMERIC.", "CAST needs the type INTEGER, REAL, TEXT or NUMERIC.")
	return _node("cast", first, {"a": inner, "type": type}, [inner])


func _raise() -> Dictionary:
	var first := token
	if not _in_trigger:
		error(token, "RAISE patří jen do triggeru.", "RAISE only belongs in a trigger.")
	advance()
	open("(")
	var action := token.upper
	var message := ""
	if accept("ABORT"):
		if not accept_operator(",") or token.kind != Lexer.TEXT:
			expected("text v apostrofech", "a text in apostrophes")
		else:
			message = token.value
			advance()
	elif not accept("IGNORE"):
		unsupported("RAISE(%s)" % action, "RAISE(%s)" % action, "Umím RAISE(ABORT, 'zpráva') a RAISE(IGNORE).", "Use RAISE(ABORT, 'message') or RAISE(IGNORE).")
	close(")")
	return _node("raise", first, {"ignore": action == "IGNORE", "message": message})


# ---------------------------------------------------------------- funkce

func _no_dates() -> void:
	error(token, "Datum a čas tu nejsou.", "Dates and times are not available here.", "V kouzlu je čas hry v tabulce world, sloupec time.",
		"In a spell, the game time is in the table world, column time.")


func _call() -> Dictionary:
	var first := token
	var word := token.upper
	if not _known_function(word):
		return _none()
	advance()
	open("(")
	var before := _aggregates
	var windows_before := _windows
	var fields := {"name": word, "star": false, "distinct": false, "order": [], "filter": null, "over": null}
	var args: Array = []
	var aggregate := Functions.AGGREGATE.has(word)
	if is_operator("*"):
		if word != "COUNT":
			error(token, "Hvězdičku bere jen COUNT(*).", "Only COUNT(*) takes the star.", "Do závorky napiš sloupec.", "Write a column in the parentheses.")
		advance()
		fields.star = true
	elif not is_operator(")"):
		if is_word("DISTINCT"):
			if not aggregate:
				error(token, "DISTINCT patří jen do agregací jako COUNT.", "DISTINCT only belongs in aggregates such as COUNT.")
			advance()
			fields.distinct = true
		else:
			accept("ALL")
		args = _list()
		if is_word("ORDER") and aggregate:
			fields.order = order_by()
	close(")")
	fields.args = args
	aggregate = aggregate and not (word in ["MIN", "MAX"] and args.size() > 1)
	fields.aggregate = aggregate
	_check_arguments(first, word, args.size())
	if fields.distinct and args.size() != 1:
		error(first, "DISTINCT v agregaci chce právě jeden sloupec.", "DISTINCT in an aggregate takes exactly one column.")
	if is_word("FILTER") and peek_operator("("):
		if not aggregate:
			error(token, "FILTER patří jen za agregaci.", "FILTER only belongs after an aggregate.")
		advance()
		open("(")
		expect("WHERE")
		fields.filter = expression("FILTER")
		close(")")
	if _windows > windows_before and (aggregate or Functions.WINDOW.has(word)):
		error(first, "%s nemůže mít uvnitř okenní funkci." % word, "%s cannot contain a window function." % word,
			"Vnitřní spočítej ve vnořeném dotazu za FROM.", "Compute the inner one in a subquery after FROM.")
	if accept("OVER"):
		fields.over = _over()
		_check_window(first, word, fields)
	elif Functions.WINDOW.has(word):
		error(first, "%s je okenní funkce a potřebuje OVER." % word, "%s is a window function and needs OVER." % word,
			"Piš %s() OVER (ORDER BY …)." % word, "Write %s() OVER (ORDER BY …)." % word)
	elif aggregate:
		_check_aggregate(first, word, before)
	var children := args.duplicate()
	children.append(fields.filter)
	children.append_array(fields.order.map(func(term): return term.e))
	if fields.over is Dictionary:
		children.append_array(fields.over.partition + fields.over.order.map(func(term): return term.e))
	return _node("fn", first, fields, children)


func _known_function(word: String) -> bool:
	if Functions.SCALAR.has(word) or Functions.AGGREGATE.has(word) or Functions.WINDOW.has(word):
		return true
	if word in Functions.DATES:
		_no_dates()
	elif Functions.FOREIGN.has(word):
		error(token, "Funkci %s tu nenajdeš." % word, "There is no function %s here." % word, "Použij %s." % Functions.FOREIGN[word], "Use %s." % Functions.FOREIGN[word])
	else:
		var hint := Errors.maybe(word, Functions.all_names())
		error(token, "Funkci %s neznám." % token.text, "Unknown function %s." % token.text, hint[0], hint[1])
	return false


func _check_arguments(place: Token, word: String, given: int) -> void:
	var limits: Array = Functions.limits(word)
	if given >= limits[0] and given <= limits[1]:
		return
	var count := [str(limits[0]), str(limits[0])]
	if limits[1] == Functions.ANY:
		count = ["aspoň %d" % limits[0], "at least %d" % limits[0]]
	elif limits[0] != limits[1]:
		count = ["%d až %d" % limits, "%d to %d" % limits]
	error(place, "%s dostává jiný počet hodnot: %s, ne %d." % [word, count[0], given], "%s takes a different number of values: %s, not %d." % [word, count[1], given])


func _check_aggregate(place: Token, word: String, before: int) -> void:
	if _aggregates > before:
		error(place, "Agregace %s nemůže mít uvnitř jinou agregaci." % word, "The aggregate %s cannot contain another aggregate." % word,
			"Vnitřní spočítej ve vnořeném dotazu za FROM.", "Compute the inner one in a subquery after FROM.")
	_aggregates += 1
	if _clause in ["SELECT", "HAVING", "ORDER BY"]:
		return
	if _clause in ["WHERE", "ON"]:
		error(place, "%s nemůže být v podmínce %s." % [word, _clause], "%s cannot be in a %s condition." % [word, _clause],
			"%s vybírá řádky dřív, než se počítají skupiny. Podmínku na skupiny piš do HAVING za GROUP BY." % _clause,
			"%s picks rows before groups are computed. Put conditions on groups in HAVING after GROUP BY." % _clause)
	else:
		error(place, "Agregace %s tu být nemůže." % word, "The aggregate %s cannot be used here." % word, "Vezmi ji vnořeným dotazem (SELECT %s(…) FROM …)." % word,
			"Take it from a subquery (SELECT %s(…) FROM …)." % word)


func _check_window(place: Token, word: String, fields: Dictionary) -> void:
	_windows += 1
	if not fields.aggregate and not Functions.WINDOW.has(word):
		error(place, "%s není agregace ani okenní funkce, OVER za ni nepatří." % word, "%s is neither an aggregate nor a window function, OVER does not belong after it." % word)
	elif fields.distinct or not fields.order.is_empty():
		error(place, "S OVER nejde použít DISTINCT ani ORDER BY v závorce funkce.", "OVER cannot be combined with DISTINCT or ORDER BY inside the function's parentheses.")
	elif _in_window:
		error(place, "Okno nemůže mít uvnitř další okenní funkci %s." % word, "A window cannot contain another window function %s." % word,
			"Vnitřní spočítej ve vnořeném dotazu za FROM.", "Compute the inner one in a subquery after FROM.")
	elif not _clause in ["SELECT", "ORDER BY"]:
		error(place, "Okenní funkce %s smí být jen za SELECT a v ORDER BY." % word, "The window function %s can only follow SELECT and ORDER BY." % word,
			"Dej ji do vnořeného dotazu a podmínku napiš ven.", "Put it in a subquery and write the condition outside.")


func _over() -> Dictionary:
	if not is_operator("("):
		var node := named_place()
		node.merge({"window": node.name, "partition": [], "order": []})
		return node
	return window()


func window() -> Dictionary:
	var node := token.place()
	node.merge({"partition": [], "order": [], "frame": null})
	var outer := _in_window
	_in_window = true
	open("(")
	if token.kind == Lexer.NAME or (token.kind == Lexer.WORD and not token.upper in ["PARTITION", "ORDER", "ROWS", "RANGE", "GROUPS"]):
		expected("PARTITION BY, ORDER BY nebo ROWS", "PARTITION BY, ORDER BY or ROWS", ["PARTITION", "ORDER", "ROWS"])
	if accept("PARTITION"):
		expect("BY")
		node.partition = _list()
	if is_word("ORDER"):
		node.order = order_by()
	if is_word("ROWS") or is_word("RANGE") or is_word("GROUPS"):
		node.frame = _frame()
	close(")")
	_in_window = outer
	return node


func _frame() -> Dictionary:
	var frame := {"rows": is_word("ROWS"), "from": ["", null], "to": ["CURRENT", null]}
	if is_word("GROUPS"):
		unsupported("GROUPS", "GROUPS", "Použij ROWS.", "Use ROWS.")
	var place := token
	advance()
	if accept("BETWEEN"):
		frame.from = _bound(frame.rows)
		expect("AND")
		frame.to = _bound(frame.rows)
	else:
		frame.from = _bound(frame.rows)
	if is_word("EXCLUDE"):
		unsupported("EXCLUDE", "EXCLUDE")
	if not failed and (frame.from[0] == FRAME_ORDER[4] or frame.to[0] == FRAME_ORDER[0] or FRAME_ORDER.find(frame.from[0]) > FRAME_ORDER.find(frame.to[0])):
		error(place, "Okno začíná až za svým koncem.", "The window starts after its end.", "Piš třeba ROWS BETWEEN 1 PRECEDING AND CURRENT ROW.",
			"Write for example ROWS BETWEEN 1 PRECEDING AND CURRENT ROW.")
	return frame


func _bound(rows: bool) -> Array:
	if accept("UNBOUNDED"):
		var side := token.upper
		if not accept("PRECEDING"):
			expect("FOLLOWING")
		return ["UNBOUNDED " + side, null]
	if accept("CURRENT"):
		expect("ROW")
		return ["CURRENT", null]
	if not rows:
		unsupported("RANGE s počtem", "RANGE with a number", "Použij ROWS.", "Use ROWS.")
	var count := _binary(SUM)
	var side := token.upper
	if not accept("PRECEDING") and not accept("FOLLOWING"):
		expected("PRECEDING nebo FOLLOWING", "PRECEDING or FOLLOWING", ["PRECEDING", "FOLLOWING"])
	return [side, count]


func order_by() -> Array:
	advance()
	expect("BY")
	var out: Array = []
	while not failed:
		var term := token.place()
		term.e = expression("ORDER BY")
		if term.e.k == "lit" and term.e.v is String:
			warning(term, "order_by_text", "Řadíš podle textu '%s', ne podle sloupce." % term.e.v, "You sort by the text '%s', not by a column." % term.e.v,
				"Jméno sloupce piš bez apostrofů.", "Write the column name without apostrophes.")
		term.desc = is_word("DESC")
		if is_word("ASC") or is_word("DESC"):
			advance()
		term.nulls = ""
		if accept("NULLS"):
			term.nulls = token.upper
			if not accept("FIRST"):
				expect("LAST")
		out.append(term)
		if not accept_operator(","):
			break
	return out

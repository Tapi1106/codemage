extends "res://scripts/systems/lang/sql_expression_parser.gd"
## Dotazy: SELECT, VALUES, spojování tabulek a WITH.

const QUERY_DEPTH := 8             ## kolik vnořených volání navíc stojí jeden dotaz
const MAX_SOURCES := 8

var _query_level := 0


func reset_statement() -> void:
	super()
	_query_level = 0


func with_clause() -> Array:
	advance()
	accept("RECURSIVE")
	var out: Array = []
	while not failed:
		var item := named_place()
		item.columns = name_list() if is_operator("(") else []
		expect("AS")
		if accept("NOT"):
			expect("MATERIALIZED")
		else:
			accept("MATERIALIZED")
		open("(")
		if not _starts_query():
			expected("SELECT", "SELECT")
		item.select = select()
		close(")")
		if out.any(func(other): return Values.lower_ascii(other.name) == Values.lower_ascii(item.name)):
			error_at(item, "%s je ve WITH dvakrát." % item.name, "%s appears twice in WITH." % item.name)
		out.append(item)
		if not accept_operator(","):
			break
	return out


func select(with: Array = []) -> Dictionary:
	var node := token.place()
	node.merge({"k": "select", "with": with, "arms": [], "order": [], "limit": null, "offset": null, "depth": 1})
	if not enter():
		return node
	var outer := [_peak, _aggregates, _clause, _loose, _in_values, _windows, _in_window]
	_in_window = false
	_peak = 0
	_loose = []
	_in_values = false
	_query_level += 1
	if is_word("WITH"):
		node.with = with_clause()
	for item in node.with:
		_peak = maxi(_peak, item.select.depth)
	_arms(node, outer[4])
	if not failed and node.arms.back().k == "values" and (is_word("ORDER") or is_word("LIMIT")):
		error(token, "Za VALUES nemůže být %s." % token.upper, "%s cannot follow VALUES." % token.upper,
			"Piš SELECT * FROM (VALUES …) %s." % ("ORDER BY 1" if is_word("ORDER") else "LIMIT 1"), "Write SELECT * FROM (VALUES …) %s." % ("ORDER BY 1" if is_word("ORDER") else "LIMIT 1"))
	if is_word("ORDER"):
		node.order = order_by()
		if is_word("UNION") or is_word("INTERSECT") or is_word("EXCEPT"):
			error(token, "ORDER BY patří až za poslední %s." % token.upper, "ORDER BY belongs after the last %s." % token.upper)
	_limit(node)
	_query_level -= 1
	node.depth = _peak + QUERY_DEPTH
	if node.depth > MAX_DEPTH:
		error_at(node, "Dotaz je příliš složitý.", "The query is too complex.")
	_peak = maxi(outer[0], node.depth)
	_aggregates = outer[1]
	_clause = outer[2]
	_loose = outer[3]
	_in_values = outer[4]
	_windows = outer[5]
	_in_window = outer[6]
	_nest -= 1
	return node


func _arms(node: Dictionary, insert_values: bool) -> void:
	var op := ""
	while not failed:
		var core := _values(insert_values) if is_word("VALUES") else _core()
		core.op = op
		node.arms.append(core)
		if not (is_word("UNION") or is_word("INTERSECT") or is_word("EXCEPT")):
			break
		op = token.upper
		advance()
		if op == "UNION" and accept("ALL"):
			op = "UNION ALL"
		if not (is_word("SELECT") or is_word("VALUES")):
			expected("SELECT", "SELECT")
	# Spojované dotazy musí mít stejně sloupců. S hvězdičkou se to pozná až za běhu.
	var width := -1
	for core in node.arms:
		if failed or (core.k == "core" and core.columns.any(func(c): return c.has("star"))):
			return
		var here: int = core.rows[0].size() if core.k == "values" else core.columns.size()
		if width >= 0 and here != width:
			error_at(core, "Dotazy kolem %s mají různý počet sloupců: %d a %d." % [core.op, width, here],
				"The queries around %s have different numbers of columns: %d and %d." % [core.op, width, here])
		width = here


func _limit(node: Dictionary) -> void:
	if accept("LIMIT"):
		node.limit = expression("LIMIT")
		if accept("OFFSET"):
			node.offset = expression("LIMIT")
		elif accept_operator(","):
			node.offset = node.limit
			node.limit = expression("LIMIT")
		if is_word("ORDER") or is_word("WHERE") or is_word("GROUP"):
			error(token, "LIMIT patří až na konec.", "LIMIT belongs at the end.", CLAUSE_ORDER[0], CLAUSE_ORDER[1])
	elif is_word("OFFSET"):
		error(token, "OFFSET potřebuje LIMIT.", "OFFSET needs LIMIT.", "Piš LIMIT -1 OFFSET 2.", "Write LIMIT -1 OFFSET 2.")


func _values(insert_values: bool) -> Dictionary:
	var node := token.place()
	node.merge({"k": "values", "rows": []})
	advance()
	_in_values = insert_values
	while not failed:
		if not is_operator("("):
			error(token, "Hodnoty za VALUES patří do závorky.", "The values after VALUES belong in parentheses.", "Piš VALUES (1, 'text').", "Write VALUES (1, 'text').")
			break
		var place := token
		open("(")
		var row := expression_list("VALUES")
		close(")")
		if not node.rows.is_empty() and row.size() != node.rows[0].size():
			error(place, "Řádky za VALUES mají různý počet hodnot: %d a %d." % [node.rows[0].size(), row.size()],
				"The rows after VALUES have different numbers of values: %d and %d." % [node.rows[0].size(), row.size()])
		node.rows.append(row)
		if is_operator("("):
			error(token, "Mezi řádky hodnot chybí čárka.", "A comma is missing between the rows of values.")
		if not accept_operator(","):
			break
	_in_values = false
	return node


func _core() -> Dictionary:
	var node := token.place()
	node.merge({"k": "core", "distinct": false, "columns": [], "from": [], "where": null, "group": [], "having": null, "windows": {}})
	_loose = []
	expect("SELECT")
	if accept("DISTINCT"):
		node.distinct = true
	else:
		accept("ALL")
	if is_word("TOP") and ahead().kind == Lexer.NUMBER:
		unsupported("SELECT TOP", "SELECT TOP", "Na konec dotazu napiš LIMIT %s." % ahead().text, "Write LIMIT %s at the end of the query." % ahead().text)
	node.columns = result_columns()
	if accept("FROM"):
		node.from = sources()
	else:
		_check_missing_from()
	if accept("WHERE"):
		node.where = expression("WHERE")
	if accept("GROUP"):
		expect("BY")
		node.group = expression_list("GROUP BY")
	if accept("HAVING"):
		node.having = expression("HAVING")
	while not failed and accept("WINDOW"):
		while not failed:
			var place := named_place()
			expect("AS")
			node.windows[Values.lower_ascii(place.name)] = window()
			if not accept_operator(","):
				break
	if is_word("WHERE") or is_word("GROUP") or (is_word("HAVING") and node.having == null):
		error(token, "%s stojí na špatném místě." % token.upper, "%s is in the wrong place." % token.upper, CLAUSE_ORDER[0], CLAUSE_ORDER[1])
	return node


## Samostatný dotaz bez FROM nemá odkud sloupec vzít.
func _check_missing_from() -> void:
	if failed or _query_level > 1 or _loose.is_empty() or _in_trigger:
		return
	var column: Dictionary = _loose[0]
	if column.quoted:
		_text_expected(column)
	elif token.kind == Lexer.END or is_operator(";") or (token.upper in RESERVED and not is_word("DISTINCT")):
		error_at(column, "Dotaz neříká, ze které tabulky je %s." % column.name, "The query does not say which table %s comes from." % column.name,
			"Dopiš FROM a jméno tabulky. Text patří do apostrofů.", "Add FROM and a table name. Text belongs in apostrophes.")


func result_columns() -> Array:
	var out: Array = []
	while not failed:
		var first := token
		var item := token.place()
		if accept_operator("*"):
			item.star = true
			item.table = ""
		elif token.kind in [Lexer.WORD, Lexer.NAME] and peek_operator(".") and ahead(2).text == "*":
			item.table = name()
			advance()
			advance()
			item.star = true
		else:
			item.e = expression("SELECT")
			item.text = source_text(first)
			if previous.line == first.line:
				item.len = maxi(previous.end - first.start, 1)
			if token.kind == Lexer.TEXT or (is_word("AS") and ahead().kind == Lexer.TEXT):
				accept("AS")
				error(token, "Jméno sloupce nepatří do apostrofů.", "A column name does not belong in apostrophes.",
					"Piš AS jmeno bez apostrofů. Je-li to hodnota, chybí před ní čárka.", "Write AS name without apostrophes. If it is a value, a comma is missing before it.")
			item.alias = optional_alias()
		out.append(item)
		if not accept_operator(","):
			break
		if is_word("FROM"):
			error(previous, "Před FROM je čárka navíc.", "There is an extra comma before FROM.")
	return out


## Tabulky a spojení za FROM.
func sources() -> Array:
	var out: Array = [_source("")]
	while not failed:
		var join := token
		var natural := accept("NATURAL")
		var kind := _join_kind(natural)
		if kind.is_empty():
			if is_word("ON") and out.size() == 1:
				_stray_on()
			break
		var source := _source(kind)
		source.natural = natural
		if accept("ON"):
			source.on = expression("ON")
		elif accept("USING"):
			source.using = name_list()
		elif not natural and kind in ["INNER", "LEFT", "RIGHT", "FULL"]:
			warning(join.place(), "join_without_on", "JOIN bez podmínky spojí každý řádek s každým.", "JOIN without a condition pairs every row with every row.",
				"Dopiš ON s podmínkou, nebo napiš CROSS JOIN.", "Add ON with a condition, or write CROSS JOIN.")
		if natural and (source.on != null or not source.using.is_empty()):
			error(join, "NATURAL JOIN nemá ON ani USING.", "NATURAL JOIN takes neither ON nor USING.")
		out.append(source)
	if out.size() > MAX_SOURCES:
		error(token, "V jednom dotazu smí být nejvýš %d tabulek." % MAX_SOURCES, "One query can have at most %d tables." % MAX_SOURCES)
	return out


## Přečte spojku mezi tabulkami. Prázdný text = seznam tabulek skončil.
func _join_kind(natural: bool) -> String:
	if not natural and accept_operator(","):
		return ","
	var kind := ""
	if is_word("LEFT") or is_word("RIGHT") or is_word("FULL"):
		kind = token.upper
		advance()
		accept("OUTER")
	elif accept("CROSS"):
		kind = "CROSS"
	elif accept("INNER") or is_word("JOIN") or natural:
		kind = "INNER"
	if not kind.is_empty():
		expect("JOIN")
	return kind


func _stray_on() -> void:
	if peek_word() == "CONFLICT":
		error(token, "Mezi SELECT a ON CONFLICT chybí WHERE.", "WHERE is missing between SELECT and ON CONFLICT.",
			"Dopiš před ON CONFLICT slova WHERE true.", "Write WHERE true before ON CONFLICT.")
	else:
		error(token, "ON patří až za JOIN.", "ON only belongs after JOIN.", "Piš FROM a JOIN b ON a.id = b.id.", "Write FROM a JOIN b ON a.id = b.id.")


func _source(join: String) -> Dictionary:
	var node := token.place()
	node.merge({"join": join, "table": "", "select": null, "on": null, "using": [], "natural": false})
	if is_operator("("):
		if not (ahead().upper in ["SELECT", "VALUES", "WITH"]):
			unsupported("Závorka kolem tabulek", "Parentheses around tables")
		open("(")
		node.select = select()
		close(")")
	else:
		if (token.kind == Lexer.WORD and token.upper in RESERVED) or token.kind == Lexer.END or is_operator(";"):
			error(token, "Tady chybí jméno tabulky.", "The table name is missing here.")
		node.table = name("jméno tabulky", "a table name")
		if is_operator(".") or is_operator("("):
			unsupported("Jméno databáze nebo funkce místo tabulky", "A database name or a function instead of a table")
	node.alias = optional_alias()
	if is_word("INDEXED"):
		unsupported("INDEXED BY", "INDEXED BY")
	return node

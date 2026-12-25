extends "res://scripts/systems/lang/sql_select_parser.gd"
## Příkazy SQL: ze slov skriptu složí stromy, které provádí sql_statements.gd a sql_schema.gd.

const STATEMENTS := ["SELECT", "WITH", "VALUES", "INSERT", "REPLACE", "UPDATE", "DELETE", "CREATE", "DROP", "ALTER", "BEGIN", "COMMIT",
	"END", "ROLLBACK", "PRAGMA"]
const UNSUPPORTED := ["ATTACH", "DETACH", "ANALYZE", "EXPLAIN", "REINDEX", "VACUUM", "SAVEPOINT", "RELEASE"]
const FOREIGN_STATEMENTS := {
	"SHOW": ["Příkaz SHOW SQLite nemá.", "SQLite has no SHOW statement."],
	"DESCRIBE": ["Příkaz DESCRIBE SQLite nemá.", "SQLite has no DESCRIBE statement."],
	"USE": ["Příkaz USE SQLite nemá, databáze je jen jedna.", "SQLite has no USE statement, there is only one database."],
	"TRUNCATE": ["TRUNCATE SQLite nemá. Všechny řádky smaže DELETE FROM tabulka.", "SQLite has no TRUNCATE. DELETE FROM table removes all rows."],
	"MERGE": ["MERGE SQLite nemá. Použij INSERT … ON CONFLICT DO UPDATE.", "SQLite has no MERGE. Use INSERT … ON CONFLICT DO UPDATE."],
}
## Části dotazu, kterými příkaz začínat nemůže.
const QUERY_PARTS := ["FROM", "WHERE", "GROUP", "HAVING", "ORDER", "LIMIT", "JOIN", "ON", "DISTINCT", "UNION"]
## Na připravené tabulce s jedním řádkem je UPDATE bez WHERE v pořádku.
const SINGLE_ROW_TABLES := ["spell", "incoming", "stats"]
const COLUMN_STOPS := ["CONSTRAINT", "GENERATED", "AUTO_INCREMENT", "IDENTITY"]

var count := 0                     ## příkazy skriptu včetně těl triggerů


func parse() -> Array:
	var out: Array = []
	while token.kind != Lexer.END and errors < Runtime.MAX_DIAGNOSTICS:
		if accept_operator(";"):
			continue
		reset_statement()
		var statement := _statement()
		if not failed and token.kind != Lexer.END and not is_operator(";"):
			_after_statement(statement)
		if failed:
			_skip_statement()
		else:
			out.append(statement)
			count += 1
	_check_transactions(out)
	return out


## Po chybě pokračuje za nejbližším středníkem, u triggeru až za END.
func _skip_statement() -> void:
	while token.kind != Lexer.END:
		if is_operator(";") and (not _in_trigger or previous.upper == "END"):
			return
		advance()


func _after_statement(statement: Dictionary) -> void:
	if token.kind == Lexer.WORD and token.upper in STATEMENTS and not token.upper in ["END", "VALUES"]:
		_missing_semicolon()
	elif is_word("WHERE") and statement.k in ["select", "update", "delete"]:
		error(token, "WHERE stojí na špatném místě.", "WHERE is in the wrong place.", CLAUSE_ORDER[0], CLAUSE_ORDER[1])
	else:
		unexpected()


func _missing_semicolon() -> void:
	error(token, "Před %s chybí středník." % token.upper, "A semicolon is missing before %s." % token.upper,
		"Každý příkaz ukonči středníkem ;.", "End every statement with a semicolon ;.")


func _check_transactions(statements: Array) -> void:
	var open_transaction := {}
	for statement in statements:
		if statement.k == "begin":
			open_transaction = statement
		elif statement.k in ["commit", "rollback"]:
			open_transaction = {}
	if not open_transaction.is_empty():
		failed = false
		warning(open_transaction, "no_commit", "Transakce z BEGIN nikdy neskončí.", "The transaction started by BEGIN never ends.",
			"Na konec dopiš COMMIT;, jinak se změny neuloží.", "Add COMMIT; at the end, or the changes will not be saved.")


func _statement() -> Dictionary:
	var first := token
	var word := token.upper if token.kind == Lexer.WORD else ""
	var node := {"k": "none"}
	match word:
		"SELECT", "VALUES":
			node = select()
		"WITH":
			node = _with()
		"INSERT", "REPLACE":
			node = _insert()
		"UPDATE":
			node = _update()
		"DELETE":
			node = _delete()
		"CREATE":
			node = _create()
		"DROP":
			node = _drop()
		"ALTER":
			node = _alter()
		"BEGIN":
			advance()
			if is_word("DEFERRED") or is_word("IMMEDIATE") or is_word("EXCLUSIVE"):
				advance()
			accept("TRANSACTION")
			node.k = "begin"
		"COMMIT", "END":
			advance()
			accept("TRANSACTION")
			node.k = "commit"
		"ROLLBACK":
			advance()
			accept("TRANSACTION")
			if is_word("TO"):
				unsupported("ROLLBACK TO", "ROLLBACK TO")
			node.k = "rollback"
		"PRAGMA":
			_pragma()
		_:
			_unknown_statement(word)
	node.merge(first.place(), true)
	return node


func _unknown_statement(word: String) -> void:
	if word in UNSUPPORTED:
		unsupported(word, word)
	elif FOREIGN_STATEMENTS.has(word):
		error(token, FOREIGN_STATEMENTS[word][0], FOREIGN_STATEMENTS[word][1])
	elif is_operator(")"):
		error(token, "Zavírací závorka ) nemá k sobě otevírací.", "The closing parenthesis ) has no opening one.")
	elif word in QUERY_PARTS:
		var extra := previous.text == ";"
		error(token, "Příkaz nemůže začínat %s." % word, "A statement cannot start with %s." % word,
			"Dotaz začíná slovem SELECT: SELECT jmeno FROM tabulka …" + (" Není před %s středník navíc?" % word if extra else ""),
			"A query starts with SELECT: SELECT name FROM table …" + (" Is there an extra semicolon before %s?" % word if extra else ""))
	else:
		var hint := Errors.maybe(token.text, STATEMENTS)
		if hint[0].is_empty() or Errors.nearest(token.text, STATEMENTS) in DESTRUCTIVE:
			hint = ["Příkaz začíná slovem SELECT, INSERT, UPDATE, DELETE nebo CREATE.",
				"A statement starts with SELECT, INSERT, UPDATE, DELETE or CREATE."]
		error(token, "Příkaz nemůže začínat „%s“." % token.text.left(24), "A statement cannot start with \"%s\"." % token.text.left(24), hint[0], hint[1])


## WITH může stát i před INSERT, UPDATE a DELETE.
func _with() -> Dictionary:
	var with := with_clause()
	var node := {}
	match token.upper:
		"INSERT", "REPLACE":
			node = _insert()
		"UPDATE":
			node = _update()
		"DELETE":
			node = _delete()
		"SELECT", "VALUES":
			return select(with)
		_:
			expected("SELECT", "SELECT")
	node.with = with
	return node


# ---------------------------------------------------------------- změny dat

func _conflict_policy() -> String:
	if not accept("OR"):
		return ""
	var policy := token.upper
	if policy in ["ABORT", "IGNORE", "REPLACE"]:
		advance()
	elif policy in ["FAIL", "ROLLBACK"]:
		unsupported("OR " + policy, "OR " + policy)
	else:
		expected("IGNORE nebo REPLACE", "IGNORE or REPLACE", ["IGNORE", "REPLACE"])
	return policy


func _insert() -> Dictionary:
	var node := {"k": "insert", "policy": "REPLACE", "columns": [], "source": null, "upsert": null}
	if not accept("REPLACE"):
		advance()
		node.policy = _conflict_policy()
	if not is_word("INTO") and token.kind == Lexer.WORD:
		error(token, "Za INSERT chybí INTO.", "INTO is missing after INSERT.", "Piš INSERT INTO tabulka …", "Write INSERT INTO table …")
	expect("INTO")
	table_name(node)
	node.alias = name("přezdívku", "an alias") if accept("AS") else ""
	if is_operator("("):
		node.columns = name_list()
	if accept("DEFAULT"):
		expect("VALUES")
		return _returning(node)
	if is_word("VALUE"):
		error(token, "Píše se VALUES, ne VALUE.", "It is VALUES, not VALUE.")
	elif is_word("SET"):
		error(token, "INSERT nemá SET.", "INSERT has no SET.", "Piš INSERT INTO tabulka (sloupce) VALUES (hodnoty).", "Write INSERT INTO table (columns) VALUES (values).")
	elif not _starts_query():
		expected("VALUES nebo SELECT", "VALUES or SELECT", ["VALUES", "SELECT"])
	_in_values = is_word("VALUES")
	node.source = select()
	_in_values = false
	_check_value_count(node)
	if is_word("ON"):
		node.upsert = _upsert()
	return _returning(node)


func _check_value_count(node: Dictionary) -> void:
	if failed or node.columns.is_empty() or node.source.arms[0].k != "values":
		return
	var given: int = node.source.arms[0].rows[0].size()
	if given != node.columns.size():
		error_at(node.source.arms[0], "Sloupců je %d, ale hodnot %d." % [node.columns.size(), given],
			"There are %d columns but %d values." % [node.columns.size(), given],
			"Ke každému sloupci v závorce patří jedna hodnota.", "Every column in the parentheses needs one value.")


func _upsert() -> Dictionary:
	var node := token.place()
	node.merge({"target": [], "sets": [], "where": null, "nothing": false})
	advance()
	expect("CONFLICT")
	if is_operator("("):
		node.target = name_list()
		if is_word("WHERE"):
			unsupported("ON CONFLICT (…) WHERE", "ON CONFLICT (…) WHERE")
	expect("DO")
	if accept("NOTHING"):
		node.nothing = true
	else:
		expect("UPDATE")
		expect("SET")
		node.sets = _assignments()
		if accept("WHERE"):
			node.where = expression("WHERE")
	if is_word("ON"):
		unsupported("Druhé ON CONFLICT", "A second ON CONFLICT")
	return node


func _assignments() -> Array:
	var out: Array = []
	while not failed:
		var item := token.place()
		if is_operator("("):
			item.names = name_list()
		else:
			item = named_place()
		if not accept_operator("=") and not accept_operator("=="):
			expected("=", "=")
		item.value = expression("SET")
		_value_place(item.value)
		_check_row(item)
		if item.value.k == "logic":
			warning(item.value, "set_and", "V SET se sloupce oddělují čárkou, ne %s." % ("AND" if item.value["and"] else "OR"),
				"SET separates columns with a comma, not %s." % ("AND" if item.value["and"] else "OR"), "Piš SET a = 1, b = 2.", "Write SET a = 1, b = 2.")
		out.append(item)
		if not accept_operator(","):
			break
		if is_word("WHERE"):
			error(previous, "Před WHERE je čárka navíc.", "There is an extra comma before WHERE.")
	return out


## SET (a, b) = (1, 2) nebo (SELECT …): vpravo musí být stejně hodnot.
func _check_row(item: Dictionary) -> void:
	var given: int = item.value.items.size() if item.value.k == "row" else 1
	var wanted: int = item.names.size() if item.has("names") else 1
	if given != wanted and (given > 1 or item.value.k != "sub"):
		error_at(item.value, "Sloupců je %d, ale hodnot %d." % [wanted, given], "There are %d columns but %d values." % [wanted, given])


func _update() -> Dictionary:
	var node := {"k": "update"}
	advance()
	node.policy = _conflict_policy()
	table_name(node)
	node.alias = optional_alias(["SET"])
	expect("SET")
	node.sets = _assignments()
	node.from = sources() if accept("FROM") else []
	return _change_tail(node, "UPDATE")


func _delete() -> Dictionary:
	var node := {"k": "delete", "policy": ""}
	advance()
	if is_operator("*"):
		error(token, "DELETE maže celé řádky, hvězdička sem nepatří.", "DELETE removes whole rows, the star does not belong here.",
			"Piš DELETE FROM tabulka WHERE …", "Write DELETE FROM table WHERE …")
	expect("FROM")
	table_name(node)
	node.alias = optional_alias()
	return _change_tail(node, "DELETE")


func _change_tail(node: Dictionary, word: String) -> Dictionary:
	node.where = expression("WHERE") if accept("WHERE") else null
	if is_word("ORDER") or is_word("LIMIT"):
		unsupported("%s … %s" % [word, token.upper], "%s … %s" % [word, token.upper], "Řádky vyber v podmínce: WHERE id IN (SELECT …).",
			"Pick the rows in the condition: WHERE id IN (SELECT …).")
	_returning(node)
	if node.where == null and not Values.lower_ascii(node.table) in SINGLE_ROW_TABLES:
		var update := word == "UPDATE"
		warning(node.place, "no_where", ("UPDATE bez WHERE změní všechny řádky tabulky %s." if update else "DELETE bez WHERE smaže všechny řádky tabulky %s.") % node.table,
			("UPDATE without WHERE changes every row of %s." if update else "DELETE without WHERE removes every row of %s.") % node.table,
			"Chceš-li jen některé, dopiš WHERE s podmínkou.", "To pick only some of them, add WHERE with a condition.")
	return node


func _returning(node: Dictionary) -> Dictionary:
	node.returning = []
	if is_word("RETURNING"):
		if _in_trigger:
			unsupported("RETURNING v triggeru", "RETURNING in a trigger")
		advance()
		var before := _aggregates
		node.returning = result_columns()
		if _aggregates > before:
			error_at(node.returning[0], "RETURNING vrací jednotlivé řádky, agregace sem nepatří.", "RETURNING gives single rows, an aggregate does not belong here.")
	return node


# ---------------------------------------------------------------- schéma

func _if_not_exists() -> bool:
	if not accept("IF"):
		return false
	expect("NOT")
	expect("EXISTS")
	return true


func _create() -> Dictionary:
	advance()
	if is_word("TEMP") or is_word("TEMPORARY"):
		advance()
	if accept("TABLE"):
		return _create_table()
	if accept("VIEW"):
		return _create_view()
	if is_word("UNIQUE") or is_word("INDEX"):
		return _create_index()
	if accept("TRIGGER"):
		return _create_trigger()
	if is_word("VIRTUAL"):
		unsupported("CREATE VIRTUAL TABLE", "CREATE VIRTUAL TABLE")
	expected("TABLE, VIEW, INDEX nebo TRIGGER", "TABLE, VIEW, INDEX or TRIGGER", ["TABLE", "VIEW", "INDEX", "TRIGGER", "UNIQUE"])
	return {"k": "none"}


func _create_table() -> Dictionary:
	var node := {"k": "create_table", "if_not": _if_not_exists(), "columns": [], "constraints": [], "source": null}
	table_name(node)
	if accept("AS"):
		if not _starts_query():
			expected("SELECT", "SELECT")
		node.source = select()
		return node
	open("(")
	while not failed:
		table_part(node)
		if not accept_operator(","):
			break
		if is_operator(")"):
			error(previous, "Před ) je čárka navíc.", "There is an extra comma before ).")
	close(")")
	if is_word("WITHOUT") or is_word("STRICT"):
		unsupported(token.upper, token.upper)
	return node


## Sloupec nebo omezení tabulky; používá ho i hra pro tabulky úkolů.
func table_part(node: Dictionary) -> void:
	if token.kind == Lexer.WORD and token.upper in ["CONSTRAINT", "PRIMARY", "UNIQUE", "CHECK", "FOREIGN"]:
		node.constraints.append(_table_constraint())
	elif node.constraints.is_empty():
		node.columns.append(column_definition())
	else:
		error(token, "Sloupce patří před omezení tabulky.", "Columns belong before the table constraints.")


## Sloupec pro CREATE TABLE a ALTER TABLE.
func column_definition() -> Dictionary:
	var node := named_place()
	node.type = type_name(COLUMN_STOPS)
	node.constraints = []
	while not failed:
		var item := token.place()
		if accept("CONSTRAINT"):
			item.name = name("jméno omezení", "a constraint name")
		if accept("PRIMARY"):
			expect("KEY")
			item.kind = "primary"
			if is_word("DESC"):
				unsupported("PRIMARY KEY DESC", "PRIMARY KEY DESC")
			accept("ASC")
			item.autoincrement = accept("AUTOINCREMENT")
		elif accept("NOT"):
			expect("NULL")
			item.kind = "not_null"
		elif accept("NULL"):
			item.kind = "null"
		elif accept("UNIQUE"):
			item.kind = "unique"
		elif accept("CHECK"):
			_check(item)
		elif accept("DEFAULT"):
			item.kind = "default"
			item.value = _default_value()
		elif accept("COLLATE"):
			item.kind = "collate"
			item.collation = collation()
		elif is_word("REFERENCES"):
			item.kind = "references"
			item.own = [{"name": node.name, "line": node.line, "col": node.col, "len": node.len}]
			_references(item)
		elif is_word("GENERATED") or is_word("AS"):
			unsupported("Počítaný sloupec", "A generated column")
		elif is_word("AUTO_INCREMENT") or is_word("IDENTITY") or is_word("AUTOINCREMENT"):
			error(token, "%s sem nepatří." % token.upper, "%s does not belong here." % token.upper,
				"Piš id INTEGER PRIMARY KEY, číslo se doplní samo.", "Write id INTEGER PRIMARY KEY, the number fills in by itself.")
		else:
			break
		_no_conflict_clause()
		node.constraints.append(item)
	return node


func _no_conflict_clause() -> void:
	if is_word("ON"):
		unsupported("ON CONFLICT u omezení", "ON CONFLICT in a constraint", "Piš INSERT OR IGNORE nebo INSERT OR REPLACE.", "Write INSERT OR IGNORE or INSERT OR REPLACE.")


func _check(item: Dictionary) -> void:
	item.kind = "check"
	open("(")
	var first := token
	item.value = expression("CHECK")
	item.text = source_text(first)
	close(")")


func _default_value() -> Dictionary:
	if is_operator("("):
		open("(")
		_in_values = true
		var value := expression("DEFAULT")
		_in_values = false
		close(")")
		return value
	if is_operator("+") or is_operator("-") or token.kind in [Lexer.NUMBER, Lexer.TEXT] or token.upper in ["NULL", "TRUE", "FALSE"] \
			or token.upper in Functions.DATES:
		return expression("DEFAULT", UNARY)
	error(token, "Za DEFAULT patří hodnota.", "DEFAULT needs a value.", "Text piš do apostrofů, výpočet do závorek.",
		"Write text in apostrophes and a calculation in parentheses.")
	return _none()


func _references(item: Dictionary) -> void:
	item.place = token.place()
	advance()
	item.table = name("jméno tabulky", "a table name")
	item.columns = name_list() if is_operator("(") else []
	item.on_delete = "NO ACTION"
	item.on_update = "NO ACTION"
	while is_word("ON") and peek_word() in ["DELETE", "UPDATE"] and not failed:
		advance()
		var event := "on_delete" if token.upper == "DELETE" else "on_update"
		advance()
		if accept("SET"):
			if accept("NULL"):
				item[event] = "SET NULL"
			else:
				expect("DEFAULT")
				item[event] = "SET DEFAULT"
		elif accept("CASCADE"):
			item[event] = "CASCADE"
		elif accept("RESTRICT"):
			item[event] = "RESTRICT"
		elif accept("NO"):
			expect("ACTION")
		else:
			expected("CASCADE, RESTRICT, SET NULL nebo SET DEFAULT", "CASCADE, RESTRICT, SET NULL or SET DEFAULT", ["CASCADE", "RESTRICT"])
	if is_word("DEFERRABLE") or (is_word("NOT") and peek_word() == "DEFERRABLE") or is_word("MATCH"):
		unsupported("DEFERRABLE a MATCH", "DEFERRABLE and MATCH")


func _table_constraint() -> Dictionary:
	var item := token.place()
	if accept("CONSTRAINT"):
		item.name = name("jméno omezení", "a constraint name")
	if accept("PRIMARY"):
		expect("KEY")
		item.kind = "primary"
		item.columns = name_list()
	elif accept("UNIQUE"):
		item.kind = "unique"
		item.columns = name_list()
	elif accept("CHECK"):
		_check(item)
	elif accept("FOREIGN"):
		expect("KEY")
		item.kind = "references"
		item.own = name_list()
		if is_word("REFERENCES"):
			_references(item)
		else:
			expect("REFERENCES")
	else:
		expected("PRIMARY KEY, UNIQUE, CHECK nebo FOREIGN KEY", "PRIMARY KEY, UNIQUE, CHECK or FOREIGN KEY")
	_no_conflict_clause()
	return item


func _create_view() -> Dictionary:
	var node := {"k": "create_view", "if_not": _if_not_exists(), "columns": []}
	table_name(node)
	if is_operator("("):
		node.columns = name_list()
	expect("AS")
	if not _starts_query():
		expected("SELECT", "SELECT")
	node.select = select()
	return node


func _create_index() -> Dictionary:
	var node := {"k": "create_index", "unique": accept("UNIQUE"), "columns": []}
	expect("INDEX")
	node.if_not = _if_not_exists()
	node.index_place = token.place()
	node.name = name("jméno indexu", "an index name")
	expect("ON")
	table_name(node)
	open("(")
	while not failed:
		if token.kind == Lexer.OPERATOR or peek_operator("("):
			unsupported("Index nad výrazem", "An index on an expression")
		node.columns.append(named_place())
		if is_word("COLLATE"):
			unsupported("COLLATE v indexu", "COLLATE in an index", "Napiš COLLATE ke sloupci v CREATE TABLE.", "Write COLLATE after the column in CREATE TABLE.")
		if is_word("ASC") or is_word("DESC"):
			advance()
		if not accept_operator(","):
			break
	close(")")
	if is_word("WHERE"):
		unsupported("CREATE INDEX … WHERE", "CREATE INDEX … WHERE")
	return node


func _create_trigger() -> Dictionary:
	_in_trigger = true
	var node := {"k": "create_trigger", "if_not": _if_not_exists(), "time": "BEFORE", "of": [], "when": null, "body": []}
	node.name_place = token.place()
	node.name = name("jméno triggeru", "a trigger name")
	if accept("AFTER"):
		node.time = "AFTER"
	elif is_word("INSTEAD"):
		unsupported("INSTEAD OF", "INSTEAD OF")
	else:
		accept("BEFORE")
	node.event = token.upper
	if not (accept("INSERT") or accept("DELETE") or accept("UPDATE")):
		expected("AFTER INSERT, AFTER UPDATE nebo AFTER DELETE", "AFTER INSERT, AFTER UPDATE or AFTER DELETE", ["AFTER", "BEFORE", "INSERT", "UPDATE", "DELETE"])
	if node.event == "UPDATE" and accept("OF"):
		while not failed:
			node.of.append(named_place())
			if not accept_operator(","):
				break
	expect("ON")
	table_name(node)
	if accept("FOR"):
		expect("EACH")
		if is_word("STATEMENT"):
			unsupported("FOR EACH STATEMENT", "FOR EACH STATEMENT")
		expect("ROW")
	if accept("WHEN"):
		node.when = expression("WHEN")
	expect("BEGIN")
	while not failed and not accept("END"):
		node.body.append(_trigger_step())
	if not failed and node.body.is_empty():
		error(previous, "Trigger mezi BEGIN a END nic nedělá.", "The trigger does nothing between BEGIN and END.")
	count += node.body.size()
	return node


func _trigger_step() -> Dictionary:
	var first := token
	var step := {}
	match token.upper:
		"SELECT", "VALUES":
			step = select()
		"INSERT", "REPLACE":
			step = _insert()
		"UPDATE":
			step = _update()
		"DELETE":
			step = _delete()
		"WITH":
			unsupported("WITH na začátku příkazu v triggeru", "WITH at the start of a statement in a trigger", "Dej WITH do vnořeného dotazu.", "Put WITH into a subquery.")
		_:
			expected("INSERT, UPDATE, DELETE, SELECT nebo END", "INSERT, UPDATE, DELETE, SELECT or END", ["INSERT", "UPDATE", "DELETE", "SELECT", "END"])
	step.merge(first.place(), true)
	if not failed and not accept_operator(";"):
		if token.kind == Lexer.WORD and token.upper in STATEMENTS:
			_missing_semicolon()
		else:
			unexpected()
	return step


func _drop() -> Dictionary:
	advance()
	var node := {"k": "drop", "what": token.upper, "if_exists": false}
	if not (accept("TABLE") or accept("VIEW") or accept("INDEX") or accept("TRIGGER")):
		expected("TABLE, VIEW, INDEX nebo TRIGGER", "TABLE, VIEW, INDEX or TRIGGER", ["TABLE", "VIEW", "INDEX", "TRIGGER"])
	if accept("IF"):
		expect("EXISTS")
		node.if_exists = true
	table_name(node)
	return node


func _alter() -> Dictionary:
	advance()
	var node := {"k": "alter"}
	expect("TABLE")
	table_name(node)
	if is_word("RENAME") or is_word("DROP") or is_word("ALTER") or is_word("MODIFY"):
		unsupported("ALTER TABLE … %s" % token.upper, "ALTER TABLE … %s" % token.upper, "Umím jen ALTER TABLE … ADD COLUMN.", "Only ALTER TABLE … ADD COLUMN is available.")
	expect("ADD")
	accept("COLUMN")
	node.column = column_definition()
	return node


## Cizí klíče jsou zapnuté vždy, takže jejich zapnutí jen projde.
func _pragma() -> void:
	advance()
	if accept("FOREIGN_KEYS"):
		if accept_operator("=") and (is_word("ON") or is_word("TRUE") or token.text == "1"):
			advance()
		else:
			unsupported("Vypnutí cizích klíčů", "Turning foreign keys off")
	else:
		unsupported("PRAGMA", "PRAGMA")

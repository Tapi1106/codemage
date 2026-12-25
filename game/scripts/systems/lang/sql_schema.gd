extends "res://scripts/systems/lang/sql_statements.gd"
## Provedení skriptu: transakce a příkazy CREATE, DROP a ALTER.

const Lexer = preload("res://scripts/systems/lang/sql_lexer.gd")
const Parser = preload("res://scripts/systems/lang/sql_parser.gd")


func run_script(statements: Array) -> void:
	for statement in statements:
		if rt._failed:
			return
		_execute(statement)


## Provede příkaz. Když selže, vrátí tabulky do stavu před ním.
func _execute(node: Dictionary) -> void:
	_place = node
	rt.trace_statement(node.line)
	if not rt.tick():
		return
	var mark := db.journal.size()
	var serial := db.run.begin()
	if not node.k in ["select", "insert", "update", "delete"]:
		Errors.charge(rt, (db.tables.size() + db.triggers.size() + db.indexes.size() + _links.size()) * 16)
	match node.k:
		"select": run_query(node)
		"insert", "update", "delete": run_data(node)
		"create_table": _create_table(node)
		"create_view": _create_view(node)
		"create_index": _create_index(node)
		"create_trigger": _create_trigger(node)
		"drop":
			_drop(node)
		"alter": _alter(node)
		"begin": _begin()
		"commit", "rollback": _end(node.k == "rollback")
	db.run.serial = serial
	if rt._failed:
		db.rewind(mini(mark, db.journal.size()))
	else:
		db.settle()


# ---------------------------------------------------------------- transakce

func _begin() -> void:
	if db.transaction >= 0:
		fail("cannot start a transaction within a transaction", "Transakce už běží.", "A transaction is already running.",
			"Nejdřív ji ukonči přes COMMIT nebo ROLLBACK.", "End it with COMMIT or ROLLBACK first.")
		return
	db.transaction = db.journal.size()


func _end(is_rollback: bool) -> void:
	if db.transaction < 0:
		var word := "rollback" if is_rollback else "commit"
		fail("cannot %s - no transaction is active" % word, "Žádná transakce neběží.", "No transaction is running.", "Začíná příkazem BEGIN;.", "It starts with BEGIN;.")
		return
	if is_rollback:
		db.rewind(db.transaction)
	db.transaction = -1


## Další řádek v ticks nebo finish: práci pomocníka udělají triggery.
func insert_tick(name: String) -> void:
	var table := binder.table(name, {})
	var mark := db.journal.size()
	var serial := db.run.begin()
	insert_row(table, [table.next_rowid(), null], "")
	_place = {}
	check_foreign(mark)
	db.run.serial = serial
	if rt._failed:
		db.rewind(mark)
	else:
		db.settle()


## Neukončená transakce se na konci skriptu ztratí, stejně jako když se sqlite3 zavře.
func finish() -> void:
	if db.transaction >= 0:
		db.rewind(db.transaction)
		db.transaction = -1


# ---------------------------------------------------------------- jména

## true = jméno je volné. Existující ohlásí, pokud příkaz nemá IF NOT EXISTS.
func _is_free(node: Dictionary) -> bool:
	var key := Values.lower_ascii(node.table)
	var kind := "view" if db.views.has(key) else "table"
	if not db.has_name(key) and (game == null or not key in game.table_names()):
		return true
	if not node.if_not:
		Errors.at(rt, node.place, "%s %s already exists" % [kind, node.table], "Jméno %s už je obsazené." % node.table, "The name %s is already taken." % node.table,
			"Zvol jiné, nebo piš IF NOT EXISTS.", "Choose another one or write IF NOT EXISTS.")
	return false


func _missing(kind: String, node: Dictionary, known: Array) -> void:
	if node.if_exists:
		return
	var words := {"table": "Tabulka", "view": "Pohled", "index": "Index", "trigger": "Trigger"}
	var hint := Errors.maybe(node.table, known)
	Errors.at(rt, node.place, "no such %s: %s" % [kind, node.table], "%s %s neexistuje." % [words[kind], node.table], "There is no %s %s." % [kind, node.table], hint[0], hint[1])


# ---------------------------------------------------------------- CREATE TABLE

func _create_table(node: Dictionary) -> void:
	if not _is_free(node):
		return
	if node.source != null:
		_create_from_query(node)
		return
	var table := build_table(node.table, node.columns, node.constraints)
	if rt._failed:
		return
	db.touch_schema()
	db.tables[table.key] = table
	guard_of(table)


func _create_from_query(node: Dictionary) -> void:
	var plan := binder.select(node.source, null)
	if rt._failed:
		return
	var rows := plan.execute(rt)
	if rt._failed:
		return
	var table := Table.new()
	table.name = node.table
	table.key = Values.lower_ascii(node.table)
	var numbers := {}              ## kolikrát už se jméno opakovalo
	for output: Sorting.Output in plan.columns:
		var name := output.name
		while table.find(Values.lower_ascii(name)) >= 0:
			numbers[output.key] = numbers.get(output.key, 0) + 1
			name = "%s:%d" % [output.name, numbers[output.key]]
		table.columns.append(Table.make_column(name, {Values.AFF_TEXT: "TEXT", Values.AFF_NUMERIC: "NUM", Values.AFF_INTEGER: "INT", Values.AFF_REAL: "REAL"}.get(output.affinity, "")))
	db.touch_schema()
	db.tables[table.key] = table
	for row: Array in rows:
		if not rt.tick():
			return
		insert_row(table, row + [null], "")


## Tabulka z popisu sloupců; používá ji i hra pro tabulky zadané v opts.tables.
func build_table(name: String, columns: Array, constraints: Array) -> Table:
	var table := Table.new()
	table.name = name
	table.key = Values.lower_ascii(name)
	for item in columns:
		var column := Table.make_column(item.name, item.type)
		if table.find(column.key) >= 0:
			Errors.at(rt, item, "duplicate column name: %s" % item.name, "Sloupec %s je v tabulce dvakrát." % item.name, "The column %s is in the table twice." % item.name)
			return table
		table.columns.append(column)
	for i in columns.size():
		for item in columns[i].constraints:
			_apply_constraint(table, item, [i])
	for item in constraints:
		var indexes: Array = []
		for column in item.get("own", item.columns) if item.kind in ["primary", "unique", "references"] else []:
			indexes.append(_column_index(table, column))
			if rt._failed:
				return table
		_apply_constraint(table, item, indexes)
	return table


## Tabulka zadaná hrou: sloupce a omezení zapsané stejně jako v CREATE TABLE.
func table_from_text(name: String, columns: Array) -> Table:
	var node := {"columns": [], "constraints": []}
	var kept := rt._diagnostics
	rt._diagnostics = []
	for text in columns:
		var tokens := Lexer.new().scan(rt, str(text))
		if tokens.is_empty():
			break
		var parser := Parser.new()
		parser.setup(rt, str(text), tokens)
		parser.table_part(node)
	var broken := rt.has_errors()
	rt._diagnostics = kept
	if broken:
		rt.abort("Zadání tabulky %s je chybné." % name, "The definition of the table %s is broken." % name)
		return null
	return build_table(name, node.columns, node.constraints)


func _apply_constraint(table: Table, item: Dictionary, indexes: Array) -> void:
	if rt._failed:
		return
	var column: Table.Column = table.columns[indexes[0]] if not indexes.is_empty() else null
	match item.kind:
		"primary":
			_primary_key(table, item, indexes)
		"not_null":
			column.not_null = true
		"unique":
			_add_unique(table, indexes, "", false)
		"check":
			table.checks.append({"expr": item.value, "text": item.get("name", item.text)})
		"default":
			column.default = item.value
		"collate":
			column.coll = item.collation
		"references":
			if not item.columns.is_empty() and item.columns.size() != indexes.size():
				Errors.at(rt, item, "number of columns in foreign key does not match the number of columns in the referenced table",
					"Odkaz má na obou stranách různý počet sloupců.", "The reference has different numbers of columns on its sides.")
				return
			var key := Table.ForeignKey.new()
			key.columns = indexes
			key.parent = item.table
			key.parent_columns = item.columns.map(func(c): return c.name)
			key.on_delete = item.on_delete
			key.on_update = item.on_update
			table.foreign.append(key)


func _primary_key(table: Table, item: Dictionary, indexes: Array) -> void:
	if table.columns.any(func(c): return c.primary > 0):
		Errors.at(rt, item, "table \"%s\" has more than one primary key" % table.name, "Tabulka má víc než jeden PRIMARY KEY.", "The table has more than one PRIMARY KEY.",
			"Klíč z více sloupců napiš na konec: PRIMARY KEY (a, b).", "Write a key of several columns at the end: PRIMARY KEY (a, b).")
		return
	for i in indexes.size():
		table.columns[indexes[i]].primary = i + 1
	if indexes.size() == 1 and table.columns[indexes[0]].type.to_upper() == "INTEGER":
		table.rowid_column = indexes[0]
		table.autoincrement = item.get("autoincrement", false)
	elif item.get("autoincrement", false):
		Errors.at(rt, item, "AUTOINCREMENT is only allowed on an INTEGER PRIMARY KEY", "AUTOINCREMENT jde jen se sloupcem INTEGER PRIMARY KEY.",
			"AUTOINCREMENT only works with an INTEGER PRIMARY KEY column.")
	else:
		_add_unique(table, indexes, "", true)


func _add_unique(table: Table, indexes: Array, name: String, primary: bool) -> void:
	if indexes == [table.rowid_column] or (name.is_empty() and table.uniques.any(func(unique): return unique.columns == indexes)):
		return
	var unique := Table.Unique.new()
	unique.name = name
	unique.columns = indexes
	unique.primary = primary
	# Pole se nahradí novým, protože původní drží záznam pro ROLLBACK.
	table.uniques = table.uniques + [unique]


# ---------------------------------------------------------------- ostatní CREATE

func _create_view(node: Dictionary) -> void:
	if _is_free(node):
		db.touch_schema()
		db.views[Values.lower_ascii(node.table)] = node


func _create_index(node: Dictionary) -> void:
	var key := Values.lower_ascii(node.name)
	if db.indexes.has(key):
		if not node.if_not:
			Errors.at(rt, node.index_place, "index %s already exists" % node.name, "Index %s už existuje." % node.name, "The index %s already exists." % node.name)
		return
	var table := _own_table(node, "vlastní index mít nemůže", "it cannot have your index")
	if table == null:
		return
	var indexes: Array = []
	for item in node.columns:
		indexes.append(_column_index(table, item))
		if rt._failed:
			return
	db.touch_schema()
	var entry := {"name": node.name, "table": table.key, "unique": null}
	db.indexes[key] = entry
	if not node.unique:
		return
	var before := table.uniques.size()
	_add_unique(table, indexes, node.name, false)
	if table.uniques.size() == before:
		return
	entry.unique = table.uniques.back()
	if not Errors.charge(rt, table.size() * (4 + indexes.size() * 4)):
		return
	if not table.build_index(entry.unique):
		var names := ", ".join(indexes.map(func(i): return "%s.%s" % [table.name, table.columns[i].name]))
		fail("UNIQUE constraint failed: %s" % names, "V tabulce už jsou řádky se stejnou hodnotou, UNIQUE index nejde vytvořit.",
			"The table already has rows with the same value, the UNIQUE index cannot be created.")


## Tabulka hráče. U tabulky hry chyba řekne, co s ní nejde.
func _own_table(node: Dictionary, cs: String, en: String) -> Table:
	var table := binder.table(node.table, node.place)
	if rt._failed:
		return null
	if table == null:
		Errors.at(rt, node.place, "%s is not a table" % node.table, "%s je pohled, ne tabulka." % node.table, "%s is a view, not a table." % node.table)
	elif table.is_game:
		Errors.at(rt, node.place, "", "Tabulka %s patří hře, %s." % [table.name, cs], "The table %s belongs to the game, %s." % [table.name, en])
	return table if not rt._failed else null


func _create_trigger(node: Dictionary) -> void:
	var key := Values.lower_ascii(node.name)
	if db.triggers.any(func(trigger): return trigger.key == key):
		if not node.if_not:
			Errors.at(rt, node.name_place, "trigger %s already exists" % node.name, "Trigger %s už existuje." % node.name, "The trigger %s already exists." % node.name)
		return
	var table := binder.table(node.table, node.place)
	if rt._failed:
		return
	if table == null:
		Errors.at(rt, node.place, "cannot create %s trigger on view: %s" % [node.time, node.table], "Trigger nejde pověsit na pohled %s." % node.table,
			"A trigger cannot be attached to the view %s." % node.table)
		return
	var trigger: Dictionary = node.duplicate()
	trigger.key = key
	trigger.on = table.key
	trigger.of_columns = []
	for item in node.of:
		trigger.of_columns.append(_column_index(table, item))
	if rt._failed:
		return
	db.touch_schema()
	db.triggers.append(trigger)


# ---------------------------------------------------------------- DROP a ALTER

func _drop(node: Dictionary) -> void:
	var key := Values.lower_ascii(node.table)
	match node.what:
		"TABLE":
			_drop_table(node, key)
		"VIEW":
			if db.views.has(key):
				db.touch_schema()
				db.views.erase(key)
			elif db.tables.has(key):
				Errors.at(rt, node.place, "use DROP TABLE to delete table %s" % node.table, "%s je tabulka." % node.table, "%s is a table." % node.table, "Piš DROP TABLE.", "Write DROP TABLE.")
			else:
				_missing("view", node, db.views.values().map(func(view): return view.table))
		"INDEX":
			if not db.indexes.has(key):
				_missing("index", node, db.indexes.values().map(func(index): return index.name))
				return
			db.touch_schema()
			var index: Dictionary = db.indexes[key]
			var table: Table = db.tables[index.table]
			table.uniques = table.uniques.filter(func(unique): return unique != index.unique)
			db.indexes.erase(key)
		"TRIGGER":
			if db.triggers.any(func(trigger): return trigger.key == key):
				db.touch_schema()
				db.triggers = db.triggers.filter(func(trigger): return trigger.key != key)
			else:
				_missing("trigger", node, db.triggers.map(func(trigger): return trigger.name))


func _drop_table(node: Dictionary, key: String) -> void:
	if db.views.has(key):
		Errors.at(rt, node.place, "use DROP VIEW to delete view %s" % node.table, "%s je pohled." % node.table, "%s is a view." % node.table, "Piš DROP VIEW.", "Write DROP VIEW.")
		return
	if not db.tables.has(key) and (game == null or not key in game.table_names()):
		_missing("table", node, db.tables.values().map(func(table): return table.name))
		return
	var table := _own_table(node, "smazat ji nejde", "it cannot be dropped")
	if table == null:
		return
	# Smazání tabulky nejdřív smaže její řádky, aby se projevily cizí klíče.
	var mark := db.journal.size()
	if _all_links().any(func(link): return link.parent == table):
		for row: Array in table.list(rt):
			delete_row(table, row.back(), false)
			if not rt.tick():
				return
		_place = node
		check_foreign(mark)
		if rt._failed:
			return
	db.touch_schema()
	db.tables.erase(key)
	db.triggers = db.triggers.filter(func(trigger): return trigger.on != key)
	for name in db.indexes.keys():
		if db.indexes[name].table == key:
			db.indexes.erase(name)


func _alter(node: Dictionary) -> void:
	var table := _own_table(node, "její sloupce změnit nejde", "its columns cannot be changed")
	if table == null:
		return
	var item: Dictionary = node.column
	var kinds: Array = item.constraints.map(func(constraint): return constraint.kind)
	if table.find(Values.lower_ascii(item.name)) >= 0:
		Errors.at(rt, item, "duplicate column name: %s" % item.name, "Sloupec %s už tabulka má." % item.name, "The table already has the column %s." % item.name)
		return
	for pair in [["primary", "PRIMARY KEY"], ["unique", "UNIQUE"]]:
		if pair[0] in kinds:
			Errors.at(rt, item, "Cannot add a %s column" % pair[1], "%s nejde přidat dodatečně." % pair[1], "%s cannot be added later." % pair[1],
				"Napiš ho už do CREATE TABLE.", "Write it in CREATE TABLE.")
			return
	# Nový sloupec se postaví v pomocné tabulce, aby měl stejná pravidla jako v CREATE TABLE.
	var helper := build_table(table.name, [item], [])
	if rt._failed:
		return
	var column := helper.columns[0]
	var value: Variant = binder.expr(column.default, Binder.Names.new()).eval(rt) if column.default != null else null
	value = Values.store(value, column.affinity)
	if not _can_add(table, column, helper, value, item):
		return
	if not Errors.charge(rt, table.size() * (16 + table.uniques.size() * 8)):
		return
	db.touch_schema()
	var fresh: Table = table.copy(column, value)
	var index := fresh.columns.size() - 1
	fresh.checks.append_array(helper.checks)
	for key: Table.ForeignKey in helper.foreign:
		key.columns = [index]
		fresh.foreign.append(key)
	for i in fresh.uniques.size():
		for entry in db.indexes:
			if db.indexes[entry].unique == table.uniques[i]:
				db.indexes[entry] = {"name": db.indexes[entry].name, "table": table.key, "unique": fresh.uniques[i]}
	db.tables[table.key] = fresh
	_check_existing(fresh, helper.checks.size())


func _can_add(table: Table, column: Table.Column, helper: Table, value: Variant, item: Dictionary) -> bool:
	if table.size() == 0:
		return true
	if column.not_null and value == null:
		Errors.at(rt, item, "Cannot add a NOT NULL column with default value NULL", "Řádky v tabulce by v novém sloupci neměly hodnotu.",
			"The rows in the table would have no value in the new column.", "Doplň DEFAULT s hodnotou.", "Add DEFAULT with a value.")
	elif not helper.foreign.is_empty() and value != null:
		Errors.at(rt, item, "Cannot add a REFERENCES column with non-NULL default value", "Nový sloupec s REFERENCES nesmí mít DEFAULT.",
			"A new column with REFERENCES cannot have a DEFAULT.")
	elif column.default != null and not (column.default.k == "lit" or (column.default.k == "un" and column.default.a.k == "lit")):
		Errors.at(rt, item, "Cannot add a column with non-constant default", "DEFAULT nového sloupce musí být obyčejná hodnota.", "The DEFAULT of a new column must be a plain value.")
	return not rt._failed


func _check_existing(table: Table, count: int) -> void:
	if count == 0:
		return
	var guard := guard_of(table)
	for row: Array in table.list(rt):
		if not rt.tick():
			return
		guard.scope.rows = [row]
		for check: Array in guard.checks.slice(-count):
			var value: Variant = check[0].eval(rt)
			if value != null and Values.truth(value) == 0:
				fail("CHECK constraint failed", "Řádky v tabulce novou podmínku CHECK nesplňují.", "The rows in the table break the new CHECK condition.")
		if rt._failed:
			return

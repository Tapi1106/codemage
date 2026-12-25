extends "res://scripts/systems/lang/sql_rows.gd"
## Příprava a provedení příkazů SELECT, INSERT, UPDATE a DELETE.

const Plans = preload("res://scripts/systems/lang/sql_select.gd")
const Sorting = preload("res://scripts/systems/lang/sql_order.gd")
const Game = preload("res://scripts/systems/lang/sql_game.gd")

const UPDATED := "UPDATE"
const DELETED := "DELETE"


class QueryPlan extends RefCounted:
	var select: Plans.Select


## INSERT, UPDATE i DELETE; co která potřebuje, má vyplněné.
class ChangePlan extends RefCounted:
	var kind := ""
	var place := {}
	var table: Table
	var policy := ""
	var scope: Expr.Scope          ## řádek tabulky pro WHERE, SET a RETURNING
	var filters: Array = []
	var sets: Array = []           ## [číslo sloupce, výraz]
	var changed := {}              ## čísla měněných sloupců
	var outputs: Array = []
	var columns: Array = []        ## sloupce RETURNING
	var source: Plans.Select       ## null u DEFAULT VALUES
	var from: Array = []           ## pro každý sloupec tabulky a rowid pořadí hodnoty ve zdroji, -1 = výchozí
	var is_query := false          ## hodnoty dává SELECT, ne VALUES
	var upsert := {}
	var matching: Plans.Select     ## UPDATE … FROM: vrací rowid a nové hodnoty


var game: Game                     ## null mimo hru
var result_columns: Array = []     ## poslední vypsaný výsledek
var result_rows: Array = []
var _count := 0                    ## řádky změněné právě běžícím příkazem


func _init(runtime: Runtime, database: Database, provider: Game) -> void:
	rt = runtime
	db = database
	game = provider
	binder = Binder.new(rt, db, game)


# ---------------------------------------------------------------- příprava

func _bind_step(node: Dictionary, names: Binder.Names) -> RefCounted:
	match node.k:
		"select":
			var plan := QueryPlan.new()
			plan.select = binder.select(node, names)
			return plan
		"insert":
			return _bind_insert(node, names)
	return _bind_change(node, names)


## Tabulka, kterou jde měnit.
func _writable(node: Dictionary) -> Table:
	var table := binder.table(node.table, node.place)
	if rt._failed:
		return null
	if table == null:
		Errors.at(rt, node.place, "cannot modify %s because it is a view" % node.table, "%s je pohled, řádky se mění v tabulce, ze které čte." % node.table,
			"%s is a view, change the rows in the table it reads." % node.table)
		return null
	if table.is_game and table.key in Game.READ_ONLY:
		Errors.at(rt, node.place, "", "Tabulka %s je jen ke čtení." % table.name, "The table %s is read-only." % table.name,
			"Co má kouzlo udělat, vlož do tabulky actions.", "Insert what the spell should do into the table actions.")
		return null
	return table


## Číslo sloupce, do kterého se zapisuje. Rowid je za posledním sloupcem.
func _column_index(table: Table, item: Dictionary) -> int:
	var key := Values.lower_ascii(item.name)
	var index := table.find(key)
	if index < 0 and key in Binder.ROWID:
		index = table.rowid_column if table.rowid_column >= 0 else table.columns.size()
	if index < 0:
		var near := Errors.maybe(item.name, table.column_names(), "Nemyslíš %s? ", "Did you mean %s? ")
		var list := ", ".join(table.column_names())
		Errors.at(rt, item, "table %s has no column named %s" % [table.name, item.name], "Tabulka %s nemá sloupec %s." % [table.name, item.name],
			"The table %s has no column %s." % [table.name, item.name], "%sSloupce: %s." % [near[0], list], "%sColumns: %s." % [near[1], list])
	return index


func _bind_insert(node: Dictionary, outer: Binder.Names = null) -> ChangePlan:
	var plan := ChangePlan.new()
	plan.kind = "INSERT"
	plan.place = node
	plan.policy = node.policy
	plan.table = _writable(node)
	if rt._failed:
		return plan
	var width := plan.table.columns.size()
	plan.from.resize(width + 1)
	plan.from.fill(-1)
	var wanted := width
	if node.columns.is_empty():
		for i in width:
			plan.from[i] = i if node.source != null else -1
	else:
		wanted = node.columns.size()
		for i in wanted:
			var index := _column_index(plan.table, node.columns[i])
			if rt._failed:
				return plan
			if plan.from[index] < 0:
				plan.from[index] = i
	var with := Binder.with_level(node.get("with", []), outer)
	if node.source != null:
		plan.source = binder.select(node.source, outer, with)
		plan.is_query = node.source.arms[0].k != "values"
		if not rt._failed and plan.source.columns.size() != wanted:
			_wrong_count(node, plan.table, plan.source.columns.size(), wanted)
	var names := binder.names_of(plan.table, node.alias, outer)
	names.with = with
	_bind_returning(plan, node, names)
	if node.upsert != null and not rt._failed:
		_bind_upsert(plan, node.upsert, names)
	return plan


func _wrong_count(node: Dictionary, table: Table, given: int, wanted: int) -> void:
	var list := ", ".join(node.columns.map(func(c): return c.name) if not node.columns.is_empty() else table.column_names())
	Errors.at(rt, node.source, "%d values for %d columns" % [given, wanted] if not node.columns.is_empty() else
		"table %s has %d columns but %d values were supplied" % [table.name, wanted, given],
		"Tabulka %s čeká hodnot: %d (%s), ale dostala jich %d." % [table.name, wanted, list, given],
		"The table %s expects %d values (%s) but got %d." % [table.name, wanted, list, given],
		"Chceš-li vyplnit jen některé sloupce, napiš je do závorky za jméno tabulky.", "To fill only some columns, list them in parentheses after the table name.")


func _bind_returning(plan: ChangePlan, node: Dictionary, names: Binder.Names) -> void:
	plan.scope = names.values
	if not node.returning.is_empty() and not rt._failed:
		var bound := binder.returning(node.returning, names)
		plan.outputs = bound[0]
		plan.columns = bound[1]


func _bind_upsert(plan: ChangePlan, node: Dictionary, names: Binder.Names) -> void:
	var table := plan.table
	plan.upsert = {"any": node.target.is_empty(), "nothing": node.nothing, "unique": null}
	if not node.target.is_empty():
		var wanted: Array = []
		for item in node.target:
			wanted.append(_column_index(table, item))
			if rt._failed:
				return
		var fits: Array = table.uniques.filter(func(unique): return unique.columns.size() == wanted.size() and unique.columns.all(func(i): return i in wanted))
		if not fits.is_empty():
			plan.upsert.unique = fits[0]
		elif wanted != [table.rowid_column]:
			Errors.at(rt, node.target[0], "ON CONFLICT clause does not match any PRIMARY KEY or UNIQUE constraint",
				"Sloupce za ON CONFLICT nemají PRIMARY KEY ani UNIQUE.", "The columns after ON CONFLICT have no PRIMARY KEY or UNIQUE.",
				"Doplň UNIQUE do CREATE TABLE.", "Add UNIQUE in CREATE TABLE.")
			return
	if node.nothing:
		return
	binder.add_table(names, table, "excluded").qualified_only = true
	_bind_sets(plan, node.sets, names)
	if node.where != null:
		plan.filters = [binder.expr(node.where, names)]


func _bind_sets(plan: ChangePlan, sets: Array, names: Binder.Names) -> void:
	for item in sets:
		var values: Array = binder.row_values(item.value, item.names.size(), names) if item.has("names") else [binder.expr(item.value, names)]
		var columns: Array = item.names if item.has("names") else [item]
		for i in columns.size():
			var index := _column_index(plan.table, columns[i]) if not rt._failed else -1
			if rt._failed:
				return
			plan.sets.append([index, values[i]])
			plan.changed[index] = true


func _bind_change(node: Dictionary, outer: Binder.Names = null) -> ChangePlan:
	var plan := ChangePlan.new()
	plan.kind = UPDATED if node.k == "update" else DELETED
	plan.place = node
	plan.policy = node.policy
	plan.table = _writable(node)
	if rt._failed:
		return plan
	var names := binder.names_of(plan.table, node.alias, outer)
	names.with = Binder.with_level(node.get("with", []), outer)
	if plan.kind == UPDATED and not node.from.is_empty():
		_bind_update_from(plan, node, outer, names)
		return plan
	if plan.kind == UPDATED:
		_bind_sets(plan, node.sets, names)
	if node.where != null and not rt._failed:
		for part in Binder._conjuncts(node.where):
			plan.filters.append(binder.expr(part, names))
	_bind_returning(plan, node, names)
	return plan


## UPDATE … FROM je dotaz nad tabulkami za FROM, ke kterým se nakonec přidá měněná tabulka. RETURNING vidí jen ji.
func _bind_update_from(plan: ChangePlan, node: Dictionary, outer: Binder.Names, names: Binder.Names) -> void:
	var bound := binder.update_from(node, plan.table, outer, names.with)
	plan.matching = bound[0]
	_bind_sets(plan, node.sets, bound[1])
	for pair in plan.sets:
		plan.matching.cores[0].outputs.append(pair[1])
	_bind_returning(plan, node, names)


# ---------------------------------------------------------------- provedení

func _run_step(plan: RefCounted) -> void:
	if plan is QueryPlan:
		plan.select.execute(rt)
	else:
		_run_change(plan)


func run_query(node: Dictionary) -> void:
	var plan := binder.select(node, null)
	if rt._failed:
		return
	var rows := plan.execute(rt)
	if not rt._failed:
		publish(plan.columns, rows)


## Řádky z RETURNING se ukážou, až když sedí i cizí klíče.
func run_data(node: Dictionary) -> void:
	var mark := db.journal.size()
	var plan := _bind_step(node, null) as ChangePlan
	if rt._failed:
		return
	var returned := _run_change(plan)
	_place = node
	if not rt._failed:
		check_foreign(mark)
	if not rt._failed and not plan.outputs.is_empty():
		publish(plan.columns, returned)


## Provede změnu a vrátí řádky pro RETURNING.
func _run_change(plan: ChangePlan) -> Array:
	var outer := _policy
	var policy := outer if not outer.is_empty() and plan.kind != DELETED else plan.policy
	_policy = policy
	var outer_count := _count
	_count = 0
	var returned: Array = []
	if plan.kind == "INSERT":
		_run_insert(plan, policy, returned)
	else:
		_run_update(plan, policy, returned)
	db.run.changes = _count
	_count = outer_count
	_policy = outer
	return returned


## Započítá změněný řádek a případně ho přidá do výsledku RETURNING.
func _return_row(plan: ChangePlan, row: Array, returned: Array) -> void:
	if row.is_empty() or rt._failed:
		return
	_count += 1
	if plan.outputs.is_empty():
		return
	plan.scope.rows[0] = row
	returned.append(plan.outputs.map(func(output): return output.eval(rt)))


func _run_insert(plan: ChangePlan, policy: String, returned: Array) -> void:
	var table := plan.table
	var rows: Array = plan.source.execute(rt) if plan.source != null else [[]]
	var origin := {}
	if table.is_game and table.key == "actions":
		origin = {"place": plan.place, "count": 0, "many": false, "joined": false, "recursive": false, "query": plan.is_query}
		if plan.is_query:
			plan.source.describe(rt, origin)
	var guard := guard_of(table)
	for values: Array in rows:
		if not rt.tick():
			return
		var row: Array = []
		for index in table.columns.size():
			row.append(values[plan.from[index]] if plan.from[index] >= 0 else default_of(guard, index))
		row.append(values[plan.from[-1]] if plan.from[-1] >= 0 else null)
		var added := insert_row(table, row, policy, plan.upsert)
		if rt._failed:
			return
		if not added.is_empty() and not origin.is_empty():
			origin.count += 1
			game.origins[added.back()] = origin
		if added.is_empty() and _conflict != null:
			added = _resolve_conflict(plan, row)
		_return_row(plan, added, returned)


## ON CONFLICT DO UPDATE: excluded je řádek, který se nevešel.
func _resolve_conflict(plan: ChangePlan, candidate: Array) -> Array:
	var id: int = _conflict
	_conflict = null
	plan.scope.rows = [plan.table.rows[id], candidate]
	if not plan.filters.is_empty() and not plan.filters[0].truth(rt):
		return []
	# Triggery změny z UPSERTu chybu nikdy nepřeskakují, ani když v nich stojí OR IGNORE.
	var outer := _policy
	_policy = "ABORT"
	var changed := _apply_sets(plan, id, "ABORT")
	_policy = outer
	return changed


func _apply_sets(plan: ChangePlan, id: int, policy: String) -> Array:
	var fresh: Array = plan.table.rows[id].duplicate()
	for pair in plan.sets:
		fresh[pair[0]] = pair[1].eval(rt)
	return change_row(plan.table, id, fresh, plan.changed, policy) if not rt._failed else []


## UPDATE a DELETE: nejdřív vybere řádky, pak je po jednom mění.
func _run_update(plan: ChangePlan, policy: String, returned: Array) -> void:
	if plan.matching != null:
		_run_update_from(plan, policy, returned)
		return
	var table := plan.table
	var found: Array = []
	plan.scope.rows = [[]]
	for row: Array in table.list(rt):
		if not rt.tick():
			return
		plan.scope.rows[0] = row
		if plan.filters.all(func(condition): return condition.truth(rt)):
			found.append(row.back())
	for id: int in found:
		if not rt.tick():
			return
		if not table.rows.has(id):
			continue
		var row: Array = table.rows[id]
		plan.scope.rows[0] = row
		if plan.kind == UPDATED:
			_return_row(plan, _apply_sets(plan, id, policy), returned)
		elif delete_row(table, id):
			_return_row(plan, row, returned)
		if rt._failed:
			return


## Sedí-li na řádek víc řádků z FROM, platí jako v SQLite poslední.
func _run_update_from(plan: ChangePlan, policy: String, returned: Array) -> void:
	var values := {}
	for found: Array in plan.matching.execute(rt):
		values[found[0]] = found
	var ids := values.keys()
	ids.sort()
	plan.scope.rows = [[]]
	for id: int in ids:
		if not rt.tick():
			return
		if not plan.table.rows.has(id):
			continue
		var fresh: Array = plan.table.rows[id].duplicate()
		for i in plan.sets.size():
			fresh[plan.sets[i][0]] = values[id][i + 1]
		_return_row(plan, change_row(plan.table, id, fresh, plan.changed, policy), returned)
		if rt._failed:
			return


# ---------------------------------------------------------------- výpis

## Vypíše výsledek jako sqlite3 a zapamatuje si ho pro hru.
func publish(columns: Array, rows: Array) -> void:
	result_columns = columns.map(func(column): return column.name)
	result_rows = rows
	for row: Array in rows:
		if not rt.tick():
			return
		rt.write("|".join(row.map(printed)) + "\n")


static func printed(value: Variant) -> String:
	if value == null:
		return "NULL"
	if not value is String:
		return Values.to_text(value)
	# Řídicí znaky vypisuje sqlite3 jako ^A.
	var out := ""
	var from := 0
	for i in value.length():
		var c: int = value.unicode_at(i)
		if c < 32 and c != 9 and c != 10:
			out += value.substr(from, i - from) + "^" + String.chr(c + 64)
			from = i + 1
	return out + value.substr(from) if from > 0 else value

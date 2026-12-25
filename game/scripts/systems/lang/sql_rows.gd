extends RefCounted
## Změny řádků: omezení tabulek, cizí klíče a triggery. Příkazy nad tím stojí v sql_statements.gd.

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Numbers = preload("res://scripts/systems/lang/sql_numbers.gd")
const Errors = preload("res://scripts/systems/lang/sql_errors.gd")
const Expr = preload("res://scripts/systems/lang/sql_expr.gd")
const Table = preload("res://scripts/systems/lang/sql_table.gd")
const Database = preload("res://scripts/systems/lang/sql_database.gd")
const Binder = preload("res://scripts/systems/lang/sql_binder.gd")

enum { FITS, SKIP }
const THREAD_COST := 1000          ## založení vlákna trvá asi jako tisíc jednotek práce
const FRESH_STACK := 16            ## po kolika vnořených triggerech a kaskádách je potřeba nový zásobník GDScriptu


## Připravené podmínky CHECK a výchozí hodnoty tabulky.
class Guard extends RefCounted:
	var version := -1
	var table: Table
	var scope: Expr.Scope
	var checks: Array = []         ## [výraz, text]
	var defaults: Array = []       ## Expr nebo null


## Cizí klíč s vyhledanými sloupci.
class Link extends RefCounted:
	var child: Table
	var columns: Array
	var parent: Table
	var parent_columns: Array = []
	var unique: Table.Unique       ## null = rodič se hledá podle rowid
	var key: Table.ForeignKey
	var exception := ""


var rt: Runtime
var db: Database
var binder: Binder
var _place := {}                   ## právě prováděný příkaz; na něj ukážou chyby
var _policy := ""                  ## INSERT OR … okolního příkazu platí i uvnitř triggerů
var _active: Array = []            ## jména běžících triggerů
var _guards := {}
var _links: Array[Link] = []
var _links_version := -1
var _conflict: Variant = null      ## rowid řádku, na který narazil UPSERT; insert_row pak vrátí prázdné pole


## Doplní potomek: provede připravený příkaz z těla triggeru.
func _run_step(_plan: RefCounted) -> void:
	pass


func _bind_step(_node: Dictionary, _names: Binder.Names) -> RefCounted:
	return null


func fail(exception: String, cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	Errors.at(rt, _place, exception, cs, en, hint_cs, hint_en)


# ---------------------------------------------------------------- řádky

## Vloží řádek a vrátí ho, nebo prázdné pole, když se přeskočil. Za sloupci má row zadané rowid nebo null.
func insert_row(table: Table, row: Array, policy: String, upsert: Dictionary = {}) -> Array:
	if not _charge_row(table):
		return []
	var guard := guard_of(table)
	var id: Variant = _fit_types(table, row)
	if rt._failed:
		return []
	if _has_trigger(table, "INSERT", "BEFORE"):
		var shown := row.duplicate()
		_set_rowid(table, shown, id if id != null else -1)
		if not fire(table, "INSERT", "BEFORE", [shown]):
			return []
	if id == null:
		id = table.next_rowid()
		if id == Numbers.INT_MIN:
			fail("database or disk is full", "Tabulce %s došla čísla řádků." % table.name, "The table %s ran out of row numbers." % table.name)
			return []
	_set_rowid(table, row, id)
	db.use_number(table, id)
	if _check(table, guard, row, policy, null, upsert) != FITS:
		return []
	db.insert(table, row)
	db.run.last_rowid = id
	_trace_row(table, row)
	fire(table, "INSERT", "AFTER", [row])
	return row if not rt._failed else []


## Změní řádek a vrátí nový. changed (pole nebo slovník) jsou čísla změněných sloupců, za sloupci je případně nové rowid.
func change_row(table: Table, id: int, fresh: Array, changed: Variant, policy: String) -> Array:
	if not _charge_row(table):
		return []
	var new_id: Variant = _fit_types(table, fresh)
	if new_id == null and not rt._failed:
		fail("datatype mismatch", "Číslo řádku nemůže být NULL.", "The row number cannot be NULL.")
	if rt._failed:
		return []
	_set_rowid(table, fresh, new_id)
	var before: Array = table.rows[id]
	if not fire(table, "UPDATE", "BEFORE", [fresh, before], changed) or not table.rows.has(id):
		return []
	# Trigger BEFORE mohl řádek mezitím změnit; příkaz přepíše jen svoje sloupce.
	var old: Array = table.rows[id]
	for i in table.columns.size():
		if not i in changed:
			fresh[i] = old[i]
	if _check(table, guard_of(table), fresh, policy, id, {}) != FITS or not table.rows.has(id):
		return []
	db.change(table, id, fresh)
	_trace_change(table, fresh, changed)
	_follow(table, old, fresh)
	fire(table, "UPDATE", "AFTER", [fresh, before], changed)
	return fresh if not rt._failed else []


func delete_row(table: Table, id: int, with_triggers := true) -> bool:
	if not table.rows.has(id) or not _charge_row(table):
		return false
	var before: Array = table.rows[id]  # OLD zůstává, i když řádek mezitím změní trigger BEFORE
	if with_triggers and (not fire(table, "DELETE", "BEFORE", [before]) or not table.rows.has(id)):
		return false
	var row: Array = table.rows[id]
	db.remove(table, id)
	_follow(table, row, [])
	if with_triggers:
		fire(table, "DELETE", "AFTER", [before])
	return not rt._failed


## Práce s jedním řádkem roste s počtem sloupců, omezení, triggerů a odkazů.
func _charge_row(table: Table) -> bool:
	return Errors.charge(rt, table.columns.size() * 6 + table.uniques.size() * 32 + (db.triggers.size() + _all_links().size()) * 12)


## Převede hodnoty podle typů sloupců a vrátí zadané rowid (null = doplní se samo).
func _fit_types(table: Table, row: Array) -> Variant:
	for i in table.columns.size():
		row[i] = Values.store(row[i], table.columns[i].affinity)
	var at := table.rowid_column if table.rowid_column >= 0 else table.columns.size()
	var id: Variant = Values.store(row[at], Values.AFF_INTEGER)
	if id != null and not id is int:
		var name: String = table.columns[at].name if table.rowid_column >= 0 else "rowid"
		fail("datatype mismatch", "Do sloupce %s patří jen celé číslo." % name, "The column %s only takes whole numbers." % name)
		return null
	return id


static func _set_rowid(table: Table, row: Array, id: int) -> void:
	row[-1] = id
	if table.rowid_column >= 0:
		row[table.rowid_column] = id


# ---------------------------------------------------------------- omezení

func guard_of(table: Table) -> Guard:
	var guard: Guard = _guards.get(table.key)
	if guard != null and guard.table == table and guard.version == db.version:
		return guard
	guard = Guard.new()
	guard.table = table
	guard.version = db.version
	var names := binder.names_of(table)
	guard.scope = names.values
	for check in table.checks:
		guard.checks.append([binder.expr(check.expr, names), check.text])
	for i in table.columns.size():
		var value: Variant = table.columns[i].default if i != table.rowid_column else null
		guard.defaults.append(binder.expr(value, Binder.Names.new()) if value != null else null)
	_guards[table.key] = guard
	return guard


func default_of(guard: Guard, index: int) -> Variant:
	return guard.defaults[index].eval(rt) if guard.defaults[index] != null else null


## except je rowid měněného řádku, u nového null.
func _check(table: Table, guard: Guard, row: Array, policy: String, except: Variant, upsert: Dictionary) -> int:
	for i in table.columns.size():
		var column := table.columns[i]
		if row[i] != null or not column.not_null:
			continue
		if policy == "REPLACE":
			row[i] = Values.store(default_of(guard, i), column.affinity)
			if row[i] != null:
				continue
		if policy == "IGNORE":
			return SKIP
		fail("NOT NULL constraint failed: %s.%s" % [table.name, column.name], "Sloupec %s nesmí být prázdný." % column.name,
			"The column %s cannot be empty." % column.name, "Doplň jeho hodnotu.", "Give it a value.")
		return SKIP
	guard.scope.rows = [row]
	for check: Array in guard.checks:
		var value: Variant = check[0].eval(rt)
		if value != null and Values.truth(value) == 0:
			if policy != "IGNORE":
				fail("CHECK constraint failed: %s" % check[1], "Řádek nesplňuje podmínku CHECK tabulky %s." % table.name,
					"The row breaks a CHECK condition of the table %s." % table.name)
			return SKIP
		if rt._failed:
			return SKIP
	return _check_unique(table, row, policy, except, upsert)


func _check_unique(table: Table, row: Array, policy: String, except: Variant, upsert: Dictionary) -> int:
	# Pořadí je jako v SQLite: rowid, pak omezení od nejnovějšího. UPSERT se ptá nejdřív na své sloupce.
	var order: Array = [null] + table.uniques
	order.reverse()
	order.insert(0, order.pop_back())
	if not upsert.is_empty() and not upsert.any:
		order.erase(upsert.unique)
		order.insert(0, upsert.unique)
	for unique: Table.Unique in order:
		var found: Variant = null
		if unique == null:
			if row.back() != except and table.rows.has(row.back()):
				found = row.back()
		else:
			found = table.conflict(unique, row, except)
		if found == null:
			continue
		if not upsert.is_empty() and (upsert.any or upsert.unique == unique):
			_conflict = found if not upsert.nothing else null
			return SKIP
		if policy == "IGNORE":
			return SKIP
		if policy == "REPLACE":
			delete_row(table, found, false)
			if rt._failed:
				return SKIP
			continue
		_not_unique(table, unique, row)
		return SKIP
	return FITS


func _not_unique(table: Table, unique: Table.Unique, row: Array) -> void:
	var columns: Array = unique.columns if unique != null else ([table.rowid_column] if table.rowid_column >= 0 else [])
	var names: Array = columns.map(func(i): return table.columns[i].name) if not columns.is_empty() else ["rowid"]
	var values: Array = columns.map(func(i): return shown(row[i])) if not columns.is_empty() else [str(row.back())]
	fail("UNIQUE constraint failed: %s" % ", ".join(names.map(func(name): return "%s.%s" % [table.name, name])),
		"V tabulce %s už řádek s %s = %s je." % [table.name, ", ".join(names), ", ".join(values)],
		"The table %s already has a row with %s = %s." % [table.name, ", ".join(names), ", ".join(values)],
		"Dej mu jinou hodnotu, nebo použij INSERT OR IGNORE či ON CONFLICT.", "Use another value, or INSERT OR IGNORE or ON CONFLICT.")


## Hodnota tak, jak by se napsala do skriptu.
static func shown(value: Variant) -> String:
	if value is String:
		return "'%s'" % value.left(40).replace("'", "''")
	return "NULL" if value == null else Values.to_text(value)


# ---------------------------------------------------------------- cizí klíče

func _all_links() -> Array[Link]:
	if _links_version == db.version:
		return _links
	_links_version = db.version
	_links = []
	for table: Table in db.tables.values():
		for key: Table.ForeignKey in table.foreign:
			_links.append(_make_link(table, key))
	return _links


func _make_link(table: Table, key: Table.ForeignKey) -> Link:
	var link := Link.new()
	link.child = table
	link.key = key
	link.columns = key.columns
	link.parent = db.tables.get(Values.lower_ascii(key.parent))
	if link.parent == null:
		link.exception = "no such table: %s" % key.parent
		return link
	if key.parent_columns.is_empty():
		for unique: Table.Unique in link.parent.uniques:
			if unique.primary:
				link.unique = unique
				link.parent_columns = unique.columns
		if link.unique == null and link.parent.rowid_column >= 0:
			link.parent_columns = [link.parent.rowid_column]
	else:
		link.parent_columns = key.parent_columns.map(func(name): return link.parent.find(Values.lower_ascii(name)))
		for unique: Table.Unique in link.parent.uniques:
			if unique.columns.size() == link.parent_columns.size() and unique.columns.all(func(i): return i in link.parent_columns):
				link.unique = unique
	var by_rowid := link.parent.rowid_column >= 0 and link.parent_columns == [link.parent.rowid_column]
	if link.parent_columns.size() != link.columns.size() or (link.unique == null and not by_rowid):
		link.exception = "foreign key mismatch - \"%s\" referencing \"%s\"" % [table.name, link.parent.name]
	return link


func _usable(link: Link) -> bool:
	if link.exception.is_empty():
		return true
	if link.parent == null:
		fail(link.exception, "Tabulka %s odkazuje na %s, která neexistuje." % [link.child.name, link.key.parent],
			"The table %s references %s, which does not exist." % [link.child.name, link.key.parent], "Vytvoř ji přes CREATE TABLE.", "Create it with CREATE TABLE.")
	else:
		fail(link.exception, "Odkaz do tabulky %s musí mířit na PRIMARY KEY nebo UNIQUE sloupec." % link.parent.name,
			"A reference into the table %s must point to a PRIMARY KEY or UNIQUE column." % link.parent.name)
	return false


## Hodnoty odkazu, nebo prázdné pole, když je některá NULL (pak odkaz neplatí).
static func _reference(row: Array, columns: Array) -> Array:
	var out := columns.map(func(i): return row[i])
	return [] if out.has(null) else out


func _parent_exists(link: Link, values: Array) -> bool:
	var wanted: Array = []
	for i in values.size():
		wanted.append(Values.store(values[i], link.parent.columns[link.parent_columns[i]].affinity))
	if link.unique == null:
		return wanted[0] is int and link.parent.rows.has(wanted[0])
	var key: Array = []
	for index in link.unique.columns:
		key.append(Values.key(wanted[link.parent_columns.find(index)], link.parent.columns[index].coll))
	return link.unique.map.has(key)


func _children(link: Link, parent_row: Array) -> Array:
	var values := _reference(parent_row, link.parent_columns)
	if values.is_empty() or not _usable(link):
		return []
	if not Errors.charge(rt, link.child.size() * 16):
		return []
	var out: Array = []
	for row: Array in link.child.list():
		var same := true
		for i in values.size():
			var column: Table.Column = link.parent.columns[link.parent_columns[i]]
			var value: Variant = Values.store(row[link.columns[i]], column.affinity)
			if value == null or Values.compare(value, values[i], column.coll) != 0:
				same = false
				break
		if same:
			out.append(row)
	return out


## Odkazy na tabulku, jejichž klíč se změnou řádku mění. Prázdné fresh = řádek se maže.
func _touched_links(table: Table, old: Array, fresh: Array) -> Array:
	return _all_links().filter(func(link):
		if link.parent != table or not link.exception.is_empty():
			return false
		return fresh.is_empty() or link.parent_columns.any(func(i): return typeof(old[i]) != typeof(fresh[i]) or old[i] != fresh[i]))


func _still_used(link: Link) -> void:
	fail("FOREIGN KEY constraint failed", "Na řádek tabulky %s ještě odkazuje tabulka %s." % [link.parent.name, link.child.name],
		"The table %s still references that row of %s." % [link.child.name, link.parent.name],
		"Nejdřív smaž nebo změň řádky v %s, případně přidej k odkazu ON DELETE CASCADE." % link.child.name,
		"First delete or change the rows in %s, or add ON DELETE CASCADE to the reference." % link.child.name)


## RESTRICT, CASCADE, SET NULL a SET DEFAULT, stejně jako v SQLite od nejnovějšího odkazu.
func _follow(table: Table, old: Array, fresh: Array) -> void:
	var links := _touched_links(table, old, fresh)
	links.reverse()
	for link: Link in links:
		var action := link.key.on_delete if fresh.is_empty() else link.key.on_update
		if action == "RESTRICT" and not _children(link, old).is_empty():
			_still_used(link)
		if rt._failed:
			return
		if action in ["NO ACTION", "RESTRICT"]:
			continue
		if not rt.enter_function("ON DELETE" if fresh.is_empty() else "ON UPDATE"):
			return
		var outer := _policy
		_policy = "" if action == "CASCADE" and fresh.is_empty() else "ABORT"  # smazání žádné OR … nemá
		_nested(_follow_link.bind(link, action, old, fresh))
		_policy = outer
		rt.leave_function()


func _follow_link(link: Link, action: String, old: Array, fresh: Array) -> void:
	for row: Array in _children(link, old):
		if rt._failed or not rt.tick():
			break
		if action == "CASCADE" and fresh.is_empty():
			delete_row(link.child, row.back())
			continue
		var changed: Array = (link.child.rows.get(row.back(), row) as Array).duplicate()
		for i in link.columns.size():
			var at: int = link.columns[i]
			if action == "CASCADE":
				changed[at] = fresh[link.parent_columns[i]]
			else:
				changed[at] = default_of(guard_of(link.child), at) if action == "SET DEFAULT" else null
		if link.child.rows.has(row.back()):
			change_row(link.child, row.back(), changed, link.columns, "")


## Změny, které vyvolala jiná změna.
func _nested(work: Callable) -> void:
	if rt._stack.size() % FRESH_STACK == 0 and Errors.charge(rt, THREAD_COST):
		Runtime.on_fresh_stack(work)
	else:
		work.call()


## Na konci příkazu musí všechny změněné odkazy mířit na existující řádek.
func check_foreign(mark: int) -> void:
	var links := _all_links()
	if links.is_empty():
		return
	var used := {}                 ## odkaz -> hodnoty, na které se z něj ještě odkazuje
	for at in range(mark, db.journal.size()):
		var entry: Array = db.journal[at]
		if entry[0] in [Database.SCHEMA, Database.SEQUENCE]:
			continue
		if not Errors.charge(rt, links.size() * 24):
			return
		var table: Table = entry[1]
		var row: Array = table.rows.get(entry[2] if entry[0] == Database.ADDED else entry[2].back(), [])
		for link in links:
			if link.child == table and not row.is_empty() and _usable(link):
				var values := _reference(row, link.columns)
				if not values.is_empty() and not _parent_exists(link, values):
					_no_parent(link, values)
			if link.parent == table and entry[0] != Database.ADDED and _usable(link):
				var values := _reference(entry[2], link.parent_columns)
				if values.is_empty() or _parent_exists(link, values):
					continue
				if not used.has(link):
					used[link] = _used_values(link)
				if used[link].has(_link_key(link, values)):
					_still_used(link)


## Všechny hodnoty odkazu v tabulce, která odkazuje.
func _used_values(link: Link) -> Dictionary:
	var out := {}
	if Errors.charge(rt, link.child.size() * (16 + link.columns.size() * 8)):
		for row: Array in link.child.list():
			var values := _reference(row, link.columns)
			if not values.is_empty():
				out[_link_key(link, values)] = true
	return out


## Hodnoty odkazu převedené na typy a porovnávání sloupců, na které míří.
static func _link_key(link: Link, values: Array) -> Array:
	var out: Array = []
	for i in values.size():
		var column: Table.Column = link.parent.columns[link.parent_columns[i]]
		out.append(Values.key(Values.store(values[i], column.affinity), column.coll))
	return out


func _no_parent(link: Link, values: Array) -> void:
	var names := ", ".join(link.parent_columns.map(func(i): return link.parent.columns[i].name))
	var text := ", ".join(values.map(shown))
	fail("FOREIGN KEY constraint failed", "Tabulka %s nemá řádek s %s = %s, na který %s odkazuje." % [link.parent.name, names, text, link.child.name],
		"The table %s has no row with %s = %s that %s references." % [link.parent.name, names, text, link.child.name],
		"Nejdřív vlož řádek do %s." % link.parent.name, "Insert the row into %s first." % link.parent.name)


# ---------------------------------------------------------------- triggery

func _has_trigger(table: Table, event: String, time: String) -> bool:
	return db.triggers.any(func(trigger): return trigger.on == table.key and trigger.event == event and trigger.time == time)


## Spustí triggery. rows je [NEW], [OLD] nebo [NEW, OLD]. false = řádek se má přeskočit nebo nastala chyba.
func fire(table: Table, event: String, time: String, rows: Array, changed: Variant = []) -> bool:
	if rt._failed:
		return false
	var all := db.triggers
	# Stejně jako SQLite spouští nejdřív nejnovější trigger.
	for i in range(all.size() - 1, -1, -1):
		var trigger: Dictionary = all[i]
		if trigger.on != table.key or trigger.event != event or trigger.time != time or trigger.key in _active:
			continue
		if not trigger.of_columns.is_empty() and not trigger.of_columns.any(func(column): return column in changed):
			continue
		if not _run_trigger(trigger, table, rows):
			return false
	return true


func _run_trigger(trigger: Dictionary, table: Table, rows: Array) -> bool:
	var outer := _place
	var plan := _trigger_plan(trigger, table)
	if rt._failed:
		return false
	plan.scope.rows = rows
	if plan.when != null:
		# Podmínka se ptá znovu pro každý řádek, i když se její vnořený dotaz v jednom příkazu počítá jen jednou.
		var serial := db.run.begin()
		var fires: bool = plan.when.truth(rt)
		db.run.serial = serial
		if not fires:
			return not rt._failed
	if not rt.enter_function("trigger " + trigger.name):
		return false
	_active.append(trigger.key)
	var kept := [db.run.changes, db.run.last_rowid]
	_nested(_run_body.bind(trigger, plan))
	db.run.changes = kept[0]
	db.run.last_rowid = kept[1]
	_active.pop_back()
	rt.leave_function()
	if rt._failed:
		if rt._exception == Expr.Raise.IGNORE:
			rt.catch_error()
			_place = outer
		return false
	_place = outer
	rt._line = outer.get("line", rt._line)
	return true


func _run_body(trigger: Dictionary, plan: Dictionary) -> void:
	for i in plan.steps.size():
		_place = trigger.body[i]
		rt.trace_statement(_place.line)
		if not rt.tick():
			return
		var serial := db.run.begin()
		_run_step(plan.steps[i])
		db.run.serial = serial
		if rt._failed:
			return


func _trigger_plan(trigger: Dictionary, table: Table) -> Dictionary:
	if trigger.has("plan") and trigger.plan.version == db.version:
		return trigger.plan
	var names := Binder.Names.new()
	names.constant = true
	for word in {"INSERT": ["NEW"], "DELETE": ["OLD"], "UPDATE": ["NEW", "OLD"]}[trigger.event]:
		binder.add_table(names, table, word).qualified_only = true
	var plan := {"version": db.version, "scope": names.values, "when": null, "steps": []}
	if trigger.when != null:
		_place = trigger.when
		plan.when = binder.expr(trigger.when, names)
	for step in trigger.body:
		if rt._failed:
			break
		_place = step
		plan.steps.append(_bind_step(step, names))
	if not rt._failed:
		trigger.plan = plan
	return plan


# ---------------------------------------------------------------- záznam pro krokování

func _traced() -> bool:
	return rt._trace.size() < rt._trace_limit


func _trace_row(table: Table, row: Array) -> void:
	if _traced():
		rt.trace_variable("%s[%d]" % [table.name, row.back()], rt.say("řádek", "row"), ", ".join(row.slice(0, -1).map(shown)), true)


func _trace_change(table: Table, row: Array, changed: Variant) -> void:
	if not _traced():
		return
	var name := table.name if table.size() == 1 else "%s[%d]" % [table.name, row.back()]
	for index in changed:
		if index < table.columns.size():
			rt.trace_variable("%s.%s" % [name, table.columns[index].name], Values.type_name(row[index]), shown(row[index]), false)

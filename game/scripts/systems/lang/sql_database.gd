extends RefCounted
## Tabulky, pohledy a triggery jednoho běhu a záznam změn, podle kterého se vrátí nepovedený příkaz nebo ROLLBACK.

const Table = preload("res://scripts/systems/lang/sql_table.gd")
const Expr = preload("res://scripts/systems/lang/sql_expr.gd")

enum { ADDED, REMOVED, CHANGED, SCHEMA, SEQUENCE }

var tables := {}                   ## klíč (malá písmena) -> Table
var views := {}                    ## klíč -> příkaz CREATE VIEW
var indexes := {}                  ## klíč -> {name, table, unique}
var triggers: Array = []           ## příkazy CREATE TRIGGER
var version := 0                   ## mění se s každou změnou schématu; podle ní se poznají zastaralé plány triggerů
var journal: Array = []            ## [druh, tabulka, řádek před změnou nebo rowid, sekvence]
var transaction := -1              ## délka záznamu při BEGIN
var changes := 0                   ## kolik řádků změnil poslední INSERT, UPDATE nebo DELETE
var last_rowid := 0
var run := Expr.Run.new()          ## společné všem plánům, i těm uloženým u triggerů


func has_name(key: String) -> bool:
	return tables.has(key) or views.has(key)


# ---------------------------------------------------------------- řádky

func insert(table: Table, row: Array) -> void:
	use_number(table, row.back())
	_add(table, row)


func _add(table: Table, row: Array) -> void:
	journal.append([ADDED, table, row.back(), table.sequence])
	table.put(row)


func remove(table: Table, id: int) -> void:
	journal.append([REMOVED, table, table.rows[id], table.sequence])
	table.erase(id)


func change(table: Table, id: int, row: Array) -> void:
	if row.back() != id:
		remove(table, id)
		_add(table, row)
		return
	journal.append([CHANGED, table, table.rows[id], table.sequence])
	table.put(row)


## AUTOINCREMENT číslo řádku spotřebuje, i když se řádek nakonec přeskočí.
func use_number(table: Table, id: int) -> void:
	if table.autoincrement and id > table.sequence:
		journal.append([SEQUENCE, table, null, table.sequence])
		table.sequence = id


# ---------------------------------------------------------------- schéma

## Volá se před změnou tabulek, pohledů, indexů nebo triggerů.
func touch_schema() -> void:
	journal.append([SCHEMA, tables.duplicate(), views.duplicate(), indexes.duplicate(), triggers.duplicate(),
		tables.values().map(func(table): return [table, table.uniques])])
	version += 1


# ---------------------------------------------------------------- vrácení změn

func rewind(mark: int) -> void:
	while journal.size() > mark:
		var entry: Array = journal.pop_back()
		match entry[0]:
			ADDED:
				entry[1].erase(entry[2])
			REMOVED, CHANGED:
				entry[1].put(entry[2])
			SCHEMA:
				tables = entry[1]
				views = entry[2]
				indexes = entry[3]
				triggers = entry[4]
				for pair in entry[5]:
					pair[0].uniques = pair[1]
				version += 1
				continue
		entry[1].sequence = entry[3]


## Konec příkazu mimo transakci: změny už vrátit nejde.
func settle() -> void:
	if transaction < 0:
		journal.clear()


## Kopie pro pomocníka: vlastní tabulky hráče s obsahem, triggery a pohledy.
func copy_for_familiar() -> RefCounted:
	var out = get_script().new()
	for key in tables:
		if not tables[key].is_game:
			out.tables[key] = tables[key].copy()
	out.views = views.duplicate()
	out.triggers = triggers.map(func(trigger):
		var fresh: Dictionary = trigger.duplicate()
		fresh.erase("plan")
		return fresh)
	return out

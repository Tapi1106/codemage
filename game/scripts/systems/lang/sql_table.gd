extends RefCounted
## Tabulka v paměti. Řádek je pole hodnot a za posledním sloupcem má číslo řádku (rowid). Změněný řádek je vždy nové
## pole, takže rozečtené výsledky a záznam pro vrácení změn zůstanou v pořádku.

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Errors = preload("res://scripts/systems/lang/sql_errors.gd")


class Column extends RefCounted:
	var name: String
	var key: String
	var type := ""
	var affinity := Values.AFF_BLOB
	var coll := "BINARY"
	var not_null := false
	var default: Variant = null    ## strom výrazu
	var primary := 0               ## kolikátý v primárním klíči


## PRIMARY KEY nebo UNIQUE. Slovník drží klíč -> rowid, aby kontrola nemusela procházet tabulku.
class Unique extends RefCounted:
	var name := ""
	var columns: Array = []
	var primary := false
	var map := {}


class ForeignKey extends RefCounted:
	var columns: Array = []
	var parent: String
	var parent_columns: Array = []      ## jména; prázdné = primární klíč
	var on_delete := "NO ACTION"
	var on_update := "NO ACTION"
	var place := {}


var name: String
var key: String
var columns: Array[Column] = []
var rowid_column := -1             ## INTEGER PRIMARY KEY
var autoincrement := false
var uniques: Array = []
var checks: Array = []             ## {expr, text, name}
var foreign: Array = []
var rows := {}                     ## rowid -> řádek
var sequence := 0
var is_game := false               ## tabulka, kterou do kouzla dodala hra
var _order: Array = []             ## rowid vzestupně
var _list: Array = []
var _list_valid := false
var _positions := {}               ## klíč sloupce -> jeho pořadí


static func make_column(column_name: String, declared := "") -> Column:
	var column := Column.new()
	column.name = column_name
	column.key = Values.lower_ascii(column_name)
	column.type = declared
	column.affinity = Values.affinity_of(declared)
	return column


func find(column_key: String) -> int:
	while _positions.size() < columns.size():
		_positions[columns[_positions.size()].key] = _positions.size()
	return _positions.get(column_key, -1)


func column_names() -> Array:
	return columns.map(func(c): return c.name)


## Řádky podle rowid. Po každé změně tabulky se seznam skládá znovu, což stojí kroky.
func list(rt: Runtime = null) -> Array:
	if not _list_valid:
		if rt != null:
			Errors.charge(rt, _order.size())
		_list = _order.map(func(id): return rows[id])
		_list_valid = true
	return _list


func size() -> int:
	return _order.size()


func next_rowid() -> int:
	var last: int = _order.back() if not _order.is_empty() else 0
	return (maxi(last, sequence) if autoincrement else last) + 1


## Klíč řádku v omezení, null když je v něm NULL (ty se nikdy neshodují).
func key_of(unique: Unique, row: Array) -> Variant:
	var out := []
	for index in unique.columns:
		if row[index] == null:
			return null
		out.append(Values.key(row[index], columns[index].coll))
	return out


## Rowid jiného řádku, který má stejný klíč, nebo null.
func conflict(unique: Unique, row: Array, except: Variant) -> Variant:
	var at: Variant = key_of(unique, row)
	if at == null or not unique.map.has(at):
		return null
	var found: int = unique.map[at]
	return null if except != null and found == except else found


# ---------------------------------------------------------------- změny bez kontrol; zapisuje je sql_database.gd

func put(row: Array) -> void:
	var id: int = row.back()
	if not rows.has(id):
		if _order.is_empty() or id > _order.back():
			_order.append(id)
		else:
			_order.insert(_order.bsearch(id), id)
	else:
		_forget(rows[id])
	rows[id] = row
	for unique: Unique in uniques:
		var at: Variant = key_of(unique, row)
		if at != null:
			unique.map[at] = id
	_list_valid = false


func erase(id: int) -> void:
	_forget(rows[id])
	rows.erase(id)
	_order.remove_at(_order.bsearch(id))
	_list_valid = false


func _forget(row: Array) -> void:
	for unique: Unique in uniques:
		var at: Variant = key_of(unique, row)
		if at != null and unique.map.get(at) == row.back():
			unique.map.erase(at)


## Naplní slovník nového omezení. false = tabulka už obsahuje stejné hodnoty.
func build_index(unique: Unique) -> bool:
	for row: Array in list():
		var at: Variant = key_of(unique, row)
		if at == null:
			continue
		if unique.map.has(at):
			return false
		unique.map[at] = row.back()
	return true


## Kopie s vlastními řádky, volitelně s dalším sloupcem na konci.
func copy(extra: Column = null, value: Variant = null) -> RefCounted:
	var out = get_script().new()
	out.name = name
	out.key = key
	out.columns = columns.duplicate()
	out.rowid_column = rowid_column
	out.autoincrement = autoincrement
	out.checks = checks.duplicate()
	out.foreign = foreign.duplicate()
	out.sequence = sequence
	out.is_game = is_game
	if extra != null:
		out.columns.append(extra)
	for unique: Unique in uniques:
		var again := Unique.new()
		again.name = unique.name
		again.columns = unique.columns
		again.primary = unique.primary
		out.uniques.append(again)
	for row: Array in list():
		var fresh := row.duplicate()
		if extra != null:
			fresh.insert(fresh.size() - 1, value)
		out.put(fresh)
	return out

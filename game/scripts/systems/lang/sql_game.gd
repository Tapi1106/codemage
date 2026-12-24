extends RefCounted
## Tabulky hry pro vstupní body (kouzlo, sestavení, výbava, bossové, pomocník), provedení tabulky actions a výsledek pro hru.

const Runtime = preload("res://scripts/systems/lang/lang_runtime.gd")
const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Errors = preload("res://scripts/systems/lang/sql_errors.gd")
const Table = preload("res://scripts/systems/lang/sql_table.gd")
const Database = preload("res://scripts/systems/lang/sql_database.gd")

const READ_ONLY := ["me", "enemies", "world", "owl", "event", "tick", "player"]
## Tabulky každého vstupního bodu. Ostatní vstupní body s argumenty jsou kouzla bossů.
const ENTRIES := {
	"cast": ["me", "enemies", "world", "actions", "ticks", "finish"],
	"build": ["stats", "player"],
	"onHit": ["incoming", "me", "actions"],
	"onSpellIncoming": ["spell", "me", "actions"],
	"onCast": ["spell", "me", "actions"],
	"onDash": ["me", "actions"],
	"onTick": ["tick", "me", "actions"],
	"onEvent": ["event", "me", "actions"],
	"update": ["ticks", "finish", "owl", "enemies", "world", "state", "actions"],
	"on_finish": ["ticks", "finish", "owl", "enemies", "world", "state", "actions"],
}
const BOSS := ["spell"]
const COLUMNS := {
	"me": ["hp INTEGER", "max_hp INTEGER", "mana INTEGER", "max_mana INTEGER", "x REAL", "y REAL", "face_x REAL", "face_y REAL", "level INTEGER"],
	"enemies": ["id INTEGER", "hp INTEGER", "max_hp INTEGER", "x REAL", "y REAL", "distance REAL", "weakness TEXT", "is_boss INTEGER"],
	"world": ["time REAL"],
	"owl": ["x REAL", "y REAL"],
	"actions": ["action TEXT", "element TEXT", "power NUMERIC", "target INTEGER", "dx NUMERIC", "dy NUMERIC", "seconds NUMERIC", "reach NUMERIC", "text TEXT"],
	"ticks": ["n INTEGER"], "finish": ["n INTEGER"], "state": ["key TEXT", "value"],
	"stats": ["hp INTEGER", "speed INTEGER", "magic INTEGER", "mana INTEGER", "regen INTEGER"], "player": ["level INTEGER"],
	"incoming": ["amount INTEGER", "element TEXT", "critical INTEGER", "pierce INTEGER"],
	"spell": ["hit INTEGER", "damage INTEGER", "element TEXT", "target"],
	"tick": ["dt REAL"], "event": ["name TEXT"],
}
## Které volání hry musí mít hráč odemčené, aby v me byl daný sloupec.
const ME_API := {"hp": "Mage.hp", "max_hp": "Mage.maxHp", "mana": "Mage.mana", "max_mana": "Mage.maxMana", "x": "Mage.pos", "y": "Mage.pos",
	"face_x": "Mage.facing", "face_y": "Mage.facing", "level": "level"}
const ACTION_NAMES := ["shoot", "heal", "shield", "dash", "wait", "print", "summon", "recover_mana"]
const TARGETS := ["player", "guardian"]

var rt: Runtime
var db: Database
var entry: String
var args: Array
var origins := {}                  ## rowid v actions -> odkud řádek přišel
var _names: Array
var _place := {}


static func is_game_entry(name: String, given: Array) -> bool:
	return ENTRIES.has(name) or given.any(func(value): return value is int or value is float)


func _init(runtime: Runtime, database: Database, entry_name: String, given: Array) -> void:
	rt = runtime
	db = database
	entry = entry_name
	args = given
	_names = ENTRIES.get(entry, BOSS)


# ---------------------------------------------------------------- tabulky

func table_names() -> Array:
	return _names


## Založí tabulku hry při prvním použití, aby se hra neptala na nic, co skript nepotřebuje.
func provide(key: String, place: Dictionary) -> void:
	if not key in _names:
		return
	_place = place
	var rows: Array = []
	var columns: Array = COLUMNS[key]
	match key:
		"me":
			columns = columns.filter(func(column): return rt.api_available(ME_API[_name(column)]))
			if columns.is_empty():
				_locked("me", "Mage.hp")
				return
			rows = [_mage_row(columns)]
		"enemies": rows = _enemies()
		"world": rows = [[_number(rt.api_call("World.time", _world(), []))]]
		"owl":
			var at := _familiar_position()
			rows = [[_number(at.x), _number(at.y)]]
		"player": rows = [[rt.api_call("level", null, [])]]
		"stats": rows = [[0, 0, 0, 0, 0]]
		"tick": rows = [[_number(args[1] if args.size() > 1 else 0.0)]]
		"event": rows = [[_event_name()]]
		"incoming":
			var hit := _argument()
			rows = [[int(hit.get("amount", 0)), element_name(hit.get("element", 0)), int(bool(hit.get("critical", false))), int(bool(hit.get("pierce", false)))]]
		"spell":
			var spell := _argument()
			rows = [[int(bool(spell.get("hit", true))), int(spell.get("damage", 0)), element_name(spell.get("element", 0)),
				Values.from_game(spell.get("target", 0)) if ENTRIES.has(entry) else TARGETS[0]]]
	if not rt._failed:
		_build(key, columns, rows)


func _build(key: String, columns: Array, rows: Array) -> void:
	var table := Table.new()
	table.name = key
	table.key = key
	table.is_game = true
	for column: String in columns:
		table.columns.append(Table.make_column(_name(column), column.get_slice(" ", 1) if " " in column else ""))
	if key == "state":
		var unique := Table.Unique.new()
		unique.columns = [0]
		unique.primary = true
		table.columns[0].primary = 1
		table.uniques.append(unique)
	for i in rows.size():
		var row: Array = []
		for at in columns.size():
			row.append(Values.store(rows[i][at], table.columns[at].affinity))
		table.put(row + [i + 1])
	db.tables[key] = table


static func _name(column: String) -> String:
	return column.get_slice(" ", 0)


## Rada ke sloupci tabulky me, který ještě není odemčený, nebo prázdné pole.
func locked_column(column: String, sources: Array) -> Array:
	if not ME_API.has(column) or rt.api_available(ME_API[column]) or not sources.any(func(source): return source.table_key == "me"):
		return []
	return ["Tabulka me ho má, ale ještě ho nemáš odemčený.", "The table me has it, but you have not unlocked it yet."]


func _locked(table: String, api: String) -> void:
	Errors.at(rt, _place, "", "Tabulku %s ještě nemáš odemčenou." % table, "You have not unlocked the table %s yet." % table,
		"Odemkne ji volání %s." % api, "The call %s unlocks it." % api)


# ---------------------------------------------------------------- čtení hry

func _handle(kind: String, otherwise: int) -> Runtime.Handle:
	for value in args:
		if value is Runtime.Handle and value.kind == kind:
			return value
	return rt.handle(kind, otherwise)


func _mage() -> Runtime.Handle:
	return _handle("Mage", 0)


func _world() -> Runtime.Handle:
	return _handle("World", Entities.WORLD_ID)


## Vektory hry jsou jednoduše přesné, bez zaokrouhlení by se vypisovalo 3.20000004768372.
static func _number(value: Variant) -> Variant:
	return roundf(value * 1000.0) / 1000.0 if value is float and is_finite(value) else value


func _mage_row(columns: Array) -> Array:
	var out: Array = []
	for column in columns:
		var name := _name(column)
		var api: String = ME_API[name]
		var value: Variant = rt.api_call(api, _mage() if api != "level" else null, [])
		if value is Vector2:
			value = value.x if name.ends_with("x") else value.y
		out.append(_number(Values.from_game(value)))
	return out


## Údaje, které tabulka potřebuje, i když jejich samostatné volání ještě není odemčené.
func _ask(api: String, id: int) -> Variant:
	if rt._failed or not rt._host.is_valid():
		return null
	var value: Variant = rt._host.call(api, [id])
	if value is Dictionary and value.has("_error"):
		rt.abort(str(value._error), str(value._error))
		return null
	return value


func _familiar_position() -> Vector2:
	var at: Variant = _ask("Familiar.pos", 0)
	return at if at is Vector2 else Vector2.ZERO


func _is_familiar() -> bool:
	return entry in ["update", "on_finish"]


func _enemies() -> Array:
	var found: Array = []
	if rt.api_available("World.enemies"):
		var all: Variant = rt.api_call("World.enemies", _world(), [])
		found = all if all is Array else []
	elif rt.api_available("World.nearestEnemy"):
		var nearest: Variant = rt.api_call("World.nearestEnemy", _world(), [])
		found = [nearest] if nearest != null else []
	else:
		_locked("enemies", "World.nearestEnemy")
	var from: Variant = null
	var out: Array = []
	for enemy: Runtime.Handle in found:
		if from == null:
			from = _familiar_position() if _is_familiar() else _ask("Mage.pos", _mage().id)
		var at: Variant = _ask("Enemy.pos", enemy.id)
		if rt._failed or not at is Vector2 or not from is Vector2:
			break
		out.append([enemy.id, _number(Values.from_game(_ask("Enemy.hp", enemy.id))), _number(Values.from_game(_ask("Enemy.maxHp", enemy.id))), _number(at.x), _number(at.y),
			_number(from.distance_to(at)), element_name(_ask("Enemy.weakness", enemy.id)), int(bool(_ask("Enemy.isBoss", enemy.id)))])
	return out


func _argument() -> Dictionary:
	return args[0] if not args.is_empty() and args[0] is Dictionary else {}


func _event_name() -> Variant:
	var number: int = args[0] if not args.is_empty() and args[0] is int else -1
	var key: Variant = Equipment.RingEvent.find_key(number)
	return str(key).to_lower() if key != null else null


static func element_name(value: Variant) -> Variant:
	if not (value is int or value is float) or value < 0 or value >= Runtime.ELEMENTS.size():
		return null
	return Runtime.ELEMENTS[int(value)].to_lower()


# ---------------------------------------------------------------- actions

## Provede řádky tabulky actions v pořadí, jak je skript vložil.
func perform() -> void:
	var table: Table = db.tables.get("actions")
	if table == null or not table.is_game:
		return
	for row: Array in table.list():
		var origin: Dictionary = origins.get(row.back(), {})
		_place = origin.get("place", {})
		rt._line = _place.get("line", rt._line)
		if not rt.tick():
			return
		var before: int = rt._stats.actions
		var values := {}
		for i in table.columns.size():
			values[table.columns[i].key] = row[i]
		_act(values)
		if rt._failed:
			return
		if rt._stats.actions > before and origin.get("query", false):
			rt._stats.loop_iterations += int(origin.many or origin.count > 1)
			rt._stats.nested_loops = rt._stats.nested_loops or origin.joined
			rt._stats.recursive_actions += int(origin.recursive)


func _wrong(cs: String, en: String, hint_cs := "", hint_en := "") -> void:
	Errors.at(rt, _place, "", cs, en, hint_cs, hint_en)


func _act(row: Dictionary) -> void:
	if row.action == null:
		_wrong("Řádek v actions nemá akci.", "A row in actions has no action.", "Do sloupce action vlož třeba 'shoot'.", "Put for example 'shoot' into the column action.")
		return
	var action: String = row.action.strip_edges().to_lower()
	if not action in ACTION_NAMES:
		var near := Errors.nearest(action, ACTION_NAMES)
		_wrong("Akci '%s' neznám." % action.left(40), "Unknown action '%s'." % action.left(40),
			"Nemyslíš '%s'?" % near if not near.is_empty() else "Akce jsou %s." % ", ".join(ACTION_NAMES),
			"Did you mean '%s'?" % near if not near.is_empty() else "The actions are %s." % ", ".join(ACTION_NAMES))
		return
	if _is_familiar() and not action in ["shoot", "print", "wait"]:
		_wrong("Pomocník umí jen 'shoot' a 'print'.", "The helper can only 'shoot' and 'print'.")
		return
	match action:
		"shoot": _shoot(row)
		"heal": _simple("Mage.heal", row, ["power"])
		"shield": _simple("Mage.shield", row, ["power", "seconds"])
		"recover_mana": _simple("Mage.recoverMana", row, ["power"])
		"dash":
			var direction := _direction(row)
			if not rt._failed:
				rt.api_call("Mage.dash", _mage(), [direction])
		"wait":
			var seconds := _needed(row, "seconds", "wait")
			if not rt._failed:
				rt.api_call("wait", null, [seconds])
		"print":
			rt.write(("NULL" if row.text == null else str(row.text)) + "\n")
		"summon": _summon()


func _simple(api: String, row: Dictionary, columns: Array) -> void:
	var values: Array = columns.map(func(column): return _needed(row, column, row.action))
	if not rt._failed:
		rt.api_call(api, _mage(), values)


## Číslo ze sloupce, bez kterého akce nejde provést.
func _needed(row: Dictionary, column: String, action: String) -> float:
	var value: Variant = row[column]
	if value is int or value is float:
		return value
	if value == null:
		_wrong("Akci '%s' chybí %s." % [action, column], "The action '%s' is missing %s." % [action, column],
			"Do INSERT přidej sloupec %s a jeho hodnotu." % column, "Add the column %s and its value to INSERT." % column)
	else:
		_wrong("Sloupec %s musí být číslo, ne '%s'." % [column, value.left(40)], "The column %s must be a number, not '%s'." % [column, value.left(40)])
	return 0.0


func _shoot(row: Dictionary) -> void:
	var element := element_number(row.element if row.element != null else "arcane")
	var power := _needed(row, "power", "shoot")
	var direction := _direction(row)
	if rt._failed:
		return
	if _is_familiar():
		rt.api_call("Familiar.shoot", null, [element, direction, power])
		return
	var values: Array = [element, direction, power]
	if row.reach != null:
		values.append(_needed(row, "reach", "shoot"))
	if not rt._failed:
		rt.api_call("Mage.shoot", _mage(), values)


## Číslo elementu, nebo -1 a chyba.
func element_number(value: Variant) -> int:
	var index := Runtime.ELEMENTS.find(str(value).strip_edges().to_upper())
	if index < 0 and value is String:
		var names := Runtime.ELEMENTS.map(func(name): return name.to_lower())
		var near := Errors.nearest(value, names)
		_wrong("Element '%s' neznám." % value.left(40), "Unknown element '%s'." % value.left(40),
			"Nemyslíš '%s'?" % near if not near.is_empty() else "Elementy jsou %s." % ", ".join(names),
			"Did you mean '%s'?" % near if not near.is_empty() else "The elements are %s." % ", ".join(names))
	elif index < 0:
		_wrong("Element nesmí být prázdný.", "The element cannot be empty.")
	return index


## Směr akce: k nepříteli v target, podle dx a dy, jinak kam se mág dívá.
func _direction(row: Dictionary) -> Vector2:
	if rt._failed:
		return Vector2.ZERO
	if row.target != null:
		return _aim(row.target)
	if row.dx != null or row.dy != null:
		return Vector2(_needed(row, "dx", row.action) if row.dx != null else 0.0, _needed(row, "dy", row.action) if row.dy != null else 0.0)
	if _is_familiar():
		_wrong("Střela pomocníka nemá cíl.", "The helper's shot has no target.", "Vyplň target, nebo dx a dy.", "Fill in target, or dx and dy.")
		return Vector2.ZERO
	var facing: Variant = _ask("Mage.facing", _mage().id)
	return facing if facing is Vector2 else Vector2(0, 1)


func _aim(target: Variant) -> Vector2:
	var known: Table = db.tables.get("enemies")
	if known == null:
		provide("enemies", _place)
		known = db.tables.get("enemies")
	if rt._failed or known == null:
		return Vector2.ZERO
	var ids: Array = known.list().map(func(enemy): return enemy[0])
	if not target is int or not target in ids:
		_wrong("Nepřítel s id %s tu není." % str(target).left(40), "There is no enemy with id %s here." % str(target).left(40),
			"Do target patří id z tabulky enemies.", "The column target takes an id from the table enemies.")
		return Vector2.ZERO
	var from: Variant = _familiar_position() if _is_familiar() else _ask("Mage.pos", _mage().id)
	var at: Variant = _ask("Enemy.pos", target)
	return at - from if at is Vector2 and from is Vector2 else Vector2.ZERO


func _summon() -> void:
	if entry != "cast":
		_wrong("Pomocníka vyvolá jen kouzlo.", "Only a spell can summon the helper.")
	elif rt._arity("update") != 3:
		_wrong("Pomocník neví, co má dělat.", "The helper does not know what to do.", "Přidej CREATE TRIGGER jmeno AFTER INSERT ON ticks BEGIN …; END;",
			"Add CREATE TRIGGER name AFTER INSERT ON ticks BEGIN …; END;")
	elif rt._summoned:
		_wrong("Kouzlo smí vyvolat jen jednoho pomocníka.", "A spell can summon only one helper.")
	else:
		rt.api_call("World.summon", _world(), [])


# ---------------------------------------------------------------- výsledek pro hru

## Hodnota vstupního bodu: upravený řádek tabulky, u ostatních null.
func result() -> Variant:
	var table: String = {"build": "stats", "onHit": "incoming", "onSpellIncoming": "spell", "onCast": "spell"}.get(entry, "" if ENTRIES.has(entry) else "spell")
	if table.is_empty() or rt._failed:
		return null
	if not db.tables.has(table):
		provide(table, {})
	var source: Table = db.tables[table]
	if source.size() != 1:
		rt.abort("Tabulka %s musí mít právě jeden řádek, má jich %d." % [table, source.size()], "The table %s must have exactly one row, it has %d." % [table, source.size()],
			"Uprav ho příkazem UPDATE %s SET …" % table, "Change it with UPDATE %s SET …" % table)
		return null
	var out := {}
	for i in source.columns.size():
		out[source.columns[i].key] = _convert(table, source.columns[i].key, source.list()[0][i])
	return out if not rt._failed else null


func _convert(table: String, column: String, value: Variant) -> Variant:
	if value == null:
		rt.abort("Sloupec %s.%s nesmí být NULL." % [table, column], "The column %s.%s cannot be NULL." % [table, column])
		return null
	if column == "element":
		return element_number(value)
	if column in ["hit", "critical", "pierce"]:
		return Values.truth(value) == 1
	if column == "target" and not ENTRIES.has(entry):
		return _boss_target(value)
	value = Values.numeric_if_possible(value)
	if value is String:
		rt.abort("Sloupec %s.%s musí být číslo, ne '%s'." % [table, column, value.left(40)], "The column %s.%s must be a number, not '%s'." % [table, column, value.left(40)])
		return null
	return Values.to_int(value)


func _boss_target(value: Variant) -> Variant:
	var index := TARGETS.find(str(value).strip_edges().to_lower())
	var ids := args.filter(func(id): return id is int or id is float)
	if index < 0 or index >= ids.size():
		var known := " nebo ".join(TARGETS.slice(0, ids.size()).map(func(name): return "'%s'" % name))
		rt.abort("Cíl kouzla nemůže být '%s'." % str(value).left(40), "The target of the spell cannot be '%s'." % str(value).left(40),
			"Do spell.target patří %s." % known, "The column spell.target takes %s." % known.replace(" nebo ", " or "))
		return null
	return int(ids[index])

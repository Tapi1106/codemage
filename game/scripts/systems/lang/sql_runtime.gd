extends "res://scripts/systems/lang/lang_runtime.gd"
## Interpret SQL v nářečí SQLite (docs/LANGUAGES.md). Skript pracuje s tabulkami v paměti; co je v nich a co z nich hra přečte, řeší sql_game.gd.

const Profile = preload("res://scripts/systems/lang/profile_sql.gd").DATA
const Lexer = preload("res://scripts/systems/lang/sql_lexer.gd")
const Parser = preload("res://scripts/systems/lang/sql_parser.gd")
const Values = preload("res://scripts/systems/lang/sql_values.gd")
const Database = preload("res://scripts/systems/lang/sql_database.gd")
const Table = preload("res://scripts/systems/lang/sql_table.gd")
const Executor = preload("res://scripts/systems/lang/sql_schema.gd")
const Game = preload("res://scripts/systems/lang/sql_game.gd")

const API_NAMES := {"Mage.shoot": "'shoot'", "Mage.heal": "'heal'", "Mage.shield": "'shield'", "Mage.dash": "'dash'", "Mage.recoverMana": "'recover_mana'",
	"World.summon": "'summon'", "Familiar.shoot": "'shoot'", "wait": "'wait'", "rand": "RANDOM_BETWEEN", "World.enemies": "enemies",
	"World.nearestEnemy": "enemies", "World.time": "world.time", "level": "level"}

var _program: Array = []           ## příkazy skriptu; po překladu se nemění
var _database: Database            ## stav po posledním běhu, převezme ho pomocník
var _columns: Array = []


# ---------------------------------------------------------------- překlad

func _compile(code: String) -> void:
	_program = _parse(code)


func _parse(code: String) -> Array:
	var tokens := Lexer.new().scan(self, code)
	if tokens.is_empty():
		return []
	var parser := Parser.new()
	parser.setup(self, code, tokens)
	var out := parser.parse()
	_statements = parser.count
	return out


## Skript nemá funkce: každý neprázdný je vstupním bodem. Pomocník je trigger na tabulkách ticks a finish.
func _arity(name: String) -> int:
	match name:
		"update": return 3 if _has_trigger("ticks") else -1
		"on_finish": return 1 if _has_trigger("finish") else -1
	return 0 if not _program.is_empty() else -1


func _missing_entry(entry: String) -> Array:
	return [Profile.no_entry_cs, Profile.no_entry_en] if _program.is_empty() else super(entry)


func _has_trigger(table: String) -> bool:
	for statement in _program:
		if statement.k == "create_trigger" and statement.event == "INSERT" and statement.time == "AFTER" and Values.lower_ascii(statement.table) == table:
			return true
	return false


func _api_label(api: String) -> String:
	return API_NAMES.get(api, api)


# ---------------------------------------------------------------- běh

func run(entry: String, args: Array, opts := {}) -> Dictionary:
	_columns = []
	var result := super(entry, args, opts)
	result.columns = _columns if result.ok else []
	return result


func _call(name: String, args: Array, opts: Dictionary) -> Variant:
	if name in ["update", "on_finish"] and not args.is_empty() and args.back() is Database:
		return _familiar_call(name, args)
	_database = Database.new()
	var game: Game = null
	if not opts.has("tables") and Game.is_game_entry(name, args):
		game = Game.new(self, _database, name, args)
	var executor := Executor.new(self, _database, game)
	if not enter_function(name):
		return null
	if opts.has("tables"):
		_add_tables(executor, opts.tables)
	executor.run_script(_program)
	executor.finish()
	if game != null:
		game.perform()
	var value: Variant = game.result() if game != null else null
	if not _failed and opts.has("check"):
		_run_check(executor, str(opts.check))
	leave_function()
	if value == null:
		_columns = executor.result_columns
		value = executor.result_rows if game == null else null
	elif value is Dictionary and name in ["onSpellIncoming", "onCast"]:
		_ref_args = [value]
	return value


## Dotaz, kterým hra po skriptu přečte výsledek úkolu. Do výpisu programu nepatří.
func _run_check(executor: Executor, code: String) -> void:
	var statements := _statements
	var kept := _diagnostics
	var line := _line
	_diagnostics = []
	var check := _parse(code)
	var broken := has_errors()
	var message: String = _diagnostics[0].message if broken else ""
	_diagnostics = kept
	_statements = statements
	if broken:
		abort("Kontrolní dotaz je chybný: %s" % message, "The check query is broken: %s" % message)
		return
	var output := _output
	var printed := _printed
	var host := _host
	_host = Callable()
	executor.run_script(check)
	_host = host
	_output = output
	_printed = printed
	_line = line


## Tabulky úkolu: {"jmeno": {"columns": ["a", "b TEXT"], "rows": [[…]]}}
func _add_tables(executor: Executor, tables: Dictionary) -> void:
	for name: String in tables:
		var table: Table = executor.table_from_text(name, tables[name].columns)
		if _failed:
			return
		_database.tables[table.key] = table
		for values: Array in tables[name].get("rows", []):
			var row: Array = values.map(Values.from_game)
			row.resize(table.columns.size() + 1)
			for i in table.columns.size():
				row[i] = Values.store(row[i], table.columns[i].affinity)
			var id: Variant = row[table.rowid_column] if table.rowid_column >= 0 else null
			row[-1] = id if id is int else table.next_rowid()
			if table.rowid_column >= 0:
				row[table.rowid_column] = row[-1]
			table.put(row)


# ---------------------------------------------------------------- pomocník

func _new_familiar_state() -> Variant:
	return _database


func _copy_program(from: RefCounted) -> void:
	_program = from._program
	_statements = from._statements
	_database = from._database.copy_for_familiar()


## Hra vloží řádek do ticks nebo finish a pracují jen triggery.
func _familiar_call(name: String, args: Array) -> Variant:
	var database: Database = args.back()
	for key in database.tables.keys():
		if database.tables[key].is_game and not key in ["ticks", "finish", "state"]:
			database.tables.erase(key)
	database.version += 1
	var game := Game.new(self, database, name, args)
	var executor := Executor.new(self, database, game)
	if enter_function(name):
		executor.insert_tick("ticks" if name == "update" else "finish")
		game.perform()
		leave_function()
	return null

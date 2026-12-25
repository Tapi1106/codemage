extends GutTest

const Runtime = preload("res://scripts/systems/lang/sql_runtime.gd")
const Base = preload("res://scripts/systems/lang/lang_runtime.gd")
const EXAMPLES := "res://tests/lang/sql"
const HEROES := {"heroes": {"columns": ["id INTEGER PRIMARY KEY", "name TEXT", "hp INTEGER"],
	"rows": [[1, "Ema", 30], [2, "Bob", null], [3, "Ivo", 12]]}}

var calls: Array = []


func before_each() -> void:
	calls = []


# ---------------------------------------------------------------- pomocné

func _compiled(code: String, flags := {}) -> Runtime:
	var r := Runtime.new()
	var result := r.compile(code, flags)
	assert_true(result.ok, "%s\n%s" % [code, result.diagnostics])
	return r


func _rows(code: String, tables := {}) -> Array:
	var run := _compiled(code).run("query", [], {"tables": tables})
	assert_true(run.ok, "%s\n%s" % [code, run.errors])
	return run.value if run.ok else []


func _error(code: String, opts := {"tables": {}}, language := "cs") -> Dictionary:
	var r := Runtime.new()
	var result := r.compile(code, {}, language)
	assert_true(result.ok, "%s\n%s" % [code, result.diagnostics])
	var run := r.run("query", [], opts)
	assert_false(run.ok, "mělo selhat: " + code)
	return run.errors[0] if not run.ok else {"line": 0, "col": 0, "message": "", "hint": ""}


func _broken(code: String, language := "cs") -> Dictionary:
	var result := Runtime.new().compile(code, {}, language)
	assert_false(result.ok, "nemělo projít: " + code.left(80))
	var errors: Array = result.diagnostics.filter(func(d): return d.severity == "error")
	return errors[0] if not errors.is_empty() else {"line": 0, "col": 0, "message": "", "hint": ""}


## Náhradní hra: mág stojí v počátku, nepřátelé 7, 8 a 9 v rostoucí vzdálenosti.
func _host(api: String, args: Array) -> Variant:
	calls.append([api, args])
	var id: int = args[0] if not args.is_empty() and args[0] is int else 0
	match api:
		"Mage.hp": return 40
		"Mage.maxHp": return 100
		"Mage.mana": return 55
		"Mage.maxMana": return 80
		"Mage.pos", "Familiar.pos": return Vector2.ZERO
		"Mage.facing": return Vector2.RIGHT
		"level": return 6
		"World.time": return 12.5
		"World.enemies": return [7, 8, 9]
		"World.nearestEnemy": return 7
		"Enemy.pos": return Vector2(0, id - 4)
		"Enemy.hp": return id * 10
		"Enemy.maxHp": return 100
		"Enemy.weakness": return 1 if id == 8 else 2
		"Enemy.isBoss": return id == 9
	return null


func _actions() -> Array:
	return calls.filter(func(call): return call[0] in Base.ACTIONS or call[0] in ["print", "wait", "Mage.recoverMana"])


func _cast(code: String, flags := {}, opts := {}) -> Dictionary:
	var r := _compiled(code, flags)
	r.set_host(_host)
	return r.run("cast", [3, 5], opts)


func _cast_ok(code: String) -> Dictionary:
	var run := _cast(code)
	assert_true(run.ok, "%s\n%s" % [code, run.errors])
	return run


func _hook(entry: String, args: Array, code: String) -> Dictionary:
	var r := _compiled(code)
	r.set_host(_host)
	var run := r.run(entry, args, {"gear_hook": true})
	assert_true(run.ok, "%s\n%s" % [code, run.errors])
	return run


static func _scripts() -> Array:
	return Array(DirAccess.get_files_at(EXAMPLES)).filter(func(file): return file.ends_with(".sql"))


# ---------------------------------------------------------------- srovnání se sqlite3

func test_same_output_as_sqlite() -> void:
	var files := _scripts()
	assert_gte(files.size(), 40)
	for file: String in files:
		var path := EXAMPLES.path_join(file)
		var r := Runtime.new()
		var result := r.compile(FileAccess.get_file_as_string(path))
		assert_true(result.ok, "%s %s" % [file, result.diagnostics])
		var run := r.run("query", [], {"max_steps": 20000})
		assert_true(run.ok, "%s %s" % [file, run.errors])
		assert_eq(run.output, FileAccess.get_file_as_string(path.get_basename() + ".out").replace("\r\n", "\n"), file)


# ---------------------------------------------------------------- dotazy a hodnoty

func test_result_is_last_select() -> void:
	var r := _compiled("SELECT 1; SELECT name, hp AS zivoty, hp * 2 FROM heroes ORDER BY id;")
	var run := r.run("query", [], {"tables": HEROES})
	assert_true(run.ok, str(run.errors))
	assert_eq(run.value, [["Ema", 30, 60], ["Bob", null, null], ["Ivo", 12, 24]])
	assert_eq(run.columns, ["name", "zivoty", "hp * 2"])
	assert_eq(run.output, "1\nEma|30|60\nBob|NULL|NULL\nIvo|12|24\n")


func test_check_query() -> void:
	var r := _compiled("UPDATE heroes SET hp = 1 WHERE id = 3; SELECT 'ahoj';")
	var run := r.run("query", [], {"tables": HEROES, "check": "SELECT name FROM heroes WHERE hp = 1"})
	assert_true(run.ok, str(run.errors))
	assert_eq(run.value, [["Ivo"]])
	assert_eq(run.columns, ["name"])
	assert_eq(run.output, "ahoj\n", "kontrolní dotaz do výstupu nepatří")
	run = r.run("query", [], {"tables": HEROES, "check": "SELECT hp FROM heroes ORDER BY id"})
	assert_eq(run.value, [[30], [null], [1]], "každý běh začíná s původními tabulkami")
	assert_false(r.run("query", [], {"tables": HEROES, "check": "SELECT FROM"}).ok)


func test_script_without_select_gives_no_rows() -> void:
	var run := _compiled("DELETE FROM heroes WHERE id = 1;").run("query", [], {"tables": HEROES})
	assert_true(run.ok, str(run.errors))
	assert_eq(run.value, [])
	assert_eq(run.columns, [])


func test_values_there_and_back() -> void:
	var tables := {"t": {"columns": ["a", "b", "c", "d", "e"], "rows": [[1, 2.5, "ž'\"", null, true]]}}
	assert_eq(_rows("SELECT * FROM t", tables), [[1, 2.5, "ž'\"", null, 1]])
	assert_eq(_rows("SELECT typeof(a), typeof(b), typeof(c), typeof(d), typeof(e) FROM t", tables), [["integer", "real", "text", "null", "integer"]])
	assert_eq(_rows("SELECT 9223372036854775807, -9223372036854775808, 9223372036854775807 + 1.0"), [[9223372036854775807, -9223372036854775807 - 1, 9223372036854775808.0]])
	var typed := {"t": {"columns": ["a INTEGER", "b TEXT", "c REAL"], "rows": [["5", 5, 5]]}}
	assert_eq(_rows("SELECT a, b, c, a = '5', b = 5 FROM t", typed), [[5, "5", 5.0, 1, 1]])
	assert_eq(typed.t.rows, [["5", 5, 5]], "vstup hry se nemění")


func test_null_rules() -> void:
	assert_eq(_rows("SELECT NULL = NULL, NULL IS NULL, 1 NOT IN (2, NULL), 1 IN (1, NULL), NULL AND 0, NULL OR 1"), [[null, 1, null, 1, 0, 1]])
	assert_eq(_rows("SELECT count(*), count(hp), sum(hp), avg(hp) FROM heroes", HEROES), [[3, 2, 42, 21.0]])
	assert_eq(_rows("SELECT count(*), sum(hp), max(hp) FROM heroes WHERE id > 9", HEROES), [[0, null, null]])
	assert_eq(_rows("SELECT 7 / 2, -7 / 2, -7 % 3, 1 / 0, 7 / 2.0"), [[3, -3, -1, null, 3.5]])


func test_transaction_and_constraints_restore_tables() -> void:
	var code := "BEGIN; DELETE FROM heroes WHERE id > 0; ROLLBACK; SELECT count(*) FROM heroes;"
	assert_eq(_rows(code, HEROES), [[3]])
	var r := _compiled("INSERT INTO heroes VALUES (9, 'Jan', 1), (1, 'Dva', 2);")
	var run := r.run("query", [], {"tables": HEROES})
	assert_eq(run.exception, "UNIQUE constraint failed: heroes.id")
	assert_eq(run.value, null)


func test_random_is_seeded() -> void:
	var r := _compiled("SELECT RANDOM_BETWEEN(1, 1000000);")
	assert_eq(r.run("query", [], {"tables": {}, "seed": 4}).value, r.run("query", [], {"tables": {}, "seed": 4}).value)
	assert_ne(r.run("query", [], {"tables": {}, "seed": 4}).value, r.run("query", [], {"tables": {}, "seed": 5}).value)


# ---------------------------------------------------------------- chyby překladu

func test_compile_errors_have_place_and_hint() -> void:
	# [skript, řádek, sloupec, část hlášky nebo rady]
	for case in [
		["SELECT 1;\nSELEC 2;", 2, 1, "SELECT"],
		["SELECT name\nFORM heroes;", 2, 1, "FROM"],
		["SELECT (1 + 2;", 1, 8, ")"],
		["SELECT 'ahoj;", 1, 8, "apostrof"],
		["SELECT \"Ema\";", 1, 8, "'Ema'"],
		["SELECT * FROM heroes WHERE hp = 1 AND;", 1, 38, "sloupec"],
		["SELECT name, FROM heroes;", 1, 12, "čárka"],
		["SELECT 1 UNION SELECT 1, 2;", 1, 0, "UNION"],
		["SELECT 1 SELECT 2;", 1, 10, ";"],
		["SELECT * FROM a WHERE x = 1 GROUP x;", 1, 35, "BY"],
		["INSERT heroes VALUES (1);", 1, 8, "INTO"],
		["UPDATE heroes hp = 1;", 1, 0, "SET"],
		["CREATE TABLE t (a INTEGER, b TEXT", 1, 0, ")"],
		["SELECT date('now');", 1, 8, "Datum"],
		["SELECT sum(hp)\nFROM heroes\nWHERE sum(hp) > 1;", 3, 7, "HAVING"],
		["SELECT random();", 1, 8, "RANDOM_BETWEEN"],
		["SELECT 1 # 2;", 1, 10, "--"],
		["/* bez konce", 1, 1, "*/"],
		["VALUES (1), (2)\nORDER BY 1;", 2, 1, "SELECT * FROM (VALUES"],
		["VALUES (1), (2) LIMIT 1;", 1, 17, "SELECT * FROM (VALUES"],
		["SELECT sum(rank() OVER ()) OVER () FROM a;", 1, 0, "vnořeném"],
		["SELECT CASE WHEN a THEN 1\nELSE IF b THEN 2 END FROM t;", 2, 1, "WHEN podmínka THEN"],
		["SELECT CASE WHEN a THEN 1 ELSE IF (b > 1) THEN 2 ELSE 3 END FROM t;", 1, 27, "WHEN podmínka THEN"],
		["SELECT CASE WHEN a THEN 1 ELSIF b THEN 2 END FROM t;", 1, 27, "WHEN podmínka THEN"],
		["FROM zaci SELECT jmeno;", 1, 1, "Dotaz začíná slovem SELECT"],
		["SELECT * FROM a; WHERE x = 1;", 1, 18, "středník navíc"],
		["SELECT * FROM a WHERE x =! 12;", 1, 25, "!="],
		["SELECT * FROM a WHERE x => 12;", 1, 25, ">="],
		["SELECT jmeno, DISTINCT mesto FROM a;", 1, 15, "hned za SELECT"],
		["SELECT jmeno DISTINCT mesto FROM a;", 1, 14, "hned za SELECT"],
		["SELECT CASE (1, 2) WHEN 1 THEN 2 END;", 1, 20, "stejně hodnot"],
		["SELECT id FROM a WHERE rank() OVER (ORDER BY id) = 1;", 1, 24, "vnořeného"],
		["SELECT (1, 2);", 1, 0, "porovnat"],
		["SELECT (1, 2) = (1, 2, 3);", 1, 0, "stejně"],
		["UPDATE a SET (x, y) = (1, 2, 3);", 1, 0, "Sloupců"],
	]:
		var error := _broken(case[0])
		assert_eq(error.line, case[1], case[0])
		if case[2] > 0:
			assert_eq(error.col, case[2], "%s %s" % [case[0], error])
		assert_ne(error.message, "", case[0])
		assert_string_contains(error.message + " " + error.hint, case[3])


## Podobnost slov nikdy nenavrhne příkaz, který maže.
func test_typo_never_suggests_deleting() -> void:
	for code in ["DROB a;", "ROP TABLE a;", "FROP a;", "DELET FROM a;", "DELTE FROM a;", "CREATE TRIGGER g AFTER INSERT ON a BEGIN DELET FROM a; END;"]:
		for language in ["cs", "en"]:
			var hint: String = _broken(code, language).hint
			assert_false(hint.contains("Nemyslíš") or hint.contains("Did you mean") or hint.contains("Piš") or hint.contains("DROP"), "%s: %s" % [code, hint])


## SQL nemá funkce, takže prázdnému skriptu chybí příkaz. Ostatní jazyky mluví dál o funkci.
func test_empty_script() -> void:
	for code in ["", "-- jen poznámka", ";;"]:
		assert_eq(_error(code).message, "Skript nemá žádný příkaz. Začni třeba slovem SELECT.")
		assert_eq(_error(code, {"tables": {}}, "en").message, "The script has no statement. Start with SELECT, for example.")
		var quest := {"type": "function", "code_language": "sql", "entry": "query", "tests": [{"args": [], "expect": []}]}
		assert_eq(Quests.evaluate_def(quest, code).violations, [CodeLanguage.of("sql").missing_entry("query")], code)
	assert_string_contains(CodeLanguage.of("sql").missing_entry("query"), "SELECT")
	var kept := Loc.language
	Loc.language = "cs"
	for language in ["python", "javascript", "csharp", "java", "c"]:
		assert_eq(CodeLanguage.of(language).missing_entry("soucet"), "Chybí funkce soucet.")
	Loc.language = "en"
	assert_eq(CodeLanguage.of("javascript").missing_entry("soucet"), "Function soucet is missing.")
	Loc.language = kept
	var script: RefCounted = CodeLanguage.of("javascript").runtime()
	assert_true(script.compile("let a = 1;").ok)
	assert_eq(script.run("soucet", []).errors[0].message, "Program nemá funkci soucet.")


func test_messages_follow_language() -> void:
	assert_ne(_broken("SELEC 1").message, _broken("SELEC 1", "en").message)
	assert_ne(_error("SELECT 1 FROM nic").message, _error("SELECT 1 FROM nic", {"tables": {}}, "en").message)


func test_deep_and_huge_code() -> void:
	for code in ["SELECT " + "(".repeat(3000) + "1" + ")".repeat(3000), "SELECT " + "-".repeat(1) + "- 1", "SELECT " + "NOT ".repeat(3000) + "1",
			"SELECT " + "(SELECT ".repeat(1500) + "1" + ")".repeat(1500), "SELECT 1" + " + 1".repeat(3900), "SELECT " + "CASE WHEN 1 THEN ".repeat(800) + "1" + " END".repeat(800),
			"SELECT " + "abs(".repeat(2000) + "1" + ")".repeat(2000), "SELECT 1" + " UNION SELECT 1".repeat(900), "SELECT " + "9".repeat(5000),
			"SELECT 1 WHERE " + "1 AND ".repeat(2600) + "1", "SELECT 1 FROM " + "(SELECT 1 FROM ".repeat(900) + "x" + ")".repeat(900)]:
		var r := Runtime.new()
		if r.compile(code).ok:
			r.run("query", [], {"tables": {}})
		else:
			assert_gt(r._diagnostics.size(), 0)
	assert_false(Runtime.new().compile("SELECT " + "(".repeat(3000) + "1" + ")".repeat(3000)).ok)
	assert_false(Runtime.new().compile("SELECT '" + "x".repeat(20000) + "'").ok)
	assert_true(Runtime.new().compile("").ok)


## Dlouhá kaskáda a řetěz triggerů nesmí přetéct zásobník GDScriptu.
func test_deep_cascade_and_triggers() -> void:
	var tree := "CREATE TABLE t (id INTEGER PRIMARY KEY, up INTEGER REFERENCES t (id) ON DELETE CASCADE);"
	tree += "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n WHERE x < %d) INSERT INTO t SELECT x, nullif(x - 1, 0) FROM n; DELETE FROM t WHERE id = 1; SELECT count(*) FROM t;"
	assert_eq(_compiled(tree % 200).run("query", [], {"tables": {}, "max_steps": 20000}).value, [[0]])
	assert_false(_compiled(tree % 400).run("query", [], {"tables": {}, "max_steps": 20000}).ok)
	var chain := "CREATE TABLE t0 (x);"
	for i in range(1, 101):
		chain += "CREATE TABLE t%d (x); CREATE TRIGGER g%d AFTER INSERT ON t%d BEGIN INSERT INTO t%d SELECT NEW.x + 1; END;" % [i, i, i - 1, i]
	assert_eq(_rows(chain + "INSERT INTO t0 VALUES (1); SELECT x FROM t100;"), [[101]])


func test_statement_count() -> void:
	assert_eq(Runtime.new().compile("SELECT 1; -- nic\n;; SELECT 2;").statements, 2)
	assert_eq(Runtime.new().compile("CREATE TRIGGER t AFTER INSERT ON a BEGIN DELETE FROM b; SELECT 1; END;").statements, 3)


func test_warning_without_where() -> void:
	for code in ["UPDATE heroes SET hp = 0;", "DELETE FROM heroes;"]:
		var result := Runtime.new().compile(code)
		assert_true(result.ok)
		assert_eq(result.diagnostics.size(), 1, code)
		assert_eq(result.diagnostics[0].severity, "warning")
		assert_string_contains(result.diagnostics[0].message + result.diagnostics[0].hint, "WHERE")
	for code in ["UPDATE heroes SET hp = 0 WHERE id = 1;", "UPDATE stats SET hp = 5;", "UPDATE incoming SET amount = 1;", "UPDATE spell SET hit = 0;"]:
		assert_eq(Runtime.new().compile(code).diagnostics, [], code)


# ---------------------------------------------------------------- chyby běhu

func test_unknown_names_are_suggested() -> void:
	var error := _error("SELECT 1;\nSELECT nmae FROM heroes;", {"tables": HEROES})
	assert_eq([error.line, error.col, error.length], [2, 8, 4])
	assert_string_contains(error.message, "nmae")
	assert_string_contains(error.hint, "name")
	assert_string_contains(error.hint, "hp")
	error = _error("SELECT *\nFROM heros;", {"tables": HEROES})
	assert_eq([error.line, error.col], [2, 6])
	assert_string_contains(error.hint, "heroes")
	error = _error("INSERT INTO heroes (id, jmeno) VALUES (5, 'x');", {"tables": HEROES})
	assert_eq(error.col, 25)
	assert_string_contains(error.hint, "name")
	# Jméno na místě hodnoty je nejspíš text bez apostrofů.
	for code in ["SELECT * FROM heroes WHERE name = Praha;", "SELECT * FROM heroes WHERE name IN ('Ema', Praha);", "UPDATE heroes SET name = Praha;",
			"SELECT * FROM heroes WHERE name LIKE Praha;", "SELECT CASE name WHEN Praha THEN 1 END FROM heroes;"]:
		assert_string_contains(_error(code, {"tables": HEROES}).hint, "Text patří do apostrofů: 'Praha'. Sloupce")
	assert_string_contains(_error("SELECT * FROM heroes WHERE name = Praha;", {"tables": HEROES}, "en").hint, "Text belongs in apostrophes: 'Praha'.")
	assert_false("apostrof" in _error("SELECT Praha FROM heroes;", {"tables": HEROES}).hint)
	# Vnořený dotaz beze jména v seznamu tabulek nechybí ani nezůstane prázdný.
	assert_string_contains(_error("SELECT x.a FROM (SELECT 1 AS a);").hint, "FROM (SELECT …) AS x.")
	assert_string_contains(_error("SELECT x.a FROM (SELECT 1 AS a), heroes h;", {"tables": HEROES}).hint, "Použít jde: h.")
	assert_eq(_error("SELECT b FROM (SELECT 1 AS a);").hint, "Sloupce – a.")


func test_runtime_errors() -> void:
	# [skript, řádek, začátek hlášky]
	for case in [
		["SELECT 1;\nINSERT INTO heroes VALUES (1, 'x', 2);", 2, "UNIQUE constraint failed: heroes.id"],
		["INSERT INTO heroes VALUES (1, 'x');", 1, "table heroes has 3 columns but 2 values were supplied"],
		["CREATE TABLE a (x INTEGER NOT NULL CHECK (x > 0));\nINSERT INTO a VALUES (0);", 2, "CHECK constraint failed"],
		["CREATE TABLE a (x INTEGER NOT NULL);\nINSERT INTO a VALUES (NULL);", 2, "NOT NULL constraint failed: a.x"],
		["CREATE TABLE a (h INTEGER REFERENCES heroes (id));\nINSERT INTO a VALUES (77);", 2, "FOREIGN KEY constraint failed"],
		["CREATE TABLE heroes (a);", 1, "table heroes already exists"],
		["SELECT 1;\nSELECT * FROM heroes WHERE name = \"Ema\";", 2, "no such column"],
		["SELECT id FROM heroes a, heroes b;", 1, "ambiguous column name"],
		["SELECT 9223372036854775807 + 0 UNION SELECT abs(-9223372036854775807 - 1);", 1, "integer overflow"],
		["COMMIT;", 1, "cannot commit"],
		["SELECT id FROM heroes\nHAVING id > 1;", 2, "HAVING clause on a non-aggregate query"],
		["SELECT id FROM heroes ORDER BY count(*);", 1, "misuse of aggregate"],
		["SELECT id FROM heroes ORDER BY -1;", 1, "ORDER BY term out of range"],
		["SELECT id FROM heroes UNION SELECT 1 ORDER BY 2;", 1, "ORDER BY term out of range"],
		["UPDATE heroes SET hp = 1 FROM heroes;", 1, "target object/alias may not appear in FROM clause: heroes"],
		["DROP TABLE actions;", 1, "no such table: actions"],
	]:
		var error := _error(case[0], {"tables": HEROES})
		assert_eq(error.line, case[1], str(case[0], error))
		assert_string_starts_with(error.message, case[2])


## Přezdívka platí až za WHERE a okenní funkce se tam použít nedá; rada ukáže cestu přes vnořený dotaz.
func test_misused_alias_explains() -> void:
	# [dotaz, začátek hlášky, část rady]
	for case in [
		["SELECT name, rank() OVER (ORDER BY hp) AS r FROM heroes WHERE r = 1;", "misuse of aliased window function r", "WITH"],
		["SELECT rank() OVER (ORDER BY hp) AS r FROM heroes GROUP BY r;", "misuse of aliased window function r", "WITH"],
		["SELECT rank() OVER (ORDER BY hp) AS r FROM heroes GROUP BY name HAVING r = 1;", "misuse of aliased window function r", "WITH"],
		["SELECT a.id, rank() OVER (ORDER BY a.hp) AS r FROM heroes a JOIN heroes b ON r = 1;", "misuse of aliased window function r", "WITH"],
		["SELECT rank() OVER (ORDER BY hp) AS r, sum(hp) OVER (ORDER BY r) FROM heroes;", "no such column", "vnořeném"],
		["SELECT hp * 2 AS double, double + 1 FROM heroes;", "no such column", "vnořeném"],
		["SELECT count(*) AS c FROM heroes WHERE c > 1;", "misuse of aggregate", "HAVING"],
	]:
		var error := _error(case[0], {"tables": HEROES})
		assert_string_starts_with(error.message, case[1])
		assert_string_contains(error.hint, case[2])


## Mnoho varování nesmí zahodit zbytek skriptu ani schovat chybu.
func test_many_warnings() -> void:
	var code := "DELETE FROM heroes;\n".repeat(60)
	assert_eq(_compiled(code + "SELECT 1;").run("query", [], {"tables": HEROES}).value, [[1]])
	var error := _broken(code + "SELEC 1;")
	assert_eq(error.line, 61)
	assert_string_contains(error.hint, "SELECT")


## Běh nemění přeložený skript, takže podruhé dopadne stejně.
func test_program_stays_same() -> void:
	for name in ["12_with", "47_right_a_full_join", "48_update_from_a_upsert", "49_dvojice_hodnot", "50_prezdivky"]:
		var r := _compiled(FileAccess.get_file_as_string("%s/%s.sql" % [EXAMPLES, name]))
		var program := var_to_str(r._program)
		var first := r.run("query", [], {"tables": {}})
		assert_true(first.ok, str(first.errors))
		assert_eq(var_to_str(r._program), program, name)
		assert_eq(r.run("query", [], {"tables": {}}).output, first.output, name)


func test_limits() -> void:
	var r := _compiled("WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n) SELECT count(*) FROM n;")
	var start := Time.get_ticks_usec()
	var run := r.run("query", [], {"tables": {}, "max_steps": 10000})
	var time := Time.get_ticks_usec() - start
	gut.p("10 000 kroků SQL: %d us" % time)
	assert_eq(run.error_kind, "step_limit")
	assert_eq(run.steps, 10000)
	assert_lt(time, 500000)
	r = _compiled("CREATE TABLE a (x); CREATE TRIGGER t AFTER INSERT ON a BEGIN UPDATE a SET x = x + 1; END; INSERT INTO a VALUES (1); SELECT x FROM a;")
	assert_eq(r.run("query", [], {"tables": {}}).value, [[2]])
	run = _compiled("WITH RECURSIVE n(x) AS (SELECT 'aaaaaaaaaaaaaaaa' UNION ALL SELECT x || x FROM n) SELECT count(*) FROM n;").run("query", [], {"tables": {}})
	assert_false(run.ok, "text nesmí růst bez omezení")
	run = _compiled("WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n LIMIT 1000) SELECT x, 'aaaaaaaaaaaaaaaaaaaaaaa' FROM n;").run("query", [], {"tables": {}})
	assert_false(run.ok, "výstup má limit")
	assert_eq(Runtime.new().run("query", [], {}).error_kind, "compile")


## Kroky musí odpovídat skutečné práci: i nejhorší skript skončí na limitu dřív, než hra znatelně zamrzne.
func test_heavy_scripts_stop_in_time() -> void:
	const NUMBERS := "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n LIMIT %d) "
	const LONG := "replace(printf('%%%dd', 0), ' ', '%s')"
	const LIMIT := 20000
	var forever := NUMBERS % 100000
	var texts := "CREATE TABLE b (t, s, d); INSERT INTO b VALUES (%s, %s || 'y', %s);" % [LONG % [10000, "x"], LONG % [4990, "x"], LONG % [1000, "7"]]
	var columns := ", ".join(range(50).map(func(i): return "i + %d AS c%d" % [i, i]))
	var views := "CREATE TABLE t (i); INSERT INTO t VALUES (1); CREATE VIEW v0 AS SELECT %s FROM t;" % columns
	for i in range(1, 8):
		views += "CREATE VIEW v%d AS %s;" % [i, " UNION ALL ".join(range(8).map(func(_j): return "SELECT * FROM v%d" % (i - 1)))]
	var keys := "CREATE TABLE p (id INTEGER PRIMARY KEY); CREATE TABLE c (p REFERENCES p); %s INSERT INTO p SELECT i FROM n; %s INSERT INTO c SELECT i FROM n;" % [NUMBERS % 700, NUMBERS % 700]
	var cases := {
		"quote v sobě": "SELECT " + "quote(".repeat(30) + "''''" + ")".repeat(30),
		"přezdívky do sebe": "SELECT 1 AS a0 ORDER BY " + " + ".join(range(60).map(func(_i): return "a0")),
		"trim dlouhou sadou": texts + forever + "SELECT count(trim(t, s)) FROM n, b;",
		"replace": texts + forever + "SELECT count(replace(t, 'x', '')) FROM n, b;",
		"instr": texts + forever + "SELECT count(instr(t, s)) FROM n, b;",
		"upper": texts + forever + "SELECT count(upper(t)) FROM n, b;",
		"spojování textu": texts + forever + "SELECT count(t || i) FROM n, b;",
		"LIKE s mnoha %": forever + "SELECT count(*) FROM n WHERE %s LIKE '%sb';" % [LONG % [1000, "a"], "%a".repeat(60)],
		"GLOB s velkou třídou": forever + "SELECT count(*) FROM n WHERE %s GLOB '*[%s]*';" % [LONG % [1000, "a"], "b-d".repeat(2000)],
		"printf %%": forever + "SELECT count(printf('%s')) FROM n;" % "%%".repeat(5000),
		"printf %d": forever + "SELECT count(printf('%s')) FROM n;" % "%d".repeat(5000),
		"printf široký": forever + "SELECT count(printf('%10000d', 1)) FROM n;",
		"SUM dlouhých čísel": texts + forever + "SELECT sum(d), avg(d) FROM n, b;",
		"porovnání textů": texts + forever + "SELECT count(*) FROM n, b WHERE t COLLATE NOCASE = upper(t);",
		"IN s dlouhým seznamem": forever + "SELECT count(*) FROM n WHERE i IN (%s);" % ", ".join(range(2000).map(func(i): return str(-i))),
		"okno po padesáti": NUMBERS % 2000 + "SELECT max(i) OVER (ORDER BY i ROWS BETWEEN 50 PRECEDING AND 50 FOLLOWING) FROM n;",
		"rostoucí GROUP_CONCAT": NUMBERS % 1500 + "SELECT max(length(z)) FROM (SELECT group_concat(i) OVER (ORDER BY i) AS z FROM n);",
		"řazení dlouhých textů": texts + NUMBERS % 3000 + "SELECT count(*) FROM (SELECT t || i AS z FROM n, b ORDER BY z);",
		"tisíckrát UNION": NUMBERS % 900 + "SELECT i FROM n" + " UNION SELECT 1".repeat(1000),
		"pohledy v sobě": views + "SELECT count(*) FROM v7;",
		"osm tabulek": NUMBERS % 4 + "SELECT count(*) FROM n a, n b, n c, n d, n e, n f, n g, n h;",
		"FULL JOIN": NUMBERS % 200 + "SELECT count(*) FROM n a FULL JOIN n b ON a.i = b.i + 60;",
		"dvojice": NUMBERS % 300 + "SELECT count(*) FROM n a WHERE (a.i, 1) IN (SELECT b.i, 2 FROM n b);",
		"UPDATE FROM": "CREATE TABLE t (a, b); " + NUMBERS % 200 + "INSERT INTO t SELECT i, i FROM n; UPDATE t SET a = x.a FROM t x WHERE x.b = t.b;",
		"cizí klíče": keys + "DELETE FROM p WHERE id NOT IN (SELECT p FROM c); UPDATE c SET p = NULL; DELETE FROM p;",
		"mnoho sloupců": "CREATE TABLE c (%s); " % ", ".join(range(2000).map(func(i): return "a%d" % i)) + NUMBERS % 3000 + "INSERT INTO c (a0) SELECT i FROM n;",
		"mnoho triggerů": "CREATE TABLE c (a);" + "".join(range(200).map(func(i): return "CREATE TRIGGER t%d AFTER DELETE ON c BEGIN SELECT 1; END;" % i)) + NUMBERS % 5000 + "INSERT INTO c SELECT i FROM n;",
		"rostoucí tabulka": "CREATE TABLE t (a);" + NUMBERS % 1000 + "INSERT INTO t SELECT i FROM n;" + "".join(range(500).map(func(i): return "ALTER TABLE t ADD c%d;" % i)),
	}
	# Tisíce klíčů řazení: účtují se dřív, než se připraví.
	var ones := ", ".join(range(5000).map(func(_i): return "1"))
	var folded := ", ".join(range(600).map(func(_i): return "'a' COLLATE NOCASE"))
	var different := ", ".join(range(500).map(func(i): return "'a%d' COLLATE NOCASE" % i))
	var wide := ", ".join(range(1000).map(func(i): return "0 AS a%d" % i))
	var positions := ", ".join(range(1, 1001).map(func(i): return str(i)))
	var numbers := NUMBERS % 1000
	for item in [["1", ones], ["'a'", folded], ["různé", different]]:
		cases["ORDER BY " + item[0]] = numbers + "SELECT i FROM n ORDER BY %s;" % item[1]
		cases["GROUP BY " + item[0]] = numbers + "SELECT count(*) FROM n GROUP BY %s;" % item[1] if item[0] != "1" else numbers + "SELECT i FROM n GROUP BY %s;" % ones
		cases["PARTITION BY " + item[0]] = numbers + "SELECT count(*) OVER (PARTITION BY %s) FROM n;" % item[1]
		cases["okno ORDER BY " + item[0]] = numbers + "SELECT rank() OVER (ORDER BY %s) FROM n;" % item[1]
		cases["agregace ORDER BY " + item[0]] = numbers + "SELECT group_concat(i, '' ORDER BY %s) FROM n;" % item[1]
	cases["ORDER BY všech sloupců"] = numbers + "SELECT %s FROM n ORDER BY %s;" % [wide, positions]
	cases["ORDER BY všech sloupců NOCASE"] = numbers + "SELECT %s FROM n ORDER BY %s;" % [wide.replace("0 AS", "'A' AS").left(9000).rsplit(",", true, 1)[0], ", ".join(range(1, 301).map(func(i): return "%d COLLATE NOCASE" % i))]
	cases["složený dotaz ORDER BY 1"] = numbers + "SELECT i FROM n UNION ALL SELECT i FROM n ORDER BY %s;" % ones
	cases["složený dotaz ORDER BY sloupců"] = numbers + "SELECT %s FROM n UNION ALL SELECT %s FROM n ORDER BY %s;" % [wide.left(5000).rsplit(",", true, 1)[0], wide.left(5000).rsplit(",", true, 1)[0], ", ".join(range(1, 401).map(func(i): return str(i)))]
	cases["rekurze ORDER BY 1"] = "WITH RECURSIVE n(i) AS (SELECT 1 UNION ALL SELECT i + 1 FROM n ORDER BY %s LIMIT 1000) SELECT count(*) FROM n;" % ones
	cases["rekurze ORDER BY sloupců"] = "WITH RECURSIVE n AS (SELECT %s UNION ALL SELECT * FROM n ORDER BY %s LIMIT 1000) SELECT count(*) FROM n;" % [wide, positions]
	var slowest := [0, ""]
	for name: String in cases:
		var r := _compiled(cases[name])
		var start := Time.get_ticks_usec()
		var run := r.run("query", [], {"tables": {}, "max_steps": LIMIT})
		var time := Time.get_ticks_usec() - start
		if time > slowest[0]:
			slowest = [time, name]
		assert_true(run.ok or run.error_kind in ["step_limit", "runtime"], name)
		# Limit se pozná až po dopočítání řádku, který může mít tisíce klíčů.
		assert_lt(run.steps, LIMIT + 5000, name)
		# Na vývojovém počítači nejvýš třetina sekundy, zbytek je rezerva pro pomalejší.
		assert_lt(time, 1500000, name)
	gut.p("nejpomalejší skript SQL: %s, %d us" % [slowest[1], slowest[0]])


func test_trace() -> void:
	var r := _compiled("CREATE TABLE a (x INTEGER);\nINSERT INTO a VALUES (4);\nUPDATE a SET x = x + 1 WHERE x = 4;")
	var run := r.run("query", [], {"tables": {}, "trace": true, "trace_statements": true})
	assert_true(run.ok, str(run.errors))
	assert_eq(run.trace.filter(func(t): return t.get("statement", false)).map(func(t): return t.line), [1, 2, 3])
	assert_true(run.trace.any(func(t): return t.get("name") == "a[1]" and t.declaration and t.line == 2 and t.value == "4"), str(run.trace))
	assert_true(run.trace.any(func(t): return t.get("name") == "a.x" and not t.declaration and t.line == 3 and t.value == "5"), str(run.trace))
	assert_eq(r.run("query", [], {"tables": {}}).trace, [])


# ---------------------------------------------------------------- kouzlo

func test_cast_reads_game_tables() -> void:
	var run := _cast_ok("""
INSERT INTO actions (action, text) SELECT 'print', hp || ' ' || max_hp || ' ' || mana || ' ' || max_mana || ' ' || x || ' ' || face_x || ' ' || level FROM me;
INSERT INTO actions (action, text) SELECT 'print', id || ' ' || hp || ' ' || distance || ' ' || weakness || ' ' || is_boss FROM enemies ORDER BY id;
INSERT INTO actions (action, text) SELECT 'print', time FROM world;""")
	assert_eq(run.output, "40 100 55 80 0.0 1.0 6\n7 70 3.0 ice 0\n8 80 4.0 fire 0\n9 90 5.0 ice 1\n12.5\n")
	assert_eq(run.value, null)
	assert_eq(run.stats.actions, 0)


func test_cast_actions() -> void:
	_cast_ok("""
INSERT INTO actions (action, element, power, target) SELECT 'shoot', 'fire', 10, id FROM enemies ORDER BY distance LIMIT 1;
INSERT INTO actions (action, power, dx, dy) VALUES ('shoot', 5.5, 0, -1);
INSERT INTO actions (action, power, reach) VALUES ('shoot', 4, 6);
INSERT INTO actions (action, power, seconds) VALUES ('shield', 20, 3), ('heal', 15, NULL), ('recover_mana', 5, NULL), ('wait', NULL, 0.5);
INSERT INTO actions (action, target) VALUES ('dash', 9);
INSERT INTO actions (action, text) VALUES ('PRINT', NULL);""")
	assert_eq(_actions(), [["Mage.shoot", [3, 1, Vector2(0, 3), 10.0]], ["Mage.shoot", [3, 0, Vector2(0, -1), 5.5]], ["Mage.shoot", [3, 0, Vector2.RIGHT, 4.0, 6.0]],
		["Mage.shield", [3, 20.0, 3.0]], ["Mage.heal", [3, 15.0]], ["Mage.recoverMana", [3, 5.0]], ["wait", [0.5]], ["Mage.dash", [3, Vector2(0, 5)]], ["print", ["NULL"]]])


func test_cast_deleted_action_does_not_run() -> void:
	_cast_ok("INSERT INTO actions (action, power) VALUES ('heal', 1), ('heal', 2); DELETE FROM actions WHERE power = 1; UPDATE actions SET power = power * 2;")
	assert_eq(_actions(), [["Mage.heal", [3, 4.0]]])


func test_cast_random_and_unused_tables() -> void:
	var run := _cast_ok("INSERT INTO actions (action, power) SELECT 'heal', RANDOM_BETWEEN(3, 3);")
	assert_eq(calls, [["Mage.heal", [3, 3.0]]], "nepoužité tabulky se hry na nic neptají")
	assert_eq(run.stats.actions, 1)
	assert_false(_cast("INSERT INTO actions (action, power) SELECT 'heal', RANDOM_BETWEEN(5, 1);").ok)


func test_cast_stats() -> void:
	var stats: Dictionary = _cast_ok("INSERT INTO actions (action, power) VALUES ('heal', 1), ('heal', 2);").stats
	assert_eq([stats.actions, stats.loop_iterations, stats.nested_loops, stats.recursion_depth, stats.recursive_actions], [2, 0, false, 1, 0])
	stats = _cast_ok("INSERT INTO actions (action, power, target) SELECT 'shoot', 5, id FROM enemies;").stats
	assert_eq([stats.actions, stats.loop_iterations, stats.nested_loops], [3, 3, false])
	stats = _cast_ok("INSERT INTO actions (action, power, target) SELECT 'shoot', 5, id FROM enemies ORDER BY distance LIMIT 1;").stats
	assert_eq([stats.actions, stats.loop_iterations, stats.nested_loops], [1, 1, false])
	stats = _cast_ok("INSERT INTO actions (action, power, target) SELECT 'shoot', 5, a.id FROM enemies a CROSS JOIN enemies b;").stats
	assert_eq([stats.actions, stats.loop_iterations, stats.nested_loops], [9, 9, true])
	stats = _cast_ok("WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n WHERE x < 5) INSERT INTO actions (action, power) SELECT 'heal', x FROM n;").stats
	assert_eq([stats.actions, stats.loop_iterations, stats.nested_loops, stats.recursion_depth, stats.recursive_actions], [5, 5, false, 5, 5])


func test_cast_errors() -> void:
	# [skript, řádek, část hlášky nebo rady]
	for case in [
		["\nINSERT INTO actions (action) VALUES ('shoot');", 2, "power"],
		["INSERT INTO actions (action, power) VALUES ('shot', 1);", 1, "shoot"],
		["INSERT INTO actions (action, power, element) VALUES ('shoot', 1, 'fier');", 1, "fire"],
		["INSERT INTO actions (action, power, target) VALUES ('shoot', 1, 99);", 1, "enemies"],
		["INSERT INTO actions (action, power) VALUES ('heal', 'hodně');", 1, "číslo"],
		["INSERT INTO actions (power) VALUES (1);", 1, "action"],
		["INSERT INTO actions (action) VALUES ('summon');", 1, "ticks"],
		["UPDATE enemies SET hp = 0 WHERE id = 7;", 1, "actions"],
		["DELETE FROM me WHERE hp > 0;", 1, "čtení"],
		["SELECT hps FROM me;", 1, "hp"],
		["SELECT * FROM enemy;", 1, "enemies"],
		["DROP TABLE actions;", 1, "smazat"],
	]:
		var run := _cast(case[0])
		assert_false(run.ok, case[0])
		if not run.ok:
			assert_eq(run.errors[0].line, case[1], case[0])
			assert_string_contains(run.errors[0].message + " " + run.errors[0].hint, case[2])


func test_cast_without_host() -> void:
	assert_false(_compiled("INSERT INTO actions (action, power) VALUES ('heal', 1);").run("cast", [3, 5]).ok)
	assert_false(_compiled("SELECT * FROM enemies;").run("cast", [3, 5]).ok)
	assert_true(_compiled("SELECT 1;").run("cast", [3, 5]).ok)


func test_locked_tables() -> void:
	var flags := {"api": ["Mage.shoot", "Mage.hp", "World.nearestEnemy"]}
	var run := _cast("SELECT * FROM me; SELECT id FROM enemies;", flags)
	assert_true(run.ok, str(run.errors))
	assert_eq(run.output, "40\n7\n")
	for case in [["SELECT mana FROM me;", "odemčen"], ["SELECT * FROM world;", "odemčen"], ["INSERT INTO actions (action, power) VALUES ('heal', 1);", "odemčen"]]:
		run = _cast(case[0], flags)
		assert_false(run.ok, case[0])
		assert_string_contains(run.errors[0].message + run.errors[0].hint, case[1])
	run = _cast("SELECT * FROM enemies;", {"api": ["Mage.shoot"]})
	assert_false(run.ok)
	assert_string_contains(run.errors[0].message, "odemčen")


func test_host_error_stops_spell() -> void:
	var r := _compiled("INSERT INTO actions (action, power) VALUES ('heal', 1), ('heal', 2);")
	r.set_host(func(api, args):
		calls.append([api, args])
		return {"_error": "Došla mana."})
	var run := r.run("cast", [3, 5])
	assert_eq(run.errors[0].message, "Došla mana.")
	assert_eq(calls.size(), 1)


# ---------------------------------------------------------------- výbava, sestavení a bossové

func test_build() -> void:
	var run := _hook("build", [], "UPDATE stats SET hp = 10, speed = 5, magic = (SELECT level FROM player), mana = 2.9;")
	assert_eq(run.value, {"hp": 10, "speed": 5, "magic": 6, "mana": 2, "regen": 0})
	assert_eq(_hook("build", [], "SELECT 1;").value, {"hp": 0, "speed": 0, "magic": 0, "mana": 0, "regen": 0})
	for code in ["DELETE FROM stats;", "INSERT INTO stats VALUES (1, 1, 1, 1, 1);", "UPDATE stats SET hp = NULL;", "UPDATE stats SET hp = 'moc';"]:
		var r := _compiled(code)
		assert_false(r.run("build", []).ok, code)


func test_gear_hooks() -> void:
	var hit := {"amount": 9, "element": 1, "critical": true, "pierce": false}
	var run := _hook("onHit", [hit, 3], "UPDATE incoming SET amount = amount / 2 WHERE element = 'fire' AND critical; INSERT INTO actions (action, power) SELECT 'heal', hp / 10 FROM me;")
	assert_eq(run.value, {"amount": 4, "element": 1, "critical": true, "pierce": false})
	assert_eq(_actions(), [["Mage.heal", [3, 4.0]]])
	assert_eq(hit.amount, 9, "vstup hry se nemění")
	var spell := {"hit": true, "damage": 8, "element": 2, "target": 5}
	run = _hook("onSpellIncoming", [spell, 3], "UPDATE spell SET hit = 0, element = 'wind' WHERE damage > 5;")
	assert_eq(run.value, {"hit": false, "damage": 8, "element": 6, "target": 5})
	assert_eq(run.ref_args, [run.value])
	run = _hook("onCast", [spell, 3], "UPDATE spell SET damage = damage + 3;")
	assert_eq(run.value.damage, 11)
	calls = []
	_hook("onDash", [3], "INSERT INTO actions (action, power, seconds) VALUES ('shield', 4, 1);")
	_hook("onTick", [3, 0.5], "INSERT INTO actions (action, power) SELECT 'heal', dt * 4 FROM tick;")
	_hook("onEvent", [Equipment.RingEvent.values()[0], 3], "INSERT INTO actions (action, text) SELECT 'print', name FROM event;")
	assert_eq(_actions(), [["Mage.shield", [3, 4.0, 1.0]], ["Mage.heal", [3, 2.0]], ["print", [str(Equipment.RingEvent.keys()[0]).to_lower()]]])


func test_boss_spell() -> void:
	assert_eq(_hook("fireball", [11, 12], "SELECT 1;").value, {"hit": true, "damage": 0, "element": 0, "target": 11})
	assert_eq(_hook("fireball", [11, 12], "UPDATE spell SET damage = 30, element = 'fire', target = 'guardian';").value, {"hit": true, "damage": 30, "element": 1, "target": 12})
	for code in ["UPDATE spell SET target = 'guardian';", "UPDATE spell SET element = 'kámen';", "DELETE FROM spell;"]:
		assert_false(_compiled(code).run("fireball", [11]).ok, code)


# ---------------------------------------------------------------- pomocník

const HELPER := """
INSERT INTO actions (action) VALUES ('summon');
CREATE TRIGGER pomocnik AFTER INSERT ON ticks BEGIN
  INSERT INTO state VALUES ('pocet', 1) ON CONFLICT (key) DO UPDATE SET value = value + 1;
  INSERT INTO actions (action, element, power, target) SELECT 'shoot', 'ice', NEW.n, id FROM enemies ORDER BY distance LIMIT 1;
END;
CREATE TRIGGER konec AFTER INSERT ON finish BEGIN
  INSERT INTO actions (action, text) SELECT 'print', value FROM state;
END;"""


func test_familiar() -> void:
	var r := _compiled(HELPER)
	r.set_host(_host)
	assert_true(r.has_function("update"))
	assert_true(r.has_function("on_finish"))
	var run := r.run("cast", [3, 5], {"keep_familiar": true})
	assert_true(run.ok, str(run.errors))
	assert_eq(_actions(), [["World.summon", [5]]])
	assert_true(run.has("familiar"))
	if not run.has("familiar"):
		return
	r.compile("")
	calls = []
	for i in 3:
		var step: Dictionary = run.familiar.familiar_step(_host, false)
		assert_true(step.ok, str(step.errors))
	assert_true(run.familiar.familiar_step(_host, true).ok)
	assert_eq(_actions(), [["Familiar.shoot", [2, Vector2(0, 3), 1.0]], ["Familiar.shoot", [2, Vector2(0, 3), 2.0]], ["Familiar.shoot", [2, Vector2(0, 3), 3.0]], ["print", ["3"]]])


func test_familiar_rules() -> void:
	var r := _compiled("SELECT 1;")
	assert_false(r.has_function("update"))
	assert_false(r.has_function("on_finish"))
	assert_false(_cast(HELPER + "INSERT INTO actions (action) VALUES ('summon');").ok)
	r = _compiled("INSERT INTO actions (action) VALUES ('summon'); CREATE TRIGGER p AFTER INSERT ON ticks BEGIN INSERT INTO actions (action, power) VALUES ('heal', 1); END;")
	r.set_host(_host)
	var run := r.run("cast", [3, 5], {"keep_familiar": true})
	assert_true(run.ok, str(run.errors))
	var step: Dictionary = run.familiar.familiar_step(_host, false)
	assert_false(step.ok)
	assert_string_contains(step.errors[0].message, "Pomocník")
	assert_true(run.familiar.familiar_step(_host, true).ok, "bez triggeru na finish pomocník prostě skončí")


# ---------------------------------------------------------------- odolnost

## Rozbije kousek skriptu: vloží slovo, prohodí slova, smaže řádek nebo změní číslo.
static func _damage(source: String, rng: RandomNumberGenerator) -> String:
	var words := ["SELECT", "FROM", "WHERE", "GROUP BY", "ORDER BY", "NULL", "(", ")", ",", ";", "'", "\"", "*", "-", "1e999", "9999999999999999999", "UNION", "JOIN",
		"BEGIN", "END", "CASE", "OVER", "AS", "sum(", "x'", "--", "/*", "%", "\u0001", "ž"]
	var at := rng.randi_range(0, source.length())
	match rng.randi_range(0, 3):
		0:
			return source.left(at) + words[rng.randi_range(0, words.size() - 1)] + source.substr(at + rng.randi_range(0, 6))
		1:
			var lines := source.split("\n")
			lines.remove_at(rng.randi_range(0, lines.size() - 1))
			return "\n".join(lines)
		2:
			var parts := source.split(" ")
			var from := rng.randi_range(0, parts.size() - 1)
			var to := rng.randi_range(0, parts.size() - 1)
			var kept := parts[from]
			parts[from] = parts[to]
			parts[to] = kept
			return " ".join(parts)
	var digit := str(rng.randi_range(0, 9))
	return source.replace(digit, ["0", "-1", "NULL", "'x'", "2.5", "99999999999"][rng.randi_range(0, 5)])


func test_damaged_programs() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 147
	var sources: Array = _scripts().map(func(file): return FileAccess.get_file_as_string(EXAMPLES.path_join(file)))
	sources.append(HELPER)
	var passed := 0
	for i in 500:
		var source: String = sources[rng.randi_range(0, sources.size() - 1)]
		if rng.randf() < 0.5:
			var lines := source.split("\n")
			source = "\n".join(lines.slice(0, rng.randi_range(1, lines.size())))
		for j in rng.randi_range(1, 3):
			source = _damage(source, rng)
		var r := Runtime.new()
		var result := r.compile(source)
		if not result.ok:
			var error: Dictionary = result.diagnostics[0]
			if error.message.is_empty() or error.line < 1 or error.col < 1:
				fail_test("chyba bez hlášky nebo místa: %s\n%s" % [error, source])
			continue
		passed += 1
		r.set_host(_host)
		var entry: String = ["query", "cast", "onHit", "build"][i % 4]
		var run := r.run(entry, {"query": [], "cast": [3, 5], "onHit": [{"amount": 1}, 3], "build": []}[entry], {"max_steps": 1500, "trace": true})
		if not run.ok and run.errors[0].message.is_empty():
			fail_test("chyba běhu bez hlášky: " + source)
	gut.p("poškozených skriptů prošlo překladem: %d z 500" % passed)
	assert_gt(passed, 20)


func test_runtime_is_freed() -> void:
	var r := _compiled(HELPER + "WITH RECURSIVE n(x) AS (SELECT 1 UNION ALL SELECT x + 1 FROM n WHERE x < 5) SELECT x, (SELECT max(id) FROM enemies WHERE id > x) FROM n;")
	r.set_host(_host)
	assert_true(r.run("cast", [3, 5]).ok)
	var watched: Array = [weakref(r), weakref(r._database), weakref(r._database.tables.actions)]
	r = null
	for reference: WeakRef in watched:
		assert_null(reference.get_ref())


## Uložený plán triggeru nesmí držet databázi, která drží trigger: po běhu nezbude žádný objekt navíc.
func test_nothing_is_left_after_run() -> void:
	const TABLES := "CREATE TABLE t (a); CREATE TABLE l (n); "
	const BODIES := {"changes": "INSERT INTO l VALUES (changes());", "rowid": "INSERT INTO l VALUES (last_insert_rowid());",
		"dotaz": "INSERT INTO l SELECT changes() + n FROM (SELECT last_insert_rowid() AS n) WHERE changes() >= 0;", "sloupec": "INSERT INTO l VALUES (NEW.a);"}
	var scripts := {
		"nespuštěný": TABLES + "CREATE TRIGGER g AFTER INSERT ON t BEGIN INSERT INTO l VALUES (changes()); END;",
		"WHEN": TABLES + "CREATE TRIGGER g AFTER INSERT ON t WHEN last_insert_rowid() >= changes() BEGIN SELECT 1; END; INSERT INTO t VALUES (1), (2);",
		"bez triggeru": TABLES + "INSERT INTO t VALUES (1); SELECT changes(), last_insert_rowid();",
		"pohled a CHECK": TABLES + "CREATE VIEW v AS SELECT changes() AS c; SELECT * FROM v; CREATE TABLE c (a CHECK (a > 0) DEFAULT 1, b REFERENCES c); INSERT INTO c DEFAULT VALUES;",
		"chyba": TABLES + "CREATE TRIGGER g AFTER INSERT ON t BEGIN SELECT changes(), RAISE(ABORT, 'dost'); END; INSERT INTO t VALUES (1);",
	}
	for name: String in BODIES:
		scripts[name] = TABLES + "CREATE TRIGGER g AFTER INSERT ON t BEGIN %s END; INSERT INTO t VALUES (1), (2); SELECT * FROM l;" % BODIES[name]
	for name: String in scripts:
		_run_and_forget(scripts[name])
		var before := Performance.get_monitor(Performance.OBJECT_COUNT)
		for i in 3:
			_run_and_forget(scripts[name])
		assert_eq(Performance.get_monitor(Performance.OBJECT_COUNT), before, name)
	for familiar in ["changes() >= 0", "last_insert_rowid() + changes() >= 0", "NEW.n > 0"]:
		var code := HELPER.replace("AFTER INSERT ON ticks BEGIN", "AFTER INSERT ON ticks WHEN %s BEGIN INSERT INTO state VALUES (NEW.n, changes() + last_insert_rowid());" % familiar)
		_summon_and_forget(code)
		var before := Performance.get_monitor(Performance.OBJECT_COUNT)
		_summon_and_forget(code)
		assert_eq(Performance.get_monitor(Performance.OBJECT_COUNT), before, familiar)


func _run_and_forget(code: String) -> void:
	_compiled(code).run("query", [], {"tables": {}})


func _summon_and_forget(code: String) -> void:
	var r := _compiled(code)
	r.set_host(_host)
	var run := r.run("cast", [3, 5], {"keep_familiar": true})
	assert_true(run.ok, str(run.errors))
	for last in [false, false, false, true]:
		var step: Dictionary = run.familiar.familiar_step(_host, last)
		assert_true(step.ok, str(step.errors))
	calls = []

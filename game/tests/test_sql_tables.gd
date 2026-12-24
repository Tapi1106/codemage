extends GutTest
## D-268: okno úkolu v SQL ukazuje vstupní tabulky a výsledek testu jako tabulku.

const QUEST := {"type": "write_function", "code_language": "sql", "tests": [
	{"visible": false, "tables": {"skryta": {"columns": ["a"], "rows": [[1]]}}, "expect": []},
	{"visible": true, "tables": {"kosiky": {"columns": ["kdo", "vejce"], "rows": [["Anežka", 12.0], ["[Bára]", null]]}}, "expect": []}]}


func _plain(bbcode: String) -> String:
	var label := RichTextLabel.new()
	label.bbcode_enabled = true
	add_child_autofree(label)
	label.text = bbcode
	return label.get_parsed_text()


func test_quest_shows_tables_of_its_first_visible_test() -> void:
	var text := _plain(SqlTables.of_quest(QUEST))
	for part in ["kosiky", "kdo", "vejce", "Anežka", "12", "[Bára]", "NULL"]:
		assert_string_contains(text, part)
	assert_false(text.contains("12.0"), "celé číslo z JSONu nemá desetinnou tečku")
	assert_false(text.contains("skryta"), "skrytý test svoje tabulky neprozradí")
	assert_eq(SqlTables.of_quest({"type": "write_function", "tests": [{"args": [1], "expect": 2}]}), "", "úkol bez tabulek nic neukazuje")


func test_demo_tables_have_priority_and_long_tables_are_shortened() -> void:
	var rows: Array = range(20).map(func(i): return [i])
	var text := _plain(SqlTables.of_quest({"type": "demo", "tables": {"cisla": {"columns": ["n"], "rows": rows}}}))
	assert_string_contains(text, "7")
	assert_false(text.contains("19"))
	assert_string_contains(text, str(20 - SqlTables.MAX_ROWS))


func test_result_shows_expected_and_actual_rows() -> void:
	var editor := QuestEditor.new()
	add_child_autofree(editor)
	var failed := {"passed": false, "visible": true, "index": 1, "tables": QUEST.tests[1].tables, "columns": ["kdo"],
		"expect": [["Matěj"]], "actual": [["Anežka"]], "args": []}
	var text := _plain(editor._table_result(failed, "x"))
	assert_string_contains(text, "Matěj")
	assert_string_contains(text, "Anežka")
	failed.actual = "no such column: jmeno"
	assert_string_contains(_plain(editor._table_result(failed, "x")), "no such column")
	failed.actual = []
	assert_string_contains(_plain(editor._table_result(failed, "x")), "žádný řádek" if Loc.language == "cs" else "no rows")

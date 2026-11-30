extends GutTest
## M10 (D-073): quest typu „native“ – projekt z více souborů přeloží skutečný kompilátor, testy stdin → stdout,
## chyby kompilátoru s českým vysvětlením; okno questu má záložky souborů.

const QUEST := {"id": "test_native", "type": "native", "phase": 8,
	"tests": [{"input": "3 4\n", "expect_output": "7\n", "visible": true}, {"input": "-2 2\n", "expect_output": "0\n", "visible": false, "category": "záporná čísla"}]}

var _has_compiler := false


func before_all() -> void:
	_has_compiler = not Quests.native_compiler().is_empty()


func test_split_and_join_files() -> void:
	var files := {"main.cpp": "#include \"soucet.h\"\nint main() {}\n", "soucet.h": "int soucet(int a, int b);\n"}
	var text := CompilerBackend.join_files(files)
	assert_string_contains(text, "// ===== soubor: soucet.h =====")
	assert_eq(CompilerBackend.split_files(text), files)
	assert_eq(CompilerBackend.split_files("int main() {}\n"), {"main.cpp": "int main() {}\n"})
	assert_eq(CompilerBackend.join_files({"main.cpp": "x"}), "x")


func test_native_quest_passes_with_multi_file_project() -> void:
	if not _has_compiler:
		pending("v počítači není kompilátor C++")
		return
	var code := CompilerBackend.join_files({
		"main.cpp": "#include <iostream>\n#include \"soucet.h\"\nint main() {\n    int a, b;\n    std::cin >> a >> b;\n    std::cout << soucet(a, b) << \"\\n\";\n}\n",
		"soucet.h": "#pragma once\nint soucet(int a, int b);\n",
		"soucet.cpp": "#include \"soucet.h\"\nint soucet(int a, int b) { return a + b; }\n"})
	var r := Quests.evaluate_def(QUEST, code)
	assert_true(r.passed, str(r))


func test_native_quest_explains_compiler_and_linker_errors() -> void:
	if not _has_compiler:
		pending("v počítači není kompilátor C++")
		return
	var r := Quests.evaluate_def(QUEST, "#include <iostream>\nint main() {\n    int a, b\n    std::cin >> a >> b;\n}\n")
	assert_false(r.passed)
	assert_false(r.compile_errors.is_empty())
	assert_eq(r.compile_errors[0].rule, "missing_semicolon", str(r.compile_errors))
	r = Quests.evaluate_def(QUEST, "#include <iostream>\nint soucet(int a, int b);\nint main() { std::cout << soucet(1, 2); }\n")
	assert_true(r.compile_errors.any(func(d): return d.stage == "linker"), str(r.compile_errors))


func test_wrong_output_and_exit_code() -> void:
	if not _has_compiler:
		pending("v počítači není kompilátor C++")
		return
	var r := Quests.evaluate_def(QUEST, "#include <iostream>\nint main() {\n    int a, b;\n    std::cin >> a >> b;\n    std::cout << a * b << \"\\n\";\n    return 1;\n}\n")
	assert_false(r.passed)
	assert_string_contains(r.results[0].message, "Návratový kód 1")


func test_missing_compiler_is_reported() -> void:
	var saved := Quests.native_compiler()
	Quests.set_native_compiler({})
	var r := Quests.evaluate_def(QUEST, "int main() {}\n")
	Quests.set_native_compiler(saved)
	assert_false(r.passed)
	assert_string_contains(str(r.violations), "chybí kompilátor")


func test_quest_editor_file_tabs() -> void:
	var ed := QuestEditor.new()
	add_child_autofree(ed)
	await wait_process_frames(1)
	var q := QUEST.duplicate(true)
	q.starter_code = CompilerBackend.join_files({"main.cpp": "int main() {}\n", "soucet.h": "int soucet(int a, int b);\n"})
	ed._open(q, "Test", "", q.starter_code)
	assert_true(ed.code_panel.native)
	assert_false(ed.code_panel.palette_enabled, "dílky 1. dějství (print, výstřel) se u skutečného C++ nenabízejí")
	assert_eq(ed.code_panel.get_code(), "int main() {}\n")
	assert_true(ed.select_file("soucet.h"))
	assert_eq(ed.code_panel.get_code(), "int soucet(int a, int b);\n")
	ed.code_panel.set_code("int soucet(int a, int b);\nint rozdil(int a, int b);\n")
	ed.select_file("main.cpp")
	assert_string_contains(ed.current_code(), "int rozdil(int a, int b);")
	assert_true(ed.code_panel.compile_now().ok, "herní interpret skutečné C++ nekontroluje")
	ed.close()


func test_quest_editor_adds_native_files() -> void:
	var ed := QuestEditor.new()
	add_child_autofree(ed)
	await wait_process_frames(1)
	var q := QUEST.duplicate(true)
	q.bundled = ["doctest.h"]
	ed._open(q, "Test", "", "int main() {}\n")
	for name in ["MAIN.cpp", "doctest.h", "../part.cpp", "CON.h", "part.txt"]:
		ed._submit_new_file(name)
	assert_eq(CompilerBackend.split_files(ed.current_code()), {"main.cpp": "int main() {}\n"})
	ed._submit_new_file("part.cpp")
	ed.code_panel.set_code("int part() { return 42; }\n")
	ed._submit_new_file("part.h")
	ed.code_panel.set_code("int part();\n")
	assert_eq(CompilerBackend.split_files(ed.current_code()), {
		"main.cpp": "int main() {}\n", "part.cpp": "int part() { return 42; }\n", "part.h": "int part();\n",
	})
	ed._open(q, "Test", "", ed.current_code())
	assert_true(ed.select_file("part.cpp"))
	assert_eq(ed.code_panel.get_code(), "int part() { return 42; }\n")
	ed.close()


func after_all() -> void:
	CompilerBackend.ci_cleanup()   # viz test_m10_compiler.gd


func test_settings_compiler_choice_and_rescan() -> void:
	var panel := SettingsPanel.new()
	add_child_autofree(panel)
	await wait_process_frames(1)
	var pick: OptionButton = panel.find_child("CompilerPick", true, false)
	assert_not_null(pick, "v nastavení je výběr kompilátoru")
	panel.fill_compilers(pick)
	if Quests.native_compilers.is_empty():
		assert_string_contains(pick.get_item_text(1), "nainstaluj")
		return
	var last: Dictionary = Quests.native_compilers.back()
	pick.select(pick.item_count - 1)
	pick.item_selected.emit(pick.item_count - 1)
	assert_eq(Settings.compiler_path, str(last.path))
	assert_eq(Quests.native_compiler().path, last.path, "zvolený kompilátor se použije")
	pick.select(0)
	pick.item_selected.emit(0)
	assert_eq(Settings.compiler_path, "")
	assert_eq(Quests.native_compiler().path, Quests.native_compilers[0].path)


func test_compile_runs_in_background_thread() -> void:
	if not _has_compiler:
		pending("v počítači není kompilátor C++")
		return
	var ed := QuestEditor.new()
	add_child_autofree(ed)
	await wait_process_frames(1)
	var q := QUEST.duplicate(true)
	var good := "#include <iostream>\nint main() {\n    int a, b;\n    std::cin >> a >> b;\n    std::cout << a + b << \"\\n\";\n}\n"
	q.starter_code = good
	ed._open(q, "Test", "", good)
	ed.run_tests_async()
	assert_true(ed._run_btn.disabled, "během překladu nejde spustit znovu")
	var frames := 0
	while ed._build_thread != null and frames < 600:
		await wait_process_frames(1)
		frames += 1
	assert_null(ed._build_thread, "překlad doběhl")
	assert_true(ed.last_result.get("passed", false), str(ed.last_result))
	assert_false(ed._turn_in.disabled)
	assert_false(ed._run_btn.disabled)
	ed.close()

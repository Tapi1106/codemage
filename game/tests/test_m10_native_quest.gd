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
	assert_eq(ed.code_panel.get_code(), "int main() {}\n")
	assert_true(ed.select_file("soucet.h"))
	assert_eq(ed.code_panel.get_code(), "int soucet(int a, int b);\n")
	ed.code_panel.set_code("int soucet(int a, int b);\nint rozdil(int a, int b);\n")
	ed.select_file("main.cpp")
	assert_string_contains(ed.current_code(), "int rozdil(int a, int b);")
	assert_true(ed.code_panel.compile_now().ok, "herní interpret skutečné C++ nekontroluje")


func after_all() -> void:
	CompilerBackend.ci_cleanup()   # viz test_m10_compiler.gd

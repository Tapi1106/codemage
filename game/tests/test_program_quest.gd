extends GutTest

const QUEST := "r4_program"


func before_each() -> void:
	GameState.new_game()


func test_runtime_input_is_per_run() -> void:
	var runtime := CppLiteRuntime.new()
	var compiled := runtime.compile("int main() { int x; std::cin >> x; std::cout << x << std::endl; }", {"phase": 4})
	assert_true(compiled.ok)
	assert_eq(runtime.run("main", [], {"input": "-12\n"}).output, "-12\n")
	assert_eq(runtime.run("main", [], {"input": "8"}).output, "8\n")
	assert_eq(runtime.run("main").output, "0\n")


func test_program_is_available_in_region_four_at_phase_four() -> void:
	assert_false(Quests.available(QUEST))
	GameState.region = 4
	assert_false(Quests.available(QUEST))
	GameState.set_phase(4)
	assert_true(Quests.available(QUEST))
	var journal := Journal.new()
	add_child_autofree(journal)
	journal.open()
	journal.show_quest(QUEST)
	watch_signals(Quests)
	journal._open_btn.pressed.emit()
	assert_signal_emitted_with_parameters(Quests, "request_ui", ["open_quest", QUEST])
	assert_eq(Quests.state(QUEST), "active")


func test_console_preview_and_submission_are_independent() -> void:
	GameState.region = 4
	GameState.set_phase(4)
	Quests.start(QUEST)
	var editor := QuestEditor.new()
	add_child_autofree(editor)
	editor.open_quest(QUEST)
	editor.code_panel.set_code(Quests.defs[QUEST].solution)
	editor._program_input.text = "6\n7"
	assert_true(editor.run_program().ok)
	assert_eq(editor._program_output.text, "42\n")
	assert_eq(Quests.state(QUEST), "active")
	assert_true(editor.run_tests().passed)
	assert_true(editor.turn_in())
	assert_eq(Quests.state(QUEST), "done")
	assert_has(GameState.codex, "main_cout")


func test_program_reports_compile_runtime_and_hidden_failures() -> void:
	var q: Dictionary = Quests.defs[QUEST]
	assert_false(Quests.evaluate_def(q, "int f() { return 0; }").passed)
	assert_false(Quests.evaluate_def(q, "int main( {").compile_errors.is_empty())
	var runtime := Quests.evaluate_def(q, "int main() { int x = 0; std::cout << 1 / x; }")
	assert_false(runtime.passed)
	assert_false(runtime.results[0].message.is_empty())
	var hardcoded := Quests.evaluate_def(q, "int main() { std::cout << 12 << std::endl; }")
	assert_false(hardcoded.passed)
	assert_true(hardcoded.results[0].passed)
	assert_false(hardcoded.results[1].visible)
	assert_false(hardcoded.results[1].passed)

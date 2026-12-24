extends GutTest
## DESIGN_ONBOARDING: pomůcky editoru (§5), žebřík a typy questů (§4), obtížnost a adaptivní pomoc (§6),
## Strom Znalostí a nástěnka (§7), Kodex „Ve skutečném světě“ a export grimoáru (§8).

func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()


func _panel() -> CodePanel:
	var cp := CodePanel.new()
	add_child_autofree(cp)
	return cp


func test_token_tooltips() -> void:
	var cp := _panel()
	cp.set_code("void cast(Mage& me, World& world) {\n    int sila = 5;\n    me.shoot(Element::Ice, me.facing(), sila);\n}\n")
	assert_string_contains(cp.tooltip_at(1, 5), "celé číslo", "int")
	assert_string_contains(cp.tooltip_at(1, 16), "středník", ";")
	assert_string_contains(cp.tooltip_at(2, 23), "led", "Element::Ice")
	assert_string_contains(cp.tooltip_at(2, 8), "vystřel", "shoot")
	assert_string_contains(cp.tooltip_at(0, 34), "blok", "{")
	assert_ne(cp.show_tip_at(1, 5), "")
	assert_true(cp._tip.visible)


func test_variables_panel_shows_loop_history() -> void:
	var cp := _panel()
	cp.flags = CppLiteRuntime.flags_for_phase(8)
	cp.trace_provider = func(rt, _statements): rt.set_host(func(_f, _a): return null); return rt.run("test", [], {"trace": true})
	cp.set_variables_visible(true)
	cp.set_code("int test() {\n    int s = 0;\n    for (int i = 1; i <= 3; i++) s += i;\n    return s;\n}\n")
	assert_eq(cp.variables.value_of("s"), "6")
	assert_eq(cp.variables.history_of("s"), ["0", "1", "3", "6"])



func test_debugger_steps_over_executed_lines_and_shows_values() -> void:
	var cp := _panel()
	cp.trace_provider = func(rt, statements): return rt.run("test", [], {"trace": true, "trace_statements": statements})
	cp.set_variables_visible(true)
	assert_false(cp._debug_bar.visible, "krokování se otevře až se Smyčkovými horami")
	GameState.set_phase(3)
	cp.set_variables_visible(true)
	assert_true(cp._debug_bar.visible)
	cp.set_code("int test() {\n    int n = 1;\n    if (n == 0) n = 3;\n    n += 2;\n    return n;\n}\n")
	cp._step_debugger()
	assert_eq(cp._debug_line, 1)
	assert_eq(cp.variables.value_of("n"), "")
	cp._step_debugger()
	assert_eq(cp._debug_line, 2)
	assert_eq(cp.variables.value_of("n"), "1")
	cp._step_debugger()
	assert_string_contains(cp._debug_status.text, "Podmínka neplatí.")
	cp._step_debugger()
	assert_eq(cp._debug_line, 3)
	cp._step_debugger()
	assert_eq(cp._debug_line, 4)
	assert_eq(cp.variables.value_of("n"), "3")
	cp._step_debugger()
	assert_eq(cp._debug_line, -1)


func test_debugger_explains_the_result_of_a_condition() -> void:
	var cp := _panel()
	cp.early_steps = true
	cp.trace_provider = func(rt, statements): return rt.run("f", [], {"trace": true, "trace_statements": statements})
	cp.set_code("int f() {\n    int x = 1;\n    if (x == 0) { return 7; }\n    return x;\n}\n")
	cp.set_variables_visible(true)
	cp._step_debugger()
	cp._step_debugger()
	cp._step_debugger()
	assert_string_contains(cp._debug_status.text, "Podmínka neplatí.")
	assert_eq(cp._debug_line, 2)
	assert_eq(cp.variables.value_of("x"), "1")
	cp._step_debugger()
	assert_eq(cp._debug_line, 3)


func test_explain_line_and_friendly_errors() -> void:
	var cp := _panel()
	cp.set_code("int f(int a) {\n    int s = a * 2;\n    return s;\n}\n")
	assert_string_contains(cp.explain_line(1), "Vytvoří")
	assert_string_contains(cp.explain_line(2), "Vrátí")
	assert_string_contains(cp.explain_line(3), "blok")
	cp.set_code("int f(int a) {\n    int s = a * 2\n    return s;\n}\n")
	var text := CodePanel.format_diagnostic(cp.diagnostics()[0])
	assert_string_contains(text, "Chybí středník")
	assert_string_contains(text, "Jak opravit")
	assert_string_contains(text, "codex:semicolon")
	assert_string_contains(text, "int sila = 5;")
	assert_string_contains(text, "[url=line:")
	cp._on_meta("line:3:5")
	assert_eq(cp.editor.get_caret_line(), 2)
	assert_eq(cp.editor.get_caret_column(), 4)
	var original := str(cp.diagnostics()[0].message)
	assert_false(cp.diagnostics_view.get_parsed_text().contains(original))
	cp._on_meta("diagnostic-details")
	assert_string_contains(cp.diagnostics_view.get_parsed_text(), original)
	cp._on_meta("diagnostic-details")
	assert_false(cp.diagnostics_view.get_parsed_text().contains(original))


func test_common_mistakes_detected() -> void:
	var cp := _panel()
	cp.set_code("int f(int a) {\n    if (a > 0);\n    return 1;\n}\n")
	assert_true(cp.diagnostics().any(func(d): return d.code == "empty_if"))
	var r := {"results": [{"passed": false, "expect": 10, "actual": 9}]}
	assert_string_contains(" ".join(EditorHelp.test_mistakes("for (int i = 0; i <= n; i++)", r)), "o jedna vedle")


func test_change_highlight_and_history() -> void:
	var cp := _panel()
	cp.original_code = "int a() {\n    return 1;\n}\n"
	cp.set_code("int a() {\n    return 2;\n}\n")
	assert_eq(cp.changed_lines(), [1])
	cp.remember()
	cp.set_code("int a() {\n    return 3;\n}\n")
	cp.remember()
	assert_true(cp.restore_previous())
	assert_string_contains(cp.get_code(), "return 2;")


func test_palette_respects_phase() -> void:
	var cp := _panel()
	cp.flags = {"phase": 1}
	cp.refresh_palette()
	await wait_process_frames(1)
	var texts: Array = cp._palette.get_children().filter(func(c): return not c.is_queued_for_deletion()).map(func(b): return b.text)
	assert_true(texts.has("+ int"))
	assert_false(texts.has("+ for"), "cykly se ve fázi 1 neukazují")


func test_all_quest_reference_solutions_pass() -> void:
	GameState.language_phase = 1
	for id in Quests.defs:
		var q: Dictionary = Quests.defs[id]
		if not q.has("solution") or q.type in ["talk", "boss", "combat"]:
			continue
		var r := Quests.evaluate_def(q, str(q.solution))
		assert_true(r.passed, "%s: referenční řešení projde %s" % [id, str(r.violations) + str(r.compile_errors)])


func test_parsons_quest_and_distractor() -> void:
	var q: Dictionary = Quests.defs.r1_v1
	var p := ParsonsPanel.new()
	add_child_autofree(p)
	p.setup(q.lines, q.distractors)
	p.arrange(q.lines, q.solution_order)
	assert_true(Quests.evaluate_def(q, p.code()).passed)
	p.remove_line(3)
	p.add_line("return strazni")
	assert_false(Quests.evaluate_def(q, p.code()).passed, "falešný řádek neprojde")


func test_difficulty_modes() -> void:
	Settings.difficulty = "ucen"
	assert_eq(Quests.hint_cost(2), 0, "Učeň: 2. nápověda zdarma")
	Settings.difficulty = "kouzelnik"
	assert_eq(Quests.hint_cost(2), 1)
	Settings.difficulty = "arcimag"
	assert_eq(Quests.max_hint_level(), 1)
	assert_eq(Settings.hack_points(3), 2)


func test_adaptive_help() -> void:
	Quests.start("r1_q02")
	for i in 3:
		Quests.note_test_failure("r1_q02")
	assert_eq(Quests.adaptive_offer("r1_q02"), "hint")
	var runes := GameState.hint_runes
	assert_ne(Quests.reveal_free_hint("r1_q02"), "")
	assert_eq(GameState.hint_runes, runes, "nabídnutá nápověda je zdarma")
	for i in 2:
		Quests.note_test_failure("r1_q02")
	assert_eq(Quests.adaptive_offer("r1_q02"), "example")


func test_knowledge_mastery_and_boss_gate() -> void:
	assert_false(Knowledge.boss_ready("r1_boss").ok)
	Knowledge.mark_familiar("variables")
	assert_eq(Knowledge.status("variables"), "familiar")
	for i in 3:
		Knowledge.on_quest_completed("q%d" % i, ["variables", "expressions", "integer_division"], 0)
	assert_eq(Knowledge.status("variables"), "mastered")
	assert_true(Knowledge.boss_ready("r1_boss").ok)
	Knowledge.on_quest_completed("hinted", ["types"], 3)
	assert_eq(Knowledge.status("types"), "familiar", "s nápovědou 3. úrovně se do zvládnutí nepočítá")
	assert_true(Quests.check("boss_ready:r1_boss"))


func test_notice_board_prefers_weak_concepts() -> void:
	Knowledge.on_quest_completed("a", ["variables", "expressions"], 0)
	Knowledge.on_quest_completed("b", ["integer_division"], 0)
	for i in 4:
		Knowledge.on_failure(["integer_division"])
	var board := Knowledge.refresh_board(5)
	assert_gt(board.size(), 0)
	assert_true(board[0].concepts.has("integer_division"), "chyby → výzva na celočíselné dělení první")
	for ch in board:
		var r := Quests.evaluate_def(ch, str(ch.solution))
		assert_true(r.passed, "výzva %s má funkční řešení" % ch.id)
	Knowledge.on_challenge_completed(board[0])
	assert_eq(Knowledge.board.size(), board.size() - 1)


func test_codex_real_world_and_deviations() -> void:
	var rw := Codex.bbcode("real_world_r1")
	assert_string_contains(rw, "Ve skutečném světě")
	assert_string_contains(rw, "std::cout")
	var g := Codex.bbcode("game_vs_cpp")
	assert_string_contains(g, "Windows 32 bitů")
	assert_string_contains(Codex.bbcode("ub"), "varováním")


func test_grimoire_export() -> void:
	var src := GrimoireExport.build_source()
	assert_string_contains(src, "#include \"codemage_api.hpp\"")
	assert_string_contains(src, "void cast_1(Mage& me, World& world)")
	assert_string_contains(src, "int main()")
	var path := GrimoireExport.export_files()
	assert_ne(path, "")
	assert_true(FileAccess.file_exists("user://export/codemage_api.hpp"))


func test_appearance_settings_update_open_editor() -> void:
	var previous := Settings.to_dict()
	var editor := CodePanel.new()
	add_child_autofree(editor)
	var syntax := editor.editor.syntax_highlighter as LanguageHighlighter
	var parchment := UiTheme.parchment_style()
	var original := parchment.texture
	Settings.readable_font = true
	Settings.colorblind_syntax = true
	Settings.high_contrast = true
	Settings.editor_font_size = 33
	Settings.apply()
	await get_tree().process_frame
	assert_eq(editor.editor.get_theme_font("font").get_font_name(), "Atkinson Hyperlegible Mono")
	assert_eq(editor.editor.get_theme_font_size("font_size"), 33)
	assert_eq(syntax.get_keyword_color("return"), Color("#ffb55a"))
	assert_eq(syntax.get_keyword_color("int"), Color("#78c8ff"))
	assert_eq(editor.editor.get_theme_color("font_color"), Color.WHITE)
	assert_ne(parchment.texture, original)
	for key in ["readable_font", "colorblind_syntax", "high_contrast", "editor_font_size"]:
		Settings.set(key, previous[key])
	Settings.apply()
	assert_eq(parchment.texture, original)

extends GutTest
## DESIGN 2 + 6: každý quest má platná data a referenční řešení, které projde všemi testy;
## výchozí kód neprojde; skryté testy; nápovědy za runy; hvězdy.


func before_each() -> void:
	Settings.difficulty = "kouzelnik"   # testy pravidel počítají se standardní obtížností
	GameState.new_game()
	Quests.reset()


func _valid_ids() -> Array:
	return Quests.defs.keys()


func test_every_quest_has_valid_data() -> void:
	assert_gt(Quests.defs.size(), 9, "Region 1: hlavní + 8 questů + boss")
	for id in Quests.defs:
		var q: Dictionary = Quests.defs[id]
		if q.type == "field":
			for key in ["title_cs", "title_en", "story_cs", "story_en"]:
				assert_false(str(q.get(key, "")).is_empty(), id + ": " + key)
		elif q.has("own_title"):
			for locale in ["cs", "en"]:
				assert_false(str(q.own_title.get(locale, "")).is_empty(), id + ": title " + locale)
				var story: Dictionary = q.own_story
				assert_false(str(story.get("text_" + locale, story.get(locale, ""))).is_empty(), id + ": story " + locale)
		else:
			assert_true(Loc.has_key(q.title_key), id + ": title_key v CSV")
			assert_true(Loc.has_key(q.story_key), id + ": story_key v CSV")
		for h in q.get("hints", []):
			assert_true(h is Dictionary or Loc.has_key(h), id + ": " + str(h))
		for p in q.get("prerequisites", []):
			assert_true(Quests.defs.has(p), id + ": prerekvizita " + p)
		for r in q.get("requires", []):
			assert_true(Quests.defs.has(r), id + ": requires " + r)
		for u in q.get("rewards", {}).get("unlocks", []):
			if str(u).begins_with("codex:"):
				assert_true(Codex.has_entry(str(u).substr(6)), id + ": " + str(u))


func test_every_code_quest_reference_solution_passes() -> void:
	for id in Quests.defs:
		if not Quests.is_code_quest(id) or Quests.defs[id].get("project", false):   # Knihu cechu řeší test_project.gd
			continue
		var q: Dictionary = Quests.defs[id]
		if q.type == "native" and Quests.native_compiler().is_empty():
			continue   # 2. dějství: bez kompilátoru v počítači nejde ověřit (CI kompilátor má)
		assert_true(q.has("solution"), id + " má solution")
		var r := Quests.evaluate_def(q, q.solution)
		assert_true(r.passed, "%s: referenční řešení projde (%s %s)" % [id, str(r.violations), str(r.compile_errors)])
		if q.get("stars", {}).has("statements_le"):
			assert_true(int(r.statements) <= int(q.stars.statements_le), id + ": řešení dosáhne na 3★")


func test_starter_code_does_not_pass() -> void:
	for id in Quests.defs:
		if not Quests.is_code_quest(id) or Quests.defs[id].type in ["predict_output", "demo", "parsons"]:
			continue
		if Quests.defs[id].get("starter_passes", false):   # Kovárna Překladače: hotový program, ověřuje se kompilátor
			continue
		if Quests.defs[id].type == "native" and Quests.native_compiler().is_empty():
			continue
		if Quests.defs[id].get("starter_needs_sanitizer", false) and not CompilerBackend.sanitizer_available(Quests.native_compiler()):
			continue   # chyba paměti bez sanitizeru často „projde“ – to je přesně lekce Kovárny Paměti
		var r := Quests.evaluate_def(Quests.defs[id], Quests.defs[id].starter_code)
		assert_false(r.passed, id + ": výchozí kód nesmí projít")


func test_combat_quest_solution_is_valid_short_reflex() -> void:
	var q: Dictionary = Quests.defs["r1_q07"]
	var s := SpellData.new()
	s.code = q.solution
	assert_true(s.compile(GameState.feature_flags()), "řešení r1_q07 se zkompiluje se svitky R1")
	assert_true(s.statements <= int(q.constraints.max_statements))
	assert_eq(s.analysis.type, "reflex")


func test_hidden_test_failure_shows_only_number_and_category() -> void:
	# průměr bez závorek: viditelný test (4,8) selže
	var r := Quests.evaluate("r1_q03", "int prumer(int a, int b) {\n    return a + b / 2;\n}\n")
	assert_false(r.passed)
	var editor := QuestEditor.new()
	add_child_autofree(editor)
	editor.open_quest("r1_q03")
	var text := editor.format_results(Quests.evaluate("r1_q03", "int prumer(int a, int b) {\n    return (a + b) / 2;\n}\n"))
	assert_string_contains(text, "skrytý test č. 3")
	var wrong := editor.format_results(Quests.evaluate("r1_q03", "int prumer(int a, int b) {\n    return (a + b + 1) / 2;\n}\n"))
	assert_string_contains(wrong, "skrytý test č. 3 selhal (lichý součet)")
	assert_false(wrong.contains("(7, 8)"), "vstup skrytého testu se neukazuje")


func test_constraints_forbidden_loops_and_conditions_locked_in_phase_one() -> void:
	Quests.start("r1_q03")
	var ok := Quests.evaluate("r1_q03", Quests.defs.r1_q03.solution)
	assert_true(ok.passed)
	var loop := Quests.evaluate("r1_q03", "int prumer(int a, int b) {\n    while (a < b) a++;\n    return a;\n}\n")
	assert_false(loop.passed, "cykly jsou zakázané (a navíc zamčené fází)")
	var cond := Quests.evaluate("r1_q03", "int prumer(int a, int b) {\n    if (a > b) return a;\n    return (a + b) / 2;\n}\n")
	assert_false(cond.passed, "podmínky přijdou až v Lese (D-157)")


func test_fix_bug_limits_changes() -> void:
	var r := Quests.evaluate("r1_q04", "double polovina(int x) {\n    double a = x;\n    double b = 2;\n    return a / b;\n}\n")
	assert_false(r.passed, "moc úprav oproti původnímu kódu")
	assert_true(r.violations.any(func(v): return str(v).contains("úprav")))


func test_fill_blanks_requires_no_blanks() -> void:
	var r := Quests.evaluate("r1_q01", Quests.defs.r1_q01.starter_code)
	assert_false(r.passed)


func test_predict_output() -> void:
	assert_false(Quests.evaluate("r1_q05", "2").passed)
	assert_true(Quests.evaluate("r1_q05", " 1 ").passed)


func test_hack_quest_goal_and_reflection() -> void:
	var src: String = Quests.defs.r1_q08.starter_code
	assert_false(Quests.evaluate("r1_q08", src).passed, "původní kouzlo zraní")
	assert_true(Quests.evaluate("r1_q08", src.replace("s.damage = 10;", "s.damage = 0; ")).passed)
	var refl := Quests.evaluate("r1_q08", src.replace("s.target = t;", "s.target = ucitel;"))
	assert_true(refl.passed, "odraz na učitele")
	assert_true(refl.results[0].reflected)
	var locked := Quests.evaluate("r1_q08", src.replace("s.hit = true;", "s.hit = false;"))
	assert_false(locked.passed, "zamčený řádek")


func test_hints_cost_runes_and_cancel_stars() -> void:
	GameState.hint_runes = 3
	Quests.start("r1_q02")
	assert_ne(Quests.reveal_hint("r1_q02"), "", "1. nápověda zdarma")
	assert_eq(GameState.hint_runes, 3)
	assert_ne(Quests.reveal_hint("r1_q02"), "")
	assert_eq(GameState.hint_runes, 2)
	assert_ne(Quests.reveal_hint("r1_q02"), "")
	assert_eq(GameState.hint_runes, 0)
	var r := Quests.submit("r1_q02", Quests.defs.r1_q02.solution)
	assert_true(r.passed)
	assert_eq(r.stars, 1, "částečné řešení ruší 2★ a 3★")


func test_hint_without_runes_is_refused() -> void:
	GameState.hint_runes = 0
	Quests.reveal_hint("r1_q03")
	assert_eq(Quests.reveal_hint("r1_q03"), "", "2. nápověda stojí runu")
	assert_eq(int(Quests.hint_level.get("r1_q03", 0)), 1)


func test_stars_three_for_short_first_try_without_hints() -> void:
	var r := Quests.submit("r1_q03", Quests.defs.r1_q03.solution)
	assert_eq(r.stars, 3)
	assert_eq(int(GameState.stars.r1_q03), 3)


func test_failed_attempt_only_costs_bonus_star() -> void:
	Quests.submit("r1_q02", "int cena(int kusy, int zaKus) {\n    return kusy + zaKus;\n}\n")
	var hp_before := GameState.xp
	var r := Quests.submit("r1_q02", "int cena(int kusy, int zaKus) {\n    int c = kusy * zaKus;\n    return c;\n}\n")
	assert_true(r.passed)
	assert_eq(r.stars, 2, "bez nápovědy (+1), ale ne první pokus a delší než 1 příkaz")
	assert_gt(GameState.xp, hp_before)


func test_rewards_gold_xp_and_unlocks() -> void:
	var g := GameState.gold
	Quests.submit("r1_q06", Quests.defs.r1_q06.solution)
	assert_eq(Quests.state("r1_q06"), "done")
	assert_gt(GameState.gold, g)
	assert_true("well_open" in GameState.flags)
	assert_true("bool" in GameState.codex)


func test_prerequisites_gate_availability() -> void:
	Quests.start("r1_main")
	assert_true(Quests.available("r1_q01"))
	assert_false(Quests.available("r1_q03"), "r1_q03 až po r1_q02")
	Quests.complete("r1_q01")
	Quests.complete("r1_q02")
	assert_true(Quests.available("r1_q03"))


func test_generated_dialog_offers_and_opens_quest() -> void:
	Quests.start("r1_main")
	var n := Quests.pick_node("merchant")
	assert_true(n.is_empty(), "obchodník čeká na r1_q01")
	Quests.complete("r1_q01")
	n = Quests.pick_node("merchant")
	assert_eq(n.id, "offer_r1_q02")
	Quests.run_actions(n.choices[0].action)
	assert_eq(Quests.state("r1_q02"), "active")
	assert_eq(Quests.pick_node("merchant").id, "active_r1_q02")


func test_codex_entries_have_design_format() -> void:
	assert_gt(Codex.entries.size(), 10)
	for e in Codex.entries:
		assert_true(Loc.has_key(e.text_key) and Loc.has_key(e.mistake_key), e.id)
		assert_ne(str(e.example), "", e.id + " má příklad")
	assert_string_contains(Loc.t(Codex.entry("overflow").text_key), "nedefinované chování")
	assert_string_contains(Loc.t(Codex.entry("overflow").text_key), "unsigned")


func test_dialogue_accessibility_options_and_skip() -> void:
	var previous_speed := Settings.dialogue_speed
	var previous_font := Settings.dialogue_font_size
	Settings.dialogue_speed = 30
	Settings.dialogue_font_size = 33
	var dialog := DialogBox.new()
	add_child_autofree(dialog)
	dialog.show_node({"cs": "Příliš žluťoučký kůň", "en": "A line of dialogue"})
	assert_eq(dialog._text.get_theme_font_size("font_size"), 33)
	assert_eq(dialog._text.visible_characters, 0)
	assert_true(dialog._reveal.visible)
	dialog._process(0.1)
	assert_eq(dialog._text.visible_characters, 3)
	dialog._reveal.pressed.emit()
	assert_eq(dialog._text.visible_characters, -1)
	assert_false(dialog._reveal.visible)
	Settings.dialogue_speed = 0
	dialog.show_node({"cs": "Další replika", "en": "Another line"})
	assert_eq(dialog._text.visible_characters, -1)
	assert_eq(dialog._choices.get_children().filter(func(choice): return choice.visible).size(), 1)
	dialog.close()
	Settings.dialogue_speed = previous_speed
	Settings.dialogue_font_size = previous_font
	await get_tree().process_frame


func test_visible_failure_replays_that_case_even_in_region_one() -> void:
	var editor := QuestEditor.new()
	add_child_autofree(editor)
	editor.open_quest("r1_q03")
	editor.qdef = editor.qdef.duplicate(true)
	editor.qdef.tests = [
		{"args": [1, 2], "expect": 1, "visible": true},
		{"args": [4, 9], "expect": 9, "visible": true},
		{"args": [7, 8], "expect": 8, "visible": false},
	]
	var code := "int prumer(int a, int b) { return a; }"
	editor.code_panel.set_code(code)
	var summary := editor.format_results(Quests.evaluate_def(editor.qdef, code))
	assert_string_contains(summary, "Pro vstup prumer(4, 9)")
	assert_string_contains(summary, "case:2")
	assert_false(summary.contains("case:3"))
	assert_true(editor.code_panel._debug_bar.visible)
	editor._on_result_meta("case:2")
	assert_eq(editor._replay_case, 1)
	assert_eq(editor.code_panel._debug_line, 0)
	editor._on_result_meta("case:3")
	assert_eq(editor._replay_case, 1)

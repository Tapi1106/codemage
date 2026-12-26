extends GutTest
## Kniha cechu (D-285): projekt přes celou hru. Vzorová řešení v tests/projects/<jazyk> projdou všemi kroky, které mají umět.

const FILES := {"python": "py", "javascript": "js", "csharp": "cs", "java": "java", "c": "c", "cpp": "cpp", "sql": "sql"}


func after_all() -> void:
	GameState.new_game()


func _stages() -> Array:
	return Quests.order.filter(func(id): return Quests.defs[id].get("project", false))


func _solution(language: String, part: String) -> String:
	return FileAccess.get_file_as_string("res://tests/projects/%s/%s.%s" % [language, part, FILES[language]])


func _explain(result: Dictionary) -> String:
	var wrong: Array = result.results.filter(func(r): return not r.passed).map(func(r): return "%s\n>> %s\n<< %s\n%s" % [
		r.get("input", r.args), r.expect, r.actual, r.get("message", "")])
	return str(result.compile_errors.slice(0, 2)) + str(result.violations) + "\n".join(wrong.slice(0, 2))


func test_every_language_has_the_whole_project() -> void:
	for language in CodeLanguage.playable():
		GameState.new_game(language)
		assert_eq(_stages().size(), 17, language)
		for id in _stages():
			assert_false(Quests.defs[id].concepts.is_empty(), id)
			assert_ne(Quests.story(id), "", id)
			assert_false(Quests.story(id).contains("{"), id)


func test_reference_solutions_pass() -> void:
	for language: String in FILES:
		# SQL nemá společné final, jen řešení po krocích
		if (_solution(language, "final") + _solution(language, "step_01")).is_empty() or OS.get_environment("PROJECT") not in ["", language]:
			continue
		GameState.new_game(language)
		var stages := _stages()
		for i in stages.size():
			var q: Dictionary = Quests.defs[stages[i]]
			if q.type == "native" and Quests.native_compiler().is_empty():
				continue
			var part := "functions" if i < 3 else ("first_program" if i == 3 else "final")
			var own := _solution(language, "step_%02d" % (i + 1))   # jazyk smí mít pro krok vlastní řešení
			var start := Time.get_ticks_msec()
			var result := Quests.evaluate_def(q, _solution(language, part) if own.is_empty() else own)
			assert_true(result.passed, "%s %s: %s" % [language, q.id, "" if result.passed else _explain(result)])
			gut.p("%s %s %d ms" % [language, q.id, Time.get_ticks_msec() - start])
			if i > 0:
				assert_false(Quests.evaluate_def(q, str(q.starter_code)).passed, "%s %s: zadání samo neprojde" % [language, q.id])


func test_next_step_opens_own_code() -> void:
	GameState.new_game("javascript")
	Quests.start("kniha_01")
	var own := _solution("javascript", "functions")
	assert_true(Quests.submit("kniha_01", own).passed)
	assert_false(Quests.available("kniha_02"), "druhá oblast ještě není otevřená")
	GameState.region = 2
	GameState.set_phase(2)
	assert_true(Quests.available("kniha_02"))
	Quests.start("kniha_02")
	assert_eq(Quests.starting_code("kniha_02"), own)
	var editor := QuestEditor.new()
	add_child_autofree(editor)
	editor.open_quest("kniha_02")
	assert_eq(editor.current_code(), own)
	assert_true(editor.turn_in())
	assert_eq(Quests.state("kniha_02"), "done")


func test_endless_loop_stops_after_one_test() -> void:
	GameState.new_game("javascript")
	var start := Time.get_ticks_msec()
	var result := Quests.evaluate_def(Quests.defs.kniha_16, "let i = 0;\nwhile (true) { i++; }")
	assert_false(result.passed)
	assert_lt(Time.get_ticks_msec() - start, 4000)
	gut.p("nekonečný cyklus: %d ms" % (Time.get_ticks_msec() - start))

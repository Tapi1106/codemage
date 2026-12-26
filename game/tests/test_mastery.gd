extends GutTest
## Procvičení, zopakování bez nápovědy, zkoušky s odstupem a kostra místo hotového řešení (D-283, D-284).

const LANGUAGES := ["python", "javascript", "csharp", "java", "c", "sql"]


func before_each() -> void:
	_language("cpp")


func after_all() -> void:
	_language("cpp")


func _language(id: String) -> void:
	GameState.new_game(id)


func _finish(id: String, hints: int) -> void:
	Quests.states[id] = "active"
	Quests.hint_level[id] = hints
	Quests.complete(id, 1 if hints >= 3 else 3)


## Dřív: jedna silná nápověda u pojmu s přesně třemi úkoly zamkla bosse navždy.
func test_strong_hint_never_locks_a_boss() -> void:
	for boss: String in Knowledge.boss_requires:
		for concept: String in Knowledge.boss_requires[boss]:
			Quests.reset()
			Knowledge.reset()
			for id in Quests.defs:
				if concept in Quests.defs[id].get("concepts", []) and Quests.is_code_quest(id):
					_finish(id, 3)
			assert_ne(Knowledge.status(concept), "mastered")
			var again := Quests.retakes_for(concept)
			assert_gte(again.size(), Knowledge.mastery_quests, "%s: %s jde doplnit opakováním" % [boss, concept])
			assert_string_contains(Knowledge.missing_text([concept]), Quests.title(again[0]))
			for id in again:
				Quests.complete_retake(id)
			assert_eq(Knowledge.status(concept), "mastered", "%s: %s" % [boss, concept])
			assert_eq(Quests.retakes_for(concept), [])


func test_retake_pays_the_other_half_once() -> void:
	var gold := GameState.gold
	_finish("r2_q06", 3)
	var full := int(Quests.defs.r2_q06.rewards.gold)
	assert_eq(GameState.gold - gold, full - full / 2)
	Quests.complete_retake("r2_q06")
	assert_eq(GameState.gold - gold, full)
	Quests.complete_retake("r2_q06")
	assert_eq(GameState.gold - gold, full, "podruhé už nic")


func test_exam_needs_distance_and_returns() -> void:
	GameState.language_phase = 8
	var id: String = Knowledge.concepts.filter(func(c): return not Knowledge.exam_templates(c.id).is_empty())[0].id
	for i in 3:
		Knowledge.on_quest_completed("q%d" % i, [id], 0)
	assert_eq(Knowledge.stage(id), "mastered")
	assert_false(Knowledge.exam_due(id), "hned po učení se nezkouší")
	for i in Knowledge.EXAM_WAIT:
		Knowledge.on_quest_completed("x%d" % i, [], 0)
	assert_true(Knowledge.exam_due(id))
	var exam: Dictionary = Knowledge.refresh_board(3).filter(func(b): return b.get("exam", "") == id)[0]
	assert_eq(exam.get("hints", []), [])
	Knowledge.on_challenge_completed(exam)
	assert_eq(Knowledge.stage(id), "proven")
	assert_false(Knowledge.exam_due(id))
	assert_gt(Knowledge.exam_wait(id), Knowledge.EXAM_WAIT, "další zkouška po delší době")
	var saved: Dictionary = JSON.parse_string(JSON.stringify(Knowledge.to_dict()))
	Knowledge.from_dict(saved)
	assert_eq(Knowledge.stage(id), "proven")


func test_failed_exam_leaves_the_board_and_returns() -> void:
	GameState.language_phase = 8
	var id: String = Knowledge.concepts.filter(func(c): return not Knowledge.exam_templates(c.id).is_empty())[0].id
	for i in 8:
		Knowledge.on_quest_completed("q%d" % i, [id], 0)
	var exam: Dictionary = Knowledge.refresh_board(3).filter(func(b): return b.get("exam", "") == id)[0]
	Knowledge.on_exam_failed(exam)
	assert_eq(Knowledge.stage(id), "mastered", "procvičení zůstává, boss se nezamkne")
	assert_false(Knowledge.board.any(func(b): return b.id == exam.id))
	assert_eq(Knowledge.exam_wait(id), 2)


## Zavření okna pokusy zkoušky nevrací.
func test_closing_the_window_keeps_exam_tries() -> void:
	var editor := QuestEditor.new()
	add_child_autofree(editor)
	var exam := {"id": "exam_x", "type": "write_function", "entry": "f", "title": "", "story": "", "starter_code": "int f() { return 0; }",
		"tests": [{"args": [], "expect": 1}], "constraints": {}, "hints": [], "concepts": ["functions"], "exam": "functions", "tries": 3}
	for i in 2:
		editor.open_challenge(exam)
		editor.run_tests()
		assert_false(editor._run_btn.disabled)
		editor.close()
	editor.open_challenge(exam)
	editor.run_tests()
	assert_true(editor._run_btn.disabled, "třetí neúspěch zkoušku ukončí")


func test_old_title_stays() -> void:
	var progress := {}
	for c in Knowledge.concepts:
		progress[c.id] = {"familiar": true, "quests": ["a", "b", "c"], "errors": 0, "last_used": 1}
	Knowledge.from_dict({"progress": progress, "clock": 300})
	assert_true(Knowledge.archmage(), "kdo titul získal dřív, nepřijde o něj")
	Knowledge.from_dict({"progress": progress, "clock": 300, "exams": true})
	assert_false(Knowledge.archmage(), "nově je potřeba zkouška")


func test_last_hint_is_a_skeleton() -> void:
	for language: String in LANGUAGES:
		_language(language)
		var checked := 0
		var samples := {}
		for id in Quests.defs:
			var q: Dictionary = Quests.defs[id]
			if q.get("code_language", "cpp") != language or not q.has("starter_code") or q.type in ["predict_output", "demo"] or q.get("hints", []).size() < 3:
				continue
			var hint := Tutorial.txt(q.hints[-1])
			checked += 1
			assert_string_contains(hint, HintSkeleton.GAP, "%s %s" % [language, id])
			if hint.contains(str(q.solution).strip_edges()):
				fail_test("%s %s: nápověda obsahuje celé řešení" % [language, id])
			samples[id] = hint
		assert_gt(checked, 60, language)
		if OS.has_environment("SKELETONS"):
			for id in samples.keys().slice(20, 26):
				print("### %s %s\n%s" % [language, id, samples[id]])


func test_retake_window_starts_clean() -> void:
	_finish("r2_q06", 3)
	Quests.solutions.r2_q06 = Quests.defs.r2_q06.solution
	var editor: Node = load("res://scripts/ui/quest_editor.gd").new()
	add_child_autofree(editor)
	editor.open_retake("r2_q06")
	assert_ne(editor.current_code(), str(Quests.defs.r2_q06.solution))
	assert_false(editor._hint_btn.visible)
	editor.code_panel.set_code(Quests.defs.r2_q06.solution)
	assert_true(editor.turn_in())
	assert_false(Quests.can_retake("r2_q06"))

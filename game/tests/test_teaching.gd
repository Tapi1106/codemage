extends GutTest
## D-155 až D-163: minilekce, nápověda „kde hledat“, zlatá okénka v 1. regionu, scénka výsledku,
## rada po neúspěchu, opakování a kódový souboj na nástěnce, Kniha mých kouzel.

const Village := preload("res://scenes/main/village.tscn")


func before_each() -> void:
	GameState.reset()
	Quests.reset()
	Knowledge.reset()


func after_all() -> void:
	GameState.reset()
	Quests.reset()
	Knowledge.reset()


func test_every_lesson_example_runs_and_question_is_valid() -> void:
	var lessons: Dictionary = Lessons.data().lessons
	assert_gte(lessons.size(), 20)
	for c in lessons:
		var l: Dictionary = lessons[c]
		var r := Lessons.run_example(c, l.example.start)
		assert_true(r.ok, "%s: příklad běží (%s)" % [c, r.text])
		assert_ne(str(r.text), "", c)
		assert_between(int(l.question.correct), 0, l.question.options.size() - 1, c)
		assert_ne(Lessons.tip(c), "", c)


func test_quest_with_new_concept_starts_with_lesson_once() -> void:
	var game: Node = Village.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var editor: QuestEditor = game.quest_editor
	Quests.start("r1_q04")
	editor.open_quest("r1_q04")
	assert_true(editor.lesson_panel.visible, "celočíselné dělení se nejdřív vysvětlí")
	assert_eq(editor.lesson_panel.current(), "integer_division")
	assert_true(editor.lesson_panel.answer(1), "správná odpověď: 4")
	editor.lesson_panel.finish()
	assert_false(editor.lesson_panel.visible)
	assert_true(GameState.flags.has("lesson:integer_division"))
	assert_true("integer_division" in GameState.codex, "Kodex se odemkne zdarma")
	editor.close()
	editor.open_quest("r1_q04")
	assert_false(editor.lesson_panel.visible, "podruhé už bez lekce")
	var code := editor.code_panel.editor
	code.add_theme_font_size_override("font_size", 48)
	editor._resize_quest_panel()
	await wait_process_frames(2)
	assert_eq(code.get_selected_text(), "x / 2")
	assert_gte(code.size.y, float(5 * code.get_line_height()))
	var field := code.get_rect_at_line_column(1, code.get_selection_from_column())
	assert_gte(field.position.y, 0)
	assert_lte(float(field.end.y), code.size.y)


func test_first_hint_points_to_line_and_explains() -> void:
	Quests.start("r1_q02")
	var hint := Quests.reveal_hint("r1_q02")
	assert_string_contains(hint, "řádek 2")
	assert_string_contains(hint, Lessons.tip("expressions"))
	assert_eq(Quests.hint_line(Quests.defs.r1_q02), 1)


func test_region1_uses_golden_boxes_and_showcase() -> void:
	var game: Node = Village.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	for c in ["expressions", "return", "variables"]:
		GameState.flags.append("lesson:" + c)
	var editor: QuestEditor = game.quest_editor
	Quests.start("r1_q02")
	editor.open_quest("r1_q02")
	assert_true(editor.code_panel.has_template(), "ve vesnici jen zlatá okénka")
	assert_false(editor.code_panel.type_text("void x() {}"), "zamčený zbytek funkce nejde přepsat")
	editor.code_panel.set_hole(0, "kusy + zaKus")
	var bad := editor.run_tests()
	assert_false(bad.passed)
	editor.run_tests()
	var text := editor.format_results(editor.last_result)
	assert_string_contains(text, "Ve světě:", "scénka i při chybě")
	assert_string_contains(text, "Obchodník", "hláška zadavatele")
	assert_string_contains(text, "case:", "po druhém neúspěchu nabídne krokování")
	editor.code_panel.set_hole(0, "kusy * zaKus")
	var seen: Array = []
	editor.showcase_shown.connect(func(_g, t, _ok): seen.append(t))
	assert_true(editor.turn_in())
	assert_eq(seen.size(), 1)
	assert_string_contains(seen[0], "15 zl.")


func test_new_region1_quests_are_simple_and_required() -> void:
	assert_true("r1_q09" in Quests.defs.r1_main.requires)
	assert_true(Quests.evaluate("r1_q03", Quests.defs.r1_q03.solution).passed)
	assert_false(Quests.defs.r1_q03.get("features_required", []).has("conditions"), "průměr bez podmínek")
	assert_true(Quests.evaluate("r1_q06", Quests.defs.r1_q06.solution).passed)
	assert_true(Quests.evaluate("r1_q09", Quests.defs.r1_q09.solution).passed)
	assert_true(Quests.evaluate("r1_q09", "int pokladna(int jablka, int hrusky) {\n    return (3 * jablka + 4 * hrusky) % 3;\n}\n").passed,
		"i jiné řešení projde")


func test_review_and_duel_on_noticeboard() -> void:
	for c in ["variables", "expressions"]:
		Knowledge.on_quest_completed("x", [c], 0)
	Knowledge.clock += 10
	var t: Dictionary = Knowledge.templates.filter(func(x): return x.id == "ch_var_sum")[0]
	var rng := RandomNumberGenerator.new()
	var ch := Knowledge.instantiate(t, rng)
	assert_true(ch.review, "dávno použitý pojem → opakování")
	var gold := GameState.gold
	Knowledge.on_challenge_completed(ch)
	assert_eq(GameState.gold, gold + 15, "opakování dá bonus")
	var duel := Knowledge.make_duel(7)
	assert_false(duel.is_empty())
	assert_eq(float(duel.time_limit), Knowledge.DUEL_SECONDS)
	duel["in_time"] = true
	gold = GameState.gold
	Knowledge.on_challenge_completed(duel)
	assert_eq(GameState.gold, gold + Knowledge.DUEL_GOLD)


func test_spellbook_collects_working_spells() -> void:
	GameState.set_spell(1, "Moje střela", "void cast(Mage& me, World& world) {\n    me.shoot(Element::Fire, me.facing(), 6);\n}\n")
	assert_true(GameState.spellbook.has("Moje střela"))
	GameState.set_spell(2, "Rozbité", "void cast(Mage& me, World& world) {\n    me.shoot(\n}\n")
	assert_false(GameState.spellbook.has("Rozbité"), "nefunkční kouzlo se nesbírá")
	assert_true(GameState.snapshot().spellbook.has("Moje střela"))

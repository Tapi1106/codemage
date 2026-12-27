extends GutTest

const Solutions := preload("res://tests/boss_spell_solutions.gd")
const Runtime = preload("res://scripts/systems/python_runtime.gd")


func after_each() -> void:
	GameState.new_game()


func test_python_functions_use_python_division_and_indentation() -> void:
	var rt = Runtime.new()
	assert_true(rt.compile("""def count(limit):
    total = 0
    for i in range(limit):
        if i % 2 == 0:
            total += i
    return [total, -3 // 2, 7 / 2]
""").ok)
	var result: Dictionary = rt.run("count", [7])
	assert_true(result.ok, str(result.errors))
	assert_eq(result.return_value, [12, -2, 3.5])
	assert_false(rt.compile("def broken():\nreturn 1").ok)
	assert_true(rt.compile("import os\ndef test():\n    pass").ok)
	assert_true(rt.compile("import subprocess").ok)
	assert_eq(rt.run("", []).exception, "ModuleNotFoundError")
	assert_true(rt.compile("def bounded():\n    while True:\n        pass").ok)
	assert_eq(rt.run("bounded", [], {"max_steps": 30}).error_kind, "step_limit")


func test_python_uses_spell_and_build_apis() -> void:
	GameState.new_game("python")
	assert_true(GameState.grimoire[0].ok, str(GameState.grimoire[0].diagnostics))
	var host := SpellHost.new(null)
	host.dry = true
	var spell: SpellData = GameState.grimoire[0]
	spell.runtime.set_host(host.call_api)
	assert_true(spell.runtime.run("cast", [1, Entities.WORLD_ID]).ok)
	assert_eq(host.actions.size(), 1)
	assert_eq(host.actions[0].args[2], 5)
	var build := BuildSystem.evaluate('def build():\n    return {"hp": 2, "magic": 1}', 10)
	assert_true(build.ok, str(build.errors))
	assert_eq(build.points.hp, 2)


func test_python_equipment_hooks_use_dictionaries_and_mage_api() -> void:
	GameState.new_game("python")
	var armor := ItemData.create("armor", "common")
	assert_true(armor.compiled_ok)
	var filtered: Dictionary = armor.runtime.run("onHit", [{"amount": 20}, 1], {"gear_hook": true})
	assert_true(filtered.ok)
	assert_eq(filtered.return_value.amount, 16)
	GameState.set_phase(3)
	var boots := ItemData.create("boots", "common")
	assert_true(boots.compiled_ok)
	var host := SpellHost.new(null)
	boots.runtime.set_host(host.call_api)
	assert_true(boots.runtime.run("onDash", [1], {"gear_hook": true}).ok)
	assert_eq(host.actions[0].type, "shield")


func test_python_quest_references_pass() -> void:
	GameState.new_game("python")
	var count := 0
	for q in Quests.defs.values():
		if not q.has("code_language") or q.get("project", false):   # Knihu cechu řeší test_project.gd
			continue
		count += 1
		var result := Quests.evaluate_def(q, q.solution)
		assert_true(result.passed, "%s: %s" % [q.id, result])
		if q.type == "write_function":
			assert_false(Quests.evaluate_def(q, q.starter_code).passed, q.id)
	assert_gt(count, 10)


func test_python_boss_spells_preserve_unedited_combat() -> void:
	var variants: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/languages/python/boss_spells.json"))
	var cpp := {}
	var host := func(_name, _args): return null
	for id in variants:
		var definition := BossSpellDef.load_def(id)
		cpp[id] = definition.evaluate(definition.source, 80, host, 81)
	GameState.new_game("python")
	for id in variants:
		var definition := BossSpellDef.load_def(id)
		assert_eq(definition.language.id, "python")
		var result := definition.evaluate(definition.source, 80, host, 81)
		assert_true(result.ok, "%s: %s" % [id, result])
		if result.ok and cpp[id].ok:
			for key in ["hit", "damage", "element", "target"]:
				assert_eq(result.spell[key], cpp[id].spell[key], "%s %s" % [id, key])
	var pressure := BossSpellDef.load_def("r1_tlak")
	var redirect := Solutions.solve(pressure.source, "r1_tlak", "python")
	assert_true(pressure.respects_locks(redirect))
	assert_eq(pressure.hack_points_used(redirect), 2)
	var reflected := pressure.evaluate(redirect, 80, host, 81)
	assert_true(reflected.ok)
	assert_eq(reflected.spell.target, 81)


func test_late_region_gate_trials_can_be_submitted_in_python() -> void:
	GameState.new_game("python")
	GameState.set_phase(8)
	for region in range(10, 18):
		GameState.region = region
		var main := "r%d_main" % region
		var trial := "r%d_boss" % region
		var giver: String = Quests.defs[main].giver
		var first := Quests.pick_node(giver)
		assert_eq(first.id, "start", main)
		Quests.run_actions(first.choices[0].action)
		assert_eq(Quests.state(main), "active", main)
		var pending: Array = Quests.defs[main].requires.duplicate()
		while not pending.is_empty():
			var available := pending.filter(func(id): return Quests.available(id))
			assert_false(available.is_empty(), "%s: %s" % [main, pending])
			if available.is_empty():
				break
			for id in available:
				Quests.start(id)
				assert_true(Quests.submit(id, Quests.defs[id].solution).passed, id)
				pending.erase(id)
		assert_eq(Quests.state(main), "ready", main)
		var ready := Quests.pick_node(giver)
		assert_eq(ready.id, "ready", main)
		Quests.run_actions(str(ready.choices[0].action).get_slice(";open_quest", 0))
		assert_eq(Quests.state(trial), "active", trial)
		assert_true(Quests.submit(trial, Quests.defs[trial].solution).passed)
		assert_true(Quests.check("quest_done:" + trial))
	assert_true("act2_done" in GameState.flags)
	assert_true(MasterMode.unlocked())


func test_python_main_quests_do_not_require_unported_cpp_exercises() -> void:
	GameState.new_game("python")
	for region in range(1, 18):
		var main: Dictionary = Quests.defs["r%d_main" % region]
		assert_false(main.requires.is_empty(), main.id)
		assert_true(main.requires.any(func(id): return Quests.defs[id].has("code_language")), main.id)
		for id in main.requires:
			var q: Dictionary = Quests.defs[id]
			assert_true(q.has("code_language") or q.type in ["talk", "combat", "boss"], id)


func test_programming_language_is_per_save_and_legacy_defaults_cpp() -> void:
	GameState.new_game("python")
	assert_eq(GameState.snapshot().coding_language, "python")
	assert_ne(GameState.save_path(GameState.current_autosave_slot()), GameState.save_path(0))
	var path := "user://python_save_header_test.json"
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(JSON.stringify({"coding_language": "python"}))
	file.close()
	assert_eq(GameState.save_file_info(path).coding_language, "python")
	file = FileAccess.open(path, FileAccess.WRITE)
	file.store_string("{}")
	file.close()
	assert_eq(GameState.save_file_info(path).coding_language, "cpp")
	DirAccess.remove_absolute(path)
	GameState.new_game()
	assert_true(GameState.grimoire[0].code.begins_with("void cast"))


func test_python_field_lessons_keep_original_tests() -> void:
	GameState.new_game("python")
	var count := 0
	for quest in Quests.defs.values():
		var lesson: Dictionary = quest.get("lesson", {})
		if lesson.is_empty():
			continue
		count += 1
		assert_true(lesson.has("code_language"), quest.id)
		var exercise := {"type": "write_function", "code_language": "python", "tests": lesson.tests, "entry": lesson.entry}
		assert_true(Quests.evaluate_def(exercise, lesson.solution).passed, quest.id)
		assert_false(Quests.evaluate_def(exercise, lesson.template).passed, quest.id)
	assert_eq(count, 155)


func test_python_iron_chest_opens_after_solving_its_lock() -> void:
	GameState.new_game("python")
	var village = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(village)
	await wait_physics_frames(2)
	var iron := get_tree().get_nodes_in_group("chests").filter(func(chest): return chest.kind == "iron")
	assert_false(iron.is_empty())
	if iron.is_empty():
		return
	var chest: Chest = iron[0]
	chest.interact(village)
	assert_true(village.quest_editor.visible)
	assert_true(village.quest_editor.code_panel.get_code().begins_with("def unlock"))
	assert_false(chest.is_open)
	village.quest_editor.code_panel.set_code("def unlock(a, b):\n    return a * b + 7\n")
	assert_true(village.quest_editor.turn_in())
	assert_true(chest.is_open)

func test_all_code_quests_use_python_and_solutions_are_playable() -> void:
	GameState.new_game("python")
	for id in Quests.defs:
		if not Quests.is_code_quest(id):
			continue
		var quest: Dictionary = Quests.defs[id]
		assert_true(quest.has("code_language"), id)
		assert_ne(quest.type, "native", id)
		if quest.type == "demo":
			continue
		if quest.type in ["hack", "program", "fill_blanks", "fix_bug", "modify"]:
			assert_false(Quests.evaluate_def(quest, quest.starter_code).passed, id)


func test_python_lessons_codex_and_board_share_curriculum() -> void:
	GameState.new_game("python")
	assert_eq(LearningProgress.region_rows().size(), 17)
	assert_eq(LearningProgress.region_name(16), "Akademie Pythonu")
	assert_eq(Codex.visible_entries().size(), Knowledge.concepts.size())
	assert_false(Codex.has_entry("pointers"))
	assert_false(LearningProgress.bbcode().contains("C++"))
	var rng := RandomNumberGenerator.new()
	rng.seed = 312
	for template in Knowledge.templates:
		var topic: String = template.concepts[0]
		var lesson := Lessons.lesson(topic)
		var output := Lessons.run_example(topic, lesson.example.start)
		assert_true(output.ok, topic)
		assert_eq(output.text, str(lesson.question.options[lesson.question.correct]), topic)
		assert_true(Codex.bbcode(topic).contains("[code]"), topic)
		var challenge := Knowledge.instantiate(template, rng)
		assert_true(challenge.code_language == "python")
		assert_true(Quests.evaluate_def(challenge, challenge.solution).passed, topic)
		assert_false(Quests.evaluate_def(challenge, challenge.starter_code).passed, topic)
		Lessons.mark_seen(topic)
	assert_eq(Knowledge.refresh_board(3).size(), 3)
	assert_true(Knowledge.make_duel(4).code_language == "python")
	GameState.new_game("cpp")
	assert_true(Codex.has_entry("pointers"))
	assert_false(Knowledge.templates[0].has("code_language"))


func test_python_master_rounds_are_seeded_and_independent_of_cpp() -> void:
	var cpp_board := MasterMode.board_path()
	GameState.new_game("python")
	assert_ne(MasterMode.board_path(), cpp_board)
	assert_eq(MasterMode.challenges().size(), 8)
	for challenge in MasterMode.challenges():
		for seed_value in [3, 184, 991]:
			var round_def := MasterMode.make_round(challenge.id, seed_value)
			assert_false(round_def.has("error"), "%s: %s" % [challenge.id, round_def.get("error", "")])
			if round_def.has("error"):
				continue
			assert_true(round_def.code_language == "python")
			assert_eq(round_def.tests.size(), 6)
			assert_true(Quests.evaluate_def(round_def, round_def.solution).passed, challenge.id)
			assert_false(Quests.evaluate_def(round_def, round_def.starter_code).passed, challenge.id)
		var a := MasterMode.make_round(challenge.id, 3)
		var b := MasterMode.make_round(challenge.id, 184)
		if a.has("tests") and b.has("tests"):
			assert_ne(a.tests.slice(2), b.tests.slice(2), challenge.id)


func test_python_repairs_and_skip_quiz() -> void:
	assert_true(Tutorial.check_skip_test([0, 1, 0], "python"))
	assert_false(Tutorial.check_skip_test([], "python"))
	Tutorial.skip_prologue(false, "python")
	assert_eq(GameState.coding_language, "python")
	assert_true(GameState.grimoire[0].code.begins_with("def cast"))
	var repairs: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/tutorial/broken_things.json"))
	var workshop: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/tutorial/forest_golem.json"))
	for original in repairs.values() + workshop:
		var repair := Tutorial.repair_lesson(original)
		assert_true(repair.code_language == "python", repair.entry)
		var q := {"type": "write_function", "code_language": "python", "entry": repair.entry, "tests": repair.tests}
		assert_true(Quests.evaluate_def(q, repair.solution).passed, repair.entry)
		assert_false(Quests.evaluate_def(q, repair.template).passed, repair.entry)


func test_python_exceptions_do_not_perform_failed_side_effects_or_bypass_limits() -> void:
	var runtime := Runtime.new()
	assert_true(runtime.compile("""def program():
    n = 4
    try:
        n += int('x')
        print('unexpected')
    except ValueError:
        print(n)
    finally:
        print('done')
    return n

def bounded():
    try:
        while True:
            pass
    except ValueError:
        return 2
""").ok)
	var result: Dictionary = runtime.run("program", [])
	assert_true(result.ok)
	assert_eq(result.output, "4\ndone\n")
	assert_eq(result.return_value, 4)
	assert_eq(runtime.run("bounded", [], {"max_steps": 30}).error_kind, "step_limit")

func test_python_familiar_uses_persistent_state_and_its_own_projectile_origin() -> void:
	GameState.new_game("python")
	GameState.set_phase(7)
	GameState.wand_tier = "mythic"
	var village = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(village)
	await wait_physics_frames(2)
	GameState.set_spell(0, "Sova", """def cast(me, world):
    world.summon()

def update(owl, world, state):
    state['volani'] = state.get('volani', 0) + 1
    if state['volani'] == 2:
        owl.shoot(Element.ARCANE, vec2(1, 0), 5)

def on_finish(state):
    print(state['volani'])
""")
	assert_true(GameState.grimoire[0].ok, str(GameState.grimoire[0].diagnostics))
	var result: Dictionary = village.player.caster.cast_slot(0)
	assert_true(result.ok, str(result))
	var helper: Node3D = village.player.caster._familiar
	assert_not_null(helper)
	if helper == null:
		return
	helper.set_process(false)
	var messages: Array[String] = []
	helper.message.connect(func(line: String, _kind: String): messages.append(line))
	var mana: float = village.player.mana
	helper._process(0.25)
	assert_eq(village.player.mana, mana)
	helper._process(0.25)
	assert_eq(village.player.mana, mana - 7.0)
	var shots: Array = village.root3d.get_children().filter(func(node): return node is Projectile)
	assert_eq(shots.size(), 1)
	if shots.size() == 1:
		assert_eq(shots[0].global_position, helper.global_position)
	helper._process(14.5)
	assert_eq(messages, ["60"])
	assert_null(helper.session)


func test_python_game_windows_show_selected_language() -> void:
	GameState.new_game("python")
	GameState.set_phase(8)
	var village = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(village)
	await wait_physics_frames(2)
	var book := GuideBook.new()
	add_child_autofree(book)
	book.open()
	for i in book._chapters.size():
		book.show_chapter(i)
	assert_eq(Loc.pick(book._chapters[0], "title"), "Python")
	assert_false(JSON.stringify(book._chapters).contains("C++"))
	book.close()
	var editor: QuestEditor = village.quest_editor
	editor.open_quest("r10_q04")
	editor.code_panel.set_code(Quests.defs.r10_q04.solution)
	var sample: Dictionary = Quests.defs.r10_q04.tests[0]
	editor._program_input.text = str(sample.input)
	var result := editor.run_program()
	assert_true(result.ok)
	assert_eq(result.output, str(sample.get("expect", sample.get("expect_output", ""))))
	editor.close()
	assert_true(Quests.node_by_id("dean", "start").cs.contains("Akademii Pythonu"))


func test_outdated_draft_stays_under_the_new_assignment() -> void:
	GameState.new_game("python")
	var old := "def stara(n):\n\n    return n\n"
	var commented := "# def stara(n):\n#\n#     return n\n"
	var field: String = Quests.defs.keys().filter(func(id): return Quests.defs[id].has("lesson"))[0]
	var program := "r10_boss"
	var saved := Quests.to_dict().duplicate(true)
	for id in ["r1_q02", "r1_q03", field, program]:
		saved.states[id] = "active"
		saved.solutions[id] = old
		saved.hint_level[id] = 3
	saved.states["r1_q03"] = "done"
	Quests.from_dict(saved.duplicate(true))
	assert_eq(Quests.solutions["r1_q02"], old, "uložená hra této verze se nemění")
	saved.erase("assignments")
	Quests.from_dict(saved.duplicate(true))
	assert_true(Quests.solutions["r1_q02"].begins_with(Quests.defs["r1_q02"].starter_code.strip_edges()), Quests.solutions["r1_q02"])
	assert_true(Quests.solutions[field].begins_with(Quests.defs[field].lesson.template.strip_edges()), Quests.solutions[field])
	for id in ["r1_q02", field, program]:
		assert_true(Quests.solutions[id].ends_with(commented), id)
		assert_false(Quests.hint_level.has(id), id)
	assert_eq(Quests.solutions["r1_q03"], old, "hotový úkol se nemění")
	assert_eq(Quests.hint_level["r1_q03"], 3)
	var once := Quests.to_dict().duplicate(true)
	Quests.from_dict(once.duplicate(true))
	assert_eq(Quests.solutions, once.solutions, "převod proběhne jen jednou")
	for id in Quests.defs:
		assert_true(int(Quests.defs[id].get("lesson", Quests.defs[id]).get("revision", 1)) <= Quests.ASSIGNMENTS, id)


## Rada k chybě mluví jazykem hráče i jazykem hry.
func test_missing_function_is_explained_without_cpp() -> void:
	GameState.new_game("python")
	var editor := QuestEditor.new()
	add_child_autofree(editor)
	Quests.start("r1_q02")
	editor.open_quest("r1_q02")
	editor.code_panel.set_code("def jina():\n    return 1\n")
	editor.code_panel.compile_now()
	var shown: String = editor.code_panel.diagnostics_view.get_parsed_text()
	assert_true(shown.contains(str(Quests.defs["r1_q02"].entry)), shown)
	assert_false(shown.contains("void") or shown.contains("&"), shown)
	editor.close()   # otevřený editor drží hru zastavenou i pro další testy
	var mistakes: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/codex/mistakes.json")).mistakes
	for code in mistakes:
		for key in ["title", "how"]:
			assert_ne(mistakes[code][key + "_en"], mistakes[code][key + "_cs"], code + " nemá anglický text")


## Hra z v0.1.41 měla v Pythonu 23 pojmů. Titul zůstane a nové pojmy hotových úkolů nabídne nástěnka.
func test_old_python_save_keeps_the_title_and_learns_new_topics() -> void:
	GameState.new_game("python")
	var old := {"progress": {}, "clock": 200}
	for concept in Knowledge.concepts.slice(0, 23):
		old.progress[concept.id] = {"familiar": true, "quests": ["a", "b", "c"], "errors": 0, "last_used": 1}
	Quests.states["r17_boss"] = "done"
	var late: Array = Quests.defs["r17_boss"].concepts.filter(func(c): return not old.progress.has(c))
	assert_false(late.is_empty())
	Knowledge.from_dict(old.duplicate(true))
	assert_true(Knowledge.titled)
	for concept in late:
		assert_eq(Knowledge.status(concept), "familiar", concept)
	old.progress.erase(old.progress.keys()[0])
	Knowledge.from_dict(old)
	assert_false(Knowledge.titled)


## Hráč nemusí psát totéž co autor: jiná správná řešení (ověřená skutečným Pythonem) musí projít taky.
func test_other_good_python_solutions_pass_too() -> void:
	var content := preload("res://tests/lang/check_content.gd")
	GameState.new_game("python")
	for pair in content.alternatives("python"):
		var id: String = pair[0]
		assert_true(Quests.defs.has(id), id)
		var quest: Dictionary = Quests.defs.get(id, {})
		if quest.has("lesson"):
			quest = {"type": "write_function", "code_language": "python", "tests": quest.lesson.tests, "entry": quest.lesson.entry}
		if not quest.is_empty():
			assert_true(Quests.evaluate_def(quest, pair[1]).passed, id)


## Interpret Pythonu počítá kroky úsporněji než ostatní jazyky, do ceny kouzla se proto násobí (D-292).
func test_python_steps_weigh_like_other_languages_in_spell_cost() -> void:
	GameState.new_game("cpp")
	var cpp_mana := SpellRules.mana_cost([], 1000)
	var cpp_cooldown := SpellRules.cooldown("reflex", 0.0, 1000) - SpellRules.cooldown("reflex", 0.0, 0)
	GameState.new_game("python")
	assert_eq(SpellRules.mana_cost([], 250), cpp_mana)
	assert_almost_eq(SpellRules.cooldown("reflex", 0.0, 250) - SpellRules.cooldown("reflex", 0.0, 0), cpp_cooldown, 0.0001)

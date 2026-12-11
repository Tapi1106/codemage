extends GutTest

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
	assert_false(rt.compile("import os\ndef test():\n    pass").ok)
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
		if not q.get("python", false):
			continue
		count += 1
		var result := Quests.evaluate_def(q, q.solution)
		assert_true(result.passed, "%s: %s" % [q.id, result])
		if q.type == "write_function":
			assert_false(Quests.evaluate_def(q, q.starter_code).passed, q.id)
	assert_gt(count, 10)


func test_python_boss_spells_preserve_unedited_combat() -> void:
	var variants: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/boss_spells/python.json"))
	var cpp := {}
	var host := func(_name, _args): return null
	for id in variants:
		var definition := BossSpellDef.load_def(id)
		cpp[id] = definition.evaluate(definition.source, 80, host, 81)
	GameState.new_game("python")
	for id in variants:
		var definition := BossSpellDef.load_def(id)
		assert_true(definition.python_mode)
		var result := definition.evaluate(definition.source, 80, host, 81)
		assert_true(result.ok, "%s: %s" % [id, result])
		if result.ok and cpp[id].ok:
			for key in ["hit", "damage", "element", "target"]:
				assert_eq(result.spell[key], cpp[id].spell[key], "%s %s" % [id, key])
	var pressure := BossSpellDef.load_def("r1_tlak")
	var redirect := pressure.source.replace("target = t  # [EDIT]", "target = strazce  # [EDIT]")
	assert_true(pressure.respects_locks(redirect))
	assert_eq(pressure.hack_points_used(redirect), 1)
	var reflected := pressure.evaluate(redirect, 80, host, 81)
	assert_true(reflected.ok)
	assert_eq(reflected.spell.target, 81)


func test_late_region_gate_trials_can_be_submitted_in_python() -> void:
	GameState.new_game("python")
	GameState.set_phase(8)
	Quests.start("r10_kovarna")
	assert_true(Quests.submit("r10_kovarna", Quests.defs.r10_kovarna.solution).passed)
	for region in range(10, 18):
		GameState.region = region
		var main := "r%d_main" % region
		var trial := "r%d_boss" % region
		Quests.start(main)
		var preparation: String = Quests.defs[trial].prerequisites[0]
		assert_true(Quests.available(preparation))
		Quests.start(preparation)
		assert_true(Quests.submit(preparation, Quests.defs[preparation].solution).passed)
		assert_true(Quests.prerequisites_met(trial))
		Quests.start(trial)
		assert_true(Quests.submit(trial, Quests.defs[trial].solution).passed)
		assert_true(Quests.check("quest_done:" + trial))
	assert_true("act2_done" in GameState.flags)


func test_python_main_quests_do_not_require_unported_cpp_exercises() -> void:
	GameState.new_game("python")
	for region in range(1, 18):
		var main: Dictionary = Quests.defs["r%d_main" % region]
		assert_false(main.requires.is_empty(), main.id)
		assert_true(main.requires.any(func(id): return Quests.defs[id].get("python", false)), main.id)
		for id in main.requires:
			var q: Dictionary = Quests.defs[id]
			assert_true(q.get("python", false) or q.type in ["talk", "combat", "boss"], id)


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
		assert_true(lesson.get("python", false), quest.id)
		var exercise := {"type": "write_function", "python": true, "tests": lesson.tests, "entry": lesson.entry}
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

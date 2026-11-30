extends GutTest
## M11 (D-077): 2. dějství – Město Hlaviček (ve hře region 11). Lidé ve městě, cesta od Brány, projekty z více souborů
## přes dialogy se skutečným kompilátorem, pravidla souborů (constraints.files), zkouška – projekt ze 3 souborů.

func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 8
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss", "r6_boss", "r7_boss", "r8_boss", "r9_boss", "r10_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"mayor": "npc_elder", "notary": "npc_ada", "watchman": "npc_guard", "bridgekeeper": "npc_smith", "surveyor": "npc_teacher"}


func _solve_via_dialog(game, npc: String, id: String) -> void:
	game.dialog.start(npc, SPRITES[npc])
	assert_true(game.dialog.visible, "%s má co říct" % npc)
	game.dialog.choose(0)
	assert_eq(Quests.state(id), "active", id)
	game.quest_editor._open_native_files(Quests.defs[id].solution)
	assert_true(game.quest_editor.turn_in(), id + ": " + str(game.quest_editor.last_result))
	assert_eq(Quests.state(id), "done", id)


func test_city_has_people_and_gate_leads_here() -> void:
	var c = load("res://scenes/main/headers_city.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 11)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["mayor", "notary", "watchman", "bridgekeeper", "surveyor"]:
		assert_true(t in types, "ve městě je " + t)
	var m = load("res://scenes/main/compiler_gate.tscn").instantiate()
	var to_city: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/headers_city.tscn")
	assert_eq(to_city.size(), 1, "z Brány vede cesta do Města Hlaviček")
	assert_eq(to_city[0].requires, "quest_done:r10_boss")
	m.free()


func test_file_rules_require_real_split() -> void:
	var q: Dictionary = Quests.defs.r11_q01
	var all_in_main := CompilerBackend.split_files(q.starter_code)
	var v := Quests.file_rule_violations(q, all_in_main)
	assert_eq(v.size(), 3, "vše v main.cpp nestačí: " + str(v))
	assert_eq(Quests.file_rule_violations(q, CompilerBackend.split_files(q.solution)), [])


func test_broken_starters_fail_the_right_way() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var expect := {"r11_q02": "compiler", "r11_q03": "linker", "r11_q04": "linker", "r11_q05": "linker", "r11_q06": "linker"}
	for id in expect:
		var r := Quests.evaluate_def(Quests.defs[id], Quests.defs[id].starter_code)
		assert_false(r.passed, id)
		assert_true(r.compile_errors.any(func(d): return d.stage == expect[id]), "%s: %s" % [id, str(r.compile_errors)])


func test_city_full_playthrough() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var c = load("res://scenes/main/headers_city.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	c.dialog.start("mayor", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r11_main"), "active")
	for pair in [["notary", "r11_q01"], ["watchman", "r11_q02"], ["notary", "r11_q03"], ["bridgekeeper", "r11_q04"],
			["surveyor", "r11_q05"], ["bridgekeeper", "r11_q06"], ["surveyor", "r11_q07"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r11_main"), "ready")
	assert_true(Knowledge.boss_ready("r11_boss").ok, "více souborů, linkování a include guards jsou zvládnuté")
	c.dialog.start("mayor", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r11_boss"), "active")
	c.quest_editor._open_native_files(Quests.defs.r11_boss.solution)
	assert_true(c.quest_editor.turn_in(), str(c.quest_editor.last_result))
	assert_eq(Quests.state("r11_boss"), "done")
	assert_true("city_of_headers_done" in GameState.flags)


func after_all() -> void:
	CompilerBackend.ci_cleanup()   # viz test_m10_compiler.gd

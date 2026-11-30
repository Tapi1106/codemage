extends GutTest
## M10 (D-074): 2. dějství – Brána Překladače (ve hře region 10). Lidé u brány, cesta z Jádra, questy typu „native“
## přes dialogy se skutečným kompilátorem, zkouška (program, který načte vstup a spočítá výsledek).

func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 8
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss", "r6_boss", "r7_boss", "r8_boss", "r9_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"gatekeeper": "npc_knight", "forgemaster": "npc_smith", "translator": "npc_ada", "linker": "npc_monk", "courier": "npc_villager"}


func _solve_via_dialog(game, npc: String, id: String) -> void:
	game.dialog.start(npc, SPRITES[npc])
	assert_true(game.dialog.visible, "%s má co říct" % npc)
	game.dialog.choose(0)
	assert_eq(Quests.state(id), "active", id)
	game.quest_editor._open_native_files(Quests.defs[id].solution)
	assert_true(game.quest_editor.turn_in(), id + ": " + str(game.quest_editor.last_result))
	assert_eq(Quests.state(id), "done", id)


func test_gate_has_people_and_core_leads_here() -> void:
	var c = load("res://scenes/main/compiler_gate.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 10)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["gatekeeper", "forgemaster", "translator", "linker", "courier"]:
		assert_true(t in types, "u brány je " + t)
	var m = load("res://scenes/main/core.tscn").instantiate()
	var to_gate: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/compiler_gate.tscn")
	assert_eq(to_gate.size(), 1, "z Jádra vede cesta k Bráně Překladače")
	assert_eq(to_gate[0].requires, "quest_done:r9_boss")
	m.free()


func test_all_gate_quests_are_native() -> void:
	for id in Quests.defs:
		if str(id).begins_with("r10_") and id != "r10_main":
			assert_eq(Quests.defs[id].type, "native", id)


func test_broken_starters_show_compiler_and_linker_errors() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var r := Quests.evaluate_def(Quests.defs.r10_q05, Quests.defs.r10_q05.starter_code)
	assert_false(r.passed)
	assert_true(r.compile_errors.any(func(d): return d.explanation_cs != ""), str(r.compile_errors))
	r = Quests.evaluate_def(Quests.defs.r10_q06, Quests.defs.r10_q06.starter_code)
	assert_true(r.compile_errors.any(func(d): return d.stage == "linker" and d.rule == "undefined_reference"), str(r.compile_errors))


func test_gate_full_playthrough() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var c = load("res://scenes/main/compiler_gate.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	c.dialog.start("gatekeeper", "npc_knight")
	c.dialog.choose(0)
	assert_eq(Quests.state("r10_main"), "active")
	for pair in [["forgemaster", "r10_kovarna"], ["forgemaster", "r10_q01"], ["translator", "r10_q02"], ["translator", "r10_q03"],
			["translator", "r10_q04"], ["linker", "r10_q05"], ["linker", "r10_q06"], ["courier", "r10_q07"], ["courier", "r10_q08"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r10_main"), "ready")
	assert_true(Knowledge.boss_ready("r10_boss").ok, "překlad a vstup jsou zvládnuté")
	c.dialog.start("gatekeeper", "npc_knight")
	c.dialog.choose(0)
	assert_eq(Quests.state("r10_boss"), "active")
	c.quest_editor._open_native_files(Quests.defs.r10_boss.solution)
	assert_true(c.quest_editor.turn_in(), str(c.quest_editor.last_result))
	assert_eq(Quests.state("r10_boss"), "done")
	assert_true("compiler_gate_open" in GameState.flags)


func after_all() -> void:
	CompilerBackend.ci_cleanup()   # viz test_m10_compiler.gd

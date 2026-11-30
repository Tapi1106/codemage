extends GutTest
## M12 (D-083): 2. dějství – Finále 2 „Mistrovské dílo“ (ve hře region 17). Předměty (abstraktní třída), testy inventáře
## ověřené mutanty a celé dílo: program, unit testy, CMake, -Werror a sanitizer. Titul Arcimág C++ = celý Strom Znalostí.

func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 8
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss", "r6_boss", "r7_boss", "r8_boss", "r9_boss", "r10_boss", "r11_boss", "r12_boss", "r13_boss", "r14_boss", "r15_boss", "r16_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"grandmaster": "npc_elder", "artisan": "npc_ada"}


func _solve_via_dialog(game, npc: String, id: String) -> void:
	game.dialog.start(npc, SPRITES[npc])
	assert_true(game.dialog.visible, "%s má co říct" % npc)
	game.dialog.choose(0)
	assert_eq(Quests.state(id), "active", id)
	game.quest_editor._open_native_files(Quests.defs[id].solution)
	assert_true(game.quest_editor.turn_in(), id + ": " + str(game.quest_editor.last_result))
	assert_eq(Quests.state(id), "done", id)


func test_hall_has_council_and_academy_leads_here() -> void:
	var c = load("res://scenes/main/council_hall.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 17)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["grandmaster", "artisan"]:
		assert_true(t in types, "v Síni Mistrů je " + t)
	var m = load("res://scenes/main/academy.tscn").instantiate()
	var to_hall: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/council_hall.tscn")
	assert_eq(to_hall.size(), 1, "z Akademie vede cesta do Síně Mistrů")
	assert_eq(to_hall[0].requires, "quest_done:r16_boss")
	m.free()


func test_masterwork_skeleton_fails_quality_check() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var q: Dictionary = Quests.defs.r17_boss
	var r := Quests.evaluate_def(q, q.starter_code)
	assert_false(r.passed, "kostra díla neprojde")
	assert_false(r.violations.is_empty(), "chybí Inventar, testy i CMake")
	assert_true(Knowledge.by_id.has("masterwork"))


func test_masterwork_full_playthrough() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var c = load("res://scenes/main/council_hall.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	c.dialog.start("grandmaster", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r17_main"), "active")
	for pojem in ["unit_tests", "smart_pointers", "virtual"]:   # zvládnuté v dřívějších regionech
		Knowledge.progress[pojem] = {"familiar": true, "quests": ["r15_q06", "r15_q07", "r15_boss"], "errors": 0, "last_used": 0}
	for pair in [["artisan", "r17_q01"], ["artisan", "r17_q02"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r17_main"), "ready")
	assert_true(Knowledge.boss_ready("r17_boss").ok, "testy, smart pointery a virtual jsou zvládnuté")
	c.dialog.start("grandmaster", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r17_boss"), "active")
	c.quest_editor._open_native_files(Quests.defs.r17_boss.solution)
	assert_true(c.quest_editor.turn_in(), str(c.quest_editor.last_result))
	assert_eq(Quests.state("r17_boss"), "done")
	assert_true("masterwork_done" in GameState.flags)
	assert_eq(Knowledge.status("masterwork"), "mastered", "tři díla = pojem Mistrovské dílo zvládnutý")


func after_all() -> void:
	CompilerBackend.ci_cleanup()   # viz test_m10_compiler.gd

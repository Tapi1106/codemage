extends GutTest
## M11 (D-078): 2. dějství – Sklady STL (ve hře region 12). Výkonové testy: generátor velkého vstupu a referenční řešení
## na stejném počítači (limit 5× čas reference + 0,5 s); pomalé O(n²) řešení neprojde, správný kontejner ano.

func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 8
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss", "r6_boss", "r7_boss", "r8_boss", "r9_boss", "r10_boss", "r11_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"quartermaster": "npc_ada", "clerk": "npc_villager", "dispatcher": "npc_guard", "accountant": "npc_merchant"}


func _solve_via_dialog(game, npc: String, id: String) -> void:
	game.dialog.start(npc, SPRITES[npc])
	assert_true(game.dialog.visible, "%s má co říct" % npc)
	game.dialog.choose(0)
	assert_eq(Quests.state(id), "active", id)
	game.quest_editor._open_native_files(Quests.defs[id].solution)
	assert_true(game.quest_editor.turn_in(), id + ": " + str(game.quest_editor.last_result))
	assert_eq(Quests.state(id), "done", id)


func test_warehouses_have_people_and_city_leads_here() -> void:
	var c = load("res://scenes/main/warehouses.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 12)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["quartermaster", "clerk", "dispatcher", "accountant"]:
		assert_true(t in types, "ve skladech je " + t)
	var m = load("res://scenes/main/headers_city.tscn").instantiate()
	var to_wh: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/warehouses.tscn")
	assert_eq(to_wh.size(), 1, "z Města Hlaviček vede cesta do Skladů")
	assert_eq(to_wh[0].requires, "quest_done:r11_boss")
	m.free()


func test_slow_solution_fails_performance_test_only() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var q: Dictionary = Quests.defs.r12_q03   # vector.erase(begin()) – správně, ale O(n²)
	var r := Quests.evaluate_def(q, q.starter_code)
	assert_false(r.passed, "pomalá fronta neprojde")
	assert_true(r.results[0].passed, "malý viditelný test projde – výstup je správně")
	assert_false(r.results[1].passed)
	assert_string_contains(r.results[1].message, "Výkonový test")
	var ok := Quests.evaluate_def(q, q.solution)
	assert_true(ok.passed, str(ok.results))


func test_warehouses_full_playthrough() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var c = load("res://scenes/main/warehouses.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	c.dialog.start("quartermaster", "npc_ada")
	c.dialog.choose(0)
	assert_eq(Quests.state("r12_main"), "active")
	for pair in [["clerk", "r12_q01"], ["clerk", "r12_q02"], ["dispatcher", "r12_q03"], ["accountant", "r12_q04"], ["accountant", "r12_q05"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r12_main"), "ready")
	assert_true(Knowledge.boss_ready("r12_boss").ok, "složitost a výběr kontejneru jsou zvládnuté")
	c.dialog.start("quartermaster", "npc_ada")
	c.dialog.choose(0)
	assert_eq(Quests.state("r12_boss"), "active")
	c.quest_editor._open_native_files(Quests.defs.r12_boss.solution)
	assert_true(c.quest_editor.turn_in(), str(c.quest_editor.last_result))
	assert_eq(Quests.state("r12_boss"), "done")
	assert_true("stl_warehouses_done" in GameState.flags)


func after_all() -> void:
	CompilerBackend.ci_cleanup()   # viz test_m10_compiler.gd

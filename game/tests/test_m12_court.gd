extends GutTest
## M12 (D-080): 2. dějství – Soud Výjimek (ve hře region 14). Výjimky a chybové stavy: nezachycená výjimka ukončí program,
## std::optional místo výjimky, RAII při výjimce, noexcept u přesunu; zkouška: soudní kniha, která nespadne na žádný vstup.

func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 8
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss", "r6_boss", "r7_boss", "r8_boss", "r9_boss", "r10_boss", "r11_boss", "r12_boss", "r13_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"judge": "npc_elder", "recorder": "npc_teacher", "advocate": "npc_merchant", "bailiff": "npc_guard"}


func _solve_via_dialog(game, npc: String, id: String) -> void:
	game.dialog.start(npc, SPRITES[npc])
	assert_true(game.dialog.visible, "%s má co říct" % npc)
	game.dialog.choose(0)
	assert_eq(Quests.state(id), "active", id)
	game.quest_editor._open_native_files(Quests.defs[id].solution)
	assert_true(game.quest_editor.turn_in(), id + ": " + str(game.quest_editor.last_result))
	assert_eq(Quests.state(id), "done", id)


func test_court_has_people_and_forge_leads_here() -> void:
	var c = load("res://scenes/main/court.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 14)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["judge", "recorder", "advocate", "bailiff"]:
		assert_true(t in types, "u soudu je " + t)
	var m = load("res://scenes/main/memory_forge.tscn").instantiate()
	var to_court: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/court.tscn")
	assert_eq(to_court.size(), 1, "z Kovárny vede cesta k Soudu Výjimek")
	assert_eq(to_court[0].requires, "quest_done:r13_boss")
	m.free()


func test_uncaught_exception_fails_and_bad_input_is_rejected() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var r := Quests.evaluate_def(Quests.defs.r14_q01, Quests.defs.r14_q01.starter_code)
	assert_false(r.passed, "nezachycená výjimka z std::stoi program ukončí")
	assert_false(r.results[0].passed)
	r = Quests.evaluate_def(Quests.defs.r14_q01, Quests.defs.r14_q01.solution)
	assert_true(r.passed, str(r))


func test_raii_and_noexcept_counters() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var r := Quests.evaluate_def(Quests.defs.r14_q04, Quests.defs.r14_q04.starter_code)
	assert_false(r.passed)
	assert_string_contains(str(r.results[0].actual), "otevreno:2", "bez RAII zůstanou spisy otevřené")
	r = Quests.evaluate_def(Quests.defs.r14_q05, Quests.defs.r14_q05.starter_code)
	assert_false(r.passed)
	assert_false(str(r.results[0].actual).contains("kopii:0"), "bez noexcept vector při růstu kopíruje")


func test_court_full_playthrough() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var c = load("res://scenes/main/court.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	c.dialog.start("judge", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r14_main"), "active")
	for pair in [["recorder", "r14_q01"], ["advocate", "r14_q02"], ["recorder", "r14_q03"], ["bailiff", "r14_q04"], ["bailiff", "r14_q05"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r14_main"), "ready")
	assert_true(Knowledge.boss_ready("r14_boss").ok, "chybové stavy jsou zvládnuté")
	c.dialog.start("judge", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r14_boss"), "active")
	c.quest_editor._open_native_files(Quests.defs.r14_boss.solution)
	assert_true(c.quest_editor.turn_in(), str(c.quest_editor.last_result))
	assert_eq(Quests.state("r14_boss"), "done")
	assert_true("court_done" in GameState.flags)


func after_all() -> void:
	CompilerBackend.ci_cleanup()   # viz test_m10_compiler.gd

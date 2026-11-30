extends GutTest
## M11 (D-079): 2. dějství – Kovárna Paměti (ve hře region 13). Move sémantika (počítadla kopií a přesunů) a kontrola
## paměti sanitizerem (únik, použití uvolněné paměti), kde ji kompilátor umí; jinde testy ověří jen výstup.

func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 8
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss", "r6_boss", "r7_boss", "r8_boss", "r9_boss", "r10_boss", "r11_boss", "r12_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"memsmith": "npc_smith", "melter": "npc_villager", "jeweler": "npc_ada", "assayer": "npc_monk"}


func _solve_via_dialog(game, npc: String, id: String) -> void:
	game.dialog.start(npc, SPRITES[npc])
	assert_true(game.dialog.visible, "%s má co říct" % npc)
	game.dialog.choose(0)
	assert_eq(Quests.state(id), "active", id)
	game.quest_editor._open_native_files(Quests.defs[id].solution)
	assert_true(game.quest_editor.turn_in(), id + ": " + str(game.quest_editor.last_result))
	assert_eq(Quests.state(id), "done", id)


func test_forge_has_people_and_warehouses_lead_here() -> void:
	var c = load("res://scenes/main/memory_forge.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 13)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["memsmith", "melter", "jeweler", "assayer"]:
		assert_true(t in types, "v kovárně je " + t)
	var m = load("res://scenes/main/warehouses.tscn").instantiate()
	var to_forge: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/memory_forge.tscn")
	assert_eq(to_forge.size(), 1, "ze Skladů vede cesta do Kovárny Paměti")
	assert_eq(to_forge[0].requires, "quest_done:r12_boss")
	m.free()


func test_sanitizer_catches_leak_and_use_after_free() -> void:
	var c := Quests.native_compiler()
	if c.is_empty() or not CompilerBackend.sanitizer_available(c):
		pending("sanitizer s tímto kompilátorem není k dispozici")
		return
	var r := Quests.evaluate_def(Quests.defs.r13_q01, Quests.defs.r13_q01.starter_code)
	assert_false(r.passed, "únik paměti neprojde")
	assert_string_contains(r.results[0].message, "Únik paměti")
	r = Quests.evaluate_def(Quests.defs.r13_q02, Quests.defs.r13_q02.starter_code)
	assert_false(r.passed)
	assert_string_contains(r.results[0].message, "uvolněné paměti")
	assert_string_contains(str(r.info), "AddressSanitizer")


func test_sanitizer_message_summaries() -> void:
	assert_string_contains(CompilerBackend.sanitizer_message("==1==ERROR: LeakSanitizer: detected memory leaks\nSUMMARY: AddressSanitizer: 40 byte(s) leaked in 1 allocation(s).\n"), "40 byte(s) leaked")
	assert_string_contains(CompilerBackend.sanitizer_message("ERROR: AddressSanitizer: attempting double-free on 0x1\nSUMMARY: AddressSanitizer: double-free\n"), "Dvojí uvolnění")


func test_copy_counter_shows_move_is_missing() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var r := Quests.evaluate_def(Quests.defs.r13_q03, Quests.defs.r13_q03.starter_code)
	assert_false(r.passed)
	assert_string_contains(str(r.results[0].actual), "kopii:3", "bez std::move se kopíruje")


func test_forge_full_playthrough() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var c = load("res://scenes/main/memory_forge.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	c.dialog.start("memsmith", "npc_smith")
	c.dialog.choose(0)
	assert_eq(Quests.state("r13_main"), "active")
	for pair in [["melter", "r13_q01"], ["melter", "r13_q02"], ["jeweler", "r13_q03"], ["jeweler", "r13_q04"], ["assayer", "r13_q05"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r13_main"), "ready")
	assert_true(Knowledge.boss_ready("r13_boss").ok, "move a sanitizery jsou zvládnuté")
	c.dialog.start("memsmith", "npc_smith")
	c.dialog.choose(0)
	assert_eq(Quests.state("r13_boss"), "active")
	c.quest_editor._open_native_files(Quests.defs.r13_boss.solution)
	assert_true(c.quest_editor.turn_in(), str(c.quest_editor.last_result))
	assert_eq(Quests.state("r13_boss"), "done")
	assert_true("memory_forge_done" in GameState.flags)


func after_all() -> void:
	CompilerBackend.ci_cleanup()   # viz test_m10_compiler.gd

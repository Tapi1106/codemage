extends GutTest
## M12 (D-082): 2. dějství – Akademie Moderního C++ (ve hře region 16). constexpr, structured bindings, string_view, span, ranges;
## úlohy „Uprav“ projdou testy už na začátku, ale pravidla chtějí moderní zápis. Zkouška: refaktor starého kódu ve stylu C.

func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 8
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss", "r6_boss", "r7_boss", "r8_boss", "r9_boss", "r10_boss", "r11_boss", "r12_boss", "r13_boss", "r14_boss", "r15_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"dean": "npc_elder", "lecturer": "npc_monk", "student": "npc_ada", "examiner": "npc_knight"}


func _solve_via_dialog(game, npc: String, id: String) -> void:
	game.dialog.start(npc, SPRITES[npc])
	assert_true(game.dialog.visible, "%s má co říct" % npc)
	game.dialog.choose(0)
	assert_eq(Quests.state(id), "active", id)
	game.quest_editor._open_native_files(Quests.defs[id].solution)
	assert_true(game.quest_editor.turn_in(), id + ": " + str(game.quest_editor.last_result))
	assert_eq(Quests.state(id), "done", id)


func test_academy_has_people_and_workshop_leads_here() -> void:
	var c = load("res://scenes/main/academy.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 16)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["dean", "lecturer", "student", "examiner"]:
		assert_true(t in types, "v Akademii je " + t)
	var m = load("res://scenes/main/tool_workshop.tscn").instantiate()
	var to_ac: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/academy.tscn")
	assert_eq(to_ac.size(), 1, "z Dílny vede cesta do Akademie")
	assert_eq(to_ac[0].requires, "quest_done:r15_boss")
	m.free()


func test_old_code_passes_tests_but_not_modern_rules() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var q: Dictionary = Quests.defs.r16_boss
	var r := Quests.evaluate_def(q, q.starter_code)
	assert_false(r.passed, "starý kód neprojde pravidly")
	assert_true(r.results.all(func(t): return t.passed), "…ale chová se správně: " + str(r.results))
	assert_false(r.violations.is_empty())
	r = Quests.evaluate_def(Quests.defs.r16_q01, Quests.defs.r16_q01.starter_code)
	assert_false(r.passed)
	assert_false(r.compile_errors.is_empty(), "static_assert s funkcí bez constexpr se nepřeloží")


func test_academy_full_playthrough() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var c = load("res://scenes/main/academy.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	c.dialog.start("dean", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r16_main"), "active")
	for pair in [["lecturer", "r16_q01"], ["lecturer", "r16_q02"], ["student", "r16_q03"], ["student", "r16_q04"], ["examiner", "r16_q05"], ["examiner", "r16_q06"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r16_main"), "ready")
	assert_true(Knowledge.boss_ready("r16_boss").ok, "ranges jsou zvládnuté")
	c.dialog.start("dean", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r16_boss"), "active")
	c.quest_editor._open_native_files(Quests.defs.r16_boss.solution)
	assert_true(c.quest_editor.turn_in(), str(c.quest_editor.last_result))
	assert_eq(Quests.state("r16_boss"), "done")
	assert_true("academy_done" in GameState.flags)


func after_all() -> void:
	CompilerBackend.ci_cleanup()   # viz test_m10_compiler.gd

extends GutTest
## M12 (D-081): 2. dějství – Dílna Nástrojů (ve hře region 15). Debugger (hodnota zjištěná za běhu), -Werror, CMakeLists.txt
## (pravidla), unit testy s přibaleným doctestem, projekt se dvěma programy (test.sources) a mutační testy (test.mutant).

func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 8
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss", "r6_boss", "r7_boss", "r8_boss", "r9_boss", "r10_boss", "r11_boss", "r12_boss", "r13_boss", "r14_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"toolmaster": "npc_ada", "mechanic": "npc_smith", "inspector": "npc_knight", "tester": "npc_teacher"}


func _solve_via_dialog(game, npc: String, id: String) -> void:
	game.dialog.start(npc, SPRITES[npc])
	assert_true(game.dialog.visible, "%s má co říct" % npc)
	game.dialog.choose(0)
	assert_eq(Quests.state(id), "active", id)
	game.quest_editor._open_native_files(Quests.defs[id].solution)
	assert_true(game.quest_editor.turn_in(), id + ": " + str(game.quest_editor.last_result))
	assert_eq(Quests.state(id), "done", id)


func test_workshop_has_people_and_court_leads_here() -> void:
	var c = load("res://scenes/main/tool_workshop.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 15)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["toolmaster", "mechanic", "inspector", "tester"]:
		assert_true(t in types, "v dílně je " + t)
	var m = load("res://scenes/main/court.tscn").instantiate()
	var to_ws: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/tool_workshop.tscn")
	assert_eq(to_ws.size(), 1, "od Soudu vede cesta do Dílny Nástrojů")
	assert_eq(to_ws[0].requires, "quest_done:r14_boss")
	m.free()


func test_file_rule_matches_regex() -> void:
	var q := {"constraints": {"files": [{"file": "main.cpp", "matches": "const long long ODPOVED = -?\\d+;", "message": "číslo"}]}}
	assert_eq(Quests.file_rule_violations(q, {"main.cpp": "const long long ODPOVED = 65263;"}).size(), 0)
	assert_eq(Quests.file_rule_violations(q, {"main.cpp": "const long long ODPOVED = tajny_kod();"}).size(), 1)


func test_werror_turns_warnings_into_errors() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var r := Quests.evaluate_def(Quests.defs.r15_q04, Quests.defs.r15_q04.starter_code)
	assert_false(r.passed)
	assert_false(r.compile_errors.is_empty(), "s -Werror je varování chyba překladu")
	assert_true(Quests.evaluate_def(Quests.defs.r15_q04, Quests.defs.r15_q04.solution).passed)


func test_doctest_project_and_mutants() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var r := Quests.evaluate_def(Quests.defs.r15_q06, Quests.defs.r15_q06.starter_code)
	assert_false(r.passed, "chybné hodiny neprojdou testy doctestu")
	assert_false(r.results[0].passed)
	assert_string_contains(str(r.results[0].actual), "minuty_mezi", "výpis doctestu ukáže selhaný CHECK")
	# testy bez CHECK neodhalí podvržené chybné verze
	r = Quests.evaluate_def(Quests.defs.r15_q07, Quests.defs.r15_q07.starter_code)
	assert_false(r.passed)
	assert_true(r.results[0].passed, "prázdné testy na správném kódu projdou")
	assert_false(r.results[1].passed, "…ale chybnou verzi neodhalí")
	assert_string_contains(r.results[1].message, "neodhalily")
	r = Quests.evaluate_def(Quests.defs.r15_q07, Quests.defs.r15_q07.solution)
	assert_true(r.passed, str(r))


func test_workshop_full_playthrough() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var c = load("res://scenes/main/tool_workshop.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	c.dialog.start("toolmaster", "npc_ada")
	c.dialog.choose(0)
	assert_eq(Quests.state("r15_main"), "active")
	for pair in [["mechanic", "r15_q01"], ["mechanic", "r15_q02"], ["inspector", "r15_q03"], ["inspector", "r15_q04"], ["toolmaster", "r15_q05"], ["tester", "r15_q06"], ["tester", "r15_q07"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r15_main"), "ready")
	assert_true(Knowledge.boss_ready("r15_boss").ok, "debugger a CMake jsou zvládnuté")
	c.dialog.start("toolmaster", "npc_ada")
	c.dialog.choose(0)
	assert_eq(Quests.state("r15_boss"), "active")
	c.quest_editor._open_native_files(Quests.defs.r15_boss.solution)
	assert_true(c.quest_editor.turn_in(), str(c.quest_editor.last_result))
	assert_eq(Quests.state("r15_boss"), "done")
	assert_true("tool_workshop_done" in GameState.flags)


func after_all() -> void:
	CompilerBackend.ci_cleanup()   # viz test_m10_compiler.gd

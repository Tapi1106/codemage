extends GutTest
## M8 – Region 7 „Citadela Tříd“: lidé na hradě, hlavní quest kastelánky, všechny questy přes dialog,
## cesta z propasti a Rytíř Dědičnosti (virtual, konstruktor a přepsaná metoda jdou rozbít hackem).

const Solutions := preload("res://tests/boss_spell_solutions.gd")


func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 7      # po porážce Stínu (r6_boss odemkne fázi 7)
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss", "r6_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"castellan": "npc_ada", "squire": "npc_villager", "armorer": "npc_smith", "herald": "npc_guard", "scholar": "npc_monk"}

func _solve_via_dialog(game, npc: String, id: String) -> void:
	game.dialog.start(npc, SPRITES[npc])
	assert_true(game.dialog.visible, "%s má co říct" % npc)
	game.dialog.choose(0)
	assert_eq(Quests.state(id), "active", id)
	var q: Dictionary = Quests.defs[id]
	if q.type == "predict_output" and q.has("choices"):
		game.quest_editor.choose(q.choices.find(q.solution))
	elif q.type == "parsons":
		game.quest_editor.parsons_panel().arrange(q.lines, q.solution_order)
	else:
		game.quest_editor.code_panel.set_code(q.solution)
	assert_true(game.quest_editor.turn_in(), id)
	assert_eq(Quests.state(id), "done", id)


func test_citadel_has_people_gates_and_abyss_leads_here() -> void:
	var c = load("res://scenes/main/citadel.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["castellan", "squire", "armorer", "herald", "scholar"]:
		assert_true(t in types, "na hradě je " + t)
	var to_boss: Array = c.portals.filter(func(p): return p.scene == "res://scenes/main/boss_r7.tscn")
	assert_eq(to_boss.size(), 1)
	assert_eq(to_boss[0].requires, "quest_active:r7_boss")
	var m = load("res://scenes/main/abyss.tscn").instantiate()
	var to_citadel: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/citadel.tscn")
	assert_eq(to_citadel.size(), 1, "z propasti vede cesta do citadely")
	assert_eq(to_citadel[0].requires, "quest_done:r6_boss")
	m.free()


func test_banner_copy_is_double_delete_until_rule_of_zero() -> void:
	var q: Dictionary = Quests.defs.r7_q11
	assert_false(Quests.evaluate_def(q, q.starter_code).passed, "kopie s ukazatelem smaže barvu dvakrát")
	assert_true(Quests.evaluate_def(q, q.solution).passed)


func test_region7_full_playthrough() -> void:
	var c = load("res://scenes/main/citadel.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 7)
	c.dialog.start("castellan", "npc_ada")
	c.dialog.choose(0)
	assert_eq(Quests.state("r7_main"), "active")
	c.dialog.choose(0)
	assert_eq(Quests.state("r7_d1"), "active")
	c.quest_editor.code_panel.set_code(Quests.defs.r7_d1.solution)
	assert_true(c.quest_editor.turn_in())
	for pair in [["castellan", "r7_q01"], ["squire", "r7_q02"], ["squire", "r7_q03"], ["armorer", "r7_q04"], ["armorer", "r7_q05"],
			["armorer", "r7_q06"], ["herald", "r7_q07"], ["herald", "r7_q08"], ["scholar", "r7_q09"], ["scholar", "r7_q10"],
			["castellan", "r7_q11"], ["castellan", "r7_q12"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r7_main"), "ready")
	_solve_via_dialog(c, "scholar", "r7_familiar")
	assert_has(GameState.codex, "familiar")
	assert_true(Knowledge.boss_ready("r7_boss").ok, "třídy, dědičnost a virtual jsou zvládnuté")
	c.dialog.start("castellan", "npc_ada")
	c.dialog.choose(0)
	assert_eq(Quests.state("r7_boss"), "active")
	c.queue_free()
	await wait_process_frames(2)
	var arena = load("res://scenes/main/boss_r7.tscn").instantiate()
	add_child_autofree(arena)
	await wait_physics_frames(2)
	assert_eq(arena.boss.boss_id, "inheritance_knight")
	arena.boss.set_physics_process(false)
	var hacks := {"r7_uder": ["return 20;", "return 0;"],
		"r7_pancir": ["Pancir p(9, false);", "Pancir p(0, false);"],
		"r7_dedictvi": ["Predek::rana() * 3;", "Predek::rana() * 0;"]}
	var rounds := 0
	while arena.boss.is_alive() and rounds < 24:
		var id: String = hacks.keys()[rounds % 3]
		arena.boss._stun = 0.0      # fyzika stojí, omráčení z minula samo nevyprší
		var p = arena.boss.cast_spell(id)
		arena.hack_system.start(p)
		var code: String = arena.hack_editor.code_panel.get_code()
		assert_true(code.contains(hacks[id][0]), id)
		arena.hack_editor.code_panel.set_code(code.replace(hacks[id][0], hacks[id][1]))
		var r: Dictionary = arena.hack_editor.submit()
		assert_eq(r.get("outcome", ""), "broken", id + " je rozbité")
		assert_false(arena.boss.is_stunned(), "zneškodněné kouzlo neomráčí")
		if arena.boss.is_alive():
			p = arena.boss.cast_spell(id)
			arena.hack_system.start(p)
			arena.hack_editor.code_panel.set_code(Solutions.solve(arena.hack_editor.code_panel.get_code(), id))
			assert_eq(arena.hack_editor.submit().get("outcome", ""), "reflected", id + " jde odrazit")
			p._land(arena.boss)
		if arena.boss.is_alive():
			assert_true(arena.boss.is_stunned(), "odraz omráčí")
			arena.boss.take_hit(40, 1, arena.player)
		await wait_seconds(0.2)
		rounds += 1
	assert_false(arena.boss.is_alive())
	assert_eq(Quests.state("r7_boss"), "done")
	assert_eq(GameState.language_phase, 8, "porážka Rytíře odemkne fázi 8 (šablony)")


func test_knight_spells_are_valid_and_hit_when_untouched() -> void:
	for id in ["r7_uder", "r7_pancir", "r7_dedictvi"]:
		var d := BossSpellDef.load_def(id)
		assert_true(CppLiteRuntime.new().compile(d.source, d.flags()).ok, id)
		assert_false(d.editable_lines.is_empty(), id + " má editovatelné řádky")
		var r := d.evaluate(d.source, 1, func(_f, _a): return null)
		assert_true(r.ok, id + ": původní kouzlo běží bez chyby")
		assert_eq(BossProjectile.broken_reason(r.spell), "", id + ": původní kouzlo zasáhne")

extends GutTest
## M8 – Region 8 „Věž Šablon“: lidé u věže, hlavní quest arcimága, všechny questy přes dialog,
## cesta z citadely a Generický Mág (šablona, lambda a mapa jdou rozbít hackem).

const Solutions := preload("res://tests/boss_spell_solutions.gd")


func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 8      # po porážce Rytíře (r7_boss odemkne fázi 8)
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss", "r6_boss", "r7_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"archmage": "npc_elder", "apprentice": "npc_villager", "enchanter": "npc_ada", "golemsmith": "npc_smith", "oracle": "npc_monk"}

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


func test_tower_has_people_gates_and_citadel_leads_here() -> void:
	var c = load("res://scenes/main/tower.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["archmage", "apprentice", "enchanter", "golemsmith", "oracle"]:
		assert_true(t in types, "u věže je " + t)
	var to_boss: Array = c.portals.filter(func(p): return p.scene == "res://scenes/main/boss_r8.tscn")
	assert_eq(to_boss.size(), 1)
	assert_eq(to_boss[0].requires, "quest_active:r8_boss")
	var m = load("res://scenes/main/citadel.tscn").instantiate()
	var to_tower: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/tower.tscn")
	assert_eq(to_tower.size(), 1, "z citadely vede cesta k věži")
	assert_eq(to_tower[0].requires, "quest_done:r7_boss")
	m.free()


func test_strong_spells_must_not_use_loops() -> void:
	var q: Dictionary = Quests.defs.r8_q05
	var loop := "int silna(std::vector<int> kouzla, int prah) {\n    int n = 0;\n    for (int k : kouzla) if (k > prah) n++;\n    return n;\n}\n"
	assert_false(Quests.evaluate_def(q, loop).passed, "cyklus je zakázaný")
	assert_true(Quests.evaluate_def(q, q.solution).passed)


func test_region8_full_playthrough() -> void:
	var c = load("res://scenes/main/tower.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 8)
	c.dialog.start("archmage", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r8_main"), "active")
	c.dialog.choose(0)
	assert_eq(Quests.state("r8_d1"), "active")
	c.quest_editor.code_panel.set_code(Quests.defs.r8_d1.solution)
	assert_true(c.quest_editor.turn_in())
	for pair in [["archmage", "r8_q01"], ["apprentice", "r8_q02"], ["apprentice", "r8_q03"], ["enchanter", "r8_q04"], ["enchanter", "r8_q05"],
			["enchanter", "r8_q06"], ["golemsmith", "r8_q07"], ["golemsmith", "r8_q08"], ["oracle", "r8_q09"], ["oracle", "r8_q10"],
			["archmage", "r8_q11"], ["archmage", "r8_q12"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r8_main"), "ready")
	assert_true(Knowledge.boss_ready("r8_boss").ok, "šablony, lambdy a algoritmy jsou zvládnuté")
	c.dialog.start("archmage", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r8_boss"), "active")
	c.queue_free()
	await wait_process_frames(2)
	var arena = load("res://scenes/main/boss_r8.tscn").instantiate()
	add_child_autofree(arena)
	await wait_physics_frames(2)
	assert_eq(arena.boss.boss_id, "generic_mage")
	arena.boss.set_physics_process(false)
	var hacks := {"r8_sablona": ["pulka(38);", "pulka(1);"],
		"r8_lambda": ["uder(4);", "uder(0);"],
		"r8_mapa": ["runy.at(\"ohen\")", "runy.at(\"blesk\")"]}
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
	assert_eq(Quests.state("r8_boss"), "done")
	assert_eq(GameState.language_phase, 8, "fáze 8 je poslední fáze jazyka; Jádro učí výjimky")


func test_mage_spells_are_valid_and_hit_when_untouched() -> void:
	for id in ["r8_sablona", "r8_lambda", "r8_mapa"]:
		var d := BossSpellDef.load_def(id)
		assert_true(CppLiteRuntime.new().compile(d.source, d.flags()).ok, id)
		assert_false(d.editable_lines.is_empty(), id + " má editovatelné řádky")
		var r := d.evaluate(d.source, 1, func(_f, _a): return null)
		assert_true(r.ok, id + ": původní kouzlo běží bez chyby")
		assert_eq(BossProjectile.broken_reason(r.spell), "", id + ": původní kouzlo zasáhne")

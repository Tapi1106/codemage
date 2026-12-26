extends GutTest
## M8 – Jádro (finále 1. dějství): lidé v chrámu, hlavní quest Strážce, všechny questy přes dialog,
## cesta od věže a Undefined Behavior (neinicializovaná proměnná, výjimka a index za polem).

const Solutions := preload("res://tests/boss_spell_solutions.gd")


func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 8      # fáze 8 zůstává; Jádro učí výjimky
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss", "r6_boss", "r7_boss", "r8_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"keeper": "npc_elder", "pilgrim": "npc_villager", "debugger": "npc_teacher", "chronicler": "npc_monk", "sentinel": "npc_knight"}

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


func test_core_has_people_gates_and_tower_leads_here() -> void:
	var c = load("res://scenes/main/core.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["keeper", "pilgrim", "debugger", "chronicler", "sentinel"]:
		assert_true(t in types, "v chrámu je " + t)
	var to_boss: Array = c.portals.filter(func(p): return p.scene == "res://scenes/main/boss_r9.tscn")
	assert_eq(to_boss.size(), 1)
	assert_eq(to_boss[0].requires, "quest_active:r9_boss")
	var m = load("res://scenes/main/tower.tscn").instantiate()
	var to_core: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/core.tscn")
	assert_eq(to_core.size(), 1, "od věže vede sestup do Jádra")
	assert_eq(to_core[0].requires, "quest_done:r8_boss")
	m.free()


func test_candle_leaks_when_exception_flies_until_raii() -> void:
	var q: Dictionary = Quests.defs.r9_q08
	assert_false(Quests.evaluate_def(q, q.starter_code).passed, "výjimka přeskočí delete – únik paměti")
	assert_true(Quests.evaluate_def(q, q.solution).passed)


func test_core_full_playthrough() -> void:
	var c = load("res://scenes/main/core.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 9)
	c.dialog.start("keeper", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r9_main"), "active")
	c.dialog.choose(0)
	assert_eq(Quests.state("r9_d1"), "active")
	c.quest_editor.code_panel.set_code(Quests.defs.r9_d1.solution)
	assert_true(c.quest_editor.turn_in())
	for pair in [["keeper", "r9_q01"], ["pilgrim", "r9_q02"], ["pilgrim", "r9_q03"], ["debugger", "r9_q04"], ["debugger", "r9_q05"],
			["chronicler", "r9_q06"], ["chronicler", "r9_q07"], ["chronicler", "r9_q08"], ["sentinel", "r9_q09"], ["sentinel", "r9_q10"],
			["keeper", "r9_q11"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r9_main"), "ready")
	assert_true(Knowledge.boss_ready("r9_boss").ok, "výjimky jsou zvládnuté")
	c.dialog.start("keeper", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r9_boss"), "active")
	c.queue_free()
	await wait_process_frames(2)
	var arena = load("res://scenes/main/boss_r9.tscn").instantiate()
	add_child_autofree(arena)
	await wait_physics_frames(2)
	assert_eq(arena.boss.boss_id, "undefined_behavior")
	arena.boss.set_physics_process(false)
	var hacks := {"r9_nahoda": ["int sila = 14;", "int sila;"],
		"r9_vyjimka": ["utok(9);", "utok(11);"],
		"r9_preteceni": ["rany[2] * 3;", "rany[3] * 3;"]}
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
	assert_eq(Quests.state("r9_boss"), "done")
	assert_true("act1_done" in GameState.flags, "porážka Undefined Behavior uzavře 1. dějství")


func test_ub_spells_are_valid_and_hit_when_untouched() -> void:
	for id in ["r9_nahoda", "r9_vyjimka", "r9_preteceni"]:
		var d := BossSpellDef.load_def(id)
		assert_true(CppLiteRuntime.new().compile(d.source, d.flags()).ok, id)
		assert_false(d.editable_lines.is_empty(), id + " má editovatelné řádky")
		var r := d.evaluate(d.source, 1, func(_f, _a): return null)
		assert_true(r.ok, id + ": původní kouzlo běží bez chyby")
		assert_eq(BossProjectile.broken_reason(r.spell), "", id + ": původní kouzlo zasáhne")

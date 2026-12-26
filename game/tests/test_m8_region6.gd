extends GutTest
## M8 – Region 6 „Propast Ukazatelů“: lidé na římsách, hlavní quest strážkyně, všechny questy přes dialog,
## cesta z bažiny a Stín Dangling (ukazatel, halda a unique_ptr jdou rozbít hackem).

const Solutions := preload("res://tests/boss_spell_solutions.gd")


func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 6      # po porážce Hydry (r5_boss odemkne fázi 6)
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"warden": "npc_knight", "cartographer": "npc_monk", "forger": "npc_smith", "collector": "npc_merchant", "lamplighter": "npc_villager"}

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


func test_abyss_has_people_gates_and_swamp_leads_here() -> void:
	var c = load("res://scenes/main/abyss.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["warden", "cartographer", "forger", "collector", "lamplighter"]:
		assert_true(t in types, "na římsách je " + t)
	var to_boss: Array = c.portals.filter(func(p): return p.scene == "res://scenes/main/boss_r6.tscn")
	assert_eq(to_boss.size(), 1)
	assert_eq(to_boss[0].requires, "quest_active:r6_boss")
	var m = load("res://scenes/main/swamp.tscn").instantiate()
	var to_abyss: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/abyss.tscn")
	assert_eq(to_abyss.size(), 1, "z bažiny vede cesta do propasti")
	assert_eq(to_abyss[0].requires, "quest_done:r5_boss")
	m.free()


func test_heap_quests_fail_on_memory_leak() -> void:
	var q: Dictionary = Quests.defs.r6_q09
	var r: Dictionary = Quests.evaluate_def(q, q.starter_code)
	assert_false(r.passed, "únik paměti test neprojde")
	assert_true(str(r.results[2].actual).contains("únik paměti"), str(r.results[2].actual))
	assert_true(Quests.evaluate_def(q, q.solution).passed)


func test_region6_full_playthrough() -> void:
	var c = load("res://scenes/main/abyss.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 6)
	c.dialog.start("warden", "npc_knight")
	c.dialog.choose(0)
	assert_eq(Quests.state("r6_main"), "active")
	c.dialog.choose(0)
	assert_eq(Quests.state("r6_d1"), "active")
	c.quest_editor.code_panel.set_code(Quests.defs.r6_d1.solution)
	assert_true(c.quest_editor.turn_in())
	for pair in [["warden", "r6_q01"], ["cartographer", "r6_q02"], ["cartographer", "r6_q03"], ["lamplighter", "r6_q04"],
			["lamplighter", "r6_q05"], ["forger", "r6_q06"], ["forger", "r6_q07"], ["forger", "r6_q08"], ["collector", "r6_q09"],
			["collector", "r6_q10"], ["collector", "r6_q11"], ["warden", "r6_q12"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r6_main"), "ready")
	assert_true(Knowledge.boss_ready("r6_boss").ok, "ukazatele, halda a chytré ukazatele jsou zvládnuté")
	c.dialog.start("warden", "npc_knight")
	c.dialog.choose(0)
	assert_eq(Quests.state("r6_boss"), "active")
	c.queue_free()
	await wait_process_frames(2)
	var arena = load("res://scenes/main/boss_r6.tscn").instantiate()
	add_child_autofree(arena)
	await wait_physics_frames(2)
	assert_eq(arena.boss.boss_id, "dangling_shadow")
	arena.boss.set_physics_process(false)
	var hacks := {"r6_stin": ["&rana;", "nullptr;"],
		"r6_halda": ["{5, 7, 9}", "{0, 0, 0}"],
		"r6_presun": ["s.damage = *uder;", "s.damage = *zbytek;"]}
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
	assert_eq(Quests.state("r6_boss"), "done")
	assert_eq(GameState.language_phase, 7, "porážka Stínu odemkne fázi 7 (třídy)")


func test_shadow_spells_are_valid_and_hit_when_untouched() -> void:
	for id in ["r6_stin", "r6_halda", "r6_presun"]:
		var d := BossSpellDef.load_def(id)
		assert_true(CppLiteRuntime.new().compile(d.source, d.flags()).ok, id)
		assert_false(d.editable_lines.is_empty(), id + " má editovatelné řádky")
		var r := d.evaluate(d.source, 1, func(_f, _a): return null)
		assert_true(r.ok, id + ": původní kouzlo běží bez chyby")
		assert_eq(BossProjectile.broken_reason(r.spell), "", id + ": původní kouzlo zasáhne")

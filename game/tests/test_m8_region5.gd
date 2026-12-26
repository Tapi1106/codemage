extends GutTest
## M8 – Region 5 „Bažina Polí“: lidé v bažině, hlavní quest čarodějnice, všechny questy přes dialog,
## cesta z města a Hydra (pole, string a vector jdou rozbít hackem).

const Solutions := preload("res://tests/boss_spell_solutions.gd")


func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 5      # po porážce Archiváře (r4_boss odemkne fázi 5)
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"witch": "npc_elder", "fisher": "npc_villager", "trader": "npc_merchant", "ferryman": "npc_guard", "runesmith": "npc_teacher"}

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


func test_swamp_has_people_gates_and_city_leads_here() -> void:
	var c = load("res://scenes/main/swamp.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["witch", "fisher", "trader", "ferryman", "runesmith"]:
		assert_true(t in types, "v bažině je " + t)
	assert_eq(c.portals[0].scene, "res://scenes/main/boss_r5.tscn")
	assert_eq(c.portals[0].requires, "quest_active:r5_boss")
	var m = load("res://scenes/main/city.tscn").instantiate()
	var to_swamp: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/swamp.tscn")
	assert_eq(to_swamp.size(), 1, "z města vede cesta do bažiny")
	assert_eq(to_swamp[0].requires, "quest_done:r4_boss")
	m.free()


func test_region5_full_playthrough() -> void:
	var c = load("res://scenes/main/swamp.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 5)
	c.dialog.start("witch", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r5_main"), "active")
	c.dialog.choose(0)
	assert_eq(Quests.state("r5_d1"), "active")
	c.quest_editor.code_panel.set_code(Quests.defs.r5_d1.solution)
	assert_true(c.quest_editor.turn_in())
	for pair in [["witch", "r5_q01"], ["fisher", "r5_q02"], ["fisher", "r5_q03"], ["trader", "r5_q04"], ["runesmith", "r5_q06"],
			["trader", "r5_q05"], ["runesmith", "r5_q07"], ["runesmith", "r5_q08"], ["ferryman", "r5_q11"], ["ferryman", "r5_q13"],
			["ferryman", "r5_q09"], ["ferryman", "r5_q10"], ["witch", "r5_q12"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r5_main"), "ready")
	assert_true(Knowledge.boss_ready("r5_boss").ok, "pole, vector a string jsou zvládnuté")
	c.dialog.start("witch", "npc_elder")
	c.dialog.choose(0)
	assert_eq(Quests.state("r5_boss"), "active")
	c.queue_free()
	await wait_process_frames(2)
	var arena = load("res://scenes/main/boss_r5.tscn").instantiate()
	add_child_autofree(arena)
	await wait_physics_frames(2)
	assert_eq(arena.boss.boss_id, "hydra")
	arena.boss.set_physics_process(false)
	var hacks := {"r5_hlavy": ["i < 3;", "i < 4;"],
		"r5_jed": ["\"sssss\"", "\"\""],
		"r5_utoky": ["push_back(9);", "push_back(-7);"]}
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
	assert_eq(Quests.state("r5_boss"), "done")
	assert_eq(GameState.language_phase, 6, "porážka Hydry odemkne fázi 6 (ukazatele)")


func test_hydra_spells_are_valid_and_hit_when_untouched() -> void:
	for id in ["r5_hlavy", "r5_jed", "r5_utoky"]:
		var d := BossSpellDef.load_def(id)
		assert_true(CppLiteRuntime.new().compile(d.source, d.flags()).ok, id)
		assert_false(d.editable_lines.is_empty(), id + " má editovatelné řádky")
		var r := d.evaluate(d.source, 1, func(_f, _a): return null)
		assert_true(r.ok, id + ": původní kouzlo běží bez chyby")
		assert_eq(BossProjectile.broken_reason(r.spell), "", id + ": původní kouzlo zasáhne")

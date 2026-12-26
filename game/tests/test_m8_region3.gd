extends GutTest
## M8 – Region 3 „Smyčkové hory“: postavy v horách, hlavní quest mudrce, všechny questy přes dialog,
## brána z lesa a Lavinový Golem (cyklus, který neproběhne, nebo nekonečná smyčka kouzlo rozbije).

const Solutions := preload("res://tests/boss_spell_solutions.gd")


func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 3      # po porážce Dvouhlavého Vlka (r2_boss odemkne fázi 3)
	Quests.states["r1_boss"] = "done"
	Quests.states["r2_boss"] = "done"


const SPRITES := {"sage": "npc_monk", "miner": "npc_smith", "shepherd": "npc_villager", "builder": "npc_knight", "pass_guard": "npc_guard"}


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


func test_mountains_have_people_gates_and_forest_leads_here() -> void:
	var m = load("res://scenes/main/mountains.tscn").instantiate()
	add_child_autofree(m)
	await wait_physics_frames(2)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["sage", "miner", "shepherd", "builder", "pass_guard"]:
		assert_true(t in types, "v horách je " + t)
	assert_eq(m.portals[0].scene, "res://scenes/main/boss_r3.tscn")
	assert_eq(m.portals[0].requires, "quest_active:r3_boss")
	var forest: PackedScene = load("res://scenes/main/forest.tscn")
	var f = forest.instantiate()
	var to_mountains: Array = f.portals.filter(func(p): return p.scene == "res://scenes/main/mountains.tscn")
	assert_eq(to_mountains.size(), 1, "z lesa vede cesta do hor")
	assert_eq(to_mountains[0].requires, "quest_done:r2_boss")
	f.free()


func test_region3_full_playthrough() -> void:
	var m = load("res://scenes/main/mountains.tscn").instantiate()
	add_child_autofree(m)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 3)
	m.dialog.start("sage", "npc_monk")
	m.dialog.choose(0)
	assert_eq(Quests.state("r3_main"), "active")
	m.dialog.choose(0)
	assert_eq(Quests.state("r3_d1"), "active")
	m.quest_editor.code_panel.set_code(Quests.defs.r3_d1.solution)
	assert_true(m.quest_editor.turn_in())
	for pair in [["sage", "r3_q01"], ["miner", "r3_q02"], ["miner", "r3_q03"], ["shepherd", "r3_q04"], ["shepherd", "r3_q05"],
			["builder", "r3_q06"], ["builder", "r3_q07"], ["pass_guard", "r3_q08"], ["pass_guard", "r3_q09"],
			["pass_guard", "r3_q10"], ["pass_guard", "r3_q11"], ["sage", "r3_q12"]]:
		_solve_via_dialog(m, pair[0], pair[1])
	assert_eq(Quests.state("r3_main"), "ready")
	assert_false("grand_ritual" in GameState.flags, "vedlejší úkol není podmínkou hlavního")
	_solve_via_dialog(m, "pass_guard", "r3_grand_ritual")
	assert_has(GameState.flags, "grand_ritual")
	assert_true(Knowledge.boss_ready("r3_boss").ok, "cykly, vnořené cykly a algoritmy jsou zvládnuté")
	m.dialog.start("sage", "npc_monk")
	m.dialog.choose(0)
	assert_eq(Quests.state("r3_boss"), "active")
	m.queue_free()
	await wait_process_frames(2)
	var arena = load("res://scenes/main/boss_r3.tscn").instantiate()
	add_child_autofree(arena)
	await wait_physics_frames(2)
	assert_eq(arena.boss.boss_id, "avalanche_golem")
	arena.boss.set_physics_process(false)
	var hacks := {"r3_lavina": ["i <= 4;", "i < 0;"],
		"r3_valouny": ["vyska -= 2;", "vyska += 2;"],
		"r3_otresy": ["k < 3;", "k < 0;"]}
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
	assert_eq(Quests.state("r3_boss"), "done")
	assert_eq(GameState.language_phase, 4, "porážka Golema odemkne fázi 4 (funkce)")


func test_golem_spells_are_valid_and_hit_when_untouched() -> void:
	for id in ["r3_lavina", "r3_valouny", "r3_otresy"]:
		var d := BossSpellDef.load_def(id)
		assert_true(CppLiteRuntime.new().compile(d.source, d.flags()).ok, id)
		assert_false(d.editable_lines.is_empty(), id + " má editovatelné řádky")
		var r := d.evaluate(d.source, 1, func(_f, _a): return null)
		assert_true(r.ok, id + ": původní kouzlo běží bez chyby")
		assert_eq(BossProjectile.broken_reason(r.spell), "", id + ": původní kouzlo zasáhne")

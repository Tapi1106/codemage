extends GutTest
## M8 – Region 2 „Les Podmínek“: postavy v lese, hlavní quest hraničářky, všechny questy přes dialog,
## brána k bossovi a Dvouhlavý Vlk (kouzla s &&/||, ! a switch se dají rozbít hackem).

const Solutions := preload("res://tests/boss_spell_solutions.gd")


func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 2      # po porážce Strážce Typů (r1_boss odemkne fázi 2)
	Quests.states["r1_boss"] = "done"


const SPRITES := {"ranger": "npc_knight", "woodcutter": "npc_smith", "herbalist": "npc_villager", "scout": "npc_guard", "hermit": "npc_monk"}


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


func test_forest_has_region2_people_and_boss_gate() -> void:
	var forest = load("res://scenes/main/forest.tscn").instantiate()
	add_child_autofree(forest)
	await wait_physics_frames(2)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["ranger", "woodcutter", "herbalist", "scout", "hermit"]:
		assert_true(t in types, "v lese je " + t)
	var gates: Array = forest.portals.map(func(p): return p.scene)
	assert_true("res://scenes/main/boss_r2.tscn" in gates, "brána k Vlkovi")
	assert_eq(forest.portals[0].requires, "quest_active:r2_boss", "k Vlkovi až po zadání bosse")


func test_region2_full_playthrough() -> void:
	var forest = load("res://scenes/main/forest.tscn").instantiate()
	add_child_autofree(forest)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 2)
	# hraničářka zadá hlavní quest a hned ukázku
	forest.dialog.start("ranger", "npc_knight")
	forest.dialog.choose(0)
	assert_eq(Quests.state("r2_main"), "active")
	forest.dialog.choose(0)
	assert_eq(Quests.state("r2_d1"), "active")
	forest.quest_editor.code_panel.set_code(Quests.defs.r2_d1.solution)
	assert_true(forest.quest_editor.turn_in())
	for pair in [["ranger", "r2_q01"], ["ranger", "r2_q02"], ["woodcutter", "r2_q03"], ["woodcutter", "r2_q04"],
			["herbalist", "r2_s1"], ["herbalist", "r2_s2"], ["herbalist", "r2_q05"], ["herbalist", "r2_q06"],
			["scout", "r2_q07"], ["scout", "r2_q08"], ["scout", "r2_q09"], ["hermit", "r2_q10"], ["hermit", "r2_q11"]]:
		_solve_via_dialog(forest, pair[0], pair[1])
	assert_eq(Quests.state("r2_main"), "ready")
	assert_true(Knowledge.boss_ready("r2_boss").ok, "if/else, && || a switch jsou zvládnuté")
	forest.dialog.start("ranger", "npc_knight")
	forest.dialog.choose(0)
	assert_eq(Quests.state("r2_boss"), "active")
	forest.queue_free()
	await wait_process_frames(2)
	# aréna: kouzla Vlka jdou rozbít, omráčený Vlk dostává zásahy
	var arena = load("res://scenes/main/boss_r2.tscn").instantiate()
	add_child_autofree(arena)
	await wait_physics_frames(2)
	assert_eq(arena.boss.boss_id, "two_headed_wolf")
	assert_eq(arena.boss.display_name, "Dvouhlavý Vlk")
	arena.boss.set_physics_process(false)
	var hacks := {"r2_kousnuti": ["vzdalenost < 4 || zivoty < 50", "vzdalenost < 4 && zivoty < 50"],
		"r2_vyti": ["case 2: s.damage = 30;", "case 2: s.damage = -9;"],
		"r2_obe_hlavy": ["s.hit = !(stit && blizko);", "s.hit = (stit && blizko);"]}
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
	assert_eq(Quests.state("r2_boss"), "done")
	assert_eq(GameState.language_phase, 3, "porážka Vlka odemkne fázi 3 (cykly)")


func test_wolf_spells_are_valid_and_hit_when_untouched() -> void:
	for id in ["r2_kousnuti", "r2_vyti", "r2_obe_hlavy"]:
		var d := BossSpellDef.load_def(id)
		assert_true(CppLiteRuntime.new().compile(d.source, d.flags()).ok, id)
		assert_false(d.editable_lines.is_empty(), id + " má editovatelné řádky")
		var r := d.evaluate(d.source, 1, func(_f, _a): return null)
		assert_true(r.ok, id + ": původní kouzlo běží bez chyby")
		assert_eq(BossProjectile.broken_reason(r.spell), "", id + ": původní kouzlo zasáhne")

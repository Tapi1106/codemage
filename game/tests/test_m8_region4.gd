extends GutTest
## M8 – Region 4 „Město Funkcí“: postavy ve městě, hlavní quest knihovnice, všechny questy přes dialog,
## brána z hor a Archivář (rekurze, reference a přetížení jdou rozbít hackem).

const Solutions := preload("res://tests/boss_spell_solutions.gd")


func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()
	GameState.language_phase = 4      # po porážce Lavinového Golema (r3_boss odemkne fázi 4)
	for b in ["r1_boss", "r2_boss", "r3_boss"]:
		Quests.states[b] = "done"


const SPRITES := {"librarian": "npc_teacher", "scribe": "npc_monk", "alchemist": "npc_baker", "messenger": "npc_guard", "architect": "npc_smith"}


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


func test_city_has_people_gates_and_mountains_lead_here() -> void:
	var c = load("res://scenes/main/city.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	var types: Array = get_tree().get_nodes_in_group("npcs").map(func(n): return n.npc_type)
	for t in ["librarian", "scribe", "alchemist", "messenger", "architect"]:
		assert_true(t in types, "ve městě je " + t)
	assert_eq(c.portals[0].scene, "res://scenes/main/boss_r4.tscn")
	assert_eq(c.portals[0].requires, "quest_active:r4_boss")
	var m = load("res://scenes/main/mountains.tscn").instantiate()
	var to_city: Array = m.portals.filter(func(p): return p.scene == "res://scenes/main/city.tscn")
	assert_eq(to_city.size(), 1, "z hor vede cesta do města")
	assert_eq(to_city[0].requires, "quest_done:r3_boss")
	m.free()


func test_region4_full_playthrough() -> void:
	var c = load("res://scenes/main/city.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	assert_eq(GameState.region, 4)
	c.dialog.start("librarian", "npc_teacher")
	c.dialog.choose(0)
	assert_eq(Quests.state("r4_main"), "active")
	c.dialog.choose(0)
	assert_eq(Quests.state("r4_d1"), "active")
	c.quest_editor.code_panel.set_code(Quests.defs.r4_d1.solution)
	assert_true(c.quest_editor.turn_in())
	for pair in [["librarian", "r4_q01"], ["librarian", "r4_q02"], ["scribe", "r4_q03"], ["scribe", "r4_q04"], ["scribe", "r4_q05"],
			["alchemist", "r4_q06"], ["alchemist", "r4_q07"], ["alchemist", "r4_q08"], ["messenger", "r4_q09"],
			["messenger", "r4_q10"], ["architect", "r4_q11"], ["architect", "r4_q12"], ["librarian", "r4_q13"]]:
		_solve_via_dialog(c, pair[0], pair[1])
	assert_eq(Quests.state("r4_main"), "ready")
	assert_true(Knowledge.boss_ready("r4_boss").ok, "funkce, reference a rekurze jsou zvládnuté")
	c.dialog.start("librarian", "npc_teacher")
	c.dialog.choose(0)
	assert_eq(Quests.state("r4_boss"), "active")
	c.queue_free()
	await wait_process_frames(2)
	var arena = load("res://scenes/main/boss_r4.tscn").instantiate()
	add_child_autofree(arena)
	await wait_physics_frames(2)
	assert_eq(arena.boss.boss_id, "archivist")
	arena.boss.set_physics_process(false)
	var hacks := {"r4_katalog": ["svazky(6);", "svazky(0);"],
		"r4_odkaz": ["s.damage = 24;", "s.damage = 0;"],
		"r4_pretizeni": ["uder(10);", "uder(0);"]}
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
	assert_eq(Quests.state("r4_boss"), "done")
	assert_eq(GameState.language_phase, 5, "porážka Archiváře odemkne fázi 5 (pole)")


func test_archivist_spells_are_valid_and_hit_when_untouched() -> void:
	for id in ["r4_katalog", "r4_odkaz", "r4_pretizeni"]:
		var d := BossSpellDef.load_def(id)
		assert_true(CppLiteRuntime.new().compile(d.source, d.flags()).ok, id)
		assert_false(d.editable_lines.is_empty(), id + " má editovatelné řádky")
		var r := d.evaluate(d.source, 1, func(_f, _a): return null)
		assert_true(r.ok, id + ": původní kouzlo běží bez chyby")
		assert_eq(BossProjectile.broken_reason(r.spell), "", id + ": původní kouzlo zasáhne")

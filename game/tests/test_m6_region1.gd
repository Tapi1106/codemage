extends GutTest
## Akceptace M6: Region 1 od začátku po bosse (dialogy → 3 úkoly s testy → boss přes hackování),
## uložit, „vypnout“ (reset stavu), načíst. Bedny se zámkem.

const Solutions := preload("res://tests/boss_spell_solutions.gd")


func before_each() -> void:
	Settings.difficulty = "kouzelnik"   # testy pravidel počítají se standardní obtížností
	GameState.new_game()
	Quests.reset()


func _solve_via_dialog(game, npc: String, id: String) -> void:
	game.dialog.start(npc, "npc_" + npc)
	assert_true(game.dialog.visible, "%s má co říct" % npc)
	game.dialog.choose(0)
	assert_eq(Quests.state(id), "active", id)
	assert_true(game.quest_editor.visible, "otevřela se kniha úkolu " + id)
	var q: Dictionary = Quests.defs[id]
	if q.type == "predict_output" and q.has("choices"):
		game.quest_editor.choose(q.choices.find(q.solution))
	elif q.type == "predict_output":
		game.quest_editor._answer.text = q.solution
	elif q.type == "parsons":
		game.quest_editor.parsons_panel().arrange(q.lines, q.solution_order)
	else:
		game.quest_editor.code_panel.set_code(q.solution)
	assert_true(game.quest_editor.turn_in(), id)
	assert_eq(Quests.state(id), "done", id)


func test_region1_full_playthrough_with_save_and_load() -> void:
	var village = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(village)
	await wait_physics_frames(2)
	assert_eq(GameState.language_phase, 1)
	# 1) stařešina zadá hlavní úkol a ukáže pokladnici (r1_q01)
	village.dialog.start("elder", "npc_elder")
	village.dialog.choose(0)
	assert_eq(Quests.state("r1_main"), "active")
	village.dialog.choose(0)
	assert_true(village.quest_editor.visible)
	village.quest_editor.code_panel.set_code(Quests.defs.r1_q01.solution)
	assert_true(village.quest_editor.turn_in())
	# 2) questy vesničanů přes dialog → kniha úkolu → testy
	_solve_via_dialog(village, "merchant", "r1_q02")
	_solve_via_dialog(village, "smith", "r1_q03")
	_solve_via_dialog(village, "baker", "r1_q04")
	_solve_via_dialog(village, "villager", "r1_q05")
	# žebřík obtížnosti (DESIGN_ONBOARDING §4): strážný (proměnné), učitel (výrazy), pekař (char/const)
	for id in ["r1_v1", "r1_v2", "r1_q09"]:
		_solve_via_dialog(village, "guard", id)
	for id in ["r1_e1", "r1_e2", "r1_e3", "r1_e4", "r1_e5"]:
		_solve_via_dialog(village, "teacher", id)
	_solve_via_dialog(village, "baker", "r1_c1")
	# studna (puzzle)
	var well: Array = get_tree().get_nodes_in_group("interactable").filter(func(n): return n is InteractPoint and n.kind == "well")
	assert_eq(well.size(), 1)
	assert_ne(well[0].prompt(), "")
	well[0].interact(village)
	village.quest_editor.code_panel.set_code(Quests.defs.r1_q06.solution)
	assert_true(village.quest_editor.turn_in())
	assert_eq(well[0].prompt(), "", "studna otevřená")
	# 3) tréninkový dvůr: tři panáci jedním kouzlem do 3 řádků (blesk přeskočí)
	village.dialog.start("teacher", "npc_teacher")
	village.dialog.choose(0)
	assert_eq(Quests.state("r1_q07"), "active")
	GameState.set_spell(0, "Blesk", Quests.defs.r1_q07.solution)
	var dummies: Array = get_tree().get_nodes_in_group("enemies").filter(func(e): return e.kind == "dummy")
	assert_eq(dummies.size(), 3, "tři panáci")
	village.player.global_position = Vector3(5.5, 0.05, 13.0)
	await wait_physics_frames(2)
	var r: Dictionary = village.player.caster.cast_slot(0)
	assert_true(r.ok, str(r))
	await wait_seconds(1.2)
	assert_eq(Quests.state("r1_q07"), "done", "všichni tři padli jedním kouzlem")
	# 4) cvičný hack u učitele
	_solve_via_dialog(village, "teacher", "r1_q08")
	assert_eq(Quests.state("r1_main"), "ready")
	assert_gt(GameState.level, 1, "XP z questů zvedly úroveň")
	# 5) stařešina pošle hráče na bosse
	village.dialog.start("elder", "npc_elder")
	village.dialog.choose(0)
	assert_eq(Quests.state("r1_boss"), "active")
	assert_true(GameState.save_game(1))
	village.queue_free()
	await wait_process_frames(2)
	# 6) aréna: rozbij kouzla → omráčení → zásahy; úkol hotov, fáze 2 odemčena, bossova bedna
	var arena = load("res://scenes/main/boss_r1.tscn").instantiate()
	add_child_autofree(arena)
	await wait_physics_frames(2)
	var exits := func() -> Array:
		return arena.root3d.get_children().filter(func(node): return node is Portal)
	assert_eq(exits.call().size(), 0, "Portál ven se objeví až po vítězství.")
	arena.boss.set_physics_process(false)
	var rounds := 0
	while arena.boss.is_alive() and rounds < 20:
		var p = arena.boss.cast_spell("r1_tlak")
		arena.hack_system.start(p)
		arena.hack_editor.code_panel.set_code(Solutions.solve(arena.hack_editor.code_panel.get_code(), "r1_tlak"))
		arena.hack_editor.submit()
		for i in 60:
			if not is_instance_valid(p):
				break
			await wait_physics_frames(1)
		if arena.boss.is_alive():
			arena.boss.take_hit(30, 1, arena.player)
		await wait_seconds(0.2)
		rounds += 1
	assert_false(arena.boss.is_alive())
	assert_eq(Quests.state("r1_boss"), "done")
	assert_eq(GameState.language_phase, 2, "odemčeny podmínky")
	assert_eq(exits.call().size(), 1, "Po vítězství lze odejít portálem.")
	var boss_chests := get_tree().get_nodes_in_group("chests").filter(func(c): return c.kind == "boss")
	assert_eq(boss_chests.size(), 1)
	var loot: ItemData = boss_chests[0].open_now(arena)
	assert_true(loot.tier in ["rare", "epic", "legendary", "mythic"])
	assert_false(GameState.inventory.any(func(i): return i.id == loot.id))
	var pending: Dictionary = GameState.pending_chest_loot[GameState.region_scene]
	assert_true(pending.values().any(func(drop): return drop.has("item") and drop.item.id == loot.id))
	# 7) uložit, „vypnout“ a načíst
	var lv := GameState.level
	assert_true(GameState.save_game(2))
	GameState.reset()
	Quests.reset()
	Equipment.reset()
	assert_true(GameState.load_data(2))
	assert_eq(Quests.state("r1_boss"), "done")
	assert_eq(GameState.language_phase, 2)
	assert_eq(GameState.level, lv)
	assert_eq(int(GameState.stars.get("r1_q03", 0)), 3)
	var restored: Dictionary = GameState.pending_chest_loot[GameState.region_scene]
	assert_true(restored.values().any(func(drop): return drop.has("item") and drop.item.id == loot.id))


func test_iron_chest_requires_solved_lock() -> void:
	var village = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(village)
	await wait_physics_frames(2)
	var iron: Array = get_tree().get_nodes_in_group("chests").filter(func(c): return c.kind == "iron")
	assert_false(iron.is_empty())
	var chest: Chest = iron[0]
	chest.interact(village)
	assert_true(village.quest_editor.visible, "zámek otevřel editor")
	assert_false(chest.is_open)
	village.quest_editor.code_panel.set_code("int unlock(int a, int b) {\n    return a * b + 7;\n}\n")
	var before := GameState.inventory.size()
	assert_true(village.quest_editor.turn_in())
	assert_true(chest.is_open)
	assert_eq(GameState.inventory.size(), before)
	var pickup = get_tree().get_nodes_in_group("loot_pickups").filter(func(n): return n.item != null)[0]
	await wait_seconds(0.65)
	village.player.global_position = Vector3(pickup.global_position.x, 0.05, pickup.global_position.z)
	for i in 35:
		if not is_instance_valid(pickup):
			break
		await wait_physics_frames(1)
	assert_eq(GameState.inventory.size(), before + 1)


func test_wooden_chest_opens_immediately() -> void:
	var village = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(village)
	await wait_physics_frames(2)
	var wood: Array = get_tree().get_nodes_in_group("chests").filter(func(c): return c.kind == "wood")
	wood[0].interact(village)
	assert_true(wood[0].is_open)


func test_fortress_gate_locked_until_quest() -> void:
	var village = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(village)
	await wait_physics_frames(2)
	var gates := get_tree().get_nodes_in_group("interactable").filter(func(n): return n is Portal)
	assert_eq(gates.size(), 1, "Před zkouškou je ve vesnici jen brána do pevnosti")
	if gates.size() == 1:
		assert_eq(gates[0].target_scene, "res://scenes/main/boss_r1.tscn")
		assert_false(Quests.check(gates[0].requires))

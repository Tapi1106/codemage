extends GutTest
## Akceptace M6: Region 1 od začátku po bosse (dialogy → 3 úkoly s testy → boss přes hackování),
## uložit, „vypnout“ (reset stavu), načíst. Bedny se zámkem.

const SOLUTIONS := {
	"r1_double": "int doubleIt(int x) {\n    return 2 * x;\n}\n",
	"r1_average": "double average(int a, int b) {\n    return (a + b) / 2.0;\n}\n",
	"r1_smith": "int totalWeight(int bars, int weightPerBar) {\n    return bars * weightPerBar;\n}\n",
}


func before_each() -> void:
	GameState.new_game()
	Quests.reset()


func test_region1_full_playthrough_with_save_and_load() -> void:
	var village = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(village)
	await wait_physics_frames(2)
	assert_eq(GameState.language_phase, 1)
	# 1) stařešina zadá hlavní úkol
	village.dialog.start("elder", "npc_elder")
	village.dialog.choose(0)
	assert_eq(Quests.state("r1_main"), "active")
	# 2) tři vesničané – úkoly „napiš funkci“ přes knihu úkolu a testy
	for npc in [["villager", "r1_double"], ["merchant", "r1_average"], ["smith", "r1_smith"]]:
		village.dialog.start(npc[0], "npc_" + npc[0])
		village.dialog.choose(0)
		assert_true(village.quest_editor.visible, "otevřela se kniha úkolu " + npc[1])
		village.quest_editor.code_panel.set_code(SOLUTIONS[npc[1]])
		assert_true(village.quest_editor.turn_in(), npc[1])
		assert_eq(Quests.state(npc[1]), "done")
	assert_eq(Quests.state("r1_main"), "ready")
	assert_true(GameState.inventory.size() >= 2, "odměny: prsten a brnění")
	# 3) stařešina pošle hráče na bosse
	village.dialog.start("elder", "npc_elder")
	village.dialog.choose(0)
	assert_eq(Quests.state("r1_boss"), "active")
	assert_true(GameState.save_game(1))
	village.queue_free()
	await wait_process_frames(2)
	# 4) aréna: boss poražen hackováním → úkol hotov, fáze 2 odemčena, bossova bedna
	var arena = load("res://scenes/main/boss_r1.tscn").instantiate()
	add_child_autofree(arena)
	await wait_physics_frames(2)
	arena.boss.set_physics_process(false)
	var casts := 0
	while arena.boss.is_alive() and casts < 12:
		var p = arena.boss.cast_spell("r1_int_strike")
		arena.hack_system.start(p)
		arena.hack_editor.code_panel.set_code(arena.hack_editor.code_panel.get_code().replace("s.target = target;", "s.target = caster;"))
		arena.hack_editor.submit()
		await wait_seconds(1.2)
		casts += 1
	assert_false(arena.boss.is_alive())
	assert_eq(Quests.state("r1_boss"), "done")
	assert_eq(GameState.language_phase, 2, "odemčeny podmínky")
	var boss_chests := get_tree().get_nodes_in_group("chests").filter(func(c): return c.kind == "boss")
	assert_eq(boss_chests.size(), 1)
	var loot: ItemData = boss_chests[0].open_now(arena)
	assert_true(loot.tier in ["rare", "epic", "legendary", "mythic"])
	# 5) uložit, „vypnout“ a načíst
	assert_true(GameState.save_game(2))
	GameState.reset()
	Quests.reset()
	Equipment.reset()
	assert_true(GameState.load_data(2))
	assert_eq(Quests.state("r1_boss"), "done")
	assert_eq(GameState.language_phase, 2)
	assert_true(GameState.inventory.any(func(i): return i.id == loot.id))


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
	assert_eq(gates.size(), 2)
	assert_false(Quests.check(gates[0].requires))

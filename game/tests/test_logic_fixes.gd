extends GutTest
## D-237: úniky lambd na signálech autoloadů, dědění hůlky, přeskočený prolog, pokrok regionů 10+, dvojitý emit quest_changed.

func before_all() -> void:
	gut.process_mode = Node.PROCESS_MODE_ALWAYS
	process_mode = Node.PROCESS_MODE_ALWAYS


func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.new_game()


func after_each() -> void:
	get_tree().paused = false


func _connection_count() -> int:
	return Quests.quest_changed.get_connections().size() + Quests.reward_message.get_connections().size() \
		+ GameState.codex_unlocked.get_connections().size() + GameState.grimoire_changed.get_connections().size() \
		+ Skills.changed.get_connections().size()


func test_scene_disconnects_autoload_signals_on_exit() -> void:
	var before := _connection_count()
	var game = load("res://scenes/main/prologue.tscn").instantiate()
	add_child(game)
	await wait_physics_frames(3)
	assert_gt(_connection_count(), before, "scéna se na autoloady napojila")
	remove_child(game)
	game.free()
	await wait_process_frames(2)
	assert_eq(_connection_count(), before, "po opuštění scény nezůstane žádné napojení")


func test_new_game_resets_wand_tier() -> void:
	GameState.wand_tier = "mythic"
	GameState.new_game()
	assert_eq(GameState.wand_tier, "common")
	assert_eq(Equipment.equipped.wand.tier, "common", "startovní hůlka není zděděná")


func test_skip_prologue_writes_fire_bolt_to_spellbook() -> void:
	Tutorial.skip_prologue(false)
	assert_true(GameState.spellbook.has("Ohnivá střela"), "Ohnivá střela je ve spellbooku")
	assert_eq(GameState.grimoire[0].name, "Ohnivá střela")
	assert_true(GameState.grimoire[0].ok)


func test_region_progress_available_beyond_region_9() -> void:
	var found := false
	for r in range(10, 18):
		if Quests.region_progress(r).y > 0:
			found = true
	assert_true(found, "regiony 10–17 mají pokrok úkolů (a HUD ho už neskrývá)")


func test_combat_quest_done_emitted_once() -> void:
	var target := ""
	for id in Quests.order:
		var q: Dictionary = Quests.defs[id]
		if q.type == "combat" and not q.goal.get("one_cast", false):
			target = id
			break
	if target == "":
		pending("žádný prostý bojový quest")
		return
	Quests.states[target] = "active"
	Quests.progress[target] = int(Quests.defs[target].goal.kills) - 1
	var kind: String = Quests.defs[target].goal.kind
	var done := [0]
	var counter := func(id: String, state: String): if id == target and state == "done": done[0] += 1
	Quests.quest_changed.connect(counter)
	Quests.on_enemy_killed(kind, 0)
	Quests.quest_changed.disconnect(counter)
	assert_eq(done[0], 1, "quest_changed(id, done) právě jednou")


func test_english_game_has_english_starter_texts() -> void:
	# D-241: v anglické hře nezůstávají české názvy kouzel a nápisy
	var original := Loc.language
	Loc.language = "en"
	GameState.new_game()
	assert_eq(GameState.grimoire[0].name, "Fire Bolt")
	assert_eq(GameState.grimoire[1].name, "Empty slot 2")
	Tutorial.skip_prologue(false)
	assert_eq(GameState.grimoire[0].name, "Fire Bolt", "přeskočený prolog zapíše anglický název")
	assert_eq(load("res://scripts/main/game.gd")._stun_banner("odraz"), "Reflected!")
	Loc.language = original
	assert_eq(load("res://scripts/main/game.gd")._stun_banner("odraz"), "Odraženo!")

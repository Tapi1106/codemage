extends GutTest
## D-269: příběh každého jazyka jde dohrát. Polní úkoly se plní ve skutečných mapách tak jako hráč:
## nabídka v rozhovoru, práce na místě, poděkování a odměna.

const STEPS := 60     ## kolikrát se nejvýš něco udělá u jednoho úkolu


func after_each() -> void:
	Quests.load_defs()
	GameState.new_game()


func test_guild_story_can_be_played_to_the_end() -> void:
	for language in CodeLanguage.playable():
		if language in ["cpp", "python"]:
			continue
		GameState.new_game(language)
		GameState.flags.append("prologue_done")
		for id in Quests.defs:
			if Quests.defs[id].type != "field":
				Quests.states[id] = "done"
		var played := 0
		var maps: Array = Quests.field_by_map.keys()
		maps.sort_custom(func(a, b): return Quests.field_by_map[a][0].region < Quests.field_by_map[b][0].region)
		for map in maps:
			var left: Array = Quests.field_by_map[map].duplicate()
			GameState.region = int(left[0].region)
			GameState.language_phase = 3
			var game: Node = load("res://scenes/main/%s.tscn" % map).instantiate()
			add_child(game)
			await wait_process_frames(2)
			game.player.set_physics_process(false)
			var stuck := false
			while not left.is_empty() and not stuck:
				stuck = true
				for quest in left.duplicate():
					if Quests.available(quest.id):
						stuck = false
						left.erase(quest)
						await _play(game, quest)
						played += 1
			assert_eq(left.map(func(q): return q.id), [], "%s %s: úkoly, ke kterým se hráč nedostane" % [language, map])
			game.free()
			await wait_process_frames(1)
		assert_eq(played, Quests.defs.values().filter(func(q): return q.type == "field").size(), language)
		assert_true(GameState.inventory.any(func(item): return item.relic == ItemData.GUILD_RELIC), language + ": památka cechu")


func _play(game: Node, quest: Dictionary) -> void:
	var id: String = quest.id
	var offer := _node_for(quest.giver, "offer_" + id)
	assert_false(offer.is_empty(), id + ": zadavatel úkol nabídne")
	Quests.run_actions(offer.choices[0].action)
	assert_ne(Quests.state(id), "inactive", id)
	var site: Node = null
	for node in get_tree().get_nodes_in_group("field_sites"):
		if node.quest.id == id:
			site = node
	assert_not_null(site, id + ": místo v mapě")
	if site == null:
		return
	for i in STEPS:
		if Quests.state(id) != "active":
			break
		match quest.action:
			"gather":
				site._pieces[0].interact(game)
			"riddle":
				for choice in Quests.pick_node(Quests.RIDDLE + id).choices:
					Quests.run_actions(choice.action)
			"hunt", "defend":
				if quest.action == "defend":
					site.interact(game)
				_slay(game)
			"repair", "cache", "trial":
				_slay(game)
				site.interact(game)
				assert_true(game.quest_editor.visible, id + ": otevře se úloha")
				game.quest_editor.close()
				site._solved()
			_:
				site.interact(game)
		await wait_process_frames(1)
	if game.dialog.visible:
		game.dialog.close()
	if Quests.state(id) == "ready":
		var thanks := _node_for(quest.giver, "ready_" + id)
		assert_false(thanks.is_empty(), id + ": zadavatel odmění")
		Quests.run_actions(thanks.choices[0].action)
	assert_eq(Quests.state(id), "done", "%s (%s)" % [id, quest.action])


func _slay(game: Node) -> void:
	for foe in game.enemies.duplicate():
		if is_instance_valid(foe) and foe.is_alive():
			foe.take_hit(999999, 0, null)


func _node_for(npc: String, node: String) -> Dictionary:
	return Quests.node_by_id(npc, node)

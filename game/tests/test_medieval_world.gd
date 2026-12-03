extends GutTest
## Středověká tematika (D-022): vesnice, les, NPC, povrchy kroků, hudba.


func _load(path: String) -> Node:
	var s = load(path).instantiate()
	add_child_autofree(s)
	await wait_physics_frames(2)
	return s


func _load_open_village() -> Node:
	var saved := Quests.states.duplicate()
	Quests.states["r1_boss"] = "done"
	var village := await _load("res://scenes/main/village.tscn")
	Quests.states = saved
	return village


func test_village_has_market_buildings_and_npcs() -> void:
	var v = await _load("res://scenes/main/village.tscn")
	assert_gt(get_tree().get_nodes_in_group("npcs").size(), 4, "NPC na tržišti")
	var names := []
	for c in v.world.get_children():
		names.append(str(c.name))
	assert_true(v.world.cell_char(20, 16) == "O", "studna uprostřed tržiště")
	assert_true(names.size() > 100, "spousta objektů: domy, stánky, stromy")
	assert_eq(Audio.current_music, "village")


func test_footstep_surfaces() -> void:
	var v := await _load_open_village()
	var p: Player = v.player
	p.global_position = Vector3(18.5, 0, 15.5)   # dlažba tržiště
	assert_eq(p.surface_under(), "stone")
	p.global_position = Vector3(3.5, 0, 3.5)
	assert_eq(p.surface_under(), "grass")
	var bridge := Vector2i(-1, -1)
	for z in v.world.map_size.y:
		for x in v.world.map_size.x:
			if v.world.cell_char(x, z) == "B":
				bridge = Vector2i(x, z)
	assert_ne(bridge, Vector2i(-1, -1), "přes potok vede most")
	p.global_position = Vector3(bridge.x + 0.5, 0, bridge.y + 0.5)
	assert_eq(p.surface_under(), "wood")


func test_bridge_is_walkable_water_is_not() -> void:
	var v := await _load_open_village()
	var w: GridWorld = v.world
	for z in w.map_size.y:
		for x in w.map_size.x:
			if w.cell_char(x, z) == "B":
				assert_true(w.is_walkable(Vector2i(x, z)))
			elif w.cell_char(x, z) == "~":
				assert_false(w.is_walkable(Vector2i(x, z)))


func test_forest_has_wolves_conifers_and_music() -> void:
	var f = await _load("res://scenes/main/forest.tscn")
	var wolves: Array = f.enemies.filter(func(e): return e.kind == "wolf")
	assert_gt(wolves.size(), 2)
	assert_gt(f.world.tree_count, 50, "hustý les")
	assert_false(f.world.find_children("Batch_conifer_*", "MultiMeshInstance3D", false, false).is_empty(), "stromy se kreslí dávkově")
	assert_eq(Audio.current_music, "forest")


func test_humanoid_enemies_use_directional_sprites() -> void:
	var f = await _load("res://scenes/main/forest.tscn")
	var goblins: Array = f.enemies.filter(func(e): return e.kind == "goblin")
	assert_false(goblins.is_empty())
	assert_true(goblins[0].sprite.sprite_frames.has_animation("walk_side"))


func test_all_audio_assets_exist() -> void:
	for n in ["music_village", "music_forest", "music_boss", "music_mountains", "music_workshop", "music_council", "sfx_cast", "sfx_hit", "step_grass_0", "step_stone_1", "step_wood_2", "step_dirt_0"]:
		assert_true(ResourceLoader.exists("res://assets/audio/%s.wav" % n), n)


func test_bosses_have_distinct_animated_sprites() -> void:
	var names: Dictionary = {}
	for region in range(1, 10):
		var scene := load("res://scenes/main/boss_r%d.tscn" % region) as PackedScene
		var arena = scene.instantiate()
		var sprite_name: String = arena.boss_config.get("sprite_name", "type_guardian")
		arena.free()
		assert_false(names.has(sprite_name), sprite_name)
		names[sprite_name] = true
		var frames := Enemy._load_frames(sprite_name)
		for animation in ["idle_down", "attack_down", "hit_down", "death_down"]:
			assert_true(frames.has_animation(animation), sprite_name + ": " + animation)


func _camp_enemy(parent: Node3D, family: String, world_position: Vector3) -> Enemy:
	var enemy := Enemy.new()
	enemy.kind = family
	for i in 96:
		var marker := String.chr(0xE100 + i)
		if Enemy.Bestiary.entry(marker).family == family:
			enemy.variant = marker
			break
	parent.add_child(enemy)
	enemy.global_position = world_position
	enemy.set_physics_process(false)
	return enemy


func test_camp_golem_core_drops_one_runic_wand() -> void:
	GameState.reset()
	var game := await _load("res://scenes/main/game.tscn")
	var golem := _camp_enemy(game.root3d, "golem", game.player.global_position + Vector3.RIGHT)
	golem.hp = 5
	golem.target = game.player
	golem._begin_attack(Vector3.LEFT)
	golem.take_hit(30, 0, game.player)
	var trophies := get_tree().get_nodes_in_group("loot_pickups").filter(func(p): return not p.claim.is_empty())
	assert_eq(trophies.size(), 1)
	assert_eq(trophies[0].item.style_index, ItemData.WandStyle.RUNIC)
	trophies[0]._collect()
	assert_true(GameState.flags.has(trophies[0].claim))
	var again := _camp_enemy(game.root3d, "golem", golem.global_position)
	again.hp = 5
	again.target = game.player
	again._begin_attack(Vector3.LEFT)
	again.take_hit(30, 0, game.player)
	assert_eq(get_tree().get_nodes_in_group("loot_pickups").filter(func(p): return not p.claim.is_empty()).size(), 1)


func test_camp_wolf_commits_to_aim_and_skeleton_wards_injured_ally() -> void:
	GameState.reset()
	var game := await _load("res://scenes/main/game.tscn")
	var pos: Vector3 = game.player.global_position
	var wolf := _camp_enemy(game.root3d, "wolf", pos - Vector3.RIGHT)
	wolf.target = game.player
	game.player.start_dash(Vector3.FORWARD)
	wolf._begin_attack(Vector3.RIGHT)
	assert_lt(wolf._locked_attack.z, -0.3)
	wolf.hp -= 4
	var skeleton := _camp_enemy(game.root3d, "skeleton", pos - Vector3.RIGHT * 2.0)
	skeleton._ward_ally()
	assert_eq(wolf._ward_left, 2.0)


func test_village_wall_has_one_walkable_east_gate_with_monster_barrier() -> void:
	var game := await _load_open_village()
	for z in range(1, 32):
		assert_eq(game.world.is_walkable(Vector2i(31, z)), z == 16)
	var gate := Vector3(31.5, 1.0, 16.5)
	var walls: PhysicsDirectSpaceState3D = game.world.get_world_3d().direct_space_state
	var from := gate + Vector3.RIGHT
	var to := gate - Vector3.RIGHT
	assert_false(walls.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, game.enemies[0].collision_mask)).is_empty())
	assert_true(walls.intersect_ray(PhysicsRayQueryParameters3D.create(from, to, game.player.collision_mask)).is_empty())

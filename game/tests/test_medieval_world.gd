extends GutTest
## Středověká tematika (D-022): vesnice, les, NPC, povrchy kroků, hudba.


func _load(path: String) -> Node:
	var s = load(path).instantiate()
	add_child_autofree(s)
	await wait_physics_frames(2)
	return s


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
	var v = await _load("res://scenes/main/village.tscn")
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
	var v = await _load("res://scenes/main/village.tscn")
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

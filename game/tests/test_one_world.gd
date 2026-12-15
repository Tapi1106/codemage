extends GutTest
## D-223: celá hra v jedné mapě (data/maps/world.txt). Regiony jsou vložené beze změny, mezi nimi vede silnice
## s hlídkou; region, ve kterém hráč stojí, dodává hře postavy a úkoly, terén se kreslí po blocích.

const RoadGuard = preload("res://scripts/world/road_guard.gd")
const RegionTravel = preload("res://scripts/world/region_travel.gd")


func after_each() -> void:
	GameState.pending_world_sector = ""
	GameState.pending_spawn = null
	if is_instance_valid(WorldTerrain.kept):
		WorldTerrain.kept.free()
	WorldTerrain.kept = null


func test_world_holds_every_region_in_order_without_overlap() -> void:
	assert_true(WorldTerrain.load_data())
	var list := WorldTerrain.sectors()
	assert_eq(list.size(), RegionTravel.MAPS.size())
	var last_right := -1
	for i in list.size():
		var s: Dictionary = list[i]
		assert_eq(s.name, RegionTravel.MAPS[i], "pořadí regionů od západu k východu")
		var rows := FileAccess.get_file_as_string("res://data/maps/%s.txt" % s.name).strip_edges(false, true).split("\n")
		assert_eq(int(s.size[1]), rows.size(), s.name)
		assert_gt(int(s.origin[0]), last_right + 30, "mezi regiony je krajina")
		last_right = int(s.origin[0]) + int(s.size[0])
		assert_lt(last_right, WorldTerrain.size.x)
		assert_lt(int(s.origin[1]) + int(s.size[1]), WorldTerrain.size.y)


func test_regions_are_pasted_unchanged_inside() -> void:
	WorldTerrain.load_data()
	for name in ["village", "city", "court"]:
		var s := WorldTerrain.sector_named(name)
		var rows := FileAccess.get_file_as_string("res://data/maps/%s.txt" % name).strip_edges(false, true).split("\n")
		var same := 0
		var total := 0
		for z in range(3, rows.size() - 3):
			for x in range(3, rows[z].length() - 3):
				total += 1
				same += int(WorldTerrain.tile_at(int(s.origin[0]) + x, int(s.origin[1]) + z) == rows[z][x])
		assert_gt(float(same) / total, 0.985, "%s: uvnitř regionu se mění jen cestovní značky" % name)


func test_guards_sit_between_neighbours_with_the_old_gate_conditions() -> void:
	WorldTerrain.load_data()
	var guards: Array = WorldTerrain.meta.guards
	assert_eq(guards.size(), RegionTravel.MAPS.size() - 1)
	for i in guards.size():
		var g: Dictionary = guards[i]
		assert_eq(g.from, RegionTravel.MAPS[i])
		assert_eq(g.to, RegionTravel.MAPS[i + 1])
		assert_eq(WorldTerrain.tile_at(int(g.pos[0]), int(g.pos[1])), "=", "stráž stojí na silnici")
		assert_lt(float(g.pos[0]), WorldTerrain.boundary_after(i), "stráž je před hranicí regionu")
	assert_eq(guards[0].requires, "quest_done:r1_boss")


func test_sector_lookup_has_hysteresis_at_the_border() -> void:
	WorldTerrain.load_data()
	var edge := WorldTerrain.boundary_after(0)
	assert_eq(WorldTerrain.sector_index_at(edge - 0.5), 0)
	assert_eq(WorldTerrain.sector_index_at(edge + 0.5), 1)
	assert_eq(WorldTerrain.sector_index_at(edge + 1.0, 0), 0, "kousek za hranicí ještě platí starý region")
	assert_eq(WorldTerrain.sector_index_at(edge - 1.0, 1), 1)


func test_region_scenes_open_as_places_in_the_world() -> void:
	assert_eq(GameState.resolve_scene("res://scenes/main/forest.tscn"), WorldTerrain.SCENE)
	assert_eq(GameState.pending_world_sector, "forest")
	assert_eq(GameState.resolve_scene("res://scenes/main/boss_r2.tscn"), "res://scenes/main/boss_r2.tscn", "arény zůstávají zvlášť")


func test_world_scene_runs_a_region_with_streamed_terrain_and_guards() -> void:
	GameState.pending_world_sector = "forest"
	var game: Node = load(WorldTerrain.SCENE).instantiate()
	add_child_autofree(game)
	await wait_process_frames(3)
	assert_true(game.world_mode)
	assert_eq(game.scene_path, "res://scenes/main/forest.tscn")
	assert_eq(game.region, 2)
	assert_eq(GameState.region_scene, "res://scenes/main/forest.tscn", "uložené truhly a pečeti mají dál klíč regionu")
	assert_true(game.world.data_only)
	assert_gt(game.terrain.chunks.size(), 9, "bloky terénu kolem hráče")
	var guards: Array = game.root3d.get_children().filter(func(n): return n.get_script() == RoadGuard)
	assert_eq(guards.size(), 2, "stráž na cestě zpět i dál")
	for p in game.root3d.get_children().filter(func(n): return n is Portal):
		assert_true((p as Portal).trial_portal, "do sousedního regionu se nejde portálem, ale po silnici")
	# hráč stojí na zemi světa (ne v prázdnu)
	var pos: Vector3 = game.player.global_position
	assert_almost_eq(pos.y, game.world.height_at(pos.x, pos.z) + 0.05, 0.6)


func test_locked_guard_blocks_and_opens_after_the_guardian() -> void:
	Quests.states.erase("r1_boss")
	var guard := RoadGuard.new()
	guard.requires = "quest_done:r1_boss"
	add_child_autofree(guard)
	assert_false(guard.is_open())
	assert_not_null(guard._body, "zavřená stráž má zábranu")
	Quests.states["r1_boss"] = "done"
	await wait_seconds(0.6)
	assert_true(guard.is_open())
	assert_false(is_instance_valid(guard._body) and guard._body.is_inside_tree(), "zábrana zmizí")
	Quests.states.erase("r1_boss")

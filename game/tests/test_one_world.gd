extends GutTest
## D-223: celá hra v jedné mapě (data/maps/world.txt). Regiony jsou vložené beze změny, mezi nimi vede silnice
## s hlídkou; region, ve kterém hráč stojí, dodává hře postavy a úkoly, terén se kreslí po blocích.

const RoadGuard = preload("res://scripts/world/road_guard.gd")
const RegionTravel = preload("res://scripts/world/region_travel.gd")


func after_each() -> void:
	Quests.use_world_sites(false)
	GameState.pending_world_sector = ""
	GameState.pending_spawn = null
	if is_instance_valid(WorldTerrain.kept):
		WorldTerrain.kept.free()
	WorldTerrain.kept = null


func test_world_holds_every_region_apart_inside_open_land() -> void:
	assert_true(WorldTerrain.load_data())
	var list := WorldTerrain.sectors()
	assert_eq(list.size(), RegionTravel.MAPS.size())
	for i in list.size():
		var s: Dictionary = list[i]
		assert_eq(s.name, RegionTravel.MAPS[i], "pořadí regionů podle příběhu")
		var rows := FileAccess.get_file_as_string("res://data/maps/%s.txt" % s.name).strip_edges(false, true).split("\n")
		assert_eq(int(s.size[1]), rows.size(), s.name)
		assert_lt(int(s.origin[0]) + int(s.size[0]), WorldTerrain.size.x)
		assert_lt(int(s.origin[1]) + int(s.size[1]), WorldTerrain.size.y)
		for j in range(i + 1, list.size()):
			var t: Dictionary = list[j]
			var a_rect := Rect2(Vector2(s.origin[0], s.origin[1]), Vector2(s.size[0], s.size[1])).grow(40)
			assert_false(a_rect.intersects(Rect2(Vector2(t.origin[0], t.origin[1]), Vector2(t.size[0], t.size[1]))),
				"%s a %s mají mezi sebou krajinu" % [s.name, t.name])
	# Síň Rady uprostřed, ostatní v kruhu kolem
	var center: Dictionary = WorldTerrain.sector_named("council_hall")
	var mid := Vector2(WorldTerrain.size) * 0.5
	assert_lt(Vector2(center.origin[0], center.origin[1]).distance_to(mid), 200.0)
	assert_gt(WorldTerrain.meta.wild.size(), 100, "tábory, poklady, osady a úkoly v přírodě")


func test_regions_keep_all_their_content_in_an_irregular_outline() -> void:
	# D-228: okraje regionů ustoupily přírodě (nepravidelný obrys); postavy, nepřátelé, truhly, stavby a cesty
	# k východům zůstaly na stejných místech
	WorldTerrain.load_data()
	const NATURE := ".,*dTYAkrR_m=~|cspXLt \uE199\uE19A\uE1AA\uE1AB\uE1AC\uE1AD\uE1AE\uE1AF\uE190\uE191\uE192"
	for name in ["village", "city", "court", "swamp"]:
		var s := WorldTerrain.sector_named(name)
		assert_lt(float(s.coverage), 0.97, name + ": region není obdélník")
		var rows := FileAccess.get_file_as_string("res://data/maps/%s.txt" % name).strip_edges(false, true).split("\n")
		var moved := []
		for z in rows.size():
			for x in rows[z].length():
				var ch := rows[z][x]
				if not NATURE.contains(ch) and WorldTerrain.tile_at(int(s.origin[0]) + x, int(s.origin[1]) + z) != ch:
					moved.append([ch, x, z])
		assert_eq(moved, [], name + ": obsah regionu zůstal")


func test_guards_hold_every_entrance_with_the_old_gate_conditions() -> void:
	WorldTerrain.load_data()
	var guards: Array = WorldTerrain.meta.guards
	var list := WorldTerrain.sectors()
	for i in list.size():
		var here := guards.filter(func(g): return int(g.sector) == i)
		var exits := 0
		for row in FileAccess.get_file_as_string("res://data/maps/%s.txt" % list[i].name).split("\n"):
			for ch in ["\uE190", "\uE191", "\uE192"]:
				exits += row.count(ch)
		assert_eq(here.size(), exits, "%s: stráž u každého vstupu" % list[i].name)
		for g: Dictionary in here:
			assert_eq(WorldTerrain.tile_at(int(g.pos[0]), int(g.pos[1])), "=", "stráž stojí v průchodu")
	var forest := guards.filter(func(g): return int(g.sector) == 1)
	assert_eq(forest[0].requires, "quest_done:r1_boss", "do Lesa po první zkoušce")
	var village := guards.filter(func(g): return int(g.sector) == 0)
	assert_eq(village[0].mode, "leave", "z vesnice ven po první zkoušce")


func test_sector_lookup_has_hysteresis_at_the_border() -> void:
	WorldTerrain.load_data()
	var a: Dictionary = WorldTerrain.sectors()[0]
	var inside := Vector2(float(a.origin[0]) + 10.0, float(a.origin[1]) + 10.0)
	assert_eq(WorldTerrain.sector_index_at(inside.x, inside.y), 0)
	# bod v přírodě: patří nejbližšímu regionu, starý region platí o kousek déle
	var b: Dictionary = WorldTerrain.sectors()[1]
	var mid := (Vector2(a.origin[0], a.origin[1]) + Vector2(a.size[0], a.size[1]) * 0.5).lerp(
		Vector2(b.origin[0], b.origin[1]) + Vector2(b.size[0], b.size[1]) * 0.5, 0.5)
	var owner := WorldTerrain.sector_index_at(mid.x, mid.y)
	var d_a := WorldTerrain.distance_to_sector(a, mid.x, mid.y)
	var d_b := WorldTerrain.distance_to_sector(b, mid.x, mid.y)
	if absf(d_a - d_b) < 6.0:
		assert_eq(WorldTerrain.sector_index_at(mid.x, mid.y, 0), 0)
		assert_eq(WorldTerrain.sector_index_at(mid.x, mid.y, 1), 1)
	assert_true(owner in [0, 1])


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
	assert_eq(guards.size(), 2, "stráž u obou vstupů do Lesa")
	assert_eq(game.world.view().position, Vector2i(-110, -110), "mapa a navigace i v okolní přírodě")
	assert_gt(game.enemies.size(), 0)
	for p in game.root3d.get_children().filter(func(n): return n is Portal):
		assert_true((p as Portal).trial_portal, "do sousedního regionu se nejde portálem, ale po silnici")
	# hráč stojí na zemi světa (ne v prázdnu)
	var pos: Vector3 = game.player.global_position
	assert_almost_eq(pos.y, game.world.height_at(pos.x, pos.z) + 0.05, 0.6)


func test_some_field_quests_move_into_the_wild_only_in_the_world() -> void:
	var sites: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/world_field_sites.json"))
	assert_gt(sites.size(), 60)
	var id: String = sites.keys()[0]
	Quests.use_world_sites(false)
	var region_site: Array = Quests.defs[id].site.duplicate()
	Quests.use_world_sites(true)
	assert_eq(Quests.defs[id].site, sites[id])
	Quests.use_world_sites(false)
	assert_eq(Quests.defs[id].site, region_site, "scény regionů mají původní místa")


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

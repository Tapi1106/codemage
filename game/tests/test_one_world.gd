extends GutTest
## D-223: celá hra v jedné mapě (data/maps/world.txt). Regiony jsou vložené beze změny, mezi nimi vede silnice
## s hlídkou; region, ve kterém hráč stojí, dodává hře postavy a úkoly, terén se kreslí po blocích.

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
	const NATURE := ".,*dTYAkrR_m=~|cspXLt \uE199\uE19A\uE1AA\uE1AB\uE1AC\uE1AD\uE1AE\uE1AF\uE190\uE191\uE192\uE1B0\uE1B1"  # kotviště → voda, lodě a mola určí harbours.py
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


func test_world_is_open_without_guards() -> void:
	# D-229: hráč chodí, kam chce; do regionu vede silnice, ale dá se vejít i lesem a loukou (obrys hlídá
	# tools/maps/world.py – aspoň čtvrtina hranice regionu je průchozí)
	WorldTerrain.load_data()
	assert_eq(WorldTerrain.meta.guards.size(), 0)
	var village := WorldTerrain.sector_named("village")
	var cx := int(village.origin[0]) + int(village.size[0]) / 2
	var cz := int(village.origin[1]) + int(village.size[1]) / 2
	var open_rays := 0
	for i in 24:
		var dir := Vector2.from_angle(TAU * i / 24.0)
		var blocked_run := 0
		var longest := 0
		for step in range(0, 140):
			var p := Vector2(cx, cz) + dir * step
			var ch := WorldTerrain.tile_at(int(p.x), int(p.y))
			blocked_run = blocked_run + 1 if GridWorld.BLOCKING.has(ch) else 0
			longest = maxi(longest, blocked_run)
		if longest < 4:
			open_rays += 1
	assert_gt(open_rays, 3, "z vesnice se dá vyjít více směry")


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
	# D-240: podrobné stromy bloků mizí s prolnutím, kužely se objeví v dálce (žádné skokové přepnutí)
	var faded := 0
	for chunk in game.terrain.chunks.values():
		for child in chunk.get_children():
			if child is MultiMeshInstance3D and child.name.begins_with("Batch_tree_"):
				assert_eq(child.visibility_range_end, WorldTerrain.TREE_FADE_END)
				assert_eq(child.visibility_range_fade_mode, GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF)
				faded += 1
	assert_gt(faded, 0, "v lese jsou podrobné stromy s prolnutím")
	for key in game.terrain._tree_lods:
		var lod: GeometryInstance3D = game.terrain._tree_lods[key]
		if lod:
			assert_true(lod.visible, "kužely se neschovávají skokem, jen vzdáleností")
			assert_eq(lod.visibility_range_begin > 0.0, game.terrain.chunks.has(key))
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


func test_world_map_releases_all_nodes_on_close() -> void:
	var grid := GridWorld.new()
	grid.view_rect = Rect2i(0, 0, 220, 220)
	var before := Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT)
	for i in 3:
		var window := preload("res://scripts/ui/region_map.gd").new(grid, null, 1, null)
		window.free()
	assert_eq(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT), before)
	grid.free()

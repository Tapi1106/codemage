extends GutTest
## Síně soudu a Paměťové výhně leží pod krajinou jednoho světa. Pojistka proti propadnutí terénem z nich dřív hráče
## hned vrátila na začátek kraje a nepřítel se postavil na povrch, takže se souboje nedaly dohrát (D-264).


func after_each() -> void:
	GameState.pending_world_sector = ""
	GameState.pending_spawn = null
	Quests.use_world_sites(false)
	if is_instance_valid(WorldTerrain.kept):
		WorldTerrain.kept.free()
	WorldTerrain.kept = null


func _enter(sector: String) -> Node:
	GameState.new_game()
	WorldTerrain.load_data()
	GameState.pending_world_sector = sector
	var game: Node = load("res://scenes/main/world.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(3)
	return game


func _assert_in_hall(game: Node, fight: Node3D) -> void:
	var player: Vector3 = game.player.global_position
	assert_almost_eq(player.y, 0.0, 0.3, "hráč stojí na podlaze síně")
	assert_lt(Vector2(player.x - fight.global_position.x, player.z - fight.global_position.z).length(), 8.0)
	assert_almost_eq(fight.enemy.global_position.y, 0.0, 0.3, "nepřítel stojí v síni, ne na povrchu nad ní")
	assert_false(game.world.is_walkable(Vector2i(floori(player.x), floori(player.z))), "síň není bezpečné místo k oživení")


func test_court_hall_keeps_the_player_until_the_fight_ends() -> void:
	var game: Node = await _enter("court")
	var from: Vector3 = game.player.global_position
	game.region_adventure._start_fight()
	await wait_physics_frames(20)
	_assert_in_hall(game, game.region_adventure._fight)
	assert_eq(game.sector.name, "court")
	game.region_adventure._abandon_fight()
	await wait_physics_frames(20)
	assert_lt(game.player.global_position.distance_to(from), 1.0, "po souboji stojí tam, odkud přišel")
	assert_false(game.world.hall.has_area())


func test_forge_hall_keeps_the_player() -> void:
	var game: Node = await _enter("memory_forge")
	var from: Vector3 = game.player.global_position
	game.expedition._start_forge(from)
	await wait_physics_frames(20)
	_assert_in_hall(game, game.expedition._fight)
	game.expedition._leave_forge(false)
	await wait_physics_frames(20)
	assert_lt(game.player.global_position.distance_to(from), 1.0)


## Pojistka vrací hráče na začátek kraje. Když odešel daleko, jeho bloky už nestojí a propadával by se pořád dokola.
func test_fall_returns_the_player_to_built_ground() -> void:
	var game: Node = await _enter("city")
	var start: Vector3 = game.world.player_start
	game.terrain.set_process(false)      # okolí začátku se smí postavit jen při návratu
	game.terrain.ensure_around(start + game.sector_origin + Vector3(400.0, 0.0, 0.0), 1)
	assert_false(game.terrain.chunks.has(game.terrain.chunk_of(start + game.sector_origin)), "začátek kraje mezitím zmizel")
	game.player.global_position = start + Vector3.DOWN * 20.0
	await wait_physics_frames(60)
	assert_almost_eq(game.player.global_position.y, start.y, 0.5, "stojí na zemi u začátku kraje")
	assert_lt(game.player.global_position.distance_to(start), 3.0)

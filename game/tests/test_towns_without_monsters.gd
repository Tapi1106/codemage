extends GutTest
## D-272: ve městech a vesnicích monstra nejsou a nedostanou se tam.

const World := preload("res://scenes/main/world.tscn")


func _open(sector: String) -> Node:
	GameState.pending_world_sector = sector
	var game: Node = World.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(3)
	return game


func test_no_monster_stands_in_any_town() -> void:
	GameState.reset()
	WorldTerrain.load_data()
	for sector: Dictionary in WorldTerrain.sectors():
		var game := await _open(str(sector.name))
		var settled := 0
		for e: Node in game.enemies:
			if is_instance_valid(e) and e is Enemy and e.kind != "dummy" and game.world.is_settled(e.global_position.x, e.global_position.z):
				settled += 1
				gut.p("%s: %s %s" % [sector.name, e.kind, e.global_position])
		assert_eq(settled, 0, str(sector.name))
		for pack: Array in game.wild_spawner.packs.values():
			for e: Enemy in pack:
				assert_false(game.world.is_settled(e.global_position.x, e.global_position.z), "divočina: " + e.kind)
		gut.p("%s: monster %d" % [sector.name, game.enemies.size()])
		game.free()


func test_chasing_monster_stops_at_the_edge_and_gives_up() -> void:
	GameState.reset()
	var game := await _open("village")
	game.set_process(false)
	game.wild_spawner.set_process(false)
	game.player.set_physics_process(false)
	var world: GridWorld = game.world
	# okraj zástavby: volné místo venku a pět metrů odtud volné místo uvnitř
	var outside := Vector3.INF
	var inside := Vector3.INF
	for z in range(4, world.map_size.y - 4):
		for x in range(4, world.map_size.x - 12):
			if outside == Vector3.INF and not world.is_settled(x + 0.5, z + 0.5) and world.is_settled(x - 5.5, z + 0.5) \
					and range(-8, 3).all(func(d: int) -> bool: return world.is_walkable(Vector2i(x + d, z))):
				outside = world.grounded(Vector3(x + 0.5, 0, z + 0.5), 0.1)
				inside = world.grounded(Vector3(x - 5.5, 0, z + 0.5), 0.1)
	assert_ne(outside, Vector3.INF)
	for other: Node in game.enemies:
		other.queue_free()
	var wolf := Enemy.new()
	wolf.kind = "wolf"
	game.root3d.add_child(wolf)
	wolf.global_position = outside
	wolf._home = outside
	game.player.global_position = inside
	wolf.state = Enemy.State.CHASE
	var hp: int = game.player.hp
	for i in 180:
		await wait_physics_frames(1)
		assert_false(world.is_settled(wolf.global_position.x, wolf.global_position.z), "vlk nesmí do vesnice")
	assert_eq(wolf.state, Enemy.State.IDLE, "hráče ve vesnici nechá být")
	assert_eq(game.player.hp, hp)
	# ani útok nebo střela vypuštěná ještě venku hráče ve vesnici nezraní
	assert_true(wolf.spares(game.player))
	var shot := Projectile.spawn(game.root3d, wolf, inside + Vector3.UP, Vector3.LEFT, 5, 1, "enemy")
	shot._on_body_entered(game.player)
	assert_eq(game.player.hp, hp)
	game.player.global_position = outside
	assert_false(wolf.spares(game.player))
	shot = Projectile.spawn(game.root3d, wolf, outside + Vector3.UP, Vector3.LEFT, 5, 1, "enemy")
	shot._on_body_entered(game.player)
	assert_lt(game.player.hp, hp, "venku střela zraňuje dál")
	game.player.global_position = inside
	# odhozený dovnitř odejde ven
	wolf.global_position = outside.lerp(inside, 0.8)
	for i in 240:
		wolf.velocity = Vector3.LEFT
		await wait_physics_frames(1)
	assert_false(world.is_settled(wolf.global_position.x, wolf.global_position.z), "odhozený vlk se vrátí ven")

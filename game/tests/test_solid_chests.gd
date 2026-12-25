extends GutTest
## D-271: truhla je pevný předmět, ale nikdy hráče neuvězní.


func _walk(player: Player, direction: Vector3, frames: int) -> void:
	for i in frames:
		player.velocity = direction * 4.0
		player.move_and_slide()
		await wait_physics_frames(1)


func _player(at: Vector3) -> Player:
	var player := Player.new()
	add_child_autofree(player)
	player.set_physics_process(false)
	player.global_position = at
	return player


func test_player_cannot_walk_through_any_chest() -> void:
	GameState.reset()
	var player := _player(Vector3(0, 0, 3))
	for kind in ["wood", "iron", "gold", "cursed", "boss", "guarded"]:
		var chest := Chest.new()
		chest.kind = kind
		add_child(chest)
		player.global_position = Vector3(0, 0.05, 2.5)
		await wait_physics_frames(3)
		await _walk(player, Vector3.FORWARD, 60)
		assert_gt(player.global_position.z, 0.4, kind + ": truhla hráče zastaví")
		assert_lt(player.global_position.distance_to(chest.global_position), 2.2, kind + ": a dá se u ní otevřít")
		chest.free()


func test_chest_under_the_player_becomes_solid_after_leaving() -> void:
	GameState.reset()
	var player := _player(Vector3(0.4, 0.05, 0))
	var chest := Chest.new()
	add_child_autofree(chest)
	await wait_physics_frames(3)
	assert_true(chest._solid.disabled, "hráč uvnitř truhly se nesmí zaseknout")
	await _walk(player, Vector3.RIGHT, 40)
	assert_gt(player.global_position.x, 1.5)
	assert_false(chest._solid.disabled)

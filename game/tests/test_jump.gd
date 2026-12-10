extends GutTest
## D-164: skok na mezerník – hráč vyskočí, přistane a ve vzduchu přeskočí kouzlo bosse i výpad nestvůry.

const Arena := preload("res://scenes/main/boss_r1.tscn")
const GameScene := preload("res://scenes/main/game.tscn")


func before_each() -> void:
	GameState.reset()
	GameState.flags.append("guardian_guide_seen")


func test_jump_goes_up_and_lands() -> void:
	var game: Node = GameScene.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(3)
	var p: Player = game.player
	assert_true(KEY_SPACE in Controls.keyboard_keys("jump"), "skok je na mezerníku")
	assert_true(p.jump())
	assert_false(p.jump(), "ve vzduchu se znovu skočit nedá")
	var top := 0.0
	for i in 60:
		await wait_physics_frames(1)
		top = maxf(top, p.global_position.y)
	assert_gt(top, 1.0, "vyskočí přes metr")
	assert_false(p.is_jumping(), "přistál")
	assert_lt(p.global_position.y, 0.1)


func test_player_lands_on_crate_and_can_jump_again() -> void:
	var world := GridWorld.new()
	world.load_text(".....\n..x..\n..@..\n.....")
	add_child_autofree(world)
	var p := Player.new()
	p.world = world
	p.position = world.player_start + Vector3.UP * 0.05
	add_child_autofree(p)
	await wait_physics_frames(3)
	assert_true(p.jump())
	Input.action_press("move_up")
	for i in 30:
		await wait_physics_frames(1)
		if p.position.z <= 1.55:
			break
	Input.action_release("move_up")
	await wait_physics_frames(50)
	assert_almost_eq(p.position.z, 1.5, 0.24)
	assert_almost_eq(p.position.y, 0.7, 0.03)
	assert_true(p.is_on_floor())
	assert_true(p.jump(), "Z horní strany bedny jde vyskočit znovu.")


func test_boss_spell_passes_under_jumping_player() -> void:
	var arena: Node = Arena.instantiate()
	add_child_autofree(arena)
	await wait_physics_frames(3)
	arena.boss.hold = true
	var p: Player = arena.player
	p.global_position = arena.boss.global_position + Vector3(0, 0, 3.0)
	await wait_physics_frames(2)
	var hp := p.hp
	arena.boss.hold = false
	arena.boss.cast_spell("r1_tlak")
	arena.boss.hold = true
	var proj: Node = null
	for i in 120:
		await wait_physics_frames(1)
		var list := get_tree().get_nodes_in_group("hackable")
		if not list.is_empty():
			proj = list[0]
		if proj and is_instance_valid(proj) and proj._charge <= 0.0 and proj.global_position.distance_to(p.global_position + Vector3(0, 0.6, 0)) < 2.2:
			break
	assert_not_null(proj)
	p.jump()
	await wait_seconds(0.8)
	assert_eq(p.hp, hp, "kouzlo proletělo pod skákajícím hráčem")
	assert_true(arena.boss.spell_log.any(func(e): return e.outcome == "jumped"), str(arena.boss.spell_log))

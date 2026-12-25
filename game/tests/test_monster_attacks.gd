extends GutTest
## D-124: noví bossové (128 px, animace nabíjení) a útok monster s nápřahem, kterému se dá uhnout.

const GameScene := preload("res://scenes/main/game.tscn")


func test_bosses_have_big_frames_and_charge_animation() -> void:
	for n in ["type_guardian", "two_headed_wolf", "avalanche_golem", "archivist", "hydra", "dangling_shadow",
			"inheritance_knight", "generic_mage", "undefined_behavior"]:
		assert_eq(Boss.frame_height(n), 128, n)
		var frames := Enemy._load_frames(n)
		assert_true(frames.has_animation("charge_down"), "%s má nabíjení" % n)
		assert_gte(frames.get_frame_count("attack_down"), 5, "%s má plynulý útok" % n)


func test_enemy_attack_has_windup_and_can_be_dodged() -> void:
	GameState.reset()
	var game: Node = GameScene.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var e: Enemy = game.enemies[0]
	for other: Enemy in game.enemies.slice(1):      # hráč nesmí uhnout do cizího monstra
		other.free()
	game.player.global_position = e.global_position + Vector3(0.5, 0, 0)
	for i in 60:
		await wait_physics_frames(1)
		if e._windup > 0.0:
			break
	assert_gt(e._windup, 0.0, "nepřítel se napřahuje")
	var hp_before: int = game.player.hp
	game.player.global_position = e.global_position + Vector3(6, 0, 0)   # uhnutí
	await wait_seconds(0.7)
	assert_eq(game.player.hp, hp_before, "uhnutý útok nezraní")

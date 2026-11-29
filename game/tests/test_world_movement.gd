extends GutTest
## M3: nízké rozlišení, kamera s pixel snappingem, pohyb hráče po mapě.

const GameScene := preload("res://scenes/main/game.tscn")

var game: Node


func before_each() -> void:
	game = GameScene.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(3)


func after_each() -> void:
	for a in ["move_left", "move_right", "move_up", "move_down", "dash"]:
		Input.action_release(a)


func test_world_renders_at_native_resolution() -> void:
	# D-021: žádný nízkorozlišovací SubViewport, 3D svět přímo v hlavním viewportu s MSAA
	assert_eq(game.root3d.get_parent(), game)
	assert_ne(get_viewport().msaa_3d, Viewport.MSAA_DISABLED)


func test_map_loaded_with_player_start() -> void:
	assert_eq(game.world.map_size, Vector2i(30, 18))
	assert_almost_eq(game.player.global_position.x, 9.5, 0.2)
	assert_almost_eq(game.player.global_position.z, 10.5, 0.2)


func test_camera_matches_reference_style() -> void:
	var cam: FollowCamera = game.camera
	assert_eq(cam.projection, Camera3D.PROJECTION_PERSPECTIVE)
	assert_between(cam.fov, 35.0, 45.0)
	assert_between(cam.pitch_degrees, 40.0, 50.0)
	assert_between(cam.distance, 10.5, 13.0, "kamera oddálená (D-023)")


func test_world_is_low_poly_3d() -> void:
	assert_true(game.world is Node3D)
	assert_gt(get_tree().get_nodes_in_group("trees").size(), 5, "low-poly stromy")
	assert_not_null(game.world.get_node_or_null("GrassTufts"), "trsy trávy")
	assert_gt(game.world.find_children("*", "OmniLight3D", true, false).size(), 0, "pochodně svítí")
	var env: Environment = game.root3d.find_children("*", "WorldEnvironment", true, false)[0].environment
	assert_true(env.fog_enabled, "mlha/opar")


func test_sprite_is_pixel_billboard() -> void:
	var s: AnimatedSprite3D = game.player.sprite
	assert_eq(s.billboard, BaseMaterial3D.BILLBOARD_FIXED_Y)
	assert_eq(s.texture_filter, BaseMaterial3D.TEXTURE_FILTER_NEAREST)
	assert_eq(s.alpha_cut, SpriteBase3D.ALPHA_CUT_DISCARD)
	assert_almost_eq(s.pixel_size, Visual.SPRITE_PIXEL, 0.0001)
	assert_almost_eq(s.scale.y, Visual.billboard_y_scale(), 0.001)
	assert_not_null(game.player.get_node("Visual/Shadow"), "blob stín")


func test_player_walks_right_and_stays_on_ground() -> void:
	var start: Vector3 = game.player.global_position
	Input.action_press("move_right")
	await wait_physics_frames(30)
	var p: Vector3 = game.player.global_position
	assert_gt(p.x, start.x + 0.5, "hráč se posunul doprava")
	assert_almost_eq(p.y, 0.0, 0.1, "hráč stojí na zemi")
	assert_eq(game.player.facing, "side")
	assert_false(game.player.facing_left)
	assert_string_starts_with(game.player.sprite.animation, "walk_side")


func test_player_faces_left_with_flip() -> void:
	Input.action_press("move_left")
	await wait_physics_frames(10)
	assert_true(game.player.facing_left)
	assert_true(game.player.sprite.flip_h)


func test_player_faces_up() -> void:
	Input.action_press("move_up")
	await wait_physics_frames(10)
	assert_eq(game.player.facing, "up")


func test_walls_block_movement() -> void:
	Input.action_press("move_up")
	await wait_physics_frames(240)
	# hráč nesmí projít zdí ani domem – zůstane na mapě
	assert_gt(game.player.global_position.z, 1.0)


func test_dash_is_faster_than_walking() -> void:
	var start: Vector3 = game.player.global_position
	Input.action_press("move_down")
	await wait_physics_frames(6)
	var walked: float = game.player.global_position.z - start.z
	game.player.global_position = start
	game.player.start_dash(Vector3(0, 0, 1))
	await wait_physics_frames(6)
	var dashed: float = game.player.global_position.z - start.z
	assert_gt(dashed, walked * 2.0)


func test_movement_is_relative_to_camera() -> void:
	game.camera.yaw_degrees = 90.0
	var dir: Vector3 = game.player.screen_to_world(Vector2(1, 0))
	assert_almost_eq(dir.x, 0.0, 0.01)
	assert_almost_eq(absf(dir.z), 1.0, 0.01)


func test_camera_follows_player() -> void:
	Input.action_press("move_right")
	await wait_physics_frames(60)
	Input.action_release("move_right")
	await wait_physics_frames(60)
	var cam_focus_x: float = game.camera.global_position.x
	assert_almost_eq(cam_focus_x, game.player.global_position.x, 0.5)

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


func test_integer_scale() -> void:
	assert_eq(PixelViewport.integer_scale(Vector2(1280, 720), Vector2i(480, 270)), 2)
	assert_eq(PixelViewport.integer_scale(Vector2(1920, 1080), Vector2i(480, 270)), 4)
	assert_eq(PixelViewport.integer_scale(Vector2(2560, 1440), Vector2i(640, 360)), 4)
	assert_eq(PixelViewport.integer_scale(Vector2(800, 600), Vector2i(480, 270)), 1)
	assert_eq(PixelViewport.integer_scale(Vector2(100, 100), Vector2i(480, 270)), 1)


func test_render_is_low_resolution() -> void:
	assert_eq(game.pixel_view.viewport.size, Vector2i(482, 272))
	assert_eq(game.pixel_view.display.texture_filter, CanvasItem.TEXTURE_FILTER_NEAREST)


func test_map_loaded_with_player_start() -> void:
	assert_eq(game.world.map_size, Vector2i(27, 16))
	assert_almost_eq(game.player.global_position.x, 13.5, 0.2)
	assert_almost_eq(game.player.global_position.z, 9.5, 0.2)


func test_camera_snaps_to_half_texel_grid() -> void:
	var cam: PixelCamera = game.camera
	var b := cam.global_transform.basis
	var p := cam.snap_to_texels(Vector3(3.3141, 7.77, -2.123), b)
	var t := cam.texel_size()
	var r := p.dot(b.x) / t - 0.5
	var u := p.dot(b.y) / t - 0.5
	assert_almost_eq(r, roundf(r), 0.001)
	assert_almost_eq(u, roundf(u), 0.001)


func test_perspective_camera_matches_plan() -> void:
	var cam: PixelCamera = game.camera
	assert_eq(cam.projection, Camera3D.PROJECTION_PERSPECTIVE)
	assert_between(cam.fov, 30.0, 40.0, "malé FOV")
	assert_between(cam.pitch_degrees, 50.0, 60.0, "úhel 50–60° od vodorovné roviny")
	# v rovině ostrosti je 1 kostka = 16 px renderu
	var visible_h := 2.0 * cam.distance * tan(deg_to_rad(cam.fov) / 2.0)
	assert_almost_eq(270.0 / visible_h, 16.0, 0.01)


func test_world_is_real_3d_with_tall_walls() -> void:
	var grid: GridWorld = game.world
	assert_true(grid is GridMap)
	# zdi jsou vysoké: horní zeď má kostky v y = 0, 1, 2
	assert_ne(grid.get_cell_item(Vector3i(5, 2, 0)), GridMap.INVALID_CELL_ITEM)
	var trees := get_tree().get_nodes_in_group("trees")
	assert_gt(trees.size(), 3, "stromy jsou 3D objekty")
	var lights := grid.find_children("*", "OmniLight3D", true, false)
	assert_gt(lights.size(), 0, "pochodně svítí")


func test_sprite_is_pixel_billboard() -> void:
	var s: AnimatedSprite3D = game.player.sprite
	assert_eq(s.billboard, BaseMaterial3D.BILLBOARD_FIXED_Y)
	assert_eq(s.texture_filter, BaseMaterial3D.TEXTURE_FILTER_NEAREST)
	assert_eq(s.alpha_cut, SpriteBase3D.ALPHA_CUT_DISCARD)
	assert_almost_eq(s.pixel_size, 1.0 / 16.0, 0.0001)
	assert_almost_eq(s.scale.y, 1.0 / cos(deg_to_rad(game.camera.pitch_degrees)), 0.001)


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
	# horní zeď je v řádku z = 0 (zabírá z ∈ [0, 1])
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

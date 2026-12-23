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


func test_world_and_ui_share_the_main_viewport() -> void:
	# D-105: interní měřítko se týká jen 3D vykreslení v hlavním viewportu.
	assert_eq(game.root3d.get_parent(), game)
	assert_eq(game.ui.get_viewport(), game.root3d.get_viewport())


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
	assert_gt(game.world.tree_count, 5, "low-poly stromy")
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



func test_low_regional_relief_keeps_roads_level_and_matches_collision() -> void:
	var city := preload("res://scenes/main/city.tscn").instantiate()
	add_child_autofree(city)
	await wait_physics_frames(3)
	var grid: GridWorld = city.world
	var ridge := Vector3.ZERO
	var road := Vector3.INF
	# Původní krajina severně od nového hradního svahu (D-223: jádro původní mapy, 128 polí na šířku).
	for z in mini(80, grid.map_size.y):
		for x in mini(128, grid.map_size.x):
			if not grid.is_walkable(Vector2i(x, z)):
				continue
			var point := grid.grounded(Vector3(x + 0.5, 0.0, z + 0.5))
			if point.y > ridge.y:
				ridge = point
			if grid.cell_char(x, z) == "=":
				road = point
	assert_gt(ridge.y, 0.4)
	assert_lte(ridge.y, 1.15)
	assert_ne(road, Vector3.INF)
	assert_almost_eq(road.y, 0.0, 0.001)
	var ray := PhysicsRayQueryParameters3D.create(ridge + Vector3.UP, ridge - Vector3.UP, 1)
	var hit := grid.get_world_3d().direct_space_state.intersect_ray(ray)
	assert_false(hit.is_empty())
	if not hit.is_empty():
		assert_almost_eq(hit.position.y, ridge.y, 0.01)
	# D-223: velký hrad na kopci nad řekou – nejbližší průchozí místo u hradu
	var castle_gate := Vector3.INF
	var castle := _find_char(grid, "\uE1A2")
	for r in range(10, 20):
		for d in [Vector2i(0, r), Vector2i(r, 0), Vector2i(-r, 0), Vector2i(0, -r)]:
			var cell: Vector2i = castle + d
			if castle_gate == Vector3.INF and grid.is_walkable(cell):
				castle_gate = grid.grounded(Vector3(cell.x + 0.5, 0, cell.y + 0.5))
	assert_gt(castle_gate.y, 6.0)   # D-250: kopec 7 m s mírným svahem k řece
	ray.from = castle_gate + Vector3.UP * 0.25
	ray.to = castle_gate + Vector3.DOWN * 0.25
	hit = grid.get_world_3d().direct_space_state.intersect_ray(ray)
	assert_false(hit.is_empty(), "Pod hradní branou je průchozí terén s kolizí")
	if not hit.is_empty():
		assert_almost_eq(hit.position.y, castle_gate.y, 0.01)


static func _find_char(grid: GridWorld, ch: String) -> Vector2i:
	for z in grid.map_size.y:
		for x in grid.map_size.x:
			if grid.cell_char(x, z) == ch:
				return Vector2i(x, z)
	return Vector2i(-1, -1)


func test_mountain_relief_keeps_ground_collision() -> void:
	var mountains := preload("res://scenes/main/mountains.tscn").instantiate()
	add_child_autofree(mountains)
	await wait_physics_frames(3)
	var grid: GridWorld = mountains.world
	var crest := grid.grounded(Vector3(61.5, 0, 8.5))
	assert_true(grid.has_relief())
	assert_gt(crest.y, grid.player_start.y + 5.0)
	var ray := PhysicsRayQueryParameters3D.create(crest + Vector3.UP, crest + Vector3.DOWN, 1)
	var hit := grid.get_world_3d().direct_space_state.intersect_ray(ray)
	assert_false(hit.is_empty(), "Na hřebeni je průchozí kolize")
	if not hit.is_empty():
		assert_almost_eq(hit.position.y, crest.y, 0.05)


func test_city_relief_keeps_bridge_collision() -> void:
	var grid := GridWorld.new()
	grid.load_file("res://data/maps/city.txt")
	add_child_autofree(grid)
	await wait_physics_frames(3)
	assert_true(grid.has_relief(), "Město má výškový terén")
	var bridges := Bridges.read("city")
	assert_false(bridges.is_empty(), "Město má most se záznamem")
	for bridge: Dictionary in bridges:
		var center: Vector2 = (bridge.a + bridge.b) * 0.5
		var top := Vector3(center.x, Bridges.profile(bridge, 0.5), center.y)
		var ray := PhysicsRayQueryParameters3D.create(top + Vector3.UP, top + Vector3.DOWN, 1)
		var hit := grid.get_world_3d().direct_space_state.intersect_ray(ray)
		assert_false(hit.is_empty(), "%s má vlastní kolizi paluby" % bridge.id)
		if not hit.is_empty():
			assert_eq(hit.collider.get_parent(), grid.get_node_or_null("Bridge_" + bridge.id),
				"%s: paprsek zasáhl most" % bridge.id)
			assert_almost_eq(hit.position.y, top.y, 0.05, "%s: kolize leží ve výšce paluby" % bridge.id)

extends GutTest
## Průhled přes překážky (D-023): nikdy nezprůhlednit postavy, jen objekty mezi kamerou a hráčem
## v malém okolí hráče na obrazovce.

const ASPECT := 16.0 / 9.0
const P := Vector2(0.5, 0.5)


func test_object_in_front_of_player_near_him_is_cut() -> void:
	assert_eq(Visual.occlusion_cut(Vector2(0.52, 0.5), 5.0, 1.5, P, 12.0, ASPECT), 1.0)


func test_edge_of_cut_is_dithered() -> void:
	assert_eq(Visual.occlusion_cut(Vector2(0.5, 0.5 + Visual.OCCLUSION_RADIUS * 0.9), 5.0, 1.5, P, 12.0, ASPECT), 0.5)


func test_objects_behind_player_are_never_cut() -> void:
	assert_eq(Visual.occlusion_cut(Vector2(0.5, 0.5), 13.0, 1.5, P, 12.0, ASPECT), 0.0)


func test_ground_is_never_cut() -> void:
	assert_eq(Visual.occlusion_cut(Vector2(0.5, 0.5), 5.0, 0.0, P, 12.0, ASPECT), 0.0)


func test_far_from_player_on_screen_is_not_cut() -> void:
	# obří objekt v popředí, ale mimo kruh kolem hráče → zůstává neprůhledný
	assert_eq(Visual.occlusion_cut(Vector2(0.2, 0.9), 3.0, 2.0, P, 12.0, ASPECT), 0.0)
	assert_eq(Visual.occlusion_cut(Vector2(0.5, 0.85), 3.0, 2.0, P, 12.0, ASPECT), 0.0)


func test_characters_do_not_use_world_shader() -> void:
	var v = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(v)
	await wait_physics_frames(2)
	var sprites: Array = [v.player.sprite]
	for n in get_tree().get_nodes_in_group("npcs"):
		sprites.append(n.sprite)
	for e in v.enemies:
		sprites.append(e.sprite)
	assert_gt(sprites.size(), 5)
	for s in sprites:
		assert_null(s.material_override, "sprite postavy nesmí mít materiál světa (průhled)")


func test_camera_publishes_player_screen_position() -> void:
	var v = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(v)
	await wait_process_frames(3)
	var cam: FollowCamera = v.camera
	var expected := cam.unproject_position(v.player.global_position + Vector3(0, 0.7, 0)) / Vector2(get_viewport().get_visible_rect().size)
	assert_almost_eq(cam.occlusion_uv.x, expected.x, 0.02)
	assert_almost_eq(cam.occlusion_uv.y, expected.y, 0.02)
	assert_gt(cam.occlusion_depth, 5.0)

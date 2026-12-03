extends GutTest
## Průhled přes překážky (D-023): nikdy nezprůhlednit postavy, jen objekty mezi kamerou a hráčem
## v malém okolí hráče na obrazovce.

const ASPECT := 16.0 / 9.0
const P := Vector2(0.5, 0.5)


func test_object_in_front_of_player_near_him_is_cut() -> void:
	assert_eq(Visual.occlusion_cut(Vector2(0.52, 0.5), 5.0, 1.5, P, 12.0, ASPECT), 1.0)


func test_edge_of_cut_fades_smoothly() -> void:
	var inner := Visual.occlusion_cut(Vector2(0.5, 0.5 + Visual.OCCLUSION_RADIUS * 0.7), 5.0, 1.5, P, 12.0, ASPECT)
	var outer := Visual.occlusion_cut(Vector2(0.5, 0.5 + Visual.OCCLUSION_RADIUS * 0.9), 5.0, 1.5, P, 12.0, ASPECT)
	assert_between(outer, 0.01, 0.99)
	assert_gt(inner, outer, "blíž k hráči je průhled silnější")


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


func test_camera_publishes_focus_on_nearby_npc() -> void:
	var v = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(v)
	await wait_process_frames(3)
	var npc: Node3D = get_tree().get_nodes_in_group("npcs")[0]
	v.player.global_position = npc.global_position + Vector3(0, 0, 3.0)
	v.camera.snap_to_target()
	await wait_process_frames(30)
	assert_not_null(v.camera.focus_node)
	assert_eq(v.camera.focus_node, v.camera._nearest_npc(), "průhled patří nejbližšímu NPC nebo cíli")
	assert_gt(v.camera.focus_strength, 0.5)
	# místo daleko od všech NPC a cílů interakce
	var targets: Array = get_tree().get_nodes_in_group("npcs") + get_tree().get_nodes_in_group("interactable")
	var lonely := Vector3.INF
	for x in range(2, v.world.map_size.x - 2, 3):
		for z in range(2, v.world.map_size.y - 2, 3):
			var p := Vector3(x + 0.5, 0, z + 0.5)
			if targets.all(func(t): return (t as Node3D).global_position.distance_to(p) > 9.0):
				lonely = p
				break
		if lonely != Vector3.INF:
			break
	assert_ne(lonely, Vector3.INF)
	v.player.global_position = lonely
	v.camera.snap_to_target()
	await wait_process_frames(40)
	assert_lt(v.camera.focus_strength, 0.5, "daleko od NPC se druhý průhled vypne")

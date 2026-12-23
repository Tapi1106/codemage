extends GutTest
## D-255: řeka má skutečné dno – hráč v ní plave, přeplave ji a vyleze kterýmkoli břehem. Velké hrady stojí na zemi.


func _river(rows: String) -> GridWorld:
	var w := GridWorld.new()
	w.streamed_height = func(_x: int, _z: int): return 3.0     # rovina ve výšce 3 m (mapa s výškami má dno)
	w.streamed_tile = func(_x: int, _z: int): return "."
	w.load_text(rows)
	add_child_autofree(w)
	return w


func _player(w: GridWorld, at: Vector3) -> Player:
	var p := Player.new()
	p.world = w
	p.position = at
	add_child_autofree(p)
	return p


const WIDE := "...............\n...............\n~~~~~~~~~~~~~~~\n~~~~~~~~~~~~~~~\n~~~~~~~~~~~~~~~\n~~~~~~~~~~~~~~~\n~~~~~~~~~~~~~~~\n~~~~~~~~~~~~~~~\n~~~~~~~~~~~~~~~\n~~~~~~~~~~~~~~~\n~~~~~~~~~~~~~~~\n...............\n..............."


func test_player_swims_across_a_wide_river_and_climbs_out() -> void:
	var w := _river(WIDE)
	var p := _player(w, Vector3(7.5, 3.05, 12.0))
	await wait_physics_frames(3)
	var swam := false
	var lowest := INF
	Input.action_press("move_up")
	for i in 600:
		await wait_physics_frames(1)
		swam = swam or p.is_swimming()
		lowest = minf(lowest, p.position.y)
		if p.position.z <= 1.0:
			break
	Input.action_release("move_up")
	assert_true(swam, "uprostřed řeky plave")
	assert_lt(p.position.z, 1.1, "přeplaval na druhý břeh")
	assert_almost_eq(p.position.y, 3.0, 0.1, "a stojí na souši")
	assert_gt(lowest, 3.0 - GridWorld.WATER_DEPTH - 0.95, "hlava zůstala nad vodou")


func test_player_who_fell_in_can_leave_in_every_direction() -> void:
	var w := _river(".........\n.~~~~~~~.\n.~~~~~~~.\n.~~~~~~~.\n.~~~~~~~.\n.~~~~~~~.\n.~~~~~~~.\n.~~~~~~~.\n.........")
	for action in ["move_up", "move_down", "move_left", "move_right"]:
		var p := _player(w, Vector3(4.5, 4.5, 4.5))
		await wait_physics_frames(40)
		assert_true(p.is_swimming(), "po skoku do jezera plave")
		Input.action_press(action)
		for i in 300:
			await wait_physics_frames(1)
			if w.ground_char(floori(p.position.x), floori(p.position.z)) == ".":
				break
		Input.action_release(action)
		assert_almost_eq(p.position.y, 3.0, 0.1, "vylezl: " + action)
		p.queue_free()


func test_narrow_stream_is_only_waded() -> void:
	var w := _river(".....\n.....\n~~~~~\n.....\n.....")
	var p := _player(w, Vector3(2.5, 3.05, 4.0))
	Input.action_press("move_up")
	var waded := false
	for i in 200:
		await wait_physics_frames(1)
		waded = waded or p.is_wading()
		assert_false(p.is_swimming())
		if p.position.z <= 1.0:
			break
	Input.action_release("move_up")
	assert_true(waded)
	assert_lt(p.position.z, 1.1)


func test_grand_castle_corner_towers_reach_the_ground() -> void:
	for style in ["river", "slate", "white"]:
		var model := Visual.model("grand_castle_" + style)
		var low := {}
		for mi in model.find_children("*", "MeshInstance3D", true, false):
			for v: Vector3 in mi.mesh.get_faces():
				for corner in [Vector2(-10, -8), Vector2(10, -8), Vector2(-10, 8), Vector2(10, 8)]:
					# jen vnější polovina věže, která přesahuje podstavu hradu
					if Vector2(v.x, v.z).distance_to(corner) < 2.3 and absf(v.x) > 10.8:
						low[corner] = minf(low.get(corner, INF), v.y)
		assert_eq(low.size(), 4)
		for corner in low:
			assert_lt(low[corner], -1.0, "věž má základy v zemi")
		model.free()


func test_grand_castles_stand_on_level_ground() -> void:
	for map in ["city", "citadel", "headers_city"]:
		var w := GridWorld.new()
		w.data_only = true
		w.load_file("res://data/maps/%s.txt" % map)
		for z in w.map_size.y:
			for x in w.map_size.x:
				if w.cell_char(x, z) != "":
					continue
				var y := w.height_at(x + 0.5, z + 0.5)
				for sx in [-12.0, 0.0, 12.0]:
					for sz in [-10.0, 0.0, 10.0]:
						assert_almost_eq(w.height_at(x + 0.5 + sx, z + 0.5 + sz), y, 0.12, "%s: rovina pod hradem i věžemi" % map)
		w.free()

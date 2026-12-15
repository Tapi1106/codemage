extends GutTest
## D-248: domy na svahu nesmí viset ve vzduchu (pohled zespodu do nitra) a v první osobě se nic nezprůhledňuje.


func _slope_world() -> GridWorld:
	var w := GridWorld.new()
	w.map_size = Vector2i(10, 10)
	var h := PackedFloat32Array()
	for z in 11:
		for x in 11:
			h.append(x * 0.5)   # svah stoupá k východu
	w._heights = h
	return w


func test_house_stands_on_lowest_point_of_footprint() -> void:
	var w := _slope_world()
	var center := w.grounded(Vector3(5.5, 0, 5.5))
	var base := w.house_base(center)
	assert_almost_eq(base.y, w.height_at(5.5 - GridWorld.HOUSE_FOOTPRINT, 5.5), 0.001)
	assert_lt(base.y, center.y - 0.5, "základ je pod středem půdorysu, ne ve vzduchu nad nižším rohem")
	for dx in [-1.7, 0.0, 1.7]:
		for dz in [-1.7, 0.0, 1.7]:
			assert_gte(w.height_at(5.5 + dx, 5.5 + dz), base.y - 0.001, "terén není nikde pod základem domu")
	w.free()


func test_flat_ground_keeps_house_height() -> void:
	var w := GridWorld.new()
	w.map_size = Vector2i(10, 10)
	var c := Vector3(5.5, 0, 5.5)
	assert_eq(w.house_base(c), c)
	w.free()


func test_first_person_does_not_cut_walls() -> void:
	# kamera v 1. osobě publikuje player_depth = 0 → fragment nikdy není „blíž než hráč“
	assert_eq(Visual.occlusion_cut(Vector2(0.5, 0.5), 3.0, 2.0, Vector2(0.5, 0.5), 0.0, 16.0 / 9.0), 0.0)
	var cam := FollowCamera.new()
	add_child_autofree(cam)
	cam.set_first_person(true)
	assert_true(cam.first_person)
	assert_lt(cam.near, 0.1)

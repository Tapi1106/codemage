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


func test_house_stands_level_with_its_door() -> void:
	var w := _slope_world()
	var center := w.grounded(Vector3(5.5, 0, 5.5))
	var low := w.height_at(5.5 - GridWorld.HOUSE_FOOTPRINT, 5.5)
	assert_almost_eq(w.house_base(center, -PI / 2).y, low, 0.001, "dveře dolů ze svahu: dům stojí na nejnižším rohu")
	assert_almost_eq(w.house_base(center).y, center.y, 0.001, "dveře podél svahu: práh je v úrovni terénu")
	assert_almost_eq(w.house_base(center, PI / 2).y, low + GridWorld.HOUSE_RISE, 0.001, "dveře do svahu: dům se zvedne jen o HOUSE_RISE")
	w.free()


func test_flat_ground_keeps_house_height() -> void:
	var w := GridWorld.new()
	w.map_size = Vector2i(10, 10)
	var c := Vector3(5.5, 0, 5.5)
	assert_eq(w.house_base(c), c)
	w.free()


func test_farm_buildings_also_stand_on_lowest_point() -> void:
	# mlýny a stodoly se usazují stejně jako domy (dřív visely nad svahem až 1,2 m)
	for kind in ["windmill", "watermill", "barn"]:
		assert_has(GridWorld.HOUSE_KINDS, kind)


func test_first_person_does_not_cut_walls() -> void:
	# kamera v 1. osobě publikuje player_depth = 0 → fragment nikdy není „blíž než hráč“
	assert_eq(Visual.occlusion_cut(Vector2(0.5, 0.5), 3.0, 2.0, Vector2(0.5, 0.5), 0.0, 16.0 / 9.0), 0.0)
	var cam := FollowCamera.new()
	add_child_autofree(cam)
	cam.set_first_person(true)
	assert_true(cam.first_person)
	assert_lt(cam.near, 0.1)


func test_fence_follows_slope() -> void:
	# D-253: plot na svahu je zkosený s terénem – oba konce sedí na zemi, sloupky zůstávají svislé
	var w := _slope_world()
	var c := w.grounded(Vector3(5.5, 0, 5.5))
	var xf := Transform3D(w.slope_basis(c, Basis()), c)
	for end in [-0.5, 0.5]:
		var p := xf * Vector3(end, 0, 0)
		assert_almost_eq(p.y, w.height_at(p.x, p.z), 0.001, "konec plotu na zemi")
	assert_eq(xf.basis.y, Vector3.UP, "sloupky svisle")
	var turned := Transform3D(w.slope_basis(c, Basis(Vector3.UP, PI / 2)), c)
	var q := turned * Vector3(0.5, 0, 0)
	assert_almost_eq(q.y, w.height_at(q.x, q.z), 0.001, "otočený plot taky")
	w.free()


func test_rock_settles_into_steep_slope() -> void:
	# D-253: kámen na prudkém svahu se zkosí nejvýš o ROUND_MAX_SHEAR a zbytek sklonu dožene zapuštěním
	var w := GridWorld.new()
	w.map_size = Vector2i(10, 10)
	var h := PackedFloat32Array()
	for z in 11:
		for x in 11:
			h.append(x * 2.0)   # svah 2 m na metr
	w._heights = h
	var c := w.grounded(Vector3(5.5, 0, 5.5))
	var xf := w.settle_round(Transform3D(Basis(), c), 0.35)
	assert_almost_eq(xf.basis.x.y, GridWorld.ROUND_MAX_SHEAR, 0.001, "kámen se nezkosí do placky")
	assert_almost_eq(xf.origin.y, c.y - (2.0 - GridWorld.ROUND_MAX_SHEAR) * 0.35, 0.001)
	var rim := xf * Vector3(-0.35, 0, 0)
	assert_lte(rim.y, w.height_at(rim.x, rim.z) + 0.001, "dolní okraj kamene neleží nad terénem")
	w.free()


func test_backdrop_bush_sinks_into_slope() -> void:
	# D-253: keř v okolí regionu se na svahu zapustí o sklon × poloměr, na rovině ne
	var backdrop = preload("res://scripts/world/region_backdrop.gd")
	var flat: float = backdrop.sink_into_slope(Vector3.ZERO, Vector3(0, 0, 1), Vector3(1, 0, 0), 0.45)
	assert_almost_eq(flat, 0.0, 0.001)
	var steep: float = backdrop.sink_into_slope(Vector3.ZERO, Vector3(0, 0, 1), Vector3(1, 1, 0), 0.45)
	assert_almost_eq(steep, 0.45, 0.001, "svah 45° → zapuštění o poloměr")


func test_barrel_stands_on_lowest_point() -> void:
	# D-254: sud na svahu stojí na nejnižším bodu půdorysu, ne ve výšce středu (strana z kopce visela)
	var w := _slope_world()
	var c := w.grounded(Vector3(5.5, 0, 5.5))
	var half: float = GridWorld.PROP_FOOTPRINT["barrel"]
	var base := w.footprint_base(c, half)
	assert_almost_eq(base.y, w.height_at(5.5 - half, 5.5), 0.001)
	assert_lt(base.y, c.y)
	w.free()


func test_town_hall_arcade_is_open() -> void:
	# podloubí vypadá průchozí, tak v něm nesmí být neviditelná zeď; dům za ním a pilíře drží dál
	for yaw: float in [0.0, 90.0, 180.0, -90.0]:
		var w := GridWorld.new()
		w.map_size = Vector2i(20, 20)
		w._body = StaticBody3D.new()
		w.add_child(w._body)
		var xf := Transform3D(Basis(Vector3.UP, deg_to_rad(yaw)), Vector3(10, 0, 10))
		w._add_town_hall_colliders(xf, absf(yaw) == 90.0)
		var hit := func(local: Vector3) -> bool:
			var p := xf * local
			for id in w._body.get_shape_owners():
				var at: Vector3 = w._body.shape_owner_get_transform(id).origin
				var half: Vector3 = (w._body.shape_owner_get_shape(id, 0) as BoxShape3D).size * 0.5
				if absf(p.x - at.x) < half.x and absf(p.y - at.y) < half.y and absf(p.z - at.z) < half.z:
					return true
			return false
		assert_false(hit.call(Vector3(0.62, 1.2, 1.3)), "podloubí je volné (%d°)" % yaw)
		assert_false(hit.call(Vector3(0.0, 1.2, 2.0)), "střední oblouk je volný (%d°)" % yaw)
		assert_true(hit.call(Vector3(0.62, 1.2, 2.0)), "pilíř drží (%d°)" % yaw)
		assert_true(hit.call(Vector3(0.0, 1.2, 0.0)), "dům drží (%d°)" % yaw)
		assert_true(hit.call(Vector3(0.0, 0.2, 1.3)), "podlaha podloubí drží (%d°)" % yaw)
		w.free()

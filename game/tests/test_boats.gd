extends GutTest
## D-261: každá umístěná loď leží na vodě, je uvázaná za skutečnou příď a dá se do ní nastoupit.

const WATER_DEPTH := 0.35


class Passenger extends Player:
	var direction := Vector2.ZERO

	func read_input() -> Vector2:
		return direction


func before_all() -> void:
	WorldTerrain.load_data()


func _outline(record: Dictionary, reach := 1.0) -> PackedVector2Array:
	var points := PackedVector2Array()
	for s: float in Boat.STATIONS:
		for side: float in [-1.0, 1.0]:
			var p := Boat.side_point(record.kind, record.size, s * reach, side).rotated(Vector3.UP, record.yaw)
			points.append(Vector2(record.x + p.x, record.z + p.z))
	return points


func test_every_boat_floats_clear_of_banks_bridges_and_other_boats() -> void:
	assert_gt(WorldTerrain.boats.size(), 40, "Ve světě jsou lodě")
	var hulls: Array[PackedVector2Array] = []
	for record: Dictionary in WorldTerrain.boats:
		var place := "%s (%.0f, %.0f)" % [record.kind, record.x, record.z]
		var points := _outline(record)
		var dry := 0
		for p in points:
			var tile := WorldTerrain.tile_at(floori(p.x), floori(p.y))
			if tile != "~" and tile != "B":
				dry += 1
			for bridge: Dictionary in WorldTerrain.bridges:
				if absf(bridge.a.x - p.x) < 40.0 and Bridges.across(bridge, p) > -INF:
					dry += 1
		assert_eq(dry, 0, "%s neleží na břehu, molu ani pod mostem" % place)
		assert_almost_eq(float(record.y), WorldTerrain.height(record.x, record.z) - WATER_DEPTH, 0.06, "%s plave na hladině" % place)
		var hull := Geometry2D.convex_hull(points)
		for other in hulls:
			assert_true(Geometry2D.intersect_polygons(hull, other).is_empty(), "%s se neprotíná s jinou lodí" % place)
		hulls.append(hull)
		if record.has("post"):
			var post: Array = record.post
			var above: float = float(post[1]) - WorldTerrain.height(post[0], post[2])
			assert_between(above, 0.2, 0.9, "%s má lano na kůlu, ne ve vzduchu" % place)


func test_hull_size_and_rope_match_the_model() -> void:
	var seen := {}
	for record: Dictionary in WorldTerrain.boats:
		var name := "%s_%d" % [record.kind, int(record.variant)]
		if seen.has(name):
			continue
		seen[name] = true
		var boat := autofree(Boat.build(record)) as Boat
		var points: Array[Vector3] = []
		for node: MeshInstance3D in boat._hull.find_children("*", "MeshInstance3D", true, false):
			for i in node.mesh.get_surface_count():
				points.append_array(Array(node.mesh.surface_get_arrays(i)[Mesh.ARRAY_VERTEX]))
		var low := Vector3.INF
		var high := -Vector3.INF
		for p in points:
			if p.y < float(Boat.HULLS[record.kind][0]) + 0.3:       # bez ráhna, plachty a kormidelního vesla
				low = low.min(p)
				high = high.max(p)
		assert_almost_eq(high.z - low.z, float(record.size[0]), float(record.size[0]) * 0.16, "%s má délku podle záznamu" % name)
		if record.has("course"):
			continue
		var rope := boat.get_node("Rope") as MeshInstance3D
		var start: Vector3 = rope.mesh.surface_get_arrays(0)[Mesh.ARRAY_VERTEX][0]
		var nearest := INF
		for p in points:
			nearest = minf(nearest, p.distance_to(start))
		assert_lt(nearest, 0.2, "%s má lano přivázané k přídi" % name)


func _wait(seconds: float) -> void:
	for i in int(seconds * Engine.physics_ticks_per_second):
		await get_tree().physics_frame


## Do veslice i na prám se dá nastoupit, stát v nich a zase vyskočit; houpání hráče neposouvá.
func test_player_can_stand_in_a_boat_and_leave_it() -> void:
	for kind: String in ["boat_row", "boat_barge"]:
		var record: Dictionary = {}
		for r: Dictionary in WorldTerrain.boats:
			if r.kind == kind:
				record = r.duplicate()
				break
		assert_false(record.is_empty(), "%s je ve světě" % kind)
		if record.is_empty():
			continue
		record.merge({"x": 0.0, "z": 0.0, "y": 0.0, "yaw": 0.0}, true)
		record.erase("post")
		var boat := Boat.build(record)
		add_child(boat)
		var player := Passenger.new()
		add_child(player)
		player.global_position = Vector3(0.0, 1.4, 0.0)
		await _wait(0.8)
		var deck: float = record.size[3]
		assert_almost_eq(player.global_position.y, deck, 0.06, "Hráč stojí na dně lodi %s" % kind)
		var stood := player.global_position
		await _wait(1.5)
		assert_lt(stood.distance_to(player.global_position), 0.05, "%s hráče neodhazuje" % kind)
		player.jump()
		player.direction = Vector2.RIGHT
		await _wait(0.7)
		assert_gt(absf(player.global_position.x) + absf(player.global_position.z), float(record.size[1]) * 0.5, "Z lodi %s se dá vyskočit" % kind)
		player.free()
		boat.free()


## Loď pod plachtou pluje a hráče na palubě veze s sebou.
func test_sailing_boat_carries_the_player() -> void:
	var sailing := WorldTerrain.boats.filter(func(r: Dictionary) -> bool: return r.has("course"))
	assert_gt(sailing.size(), 0, "Po jezerech plují lodě")
	var record: Dictionary = sailing[0].duplicate()
	record.merge({"x": 40.0, "z": 25.0, "y": 0.0}, true)
	var boat := Boat.build(record)
	boat.place(Vector3(32.0, 0.0, 0.0))
	add_child(boat)
	await _wait(0.1)
	assert_almost_eq(boat.global_position.distance_to(Vector3(8.0, 0.0, 25.0)), float(record.course), 0.01, "Loď krouží kolem svého místa")
	var player := Passenger.new()
	add_child(player)
	player.global_position = boat.to_global(Vector3(0.7, 1.4, 1.2))
	await _wait(1.0)
	var spot := boat.to_local(player.global_position)
	var start := boat.global_position
	await _wait(3.0)
	assert_gt(start.distance_to(boat.global_position), 0.8, "Loď pluje")
	assert_almost_eq(player.global_position.y, float(record.size[3]), 0.08, "Hráč stojí na palubě")
	assert_lt(spot.distance_to(boat.to_local(player.global_position)), 0.4, "Hráč se veze s lodí")
	player.free()
	boat.free()

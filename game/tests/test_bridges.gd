extends GutTest
## D-256: záznamy, průchodnost mostů a jejich životnost při načítání bloků světa.

const MAPS := "res://data/maps/"
const BRIDGE_SUFFIX := ".bridges.json"
const FLOW_RADIUS := 12


class DirectedPlayer extends Player:
	var direction := Vector2.ZERO

	func read_input() -> Vector2:
		return direction


func _map_names() -> PackedStringArray:
	var maps := PackedStringArray()
	for file in DirAccess.get_files_at(MAPS):
		if file.ends_with(BRIDGE_SUFFIX):
			maps.append(file.trim_suffix(BRIDGE_SUFFIX))
	assert_false(maps.is_empty(), "Ve složce map jsou záznamy mostů")
	return maps


func _grid(map_name: String, build := false) -> GridWorld:
	var grid := autofree(GridWorld.new()) as GridWorld
	var path := MAPS + map_name + ".txt"
	assert_true(FileAccess.file_exists(path), "Existuje mapa %s" % path)
	if build:
		grid.load_file(path)
		add_child(grid)
	else:
		grid.prepare_terrain(path)
	return grid


func _cell(grid: GridWorld, point: Vector2) -> String:
	var tile := Vector2i(point.floor())
	return grid.cell_char(tile.x, tile.y)


func test_bridge_records_match_terrain_and_water() -> void:
	for map_name in _map_names():
		var grid := _grid(map_name)
		var data: Variant = JSON.parse_string(
			FileAccess.get_file_as_string(MAPS + map_name + BRIDGE_SUFFIX))
		assert_true(data is Dictionary and data.get("bridges") is Array,
			"%s má čitelný seznam mostů" % map_name)
		if not data is Dictionary or not data.get("bridges") is Array:
			continue
		var records := Bridges.read(map_name)
		assert_eq(records.size(), data.bridges.size(), "%s načetla všechny mosty" % map_name)
		var water_by_id := {}
		for record: Dictionary in data.bridges:
			assert_true(record.get("water") is float, "%s uvádí výšku hladiny" % record.id)
			water_by_id[record.id] = float(record.get("water", INF))

		var valid_records := []
		for record: Dictionary in records:
			var a: Vector2 = record.a
			var b: Vector2 = record.b
			var length := a.distance_to(b)
			var id: String = record.id
			assert_gt(length, 0.0, "%s má kladnou délku" % id)
			if length <= 0.0:
				continue
			valid_records.append(record)
			for end in [a, b]:
				assert_true(grid.is_walkable(Vector2i(end.floor())) and _cell(grid, end) not in ["~", "B"],
					"%s má konec %s na pochozí souši" % [id, end])
			assert_eq(_cell(grid, (a + b) * 0.5), "B", "%s má uprostřed vodu označenou B" % id)
			assert_almost_eq(Bridges.profile(record, 0.0), grid.terrain_height(a.x, a.y), 0.25,
				"%s navazuje na terén u konce a" % id)
			assert_almost_eq(Bridges.profile(record, 1.0), grid.terrain_height(b.x, b.y), 0.25,
				"%s navazuje na terén u konce b" % id)
			# Paluba je po polích lineární. Stačí zkoumat výšky a sklon na jejich spojích.
			var spans: int = record.spans
			var previous := Bridges.profile(record, 0.0)
			for joint in spans + 1:
				var t := float(joint) / spans
				var height := Bridges.profile(record, t)
				var point := a.lerp(b, t)
				var water := maxf(water_by_id[id], grid.water_surface(point.x, point.y))
				assert_gt(height, water, "%s má spoj paluby %d nad hladinou" % [id, joint])
				if joint > 0:
					assert_lte(absf(height - previous) / (length / spans), 0.45,
						"%s má sklon pole %d nejvýš 0,45 m/m" % [id, joint])
				previous = height

		var jetties := Bridges.read(map_name, "harbour")
		for jetty: Dictionary in jetties:
			assert_almost_eq(Bridges.profile(jetty, 0.0), grid.terrain_height(jetty.a.x, jetty.a.y), 0.1,
				"%s navazuje na břeh" % jetty.id)
			assert_ne(_cell(grid, jetty.a), "B", "%s začíná na souši" % jetty.id)
			assert_eq(_cell(grid, jetty.b.lerp(jetty.a, 0.1)), "B", "%s končí nad vodou" % jetty.id)
			assert_gt(Bridges.profile(jetty, 1.0), grid.water_surface(jetty.b.x, jetty.b.y) + 0.3, "%s je nad hladinou" % jetty.id)
		var covered := Bridges.cells(valid_records + jetties)
		var missing: Array[Vector2i] = []
		for z in grid.map_size.y:
			for x in grid.map_size.x:
				if grid.cell_char(x, z) == "B" and not covered.has(Vector2i(x, z)):
					missing.append(Vector2i(x, z))
		assert_true(missing.is_empty(), "%s má %d polí B bez mostu. První souřadnice: %s"
			% [map_name, missing.size(), missing.slice(0, 8)])
		grid.free()


func _flow_axis(grid: GridWorld, center: Vector2) -> Vector2:
	var points := PackedVector2Array()
	var mean := Vector2.ZERO
	var cell := Vector2i(center.floor())
	for z in range(cell.y - FLOW_RADIUS, cell.y + FLOW_RADIUS + 1):
		for x in range(cell.x - FLOW_RADIUS, cell.x + FLOW_RADIUS + 1):
			var point := Vector2(x + 0.5, z + 0.5)
			if point.distance_squared_to(center) <= FLOW_RADIUS * FLOW_RADIUS and _cell(grid, point) in ["~", "B"]:
				points.append(point)
				mean += point
	if points.size() < 2:
		return Vector2.ZERO
	mean /= points.size()
	var xx := 0.0
	var xz := 0.0
	var zz := 0.0
	for point in points:
		var offset := point - mean
		xx += offset.x * offset.x
		xz += offset.x * offset.y
		zz += offset.y * offset.y
	var trace := xx + zz
	var spread := Vector2(xx - zz, 2.0 * xz).length()
	# Rozptyl podél obou hlavních os je úměrný trace ± spread.
	if (trace - spread) / (trace + spread) > 0.5:
		return Vector2.ZERO
	return Vector2.from_angle(0.5 * atan2(2.0 * xz, xx - zz))


func test_bridges_cross_the_flow_at_65_degrees_or_more() -> void:
	var checked := 0
	for map_name in _map_names():
		var grid := _grid(map_name)
		for record: Dictionary in Bridges.read(map_name):
			if record.type == "draw":
				continue
			var axis: Vector2 = (record.b - record.a).normalized()
			if axis == Vector2.ZERO:
				continue
			var flow := _flow_axis(grid, (record.a + record.b) * 0.5)
			if flow == Vector2.ZERO:
				continue
			var angle := rad_to_deg(acos(clampf(absf(axis.dot(flow)), 0.0, 1.0)))
			assert_gte(angle, 65.0, "%s kříží tok pod úhlem %.1f°" % [record.id, angle])
			checked += 1
		grid.free()
	assert_gt(checked, 0, "Alespoň u jednoho mostu má voda rozlišitelný směr toku")


func _city_bridges() -> Array:
	var records := Bridges.read("city")
	for kind in ["stone", "wood"]:
		assert_true(records.any(func(record: Dictionary) -> bool: return record.type == kind),
			"V city je most typu %s" % kind)
	return records.filter(func(record: Dictionary) -> bool: return record.type in ["wood", "stone"])


func _player(grid: GridWorld, point: Vector2, height: float) -> DirectedPlayer:
	var player := DirectedPlayer.new()
	player.world = grid
	player.position = Vector3(point.x, height, point.y)
	add_child_autofree(player)
	return player


func _position_xz(player: Player) -> Vector2:
	return Vector2(player.position.x, player.position.z)


func _walk_bridge(grid: GridWorld, record: Dictionary, start: Vector2, end: Vector2) -> void:
	var axis := start.direction_to(end)
	var origin := start - axis * 0.75
	var destination := end + axis * 0.6
	var player := _player(grid, origin, grid.terrain_height(origin.x, origin.y) + 0.05)
	await wait_physics_frames(6)
	player.direction = axis
	var lowest_gap := INF
	var progress := 0.0
	var max_drift := 0.0
	for frame in 420:
		await wait_physics_frames(1)
		var at := _position_xz(player)
		progress = (at - end).dot(axis)
		max_drift = maxf(max_drift, absf((at - start).cross(axis)))
		var t := Bridges.across(record, at)
		if t >= 0.0:
			lowest_gap = minf(lowest_gap, player.position.y - Bridges.profile(record, t))
		if progress >= 0.6:
			break
	player.direction = Vector2.ZERO
	var label := "%s z %s do %s" % [record.id, origin, destination]
	assert_gte(progress, 0.6, "%s: hráč přešel až na druhý břeh (od konce paluby %.2f m)" % [label, progress])
	assert_lte(max_drift, 0.3, "%s: hráč se držel osy mostu" % label)
	assert_true(is_finite(lowest_gap), "%s: hráč vstoupil na palubu" % label)
	assert_gte(lowest_gap, -0.05, "%s: chodidla zůstala na palubě (nejníž %.3f m vůči palubě)" % [label, lowest_gap])
	player.queue_free()


func test_player_walks_city_bridges_in_both_directions() -> void:
	var grid := _grid("city", true)
	for record: Dictionary in _city_bridges():
		await _walk_bridge(grid, record, record.a, record.b)
		await _walk_bridge(grid, record, record.b, record.a)


func test_player_swims_across_under_city_bridges() -> void:
	var grid := _grid("city", true)
	for record: Dictionary in _city_bridges():
		var a: Vector2 = record.a
		var b: Vector2 = record.b
		var across := a.direction_to(b).orthogonal()
		var distance: float = record.width * 0.5 + 0.6
		# Uprostřed polí je průjezd mezi pilíři. Celá dráha musí zůstat ve vodě.
		var best_clearance := -INF
		var best_depth := -INF      # krajní pole může být mělčina, kde se jen brodí
		var passage := Vector2.INF
		for span in int(record.spans):
			var t := (span + 0.5) / float(record.spans)
			var center := a.lerp(b, t)
			var clearance := INF
			for sample in 21:
				var point := center + across * lerpf(-distance, distance, sample / 20.0)
				var water := grid.water_surface(point.x, point.y)
				if water == -INF:
					clearance = -INF
					break
				clearance = minf(clearance, Bridges.profile(record, t) - Bridges.DECK - water)
			var depth: float = grid._shore[roundi(center.y) * (grid.map_size.x + 1) + roundi(center.x)] + clearance * 0.1
			if clearance > -INF and depth > best_depth:
				best_depth = depth
				best_clearance = clearance
				passage = center
		assert_gte(best_clearance, 0.4, "%s má pod palubou průjezd s rezervou 0,4 m" % record.id)
		if best_clearance < 0.4:
			continue
		var origin := passage - across * distance
		var player := _player(grid, origin, grid.water_surface(origin.x, origin.y) - GridWorld.SWIM_DEPTH)
		await wait_physics_frames(6)
		player.direction = across
		var swam_under := false
		var progress := 0.0
		for frame in 300:
			await wait_physics_frames(1)
			swam_under = swam_under or (player.is_swimming() and grid.is_under_bridge(player.position))
			progress = (_position_xz(player) - passage).dot(across)
			if progress >= distance:
				break
		player.direction = Vector2.ZERO
		if progress < distance:
			var blockers := []
			for i in player.get_slide_collision_count():
				var hit := player.get_slide_collision(i)
				blockers.append("%s n=%s" % [hit.get_collider().get_path(), hit.get_normal()])
			gut.p("%s: průjezd %s → %s, hladina %.2f, rezerva %.2f m, hráč %s, kolize %s"
				% [record.id, origin, passage + across * distance, grid.water_surface(origin.x, origin.y),
					best_clearance, player.position, blockers])
		assert_true(swam_under, "%s: hráč pod palubou skutečně plaval" % record.id)
		assert_gte(progress, distance, "%s: hráč proplaval napříč pod palubou (%.2f m od osy)" % [record.id, progress])
		player.queue_free()


func test_wooden_rails_and_stone_parapets_keep_player_on_deck() -> void:
	var grid := _grid("city", true)
	for record: Dictionary in _city_bridges():
		var a: Vector2 = record.a
		var b: Vector2 = record.b
		var across := a.direction_to(b).orthogonal()
		var center := (a + b) * 0.5
		var deck := Bridges.profile(record, 0.5)
		var half_width: float = record.width * 0.5
		for side in [-1, 1]:
			var direction: Vector2 = across * side
			var player := _player(grid, center, deck + 0.05)
			await wait_physics_frames(6)
			var ray_start := Vector3(center.x, deck + 0.4, center.y)
			var ray_end := ray_start + Vector3(direction.x, 0.0, direction.y) * (half_width + 0.5)
			var query := PhysicsRayQueryParameters3D.create(ray_start, ray_end, 1)
			var hit := grid.get_world_3d().direct_space_state.intersect_ray(query)
			player.direction = direction
			var farthest := 0.0
			var lowest := INF
			for frame in 90:
				await wait_physics_frames(1)
				farthest = maxf(farthest, (_position_xz(player) - center).dot(direction))
				lowest = minf(lowest, player.position.y)
			var label := "%s, strana %d" % [record.id, side]
			assert_gte(farthest, half_width - 0.5, "%s: hráč došel k okraji paluby" % label)
			assert_lte(farthest, half_width, "%s: sloupky či parapet hráče nepustily přes okraj" % label)
			assert_false(hit.is_empty(), "%s: nad okrajem paluby je boční kolize" % label)
			if not hit.is_empty():
				assert_eq(hit.collider.get_parent(), grid.get_node_or_null("Bridge_" + record.id),
					"%s: boční kolize patří mostu" % label)
			assert_gte(lowest, deck - 0.05, "%s: hráč nespadl z paluby" % label)
			player.queue_free()


func test_grid_distinguishes_deck_from_terrain() -> void:
	var grid := _grid("city", true)
	for record: Dictionary in _city_bridges():
		var a: Vector2 = record.a
		var b: Vector2 = record.b
		var center := (a + b) * 0.5
		var deck := Bridges.profile(record, 0.5)
		var terrain := grid.terrain_height(center.x, center.y)
		assert_almost_eq(grid.height_at(center.x, center.y), deck, 0.001,
			"%s: height_at vrací výšku paluby" % record.id)
		var water := grid.water_surface(center.x, center.y)
		assert_almost_eq(terrain, water + GridWorld.WATER_DEPTH, 0.001,
			"%s: terén pod palubou určuje výšku hladiny" % record.id)
		assert_lt(terrain, deck, "%s: terrain_height vrací nižší terén pod palubou" % record.id)
		assert_true(grid.is_under_bridge(Vector3(center.x, water - GridWorld.SWIM_DEPTH, center.y)),
			"%s: plavec se nachází pod palubou" % record.id)
		assert_false(grid.is_under_bridge(Vector3(center.x, deck, center.y)),
			"%s: stojící hráč se nachází na palubě" % record.id)
		if deck - terrain > 0.7:   # pod nižší palubu se nic nevejde
			assert_almost_eq(grid.grounded_below(Vector3(center.x, terrain, center.y)).y, terrain, 0.001,
				"%s: kořist pod mostem zůstane pod ním" % record.id)
		assert_almost_eq(grid.grounded_below(Vector3(center.x, deck, center.y)).y, deck, 0.001,
			"%s: kořist na mostě zůstane na palubě" % record.id)


func _bridge_nodes(terrain: WorldTerrain, id: String) -> Array[Node]:
	return terrain.get_children().filter(func(node: Node) -> bool:
		# Godot přejmenuje druhý uzel se shodným jménem. GridWorld také obsahuje uzel Collision.
		return node.name == "Bridge_" + id or (
			node.get_class() == "Node3D" and node.get_script() == null and node.has_node("Collision")))


func test_world_bridge_lives_until_last_chunk_is_dropped() -> void:
	assert_true(WorldTerrain.load_data(), "Pro načtení bloků jsou dostupná data světa")
	if WorldTerrain.size == Vector2i.ZERO:
		return
	var terrain := WorldTerrain.new()
	add_child_autofree(terrain)
	var saved_bridges := WorldTerrain.bridges
	var saved_cells := WorldTerrain.bridge_cells
	var saved_chunks := WorldTerrain._bridge_chunks
	var edge := float(WorldTerrain.CHUNK)
	var record := {"id": "test_boundary", "type": "wood", "a": Vector2(edge - 3.0, 12.0),
		"b": Vector2(edge + 3.0, 12.0), "width": 3.0, "ha": 1.0, "hb": 1.0, "crown": 0.0, "spans": 2}
	var left := Vector2i.ZERO
	var right := Vector2i.RIGHT
	WorldTerrain.bridges = [record]
	WorldTerrain.bridge_cells = Bridges.cells([record])
	WorldTerrain._bridge_chunks = {left: [0], right: [0]}

	terrain._build(left)
	assert_eq(_bridge_nodes(terrain, record.id).size(), 1, "První blok založí jeden uzel mostu")
	var bridge := terrain.get_node_or_null("Bridge_" + record.id)
	terrain._build(right)
	assert_eq(_bridge_nodes(terrain, record.id).size(), 1, "Druhý blok sdílí jeden uzel mostu")
	var last_in_range := int(GraphicsDetail.value("chunks")) + 2
	terrain._update_window(Vector3(last_in_range * edge, 0, 0))
	await wait_idle_frames(2)
	assert_false(terrain.chunks.has(left), "Levý blok byl uvolněn")
	assert_true(terrain.chunks.has(right), "Pravý blok stále existuje")
	assert_eq(_bridge_nodes(terrain, record.id).size(), 1, "Pravý blok drží most")
	assert_eq(terrain.get_node_or_null("Bridge_" + record.id), bridge, "Původní uzel mostu dál stojí")
	terrain._update_window(Vector3((last_in_range + 1) * edge, 0, 0))
	await wait_idle_frames(2)
	assert_false(terrain.chunks.has(right), "Uvolnil se i pravý blok")
	assert_eq(_bridge_nodes(terrain, record.id).size(), 0, "Po uvolnění obou bloků most zmizel")
	terrain._build(right)
	terrain._build(left)
	assert_eq(_bridge_nodes(terrain, record.id).size(), 1, "Při návratu přes hranici vznikne jeden nový uzel")

	WorldTerrain.bridges = saved_bridges
	WorldTerrain.bridge_cells = saved_cells
	WorldTerrain._bridge_chunks = saved_chunks


func _check_house_sites(map_name: String) -> void:
	var grid := _grid(map_name)
	var houses := 0
	var above_warning := 0
	for z in grid.map_size.y:
		for x in grid.map_size.x:
			if grid.cell_char(x, z) != "\uE1A1":
				continue
			houses += 1
			var low := INF
			var high := -INF
			# Střed domu je (x + 0,5, z + 0,5). Čtverec o straně 9 m obsahuje 10 × 10 vrcholů.
			for vz in range(maxi(0, z - 4), mini(grid.map_size.y, z + 5) + 1):
				for vx in range(maxi(0, x - 4), mini(grid.map_size.x, x + 5) + 1):
					var height := grid.terrain_height(vx, vz)
					low = minf(low, height)
					high = maxf(high, height)
			var relief := high - low
			if relief > 1.5:
				above_warning += 1
			assert_lte(relief, 2.5, "%s: dům (%d, %d) má v okolí 9 × 9 m převýšení %.2f m"
				% [map_name, x, z, relief])
	assert_gt(houses, 0, "%s obsahuje domy" % map_name)
	gut.p("%s: %d z %d domů má v okolí převýšení nad 1,5 m" % [map_name, above_warning, houses])


func test_city_house_sites_are_level() -> void:
	_check_house_sites("city")


func test_citadel_house_sites_are_level() -> void:
	_check_house_sites("citadel")


func test_headers_city_house_sites_are_level() -> void:
	_check_house_sites("headers_city")

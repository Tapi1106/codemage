extends GutTest

const Overworld = preload("res://scripts/world/overworld_terrain.gd")
const Stream = preload("res://scripts/world/overworld_stream.gd")


func test_overworld_preserves_all_regions_inside_one_large_extent() -> void:
	var terrain := Overworld.new()
	assert_eq(terrain.sectors.size(), 17)
	assert_gte(terrain.bounds.x * terrain.bounds.y, terrain.source_area * 11)
	for sector in terrain.sectors:
		var rect: Rect2i = sector.rect
		assert_true(Rect2i(Vector2i.ZERO, terrain.bounds).encloses(rect))
		assert_false(terrain.tile_at(rect.get_center().x, rect.get_center().y) == " ")


func test_terrain_releases_sector_grids_with_last_chunk() -> void:
	var terrain := Overworld.new()
	var grids: Array[GridWorld] = []
	for sector in terrain.sectors:
		grids.append(sector.grid)
	var chunk := terrain.build_chunk(Vector2i(10, 5))
	terrain = null
	chunk.free()
	for grid in grids:
		assert_false(is_instance_valid(grid), "Po uvoln?n? ter?nu nesm? z?stat datov? mapa kraje.")


func test_neighboring_world_chunks_share_height_and_floor_collision() -> void:
	var terrain := Overworld.new()
	var left := terrain.build_chunk(Vector2i(10, 5))
	var right := terrain.build_chunk(Vector2i(11, 5))
	add_child_autofree(left)
	add_child_autofree(right)
	await wait_physics_frames(2)
	for z in range(1, Overworld.CHUNK):
		assert_almost_eq(left.height_at(Overworld.CHUNK, z), right.height_at(0, z), 0.0001)
	var point := Vector3(352.0, terrain.height_at(352, 166), 166.0)
	var ray := PhysicsRayQueryParameters3D.create(point + Vector3.UP, point - Vector3.UP)
	var hit := left.get_world_3d().direct_space_state.intersect_ray(ray)
	assert_false(hit.is_empty(), "the continuous terrain has a floor at the chunk seam")
	if not hit.is_empty():
		assert_almost_eq(hit.position.y, point.y, 0.001)


func test_stream_updates_terrain_without_replacing_the_actor_or_scene() -> void:
	var terrain := Overworld.new()
	var stream := Stream.new()
	var actor := Node3D.new()
	add_child_autofree(stream)
	stream.add_child(actor)
	actor.position = Vector3(351.75, 4, 166)
	stream.activate(terrain, actor)
	await wait_process_frames(6)
	var original_scene := get_tree().current_scene
	actor.position.x += 0.5
	await wait_process_frames(6)
	assert_same(stream.target, actor)
	assert_same(get_tree().current_scene, original_scene)
	assert_true(stream.chunks.has(Vector2i(10, 5)))
	assert_true(stream.chunks.has(Vector2i(11, 5)))

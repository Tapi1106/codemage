extends GutTest


func test_every_map_has_solid_borders_against_void() -> void:
	var files := DirAccess.get_files_at("res://data/maps")
	var checked := 0
	for file in files:
		if not file.ends_with(".txt") or file == "world.txt":
			continue   # D-223: jeden svět – okraje a uzavřenou divočinu hlídá tools/maps/world.py a test_one_world
		var map := GridWorld.new()
		map.load_file("res://data/maps/" + file)
		add_child(map)
		await wait_physics_frames(2)
		var space := map.get_world_3d().direct_space_state
		var gaps: Array = []
		for z in map.map_size.y:
			for x in map.map_size.x:
				if map.cell_char(x, z) == " ":
					continue
				for direction in [Vector2i.UP, Vector2i.DOWN, Vector2i.LEFT, Vector2i.RIGHT]:
					if map.cell_char(x + direction.x, z + direction.y) != " ":
						continue
					var center := Vector3(x + 0.5, 2.45, z + 0.5)
					var outside := center + Vector3(direction.x, 0.0, direction.y)
					var ray := PhysicsRayQueryParameters3D.create(center, outside, 1)
					if space.intersect_ray(ray).is_empty():
						gaps.append([x, z, direction])
					checked += 1
		assert_eq(gaps.size(), 0, file + " · mezery: " + str(gaps.slice(0, 5)))
		assert_eq(map.safe_spawn(Vector3(-10.0, 0.0, -10.0)), map.player_start, file)
		map.queue_free()
		await wait_process_frames(1)
	assert_gt(checked, 100, "test pokryl obvod herních map")

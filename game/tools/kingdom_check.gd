extends SceneTree
func _initialize() -> void:
	for name in ["city", "citadel", "headers_city"]:
		var map := GridWorld.new()
		map.load_text(FileAccess.get_file_as_string("res://data/maps/%s.txt" % name))
		map._map_name = name
		map._build_heights()
		var start := Vector2i(floori(map.player_start.x), floori(map.player_start.z))
		var seen := {start: true}
		var stack := [start]
		while not stack.is_empty():
			var c: Vector2i = stack.pop_back()
			for d in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
				var n: Vector2i = c + d
				if not seen.has(n) and map.is_walkable(n):
					seen[n] = true
					stack.append(n)
		var lost := []
		for item in map.chests + map.spawns:
			var cell := Vector2i(floori(item.pos.x), floori(item.pos.z))
			if not seen.has(cell):
				lost.append([item.get("kind", ""), cell, map.cell_char(cell.x, cell.y)])
		print(name, " lost ", lost)
		for z in map.map_size.y:
			for x in map.map_size.x:
				if map.cell_char(x, z) == "":
					var near := 0
					for dz in range(-14, 15):
						for dx in range(-14, 15):
							if seen.has(Vector2i(x + dx, z + dz)):
								near += 1
					print(name, " castle ", x, ",", z, " h ", map.height_at(x + 0.5, z + 0.5), " reach_near ", near)
		map.free()
	quit()

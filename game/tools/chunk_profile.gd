extends SceneTree
func _initialize() -> void:
	_run.call_deferred()
func _run() -> void:
	WorldTerrain.load_data()
	for key in [Vector2i(10, 7), Vector2i(11, 7), Vector2i(12, 7)]:
		var offset: Vector2i = key * 32
		var rows := PackedStringArray()
		var t0 := Time.get_ticks_usec()
		for z in 32:
			var row := ""
			for x in 32:
				row += WorldTerrain.tile_at(offset.x + x, offset.y + z)
			rows.append(row)
		var g := GridWorld.new()
		root.add_child(g)
		g.streamed_height = func(x: int, z: int): return WorldTerrain.vertex_height(offset.x + x, offset.y + z)
		g.streamed_tile = func(x: int, z: int): return WorldTerrain.tile_at(offset.x + x, offset.y + z)
		var t1 := Time.get_ticks_usec()
		g._read_rows("\n".join(rows))
		g._heights.resize(33 * 33)
		for z in 33:
			for x in 33:
				g._heights[z * 33 + x] = g.streamed_height.call(x, z)
		var t2 := Time.get_ticks_usec()
		g._body = StaticBody3D.new()
		g.add_child(g._body)
		g._build_ground()
		var t3 := Time.get_ticks_usec()
		var rr := RandomNumberGenerator.new()
		var tg := Time.get_ticks_usec()
		g._grass_tufts(rr)
		print("tufts %.1f" % ((Time.get_ticks_usec() - tg) / 1000.0))
		for z in 32:
			for x in 32:
				g._place(g._rows[z][x], x, z)
		var t4 := Time.get_ticks_usec()
		g._build_batches()
		var t5 := Time.get_ticks_usec()
		print("rows %.1f heights %.1f ground %.1f place %.1f batches %.1f" % [(t1-t0)/1000.0, (t2-t1)/1000.0, (t3-t2)/1000.0, (t4-t3)/1000.0, (t5-t4)/1000.0])
	quit()

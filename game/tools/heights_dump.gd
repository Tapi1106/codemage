extends SceneTree
## D-223: uloží výšky terénu každého regionu (jak je počítá GridWorld) pro skladbu světa.
## godot --headless --path game -s res://tools/heights_dump.gd -- <složka>
const Travel = preload("res://scripts/world/region_travel.gd")

func _initialize() -> void:
	var dir: String = OS.get_cmdline_user_args()[0]
	for name in Travel.MAPS:
		var grid := GridWorld.new()
		grid.prepare_terrain("res://data/maps/%s.txt" % name)
		var w := grid.map_size.x + 1
		var h := grid.map_size.y + 1
		var data := PackedByteArray()
		data.append_array("CMH1".to_ascii_buffer())
		data.resize(8 + w * h * 2)
		data.encode_u16(4, w)
		data.encode_u16(6, h)
		for z in h:
			for x in w:
				var v := grid._heights[z * w + x] if grid.has_relief() else 0.0
				data.encode_s16(8 + (z * w + x) * 2, clampi(roundi(v * 100.0), -32000, 32000))
		var f := FileAccess.open("%s/%s.heights" % [dir, name], FileAccess.WRITE)
		f.store_buffer(data)
		f.close()
		print(name, " ", w, "x", h, " relief=", grid.has_relief())
		grid.free()
	quit()

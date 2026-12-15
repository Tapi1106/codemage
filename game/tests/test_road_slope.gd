extends GutTest
## D-249: na cesty, dlažbu a mosty ve světě (world.txt + world.heights) jde vyjít – žádné pole nemá sklon přes ~31°
## (postava má floor_max_angle 45°). Hra skládá pole z trojúhelníků a-b-d a a-d-c (GridWorld.height_at).

const ROAD_CHARS := "=cspB"
const MAX_SLOPE := 0.60


func test_road_cells_are_climbable() -> void:
	var rows := FileAccess.get_file_as_string("res://data/maps/world.txt").strip_edges(false, true).split("\n")
	var data := FileAccess.get_file_as_bytes("res://data/maps/world.heights")
	assert_eq(data.slice(0, 4).get_string_from_ascii(), "CMH1")
	var stride := data.decode_u16(4)
	assert_eq(data.decode_u16(6), rows.size() + 1, "výšky odpovídají mapě")
	assert_eq(stride, rows[0].length() + 1)
	var checked := 0
	var worst := 0.0
	var steep: Array[Vector2i] = []
	for z in rows.size():
		var row: String = rows[z]
		for ch in ROAD_CHARS:
			var x := row.find(ch)
			while x >= 0:
				var a := _h(data, stride, x, z)
				var b := _h(data, stride, x + 1, z)
				var c := _h(data, stride, x, z + 1)
				var d := _h(data, stride, x + 1, z + 1)
				var slope := maxf(Vector2(b - a, d - b).length(), Vector2(d - c, c - a).length())
				worst = maxf(worst, slope)
				if slope > MAX_SLOPE and steep.size() < 5:
					steep.append(Vector2i(x, z))
				checked += 1
				x = row.find(ch, x + 1)
	assert_gt(checked, 60000, "cest a dlažby je ve světě hodně")
	assert_eq(steep, [] as Array[Vector2i], "nejstrmější pole cesty má sklon %.2f (limit %.2f)" % [worst, MAX_SLOPE])


func _h(data: PackedByteArray, stride: int, x: int, z: int) -> float:
	return data.decode_s16(8 + (z * stride + x) * 2) / 100.0

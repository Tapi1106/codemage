extends RefCounted
## A single coordinate space for the outdoor world. Only visible terrain chunks are built.

const Travel = preload("res://scripts/world/region_travel.gd")
const CHUNK := 32
const COLUMNS := 5
const ROWS := 4
const AREA_MULTIPLIER := 11.0
const ROAD_HALF_WIDTH := 2.8
const DARK_REGIONS := ["abyss", "core", "council_hall"]
const WOODED_REGIONS := ["village", "forest", "swamp", "warehouses"]

var bounds: Vector2i
var source_area := 0
var sectors: Array[Dictionary] = []
var _terrain := FastNoiseLite.new()
var _groves := FastNoiseLite.new()
var _roads := {}
var _spot_index := {}
var _hamlets: Array[Dictionary] = []
var _span := 0


func _init() -> void:
	_terrain.seed = 72919
	_terrain.frequency = 0.008
	_groves.seed = 38414
	_groves.frequency = 0.034
	var sources: Array[GridWorld] = []
	for name in Travel.MAPS:
		var grid := GridWorld.new()
		grid.prepare_terrain("res://data/maps/%s.txt" % name)
		source_area += grid.map_size.x * grid.map_size.y
		sources.append(grid)
	_span = CHUNK * ceili(sqrt(source_area * AREA_MULTIPLIER / (COLUMNS * ROWS)) / CHUNK)
	bounds = Vector2i(COLUMNS, ROWS) * _span
	for index in sources.size():
		_add_sector(index, sources[index])
	for index in range(sectors.size() - 1):
		var previous := sectors[index]
		var following := sectors[index + 1]
		var turn: bool = previous.slot.y != following.slot.y
		var eastward: bool = previous.slot.y % 2 == 0
		if turn:
			var outside: float = previous.rect.end.x + 14 if eastward else previous.rect.position.x - 14
			var a := _exit(previous, eastward)
			var b := _exit(following, eastward)
			_add_road([a, Vector2(outside, a.y), Vector2(outside, b.y), b])
		else:
			var a := _exit(previous, eastward)
			var b := _exit(following, not eastward)
			var span := b.x - a.x
			var bend := 12.0 if index % 2 == 0 else -12.0
			_add_road([a, a + Vector2(span * 0.22, 0), a.lerp(b, 0.5) + Vector2(0, bend),
				b - Vector2(span * 0.22, 0), b])
			if index in [0, 5, 9]:
				_add_hamlet(Vector2i(a.lerp(b, 0.5) + Vector2(0, bend + 13.0)), index)


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE:
		for sector in sectors:
			sector.grid.free()


func _add_sector(index: int, grid: GridWorld) -> void:
	@warning_ignore("integer_division")
	var row := index / COLUMNS
	var column := index % COLUMNS if row % 2 == 0 else COLUMNS - 1 - index % COLUMNS
	var slot := Vector2i(column, row)
	@warning_ignore("integer_division")
	var origin := slot * _span + (Vector2i(_span, _span) - grid.map_size) / 2
	var name: String = Travel.MAPS[index]
	var rect := Rect2i(origin, grid.map_size)
	var ends := [Vector2(4.5, grid.map_size.y * 0.44), Vector2(grid.map_size.x - 4.5, grid.map_size.y * 0.62)]
	for z in grid.map_size.y:
		for x in [4, grid.map_size.x - 5]:
			if grid.cell_char(x, z) in ["\ue190", "\ue191", "\ue192"]:
				ends[0 if x == 4 else 1] = Vector2(x + 0.5, z + 0.5)
	var sector := {"name": name, "grid": grid, "rect": rect, "slot": slot, "ends": ends}
	sectors.append(sector)
	_spot_index[slot] = sector


func _exit(sector: Dictionary, east: bool) -> Vector2:
	var endpoint: Vector2 = sector.ends[1 if east else 0]
	return Vector2(sector.rect.position) + endpoint


func _add_road(points: Array) -> void:
	for index in range(points.size() - 1):
		var a: Vector2 = points[index]
		var b: Vector2 = points[index + 1]
		var first := _chunk_for(a.min(b) - Vector2.ONE * 9.0)
		var last := _chunk_for(a.max(b) + Vector2.ONE * 9.0)
		for z in range(first.y, last.y + 1):
			for x in range(first.x, last.x + 1):
				var segments: Array = _roads.get_or_add(Vector2i(x, z), [])
				segments.append([a, b])


func _add_hamlet(center: Vector2i, variant: int) -> void:
	var garden := Rect2i(center + Vector2i(-16, -9), Vector2i(33, 25))
	var cells := {}
	for z in range(garden.position.y, garden.end.y):
		for x in range(garden.position.x, garden.end.x):
			var q := Vector2i(x, z) - center
			if abs(q.x) <= 1 or abs(q.y) <= 1 and abs(q.x) < 12:
				cells[Vector2i(x, z)] = "="
			elif q.y >= 7 and abs(q.x) in [5, 6, 8, 9, 11, 12, 14]:
				cells[Vector2i(x, z)] = "\ue199" if abs(q.x) <= 8 else "\ue19a"
	cells[center + Vector2i(2, 1)] = "O"
	var farms := [Vector2i(-9, -4), Vector2i(-5, 4), Vector2i(7, -5), Vector2i(11, 4)]
	if variant == 5:
		farms = [Vector2i(-12, -3), Vector2i(-7, -3), Vector2i(6, -3), Vector2i(12, -3), Vector2i(8, 5)]
	elif variant == 9:
		farms = [Vector2i(-11, 2), Vector2i(-6, -4), Vector2i(4, -4), Vector2i(9, 2)]
	for plot in farms:
		var at: Vector2i = center + plot
		for z in range(at.y - 1, at.y + 2):
			for x in range(at.x - 1, at.x + 2):
				cells[Vector2i(x, z)] = "h"
		cells[at] = "J" if variant == 9 and plot.x > 0 else "H"
		cells[at + Vector2i(2, 2)] = "z"
		for step in range(3):
			var fence_at := at + Vector2i(-1 + step, 3)
			if not cells.has(fence_at):
				cells[fence_at] = "|"
	for plot in [Vector2i(-3, 5), Vector2i(3, 5), Vector2i(-13, 6), Vector2i(13, 6)]:
		cells[center + plot] = "l" if abs(plot.x) == 3 else "T"
	for plot in [Vector2i(-3, 2), Vector2i(4, 3), Vector2i(-12, 6), Vector2i(12, 6)]:
		if not cells.has(center + plot):
			cells[center + plot] = "u" if abs(plot.x) < 10 else "y"
	_hamlets.append({"center": center, "bounds": garden, "cells": cells})


static func _chunk_for(p: Vector2) -> Vector2i:
	return Vector2i(floori(p.x / CHUNK), floori(p.y / CHUNK))


func _road_distance(p: Vector2) -> float:
	var best := INF
	for segment in _roads.get(_chunk_for(p), []):
		var closest := Geometry2D.get_closest_point_to_segment(p, segment[0], segment[1])
		best = minf(best, p.distance_to(closest))
	return best


func _sector(p: Vector2) -> Dictionary:
	return _spot_index.get(Vector2i(floori(p.x / _span), floori(p.y / _span)), {})


func _woodland(p: Vector2) -> float:
	var sample := p / float(_span) - Vector2.ONE * 0.5
	var base := Vector2i(sample.floor())
	var blend := sample - Vector2(base)
	var weights := Vector2(smoothstep(0.0, 1.0, blend.x), smoothstep(0.0, 1.0, blend.y))
	var top := lerpf(_woodland_at(base), _woodland_at(base + Vector2i.RIGHT), weights.x)
	var bottom := lerpf(_woodland_at(base + Vector2i.DOWN), _woodland_at(base + Vector2i.ONE), weights.x)
	return lerpf(top, bottom, weights.y)


func _woodland_at(slot: Vector2i) -> float:
	var cell: Dictionary = _spot_index.get(slot, {})
	return 1.0 if cell.get("name", "") in WOODED_REGIONS else 0.0


func _river_distance(p: Vector2) -> float:
	var centerline := float(_span * 2) + 32.0 * sin(p.x / 104.0) + 16.0 * sin(p.x / 39.0)
	return absf(p.y - centerline)


func tile_at(x: int, z: int) -> String:
	var p := Vector2(x + 0.5, z + 0.5)
	if not Rect2(Vector2.ZERO, Vector2(bounds)).has_point(p):
		return " "
	var sector := _sector(p)
	var road := _road_distance(p) < ROAD_HALF_WIDTH
	if not sector.is_empty() and sector.rect.has_point(Vector2i(x, z)):
		var local := Vector2i(x, z) - Vector2i(sector.rect.position)
		var grid: GridWorld = sector.grid
		var tile := grid.cell_char(local.x, local.y)
		if road:
			if tile in ["~", "B"]:
				return "B"
			if tile in ".,=csdkTYARr*_m" or tile in ["\ue190", "\ue191", "\ue192"]:
				return "="
		if GridWorld.GROUND.has(tile) or GridWorld.OBJECTS.has(tile) and tile not in ["P", "\ue183"]:
			return tile
		return grid.ground_char(local.x, local.y)
	if _river_distance(p) < 3.2:
		return "B" if road else "~"
	if road:
		return "="
	for hamlet in _hamlets:
		if hamlet.bounds.has_point(Vector2i(x, z)):
			return hamlet.cells.get(Vector2i(x, z), ",")
	var ground := _groves.get_noise_2d(x, z)
	var cover := _terrain.get_noise_2d(x, z)
	var near: String = sector.get("name", "")
	var distribution := posmod(hash(Vector2i(x, z)), 4093)
	if near in DARK_REGIONS and ground > 0.53 and distribution % 29 == 0:
		return "X"
	var woodland := _woodland(p)
	if ground + cover * 0.35 > lerpf(0.32, 0.15, woodland) and distribution % 11 == 0:
		return "Y" if float(distribution % 101) < woodland * 90.0 else "T"
	if cover > 0.42 and distribution % 21 == 0:
		return "r"
	return "," if ground > -0.02 else "."


func height_at(x: int, z: int) -> float:
	var p := Vector2(x, z)
	var road := _road_distance(p)
	var relief := (_terrain.get_noise_2d(x, z) + 1.0) * 7.0
	relief += _groves.get_noise_2d(x, z) * 1.4
	for hamlet in _hamlets:
		var distance := p.distance_to(Vector2(hamlet.center))
		if distance < 34.0:
			var center: Vector2i = hamlet.center
			var elevation := (_terrain.get_noise_2d(center.x, center.y) + 1.0) * 7.0
			relief = lerpf(elevation, relief, smoothstep(13.0, 34.0, distance))
			break
	var sector := _sector(p)
	if not sector.is_empty():
		var local: Vector2 = p - Vector2(sector.rect.position)
		var size := Vector2(sector.rect.size)
		var outside := (p - p.clamp(Vector2(sector.rect.position), Vector2(sector.rect.end))).length()
		var grid: GridWorld = sector.grid
		if outside == 0.0:
			return grid.height_at(local.x, local.y)
		var edge := local.clamp(Vector2.ZERO, size)
		var boundary := grid.height_at(edge.x, edge.y)
		var rise := smoothstep(0.0, 40.0, outside)
		var road_grade := lerpf(0.66, 1.0, smoothstep(ROAD_HALF_WIDTH, 7.0, road))
		relief = lerpf(boundary, relief, rise * road_grade)
	elif road < 7.0:
		relief *= lerpf(0.66, 1.0, smoothstep(ROAD_HALF_WIDTH, 7.0, road))
	return lerpf(2.0, relief, smoothstep(5.5, 28.0, _river_distance(p)))


func build_chunk(key: Vector2i) -> GridWorld:
	var offset := key * CHUNK
	var rows := PackedStringArray()
	for z in CHUNK:
		var row := ""
		for x in CHUNK:
			row += tile_at(offset.x + x, offset.y + z)
		rows.append(row)
	var grid := GridWorld.new()
	grid.position = Vector3(offset.x, 0.0, offset.y)
	grid.streamed_castle_style = {"citadel": 1, "headers_city": 2}.get(_sector(Vector2(offset) + Vector2.ONE * (CHUNK * 0.5)).get("name", ""), 0)
	grid.streamed_height = func(x: int, z: int): return height_at(offset.x + x, offset.y + z)
	grid.streamed_tile = func(x: int, z: int): return tile_at(offset.x + x, offset.y + z)
	grid.load_text("\n".join(rows))
	return grid

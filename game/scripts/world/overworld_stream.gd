extends Node3D
## Keeps a bounded number of collidable chunks resident in the same scene.

const Terrain = preload("res://scripts/world/overworld_terrain.gd")
const KEEP_RADIUS := 4
const PREFETCH_RADIUS := 3

var terrain: Terrain
var target: Node3D
var chunks := {}
var _center := Vector2i(-100, -100)
var _queue: Array[Vector2i] = []


func activate(p_terrain: Terrain, p_target: Node3D) -> void:
	terrain = p_terrain
	target = p_target
	update_window()
	_build(_center)
	_queue.erase(_center)


func _process(_delta: float) -> void:
	if not is_instance_valid(target):
		return
	update_window()
	if not _queue.is_empty():
		_build(_queue.pop_front())


func update_window() -> void:
	var center := Terrain._chunk_for(Vector2(target.position.x, target.position.z))
	if center == _center:
		return
	_center = center
	_queue.clear()
	for z in range(center.y - PREFETCH_RADIUS, center.y + PREFETCH_RADIUS + 1):
		for x in range(center.x - PREFETCH_RADIUS, center.x + PREFETCH_RADIUS + 1):
			var key := Vector2i(x, z)
			if not chunks.has(key) and Rect2i(Vector2i.ZERO, terrain.bounds / Terrain.CHUNK).has_point(key):
				_queue.append(key)
	_queue.sort_custom(func(a: Vector2i, b: Vector2i): return a.distance_squared_to(center) < b.distance_squared_to(center))
	for key in chunks.keys():
		if (key - center).abs().x > KEEP_RADIUS or (key - center).abs().y > KEEP_RADIUS:
			chunks[key].queue_free()
			chunks.erase(key)


func _build(key: Vector2i) -> void:
	if chunks.has(key):
		return
	var chunk := terrain.build_chunk(key)
	add_child(chunk)
	chunks[key] = chunk

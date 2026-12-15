extends SceneTree
## Offline capture. Run through tools/art/build_menu_flythrough.py.

const FRAMES := 156
const SIZE := Vector2i(832, 468)
const SUBJECTS := {
	"village": Vector2(19, 16), "forest": Vector2(61, 34),
	"mountains": Vector2(68, 46), "city": Vector2(64, 117),
	"swamp": Vector2(88, 34), "abyss": Vector2(26, 13),
	"citadel": Vector2(57, 119), "tower": Vector2(21, 14),
	"core": Vector2(23, 14), "compiler_gate": Vector2(26, 13),
	"headers_city": Vector2(72, 119), "warehouses": Vector2(23, 16),
	"memory_forge": Vector2(24, 15), "court": Vector2(24, 17),
	"tool_workshop": Vector2(22, 14), "academy": Vector2(22, 17),
	"council_hall": Vector2(19, 14),
}


func _initialize() -> void:
	await process_frame
	var folder := OS.get_cmdline_user_args()[0]
	root.size = SIZE
	root.get_node("GameState").new_game()
	root.get_node("Quests").states["r1_boss"] = "done"
	var travel: Script = load("res://scripts/world/region_travel.gd")
	for index in travel.MAPS.size():
		var region: String = travel.MAPS[index]
		if not await _capture(folder, region, index):
			quit(1)
			return
	quit()


func _capture(folder: String, region: String, index: int) -> bool:
	var scene: Node = load("res://scenes/main/" + region + ".tscn").instantiate()
	scene.process_mode = Node.PROCESS_MODE_DISABLED
	root.add_child(scene)
	await process_frame
	if not is_instance_valid(scene.hud):
		push_error("Region did not initialize: " + region)
		return false
	for child in scene.get_children():
		if child is CanvasLayer:
			child.hide()
	for tag in scene.find_children("*", "NameTag", true, false):
		tag.hide()
	scene.player.hide()

	var point: Vector2 = SUBJECTS[region]
	var ground: Vector3 = scene.world.grounded(Vector3(point.x, 0, point.y))
	var target := ground + Vector3.UP * 1.4
	var camera: Camera3D = scene.camera
	camera.fov = 52.0
	camera.h_offset = -3.1
	var heading := 0.82 if index % 2 == 0 else -0.75
	var frame_file := FileAccess.open(folder.path_join(region + ".rgb"), FileAccess.WRITE)
	if frame_file == null:
		push_error("Cannot open capture for " + region)
		return false
	for frame in FRAMES:
		var progress := float(frame) / float(FRAMES - 1)
		var angle := heading + lerpf(-0.23, 0.23, progress)
		var orbit := Vector3(sin(angle), 0.0, cos(angle)) * lerpf(19.0, 15.0, progress)
		camera.global_position = ground + orbit + Vector3.UP * lerpf(9.5, 7.5, progress)
		camera.look_at(target)
		await RenderingServer.frame_post_draw
		var image := root.get_texture().get_image()
		if image.get_size() != SIZE:
			push_error("Unexpected capture size: " + str(image.get_size()))
			return false
		image.convert(Image.FORMAT_RGB8)
		if not frame_file.store_buffer(image.get_data()):
			push_error("Cannot write capture frame for " + region)
			return false
	frame_file.close()
	print("Captured ", region)
	scene.queue_free()
	paused = false
	await process_frame
	return true

extends SceneTree
## Screenshoty regionů: vesnice, les, aréna bosse.
## godot --path game --resolution 1920x1080 -s res://tools/region_shots.gd -- <složka>

func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)
	print("saved ", path)


func _scene(path: String, out: String, pos = null, frames := 50) -> void:
	var s = load(path).instantiate()
	root.add_child(s)
	await process_frame
	if pos != null:
		s.player.global_position = pos
		s.camera.snap_to_target()
	for i in frames:
		await process_frame
	await _shot(out)
	s.queue_free()
	await process_frame


func _initialize() -> void:
	var d: String = OS.get_cmdline_user_args()[0]
	await _scene("res://scenes/main/village.tscn", d + "/village.png", Vector3(21.5, 0, 18.5))
	await _scene("res://scenes/main/village.tscn", d + "/village_bridge.png", Vector3(32.5, 0, 18.5))
	await _scene("res://scenes/main/forest.tscn", d + "/forest.png", Vector3(20.5, 0, 17.5))
	await _scene("res://scenes/main/boss_r1.tscn", d + "/boss.png", Vector3(10.5, 0, 11.5))
	quit()

extends SceneTree
## Snímky regionů a hlavního menu pro revizi (D-194).

func _shot(p: String) -> void:
	for i in 10:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(p)
	print("saved ", p)


func _initialize() -> void:
	var d: String = OS.get_cmdline_user_args()[0]
	await process_frame
	var gs = root.get_node("GameState")
	var menu = load("res://scenes/main/main_menu.tscn").instantiate()
	root.add_child(menu)
	await _shot(d + "/00_menu.png")
	menu.queue_free()
	gs.new_game()
	gs.level = 6
	for scene in ["prologue", "village", "forest", "mountains", "city", "swamp", "tower", "citadel", "abyss", "core", "memory_forge"]:
		var path := "res://scenes/main/%s.tscn" % scene
		if not ResourceLoader.exists(path):
			continue
		var g = load(path).instantiate()
		root.add_child(g)
		for i in 30:
			await process_frame
		await _shot(d + "/%s.png" % scene)
		g.queue_free()
		await process_frame
	quit()

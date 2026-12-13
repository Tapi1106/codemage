extends SceneTree
## D-194: vykreslí pozadí hlavního menu z vesnice (bez HUD). godot --path game --resolution 1920x1080 -s res://tools/menu_bg.gd -- <png>
func _initialize() -> void:
	var out: String = OS.get_cmdline_user_args()[0]
	await process_frame
	root.get_node("GameState").new_game()
	var g = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(g)
	for i in 30:
		await process_frame
	g.hud.visible = false
	for c in g.get_children():
		if c is CanvasLayer:
			c.visible = false
	for tag in g.find_children("*", "NameTag", true, false):
		tag.visible = false
	var cam: Camera3D = g.camera
	cam.set_process(false)
	var p: Vector3 = g.player.global_position
	cam.fov = 50
	cam.global_position = p + Vector3(-9.0, 6.5, 11.0)
	cam.look_at(p + Vector3(2.5, 0.8, -2.0))
	for i in 20:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out)
	print("saved ", out)
	quit()

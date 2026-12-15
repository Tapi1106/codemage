extends SceneTree
## Letecké snímky map (kontrola měst a krajiny). -- <složka> <scéna> [<scéna> ...]
func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var d: String = args[0]
	await process_frame
	var gs = root.get_node("GameState")
	gs.new_game()
	root.get_node("Quests").states["r1_boss"] = "done"
	for scene in args.slice(1):
		var g = load("res://scenes/main/%s.tscn" % scene).instantiate()
		root.add_child(g)
		for i in 20:
			await process_frame
		g.hud.visible = false
		for c in g.get_children():
			if c is CanvasLayer:
				c.visible = false
		var cam: Camera3D = g.camera
		cam.set_process(false)
		cam.far = 700.0
		var size: Vector2 = Vector2(g.world.map_size)
		var mid := Vector3(size.x * 0.5, 0, size.y * 0.5)
		var shots := [
			[mid + Vector3(0, size.length() * 0.55, size.y * 0.62), mid, 55.0],
			[mid + Vector3(-size.x * 0.55, 45, size.y * 0.55), mid + Vector3(0, 0, size.y * 0.1), 50.0],
			[g.player.global_position + Vector3(8, 11, 14), g.player.global_position, 55.0],
		]
		for k in shots.size():
			cam.fov = shots[k][2]
			cam.global_position = shots[k][0]
			cam.look_at(shots[k][1])
			for i in 8:
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/%s_%d.png" % [d, scene, k])
		g.queue_free()
		await process_frame
	quit()

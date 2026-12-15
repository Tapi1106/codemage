extends SceneTree
## D-223: snímky jednoho světa – hráč u vstupu, pohled ze silnice, výhledy na království. -- <složka>
func _initialize() -> void:
	var d: String = OS.get_cmdline_user_args()[0]
	await process_frame
	var gs = root.get_node("GameState")
	gs.new_game()
	root.get_node("Quests").states["r1_boss"] = "done"
	# [region, místní bod hráče, posun kamery od hráče, cíl pohledu od hráče]
	var shots := [
		["village", Vector3(70, 0, 60), Vector3(-9, 9, 14), Vector3(0, 1, 0)],
		["village", Vector3(160, 0, 62), Vector3(-14, 7, 6), Vector3(30, 2, 0)],
		["city", Vector3(-30, 0, 59), Vector3(-6, 14, 10), Vector3(120, 0, 120)],
		["city", Vector3(-12, 0, 59), Vector3(-12, 5, 0), Vector3(30, 3, 10)],
		["city", Vector3(128, 0, 40), Vector3(0, 60, -60), Vector3(0, 0, 120)],
		["citadel", Vector3(128, 0, 60), Vector3(0, 70, -50), Vector3(0, 10, 150)],
		["headers_city", Vector3(128, 0, 60), Vector3(-40, 60, -40), Vector3(0, 0, 150)],
		["forest", Vector3(60, 0, 50), Vector3(-8, 8, 12), Vector3(0, 1, 0)],
	]
	var k := 0
	for shot in shots:
		gs.pending_world_sector = shot[0]
		gs.pending_spawn = shot[1]
		var g = load("res://scenes/main/world.tscn").instantiate()
		root.add_child(g)
		g.player.set_physics_process(false)
		for i in 90:
			await process_frame
		print(shot[0], " -> ", g.scene_path, " label ", load("res://scripts/world/region_travel.gd").label_for(g.scene_path), " region ", g.region)
		for c in g.get_children():
			if c is CanvasLayer:
				c.visible = false
		g.ui.visible = false
		var cam: Camera3D = g.camera
		cam.set_process(false)
		cam.fov = 60.0
		var p: Vector3 = g.player.global_position
		cam.global_position = p + shot[2]
		cam.look_at(p + shot[3])
		for i in 8:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/world_%d_%s.png" % [d, k, shot[0]])
		k += 1
		root.get_node("GameState").get_tree().call_group("world_terrain", "detach")
		g.queue_free()
		await process_frame
	quit()

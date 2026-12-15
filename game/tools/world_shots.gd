extends SceneTree
## D-223: snímky jednoho světa – hráč u vstupu, pohled ze silnice, výhledy na království. -- <složka>
func _initialize() -> void:
	var d: String = OS.get_cmdline_user_args()[0]
	await process_frame
	var gs = root.get_node("GameState")
	gs.new_game()
	root.get_node("Quests").states["r1_boss"] = "done"
	# [region, místní bod hráče, posun kamery od hráče, cíl pohledu od hráče]
	WorldTerrain.load_data()
	var shots := [
		["council_hall", Vector3(-60, 0, 80), Vector3(-6, 4, 9), Vector3(40, 2, -40)],
		["village", Vector3(170, 0, 80), Vector3(-5, 6, 10), Vector3(60, 0, -60)],
		["city", Vector3(160, 0, 330), Vector3(-6, 9, 12), Vector3(0, 0, -150)],
		["mountains", Vector3(140, 0, 60), Vector3(-6, 8, 10), Vector3(80, 10, -40)],
		["court", Vector3(-50, 0, 48), Vector3(-6, 5, 9), Vector3(80, 0, 0)],
		["headers_city", Vector3(-40, 0, 150), Vector3(-8, 10, 10), Vector3(120, 0, 0)],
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

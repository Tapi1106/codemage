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
		["village", Vector3(70, 0, 60), Vector3(-9, 9, 14), Vector3(0, 1, 0)],
		["village", Vector3(160, 0, 62), Vector3(-14, 8, 10), Vector3(40, 2, -20)],
		["city", Vector3(-40, 0, 59), Vector3(-10, 16, 10), Vector3(120, 0, 120)],
		["citadel", Vector3(128, 0, 60), Vector3(0, 70, -50), Vector3(0, 10, 150)],
	]
	# tábor, osada a úkol v přírodě
	var seen := {}
	for entry in WorldTerrain.meta.wild:
		if entry.type in ["pack", "npc", "quest"] and not seen.has(entry.type):
			seen[entry.type] = true
			var s: Dictionary = WorldTerrain.sectors()[int(entry.sector)]
			var local := Vector3(entry.pos[0] - s.origin[0], 0, entry.pos[1] - s.origin[1])
			shots.append([s.name, local + Vector3(0, 0, 6), Vector3(-10, 10, 14), Vector3(0, 1, -6)])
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

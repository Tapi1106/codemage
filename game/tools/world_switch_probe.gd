extends SceneTree
func _initialize() -> void:
	_run.call_deferred()
func _run() -> void:
	var gs = root.get_node("GameState")
	gs.new_game()
	root.get_node("Quests").states["r1_boss"] = "done"
	gs.pending_world_sector = "village"
	gs.pending_spawn = Vector3(150, 0, 62)
	change_scene_to_file("res://scenes/main/world.tscn")
	await process_frame
	await process_frame
	var g = current_scene
	print("start ", g.scene_path, " pos ", g.player.global_position, " chunks ", g.terrain.chunks.size())
	var forest: Dictionary = WorldTerrain.sector_named("forest")
	var target: Vector3 = Vector3(forest.origin[0] - 12.0, 0, forest.origin[1] + 41.5) - g.sector_origin
	var terrain = g.terrain
	g.player.global_position = Vector3(target.x, g.world.height_at(target.x, target.z) + 0.2, target.z)
	var t0 := Time.get_ticks_msec()
	for i in 60:
		await process_frame
		if current_scene != g and current_scene != null and current_scene.get("scene_path") == "res://scenes/main/forest.tscn":
			break
	var h = current_scene
	print("switched in ", Time.get_ticks_msec() - t0, " ms to ", h.scene_path, " same terrain ", h.terrain == terrain, " chunks ", h.terrain.chunks.size(), " player ", h.player.global_position + h.sector_origin, " region ", gs.region)
	quit()

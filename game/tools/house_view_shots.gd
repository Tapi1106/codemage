extends SceneTree
## D-248: pohled z první osoby těsně u domu ve Městě Funkcí.
## godot --path game --resolution 1280x720 -s res://tools/house_view_shots.gd -- <složka> [značka]
func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var d: String = args[0]
	var tag: String = args[1] if args.size() > 1 else "shot"
	await process_frame
	var gs = root.get_node("GameState")
	gs.new_game()
	root.get_node("Quests").states["r1_boss"] = "done"
	root.get_node("Settings").first_person = true
	WorldTerrain.load_data()
	gs.pending_world_sector = "city"
	gs.pending_spawn = Vector3(160, 0, 330)
	var g = load("res://scenes/main/world.tscn").instantiate()
	root.add_child(g)
	for i in 90:
		await process_frame
	var t = g.terrain
	var pl = g.player
	pl.set_physics_process(false)
	t.ensure_around(t.world_position(pl), 3)
	var found := []
	for key in t.chunks:
		var grid: GridWorld = t.chunks[key]
		for model in grid._batches:
			if model.begins_with("khouse") or model.begins_with("town_house"):
				for cell in grid._batches[model]:
					for xf in grid._batches[model][cell]:
						found.append([model, Transform3D(xf.basis, xf.origin + grid.position)])
		for n in grid.get_children():
			if str(n.name).begins_with("town_house") or str(n.scene_file_path).find("town_house") >= 0:
				found.append([n.name, Transform3D(n.transform.basis, n.position + grid.position)])
	print("houses ", found.size())
	var p: Vector3 = t.world_position(pl)
	found.sort_custom(func(a, b): return a[1].origin.distance_to(p) < b[1].origin.distance_to(p))
	for k in 5:
		var h: Transform3D = found[k][1]
		print(found[k][0], " at ", h.origin, " yaw ", rad_to_deg(h.basis.get_euler().y), " dist ", h.origin.distance_to(p))
	# nejprudší svahy mezi nejbližšími domy; hráč stojí na nižší straně těsně u kolize
	var steep := []
	for k in found.size():
		var o: Vector3 = found[k][1].origin
		var lo := 1e9
		var hi := -1e9
		for dx in [-1.7, 0.0, 1.7]:
			for dz in [-1.7, 0.0, 1.7]:
				var y := WorldTerrain.height(o.x + dx, o.z + dz)
				lo = minf(lo, y)
				hi = maxf(hi, y)
		steep.append([hi - lo, found[k]])
	steep.sort_custom(func(a, b): return a[0] > b[0])
	for k in 3:
		var h: Transform3D = steep[k][1][1]
		var best_dir := Vector3.ZERO
		var best_y := 1e9
		for ang in [0.0, 90.0, 180.0, 270.0]:
			var dir := Vector3(sin(deg_to_rad(ang)), 0, cos(deg_to_rad(ang)))
			var y := WorldTerrain.height(h.origin.x + dir.x * 1.9, h.origin.z + dir.z * 1.9)
			if y < best_y:
				best_y = y
				best_dir = dir
		var pos: Vector3 = h.origin + best_dir * 1.9
		pos.y = best_y
		print("shot ", k, " ", steep[k][1][0], " slope ", steep[k][0], " at ", h.origin, " player ", pos)
		pl.global_position = pos + t.global_position
		pl.velocity = Vector3.ZERO
		var yaw := rad_to_deg(atan2(best_dir.x, best_dir.z))
		for pitch in [10.0, 50.0]:
			g.camera.yaw_degrees = yaw
			g.camera._target_yaw = yaw
			g.camera._eye_pitch = pitch
			for c in g.get_children():
				if c is CanvasLayer:
					c.visible = false
			g.ui.visible = false
			for i in 8:
				await process_frame
			await RenderingServer.frame_post_draw
			root.get_texture().get_image().save_png("%s/%s_%d_p%d.png" % [d, tag, k, int(pitch)])
	quit()

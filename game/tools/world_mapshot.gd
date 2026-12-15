extends SceneTree
## D-231: snímek mapy regionu ve hře (okno mapy) v jednom světě. -- <složka> <region> <x> <z>
func _initialize() -> void:
	var a := OS.get_cmdline_user_args()
	await process_frame
	var gs = root.get_node("GameState")
	gs.new_game()
	gs.pending_world_sector = a[1]
	gs.pending_spawn = Vector3(float(a[2]), 0, float(a[3]))
	var g = load("res://scenes/main/world.tscn").instantiate()
	root.add_child(g)
	current_scene = g
	for i in 60:
		await process_frame
	g.region_map.open()
	for i in 20:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png("%s/map_%s.png" % [a[0], a[1]])
	var tabs: Array = g.region_map.find_children("*", "TabContainer", true, false)
	if not tabs.is_empty():
		tabs[0].current_tab = 1
		for i in 20:
			await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/atlas_%s.png" % [a[0], a[1]])
	quit()

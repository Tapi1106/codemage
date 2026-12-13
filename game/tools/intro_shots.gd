extends SceneTree
## D-190: snímky cinematicu příchodu bosse v daných časech.
## godot --path game --resolution 1280x720 -s res://tools/intro_shots.gd -- <složka> <aréna> [first_person]

const TIMES := [0.4, 1.8, 3.0, 3.6, 4.3, 5.0, 6.4, 7.6]


func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)
	print("saved ", path)


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var out: String = args[0]
	var arena: String = args[1]
	var fp := args.size() > 2 and args[2] == "first_person"
	await process_frame
	var settings = root.get_node("Settings")
	settings.first_person = fp
	var flags: Array = root.get_node("GameState").flags
	flags.erase("boss_intro:" + arena)
	var g = load("res://scenes/main/%s.tscn" % arena).instantiate()
	root.add_child(g)
	# hra si cinematic spustí sama (current_scene je v nástroji prázdná) – řídíme ho ručně po krocích
	var c = g.cinematic
	c.set_process(false)
	if fp:
		g._set_camera_perspective(true)
	var step := 1.0 / 30.0
	var t := 0.0
	for when in TIMES:
		while t < when and is_instance_valid(c) and not c.done:
			c.advance(step)
			t += step
		for i in 3:
			await process_frame
		await _shot("%s/%s%s_%04.1f.png" % [out, arena, "_fp" if fp else "", when])
	quit()

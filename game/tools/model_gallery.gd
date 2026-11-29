extends SceneTree
## Galerie všech low-poly modelů (vizuální kontrola generátoru tools/art/models.py).
## godot --path game --resolution 1920x1080 -s res://tools/model_gallery.gd -- <výstup.png> [filtr]

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var filter: String = args[1] if args.size() > 1 else ""
	var root3d := Node3D.new()
	root.add_child(root3d)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#a8643c")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#7a6e98")
	env.ambient_light_energy = 0.3
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	var we := WorldEnvironment.new()
	we.environment = env
	root3d.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-35, -45, 0)
	sun.light_color = Color("#ffd29a")
	sun.shadow_enabled = true
	root3d.add_child(sun)
	RenderingServer.global_shader_parameter_set("camera_pos", Vector3(0, -100, 0))
	RenderingServer.global_shader_parameter_set("player_pos", Vector3(0, -100, 0))
	var names: Array = []
	for f in DirAccess.get_files_at("res://assets/models"):
		if f.ends_with(".glb") and (filter == "" or f.contains(filter)):
			names.append(f.get_basename())
	names.sort()
	var cols := mini(5, names.size())
	for i in names.size():
		var n: Node3D = Visual.model(names[i])
		n.position = Vector3((i % cols) * 4.5, 0, (i / cols) * 5.0)
		root3d.add_child(n)
		var label := Label3D.new()
		label.text = names[i]
		label.font_size = 48
		label.pixel_size = 0.005
		label.position = n.position + Vector3(0, -0.1, 1.9)
		label.rotation_degrees.x = -60
		root3d.add_child(label)
	var rows := ceili(names.size() / float(cols))
	var cam := Camera3D.new()
	cam.fov = 40
	root3d.add_child(cam)
	var center := Vector3((cols - 1) * 4.5 / 2.0, 0, (rows - 1) * 5.0 / 2.0)
	var span := maxf(float(mini(cols, names.size())) * 4.5, rows * 5.0)
	cam.look_at_from_position(center + Vector3(0, span * 0.55 + 2.0, span * 0.75 + 3.0), center + Vector3(0, 1, 0), Vector3.UP)
	cam.current = true
	for i in 10:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(args[0])
	quit()

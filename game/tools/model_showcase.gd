extends SceneTree
## Ukázka modelů v řadě (kontrola nových modelů). -- <png> <model> [<model> ...]
func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var out: String = args[0]
	var names := args.slice(1)
	await process_frame
	var world := Node3D.new()
	root.add_child(world)
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color("#8fb3d0")
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("#d8dce6")
	env.ambient_light_energy = 0.55
	var we := WorldEnvironment.new()
	we.environment = env
	world.add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-42, -35, 0)
	sun.light_energy = 1.2
	sun.shadow_enabled = true
	world.add_child(sun)
	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(400, 400)
	ground.mesh = plane
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color("#6f9a4a")
	ground.material_override = gm
	world.add_child(ground)
	var x := 0.0
	var widest := 0.0
	var spans := []
	for n in names:
		var node := Visual.model(n)
		var box := AABB()
		var first := true
		world.add_child(node)
		for mi in node.find_children("*", "MeshInstance3D", true, false):
			var b: AABB = mi.global_transform * mi.get_aabb()
			box = b if first else box.merge(b)
			first = false
		x += box.size.x * 0.5 + 1.0
		node.position.x = x
		x += box.size.x * 0.5 + 1.0
		widest = maxf(widest, maxf(box.size.y, box.size.z))
	var cam := Camera3D.new()
	world.add_child(cam)
	cam.fov = 40
	var center := Vector3(x * 0.5, widest * 0.35, 0)
	var dist := maxf(x * 0.75, widest * 2.2)
	cam.position = center + Vector3(0, dist * 0.45, dist)
	cam.look_at(center)
	cam.far = 1000
	cam.current = true
	for i in 8:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out)
	quit()

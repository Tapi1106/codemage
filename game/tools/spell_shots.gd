extends SceneTree
## D-176: snímky nového vzhledu kouzel – 9 elementů v letu a animace sesílání (xvfb).

func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)


func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	await process_frame
	var v: Node = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(v)
	await create_timer(0.8).timeout
	var proj_script = load("res://scripts/combat/projectile.gd")
	var look = load("res://scripts/combat/spell_look.gd")
	var p: Node3D = v.player
	var base := p.global_position
	for e in 9:
		var pos := base + Vector3(-5.6 + e * 1.4, 0.6, 1.6)
		var proj = proj_script.spawn(p.get_parent(), p, pos, Vector3(0, 0, 0.01), 1, e, "player")
		proj.set("_speed", 0.05)
	await create_timer(0.35).timeout
	await _shot(out_dir + "/elements.png")
	look.cast_flourish(p, 1, "ancient", 0.6)
	await create_timer(0.3).timeout
	await _shot(out_dir + "/cast_ancient.png")
	await create_timer(1.2).timeout
	look.cast_flourish(p, 2, "reflex")
	await create_timer(0.15).timeout
	await _shot(out_dir + "/cast_reflex.png")
	quit()

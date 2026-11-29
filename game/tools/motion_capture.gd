extends SceneTree
## Nahraje sekvenci snímků low-res viewportu, zatímco hráč jde doprava a dolů.
## Slouží k ověření, že se statické pixely při pohybu kamery posouvají jen o celé pixely.
## godot --path game -s res://tools/motion_capture.gd -- <výstupní složka> [--no-snap]

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var out_dir: String = args[0]
	DirAccess.make_dir_recursive_absolute(out_dir)
	var game: Node = load("res://scenes/main/game.tscn").instantiate()
	root.add_child(game)
	for i in 10:
		await process_frame
	Input.action_press("move_right")
	Input.action_press("move_down")
	for i in 80:
		await process_frame
		if i < 40:
			await RenderingServer.frame_post_draw
			var img: Image = game.pixel_view.viewport.get_texture().get_image()
			img.save_png("%s/f_%03d.png" % [out_dir, i])
			var cam: PixelCamera = game.camera
			print("frame %d cam=%s sub=%s" % [i, cam.global_position, cam.subpixel_offset])
	Input.action_release("move_right")
	Input.action_release("move_down")
	game.queue_free()
	await process_frame
	quit()

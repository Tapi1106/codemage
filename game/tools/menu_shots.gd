extends SceneTree
## D-174: snímek hlavního menu a panelu Uložené hry (xvfb).

func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)


func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	await process_frame
	var menu: Node = load("res://scenes/main/main_menu.tscn").instantiate()
	root.add_child(menu)
	await create_timer(0.4).timeout
	await _shot(out_dir + "/menu.png")
	menu.saves_button.pressed.emit()
	await create_timer(0.3).timeout
	await _shot(out_dir + "/saves.png")
	quit()

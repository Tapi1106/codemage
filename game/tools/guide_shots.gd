extends SceneTree
## D-168: snímky rozšířené příručky a nastavení obtížnosti (xvfb).

func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)


func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	var v: Node = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(v)
	await create_timer(0.6).timeout
	v.guide_book.open()
	for title in ["Ovládání", "Úkoly a učení", "Pokročilé a 2. dějství"]:
		var i: int = v.guide_book._chapters.find_custom(func(c): return c.title_cs == title)
		v.guide_book._buttons[i].pressed.emit()
		await create_timer(0.3).timeout
		await _shot(out_dir + "/guide_%d.png" % i)
	v.guide_book.close()
	v.pause_menu.open()
	v.pause_menu.pages.open("settings")
	await create_timer(0.4).timeout
	await _shot(out_dir + "/settings.png")
	quit()

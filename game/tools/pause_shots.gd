extends SceneTree
## Snímky pauzy: nastavení s rozbaleným výběrem písma a ovládání (xvfb).

func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)


func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	var v: Node = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(v)
	await create_timer(0.6).timeout
	v.pause_menu.open()
	v.pause_menu.pages.open("settings")
	await create_timer(0.4).timeout
	await _shot(out_dir + "/settings.png")
	var pick: OptionButton = v.pause_menu.settings_panel.find_child("editor_font_size", true, false)
	pick.show_popup()
	await create_timer(0.3).timeout
	await _shot(out_dir + "/font_popup.png")
	pick.get_popup().hide()
	v.pause_menu.pages.open("keys")
	await create_timer(0.4).timeout
	await _shot(out_dir + "/keyboard.png")
	quit()

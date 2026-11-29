extends SceneTree
## Demo M5: boss sešle kouzlo, hráč ho hackne (target = caster), kouzlo se odrazí do bosse.

func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	var game: Node = load("res://scenes/main/boss_r1.tscn").instantiate()
	root.add_child(game)
	print("start")
	await create_timer(2.8).timeout
	print("waited, boss=", game.boss, " target=", game.boss.target, " hackables=", game.get_tree().get_nodes_in_group("hackable").size())
	var p = null
	while p == null:
		await process_frame
		var list := game.get_tree().get_nodes_in_group("hackable")
		if not list.is_empty():
			p = list[0]
	await create_timer(0.6).timeout
	game.hack_system.start(p)
	var code: String = game.hack_editor.code_panel.get_code().replace("s.target = target;", "s.target = caster;")
	game.hack_editor.code_panel.set_code(code)
	for i in 4: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out_dir + "/hack.png")
	var r: Dictionary = game.hack_editor.submit()
	print("hack: ", r)
	await create_timer(0.5).timeout
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out_dir + "/reflect.png")
	await create_timer(2.5).timeout
	print("boss hp: ", game.boss.hp, "/", game.boss.max_hp, " player hp: ", game.player.hp, " log: ", game.boss.spell_log)
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(out_dir + "/after_hack.png")
	game.queue_free()
	await process_frame
	quit()

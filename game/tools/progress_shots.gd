extends SceneTree
## D-168: snímky záložky Postup ve Stromu Znalostí (xvfb).

func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)


func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	var v: Node = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(v)
	await create_timer(0.6).timeout
	var quests = root.get_node("Quests")
	for id in ["r1_q01", "r1_q02"]:
		quests.start(id)
		quests.complete(id)
	quests.start("r1_q03")
	v.knowledge_tree.open()
	v.knowledge_tree.show_progress(true)
	await create_timer(0.4).timeout
	await _shot(out_dir + "/progress_top.png")
	v.knowledge_tree.progress_view.scroll_to_line(40)
	await create_timer(0.3).timeout
	await _shot(out_dir + "/progress_regions.png")
	quit()

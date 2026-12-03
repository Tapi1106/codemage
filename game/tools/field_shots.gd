extends SceneTree
## D-173: snímky terénních questů – mapa se zadavateli, lov a převrácený vůz (xvfb).

func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)


func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	await process_frame
	var quests = root.get_node("Quests")
	quests.states["r1_boss"] = "done"
	var v: Node = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(v)
	await create_timer(0.8).timeout
	v.region_map.open()
	await create_timer(0.4).timeout
	await _shot(out_dir + "/map.png")
	v.region_map.close()
	for id in ["field_01_4_1", "field_01_7_2"]:
		var site: Node3D = null
		for s in v.get_tree().get_nodes_in_group("field_sites"):
			if s.quest.id == id:
				site = s
		if site == null:
			print("chybí ", id)
			continue
		quests.states[id] = "active"
		quests.quest_changed.emit(id, "active")
		v.player.global_position = site.global_position + Vector3(0, 0, 2.6)
		await create_timer(1.0).timeout
		await _shot(out_dir + "/%s.png" % id)
	quit()

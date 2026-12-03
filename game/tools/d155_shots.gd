extends SceneTree
## D-155–D-158: snímky minilekce, zlatých okének a scénky výsledku (xvfb).

func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)


func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	var v: Node = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(v)
	await create_timer(0.6).timeout
	var quests = root.get_node("Quests")
	quests.start("r1_q04")
	v.quest_editor.open_quest("r1_q04")
	await create_timer(0.4).timeout
	await _shot(out_dir + "/lesson.png")
	v.quest_editor.lesson_panel.answer(0)
	await create_timer(0.2).timeout
	await _shot(out_dir + "/lesson_answer.png")
	v.quest_editor.lesson_panel.finish()
	v.quest_editor.close()
	quests.start("r1_q02")
	v.quest_editor.open_quest("r1_q02")
	v.quest_editor.lesson_panel.finish()
	v.quest_editor.code_panel.set_hole(0, "kusy + zaKus")
	v.quest_editor.run_tests()
	v.quest_editor.run_tests()
	quests.reveal_hint("r1_q02")
	v.quest_editor._refresh_hints()
	await create_timer(0.4).timeout
	await _shot(out_dir + "/fail.png")
	quit()

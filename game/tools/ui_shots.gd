extends SceneTree
## Screenshoty oken M6 (dialog, kniha úkolu, inventář, deník).
func _shot(p: String) -> void:
	for i in 6: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(p)

func _initialize() -> void:
	var d: String = OS.get_cmdline_user_args()[0]
	await process_frame
	root.get_node("GameState").new_game()
	var v = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(v)
	for i in 20: await process_frame
	v.dialog.start("elder", "npc_elder")
	await _shot(d + "/ui_dialog.png")
	v.dialog.choose(0)
	v.dialog.close()
	root.get_node("Quests").start("r1_average")
	v.quest_editor.open_quest("r1_average")
	v.quest_editor.run_tests()
	await _shot(d + "/ui_quest.png")
	v.quest_editor.close()
	root.get_node("GameState").inventory.append(load("res://scripts/systems/item_data.gd").create("ring", "rare"))
	v.inventory.open()
	await _shot(d + "/ui_inventory.png")
	v.inventory.close()
	root.get_node("GameState").unlock_codex("integer_division")
	v.journal.open()
	v.journal._tab = "codex"
	v.journal.refresh()
	await _shot(d + "/ui_journal.png")
	quit()

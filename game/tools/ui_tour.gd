extends SceneTree
## D-193: prohlídka oken hry (grimoár, úkol, hack, deník, inventář, dovednosti, příručka, pauza, mapa).
## godot --path game --resolution 1920x1080 -s res://tools/ui_tour.gd -- <složka>

var g


func _shot(p: String) -> void:
	for i in 8:
		await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(p)
	print("saved ", p)


func _close_all() -> void:
	for w in g.windows:
		if w.visible and w.has_method("close"):
			w.close()
	if g.spell_editor.visible:
		g.spell_editor.close()
	if g.quest_editor.visible:
		g.quest_editor.close()


func _initialize() -> void:
	var d: String = OS.get_cmdline_user_args()[0]
	await process_frame
	var gs = root.get_node("GameState")
	gs.new_game()
	var quests = root.get_node("Quests")
	for r in range(1, 5):
		quests.states["r%d_boss" % r] = "done"
	gs.level = 6
	g = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(g)
	for i in 20:
		await process_frame
	g.spell_editor.open(0)
	await _shot(d + "/01_grimoar.png")
	g.spell_editor.close()
	quests.start("r1_q01")
	g.quest_editor.open_quest("r1_q01")
	g.quest_editor.run_tests()
	await _shot(d + "/02_ukol.png")
	g.quest_editor.lesson_panel.finish()
	g.quest_editor.code_panel.set_code("int zlato() {\n    int x = 3\n    return x;\n}")
	g.quest_editor.run_tests()
	await _shot(d + "/02b_ukol_testy.png")
	if OS.get_cmdline_user_args().size() > 1:
		quit()
		return
	g.quest_editor.close()
	g.journal.open()
	await _shot(d + "/03_denik.png")
	_close_all()
	g.character_menu.open()
	await _shot(d + "/04_postava.png")
	_close_all()
	g.skill_tree_ui.open()
	await _shot(d + "/05_dovednosti.png")
	_close_all()
	g.knowledge_tree.open()
	await _shot(d + "/06_znalosti.png")
	_close_all()
	g.guide_book.open()
	await _shot(d + "/07_prirucka.png")
	_close_all()
	g.pause_menu.open()
	await _shot(d + "/08_pauza.png")
	_close_all()
	if g.region_map:
		g.region_map.open()
		await _shot(d + "/09_mapa.png")
		_close_all()
	g.dialog.start("elder", "npc_elder")
	await _shot(d + "/10_dialog.png")
	g.dialog.close()
	await _shot(d + "/11_hra.png")
	# hack v aréně
	var arena = load("res://scenes/main/boss_r1.tscn").instantiate()
	g.queue_free()
	await process_frame
	root.add_child(arena)
	for i in 20:
		await process_frame
	if arena.cinematic:
		arena.cinematic.finish()
	if arena.guardian_guide:
		arena.guardian_guide.close()
	arena.boss.set_physics_process(false)
	var proj = arena.boss.cast_spell("r1_tlak")
	for i in 3:
		await process_frame
	if proj:
		arena.hack_system.start(proj)
		await _shot(d + "/12_hack.png")
	quit()

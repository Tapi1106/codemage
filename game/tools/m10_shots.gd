extends SceneTree
## Screenshoty M10 (2. dějství): okno questu typu „native“ se záložkami souborů a chybou linkeru s vysvětlením,
## úspěšné testy a výběr kompilátoru v nastavení. Spuštění:
## godot --path game --resolution 1920x1080 -s tools/m10_shots.gd -- <dir>
func _shot(p: String, frames := 10) -> void:
	for i in frames: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(p)
	print("saved ", p)


func _wait_build(ed) -> void:
	var n := 0
	while ed._build_thread != null and n < 1200:
		await process_frame
		n += 1


func _initialize() -> void:
	var d: String = OS.get_cmdline_user_args()[0]
	await process_frame
	var gs = root.get_node("GameState")
	var quests = root.get_node("Quests")
	root.get_node("Settings").difficulty = "kouzelnik"
	gs.new_game()
	gs.language_phase = 8
	for b in ["r1_boss", "r2_boss", "r3_boss", "r4_boss", "r5_boss", "r6_boss", "r7_boss", "r8_boss", "r9_boss"]:
		quests.states[b] = "done"
	var g = load("res://scenes/main/compiler_gate.tscn").instantiate()
	root.add_child(g)
	for i in 30: await process_frame
	await _shot(d + "/m10_gate.png")
	print("compiler: ", quests.native_compiler())
	quests.start("r10_main")
	quests.states["r10_kovarna"] = "done"
	for q in ["r10_q01", "r10_q02", "r10_q03", "r10_q04", "r10_q05"]:
		quests.states[q] = "done"
	quests.start("r10_q06")
	g.quest_editor.open_quest("r10_q06")
	g.quest_editor.select_file("kouzla.cpp")
	g.quest_editor.run_tests_async()
	await _wait_build(g.quest_editor)
	await _shot(d + "/m10_linker_error.png")
	g.quest_editor._open_native_files(quests.defs.r10_q06.solution)
	g.quest_editor.select_file("kouzla.cpp")
	g.quest_editor.run_tests_async()
	await _wait_build(g.quest_editor)
	await _shot(d + "/m10_passed.png")
	g.quest_editor.close()
	# nastavení s výběrem kompilátoru (pauza → Nastavení)
	g.pause_menu.open()
	g.pause_menu.settings_panel.visible = true
	for i in 5: await process_frame
	g.pause_menu.settings_panel.fill_compilers(g.pause_menu.settings_panel.find_child("CompilerPick", true, false))
	await _shot(d + "/m10_settings.png")
	quit()

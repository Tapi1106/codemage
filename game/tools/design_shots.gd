extends SceneTree
## Screenshoty DESIGN_QUESTS_SPELLS (M6): quest s výsledky testů, Kodex, Oltář Sebe, editor kouzla s typem,
## boj se Strážcem Typů (omráčený po rozbitém kouzle). Spuštění: godot --path game -s tools/design_shots.gd -- <dir>
func _shot(p: String, frames := 8) -> void:
	for i in frames: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(p)
	print("saved ", p)


func _initialize() -> void:
	var d: String = OS.get_cmdline_user_args()[0]
	await process_frame
	var gs = root.get_node("GameState")
	var quests = root.get_node("Quests")
	gs.new_game()
	var v = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(v)
	for i in 30: await process_frame
	# 1) quest r1_q03 s výsledky testů (jedna viditelná chyba, jeden skrytý test selhal) + 1. nápověda
	quests.start("r1_main")
	quests.complete("r1_q01")
	quests.complete("r1_q02")
	quests.start("r1_q03")
	v.quest_editor.open_quest("r1_q03")
	v.quest_editor.code_panel.set_code("int vetsi(int a, int b) {\n    if (a > 0) return a > b ? a : b;\n    return b;\n}\n")
	v.quest_editor.take_hint()
	v.quest_editor.run_tests()
	await _shot(d + "/design_quest_results.png")
	v.quest_editor.code_panel.set_code(quests.defs.r1_q03.solution)
	v.quest_editor.run_tests()
	await _shot(d + "/design_quest_passed.png")
	v.quest_editor.close()
	# 2) Kodex: přetečení
	for c in ["variables", "integer_division", "overflow", "bool", "conditions", "spell_types", "build"]:
		gs.unlock_codex(c)
	v.journal.open()
	v.journal.show_tab("codex")
	v.journal.show_codex("overflow")
	await _shot(d + "/design_codex.png")
	v.journal.show_tab("quests")
	v.journal.show_quest("r1_q03")
	await _shot(d + "/design_journal_quests.png")
	v.journal.close()
	# 3) Oltář Sebe s editorem build()
	gs.level = 3
	v.build_editor.open_altar()
	v.build_editor.code_panel.set_code("Stats build() {\n    Stats s;\n    s.hp = 5;\n    s.speed = 2;\n    s.magic = level() >= 3 ? 6 : 2;\n    s.mana = 2;\n    s.regen = 1;\n    return s;\n}\n")
	gs.set_phase(2)
	v.build_editor.open_altar()
	v.build_editor.code_panel.set_code("Stats build() {\n    Stats s;\n    s.hp = 5;\n    s.speed = 2;\n    s.magic = level() >= 3 ? 6 : 2;\n    s.mana = 2;\n    s.regen = 1;\n    return s;\n}\n")
	v.build_editor.refresh()
	await _shot(d + "/design_altar_build.png")
	v.build_editor.close()
	# 4) editor kouzla: Rituál s typem, silou, cooldownem a manou
	gs.set_phase(3)
	gs.wand_tier = "rare"
	v.spell_editor.open(2)
	v.spell_editor._name_edit.text = "Ohnivá salva"
	v.spell_editor.code_panel.set_code("void cast(Mage& me, World& world) {\n    Enemy* cil = world.nearestEnemy();\n    if (cil == nullptr) return;\n    Vec2 smer = cil->pos() - me.pos();\n    for (int i = 0; i < 8; i++) {\n        me.shoot(Element::Fire, smer.rotate(i * 4 - 14), 1);\n    }\n}\n")
	v.spell_editor.refresh_summary()
	await _shot(d + "/design_spell_editor.png")
	v.spell_editor.close()
	v.queue_free()
	await process_frame
	# 5) boj se Strážcem Typů: kouzlo „Obr“ rozbito přetečením → omráčení
	gs.set_phase(1)
	gs.wand_tier = "common"
	var a = load("res://scenes/main/boss_r1.tscn").instantiate()
	root.add_child(a)
	for i in 30: await process_frame
	a.boss.set_physics_process(false)
	var p = a.boss.cast_spell("r1_obr")
	for i in 20: await physics_frame
	a.hack_system.start(p)
	a.hack_editor.code_panel.set_code(a.hack_editor.code_panel.get_code().replace("int rana = 25;", "int rana = 99;"))
	await _shot(d + "/design_boss_hack.png", 12)
	a.hack_editor.submit()
	a.boss.set_physics_process(true)
	a.boss._cast_timer = 99.0
	a.player.global_position = a.boss.global_position + Vector3(-2.5, 0, 4.0)
	for i in 3:
		var pr = load("res://scripts/combat/projectile.gd").spawn(a.root3d, a.player, a.player.global_position + Vector3(0, 0.5, 0),
			a.boss.global_position - a.player.global_position, 6, 1, "player")
	await _shot(d + "/design_boss_stunned.png", 14)
	quit()

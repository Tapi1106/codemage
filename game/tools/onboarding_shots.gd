extends SceneTree
## Screenshoty DESIGN_ONBOARDING: kroky prologu 2, 4, 6, 8, 10, editor s tooltipem a panelem proměnných,
## Strom Znalostí. Spuštění: godot --path game --resolution 1920x1080 -s tools/onboarding_shots.gd -- <dir>
func _shot(p: String, frames := 10) -> void:
	for i in frames: await process_frame
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(p)
	print("saved ", p)


func _initialize() -> void:
	var d: String = OS.get_cmdline_user_args()[0]
	await process_frame
	var gs = root.get_node("GameState")
	var tut = root.get_node("Tutorial")
	var know = root.get_node("Knowledge")
	root.get_node("Settings").difficulty = "ucen"
	gs.new_game()
	gs.tutorial_step = 0
	var g = load("res://scenes/main/prologue.tscn").instantiate()
	root.add_child(g)
	for i in 30: await process_frame
	g.player.global_position = Vector3(13.5, 0.05, 8.6)
	# krok 2: změň číslo – zamčený kód, upravitelné jen okénko s 3
	tut.enter_step(2)
	for i in 5: await process_frame
	g.spell_editor.code_panel.set_hole(0, "10")
	await _shot(d + "/prologue_step02_number.png")
	g.spell_editor.close()
	# krok 4: záměrná chyba – smazaný středník a přátelská chyba
	tut.enter_step(4)
	for i in 5: await process_frame
	g.spell_editor.code_panel.set_hole(0, "")
	g.spell_editor.code_panel.compile_now()
	await _shot(d + "/prologue_step04_error.png")
	g.spell_editor.code_panel.set_hole(0, ";")
	g.spell_editor.close()
	# krok 6: krabičky – panel proměnných
	tut.enter_step(6)
	for i in 5: await process_frame
	g.spell_editor.code_panel.set_hole(0, "7")
	g.spell_editor.code_panel.set_hole(1, "sila")
	g.spell_editor.code_panel.compile_now()
	await _shot(d + "/prologue_step06_boxes.png")
	g.spell_editor.close()
	# krok 8: skládačka (Parsons)
	tut.enter_step(8)
	for i in 5: await process_frame
	var s: Dictionary = tut.steps[8]
	tut.panel.parsons.arrange(s.parsons.lines, [0, 1])
	await _shot(d + "/prologue_step08_parsons.png")
	tut.panel._hide_window()
	# krok 10: hack bez stresu – čas stojí
	tut.enter_step(10)
	for i in 20: await process_frame
	var cp = g.hack_editor.code_panel
	cp.set_code(cp.get_code().replace("s.damage = 10;", "s.damage = 0;"))
	await _shot(d + "/prologue_step10_hack.png")
	g.hack_editor._end("abort")
	Engine.time_scale = 1.0
	g.queue_free()
	for i in 5: await process_frame
	# editor s tooltipem a panelem proměnných (mimo prolog)
	tut.skip_prologue(false)
	gs.set_phase(3)
	var v = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(v)
	for i in 30: await process_frame
	gs.wand_tier = "rare"
	v.spell_editor.open(0)
	v.spell_editor.code_panel.set_code("void cast(Mage& me, World& world) {\n    int sila = 2;\n    for (int i = 0; i < 4; i++) {\n        sila += 2;\n        me.shoot(Element::Ice, me.facing(), sila);\n    }\n}\n")
	for i in 5: await process_frame
	v.spell_editor.code_panel.explain_line(3)
	v.spell_editor.code_panel.show_tip_at(3, 13)
	await _shot(d + "/editor_tooltip_variables.png")
	v.spell_editor.close()
	# Strom Znalostí s rozpracovaným Regionem 1
	for c in ["variables", "expressions", "types"]:
		for k in 3:
			know.on_quest_completed("shot_%s_%d" % [c, k], [c], 0)
	know.on_quest_completed("shot_x", ["integer_division", "modulo", "return", "comparison"], 0)
	v.knowledge_tree.open()
	v.knowledge_tree.select("integer_division")
	await _shot(d + "/knowledge_tree.png")
	quit()

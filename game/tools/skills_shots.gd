extends SceneTree
## D-169: snímky Stromu dovedností s návodem uzlu a hlášky o zamčeném elementu v grimoáru (xvfb).

func _shot(path: String) -> void:
	await RenderingServer.frame_post_draw
	root.get_texture().get_image().save_png(path)


func _initialize() -> void:
	var out_dir: String = OS.get_cmdline_user_args()[0]
	var v: Node = load("res://scenes/main/village.tscn").instantiate()
	root.add_child(v)
	await create_timer(0.6).timeout
	var gs = root.get_node("GameState")
	gs.level = 4
	v.skill_tree_ui.open()
	v.skill_tree_ui.learn("fire_heat")
	v.skill_tree_ui.select("ice_freeze")
	await create_timer(0.3).timeout
	await _shot(out_dir + "/skills.png")
	v.skill_tree_ui.close()
	v.spell_editor.open()
	await create_timer(0.3).timeout
	v.spell_editor.code_panel.editor.text = "void cast(Mage& me, World& world) {\n    me.shoot(Element::Ice, me.facing(), 5);\n    me.shoot(Element::Poison, me.facing(), 5);\n    wait(0.3);\n}\n"
	v.spell_editor.code_panel.compile_now()
	await create_timer(0.3).timeout
	await _shot(out_dir + "/grimoire_locked.png")
	quit()

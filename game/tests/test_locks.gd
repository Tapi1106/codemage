extends GutTest
## D-169: editor řekne, co ještě neumíš a kde se to odemkne; Strom dovedností ukáže, jak uzel použít v kódu.


func before_each() -> void:
	GameState.reset()
	Quests.reset()
	Knowledge.reset()
	GameState.set_phase(1)


func after_all() -> void:
	GameState.reset()
	GameState.set_phase(1)
	Quests.reset()
	Knowledge.reset()


func test_locked_element_is_an_error_with_unlock_hint() -> void:
	var diags := CodePanel.element_locks("me.shoot(Element::Poison, me.facing(), 3);\nme.shoot(Element::Fire, me.facing(), 3);")
	assert_eq(diags.size(), 1)
	assert_eq(diags[0].line, 1)
	assert_string_contains(diags[0].message, "ještě neumíš")
	assert_string_contains(diags[0].hint, "Stromu dovedností")
	Skills.unlock_element("poison")
	assert_eq(CodePanel.element_locks("me.shoot(Element::Poison, me.facing(), 3);").size(), 0)


func test_spell_editor_refuses_locked_element() -> void:
	var panel := CodePanel.new()
	panel.check_elements = true
	panel.entry_function = "cast"
	add_child_autofree(panel)
	panel.flags = GameState.feature_flags()
	panel.editor.text = "void cast(Mage& me, World& world) {\n    me.shoot(Element::Shadow, me.facing(), 3);\n}\n"
	var r := panel.compile_now()
	assert_false(r.ok)
	assert_string_contains(panel.diagnostics_view.get_parsed_text(), "Stín")
	panel.editor.text = "void cast(Mage& me, World& world) {\n    // Element::Shadow až později\n    me.shoot(Element::Ice, me.facing(), 3);\n}\n"
	assert_true(panel.compile_now().ok)


func test_locked_scroll_says_where_it_unlocks() -> void:
	var f := EditorHelp.friendly({"code": "scroll_locked", "severity": "error", "message": "Tenhle svitek ještě nemáš: wait"})
	assert_string_contains(f.title, "wait()")
	assert_string_contains(f.how, "fázi 3")
	assert_string_contains(f.how, "Smyčkové hory")
	assert_string_contains(f.how, "ještě jsi tam nebyl")


func test_locked_language_feature_says_where_it_unlocks() -> void:
	var f := EditorHelp.friendly({"code": "feature_locked.conditions", "severity": "error", "message": "Podmínky ještě neovládáš."})
	assert_string_contains(f.title, "if / else")
	assert_string_contains(f.how, "Les Podmínek")
	GameState.set_phase(2)
	f = EditorHelp.friendly({"code": "feature_locked.conditions", "severity": "error", "message": ""})
	assert_string_contains(f.how, "Už to máš")


func test_real_compile_error_for_if_in_phase_one_is_explained() -> void:
	var panel := CodePanel.new()
	panel.entry_function = "cast"
	add_child_autofree(panel)
	panel.flags = GameState.feature_flags()
	panel.editor.text = "void cast(Mage& me, World& world) {\n    int a = 2;\n    if (a > 1) {\n        me.shoot(Element::Fire, me.facing(), 3);\n    }\n}\n"
	assert_false(panel.compile_now().ok)
	var text := panel.diagnostics_view.get_parsed_text()
	assert_string_contains(text, "Tohle ještě neumíš")
	assert_string_contains(text, "Les Podmínek")


func test_every_skill_node_explains_usage_and_example_compiles() -> void:
	GameState.set_phase(8)
	for n in Skills.data.nodes:
		assert_ne(Skills.txt(n.get("use", {})), "", n.id)
		var code := str(n.get("code", ""))
		if code == "":
			continue
		var rt := CppLiteRuntime.new()
		var r: Dictionary = rt.compile("void cast(Mage& me, World& world) {\n%s\n}\n" % code, GameState.feature_flags(), "cs")
		assert_true(bool(r.ok), "%s: %s" % [n.id, str(r.diagnostics)])


func test_skill_tree_greys_locked_nodes_and_shows_usage() -> void:
	GameState.level = 5
	var ui := SkillTreeUI.new()
	add_child_autofree(ui)
	ui.open()
	var locked: Button = ui.buttons["fire_inferno"]
	var locked_style := locked.get_theme_stylebox("normal") as StyleBoxFlat
	assert_lt(locked_style.border_color.s, 0.15, "zamčený uzel má ztlumený okraj")
	ui.select("fire_heat")
	var card := ui._skill_card
	assert_string_contains(card._text.get_parsed_text(), "Použití")
	assert_string_contains(card._text.get_parsed_text(), "Element::Fire")
	assert_eq(card.learn_button.text, "Naučit se")
	assert_true(ui.learn("fire_heat"))
	var bought: Button = ui.buttons["fire_heat"]
	var bought_style := bought.get_theme_stylebox("normal") as StyleBoxFlat
	assert_gt(bought_style.bg_color.s, 0.15, "koupený uzel má výplň v barvě větve")
	ui.select("fire_heat")
	assert_string_contains(card._text.get_parsed_text(), "Naučeno")
	assert_true(card.learn_button.disabled)
	ui.close()

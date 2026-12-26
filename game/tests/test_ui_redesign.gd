extends GutTest
## D-193: přehlednější okna ve středověkém stylu – grimoár (sloty vlevo, nápověda s vkládáním), jeden stavový řádek,
## nabídka „Vložit“, chyby přímo u řádku, úkol se vejde na obrazovku, karty uložených pozic.


func _editor_in(size: Vector2i) -> Array:
	var viewport := SubViewport.new()
	viewport.size = size
	add_child_autofree(viewport)
	var spell_editor := SpellEditor.new()
	viewport.add_child(spell_editor)
	spell_editor.show()
	return [viewport, spell_editor]


func test_grimoire_has_slot_column_single_status_and_quiet_actions() -> void:
	var made := _editor_in(Vector2i(1920, 1080))
	var editor: SpellEditor = made[1]
	await wait_process_frames(4)
	editor.open(0)
	assert_eq(editor._slot_buttons.size(), GameState.SLOT_COUNT)
	assert_eq(editor._slot_buttons[0].get_parent().name, &"Slots", "sloty jsou svislý seznam vlevo")
	assert_not_null(editor._slot_buttons[0].icon, "slot má ikonu elementu")
	assert_false(editor.code_panel.status.visible, "stav kompilace je jen v jednom řádku pod kódem")
	assert_eq(editor.code_panel.editor.wrap_mode, TextEdit.LINE_WRAPPING_NONE)
	var bar := editor.find_child("StatusBar", true, false)
	assert_false((bar.find_child("Save", true, false) as Button).flat, "Uložit je jediná výrazná akce")
	assert_true((bar.find_child("Revert", true, false) as Button).flat)
	assert_true((bar.find_child("Practice", true, false) as Button).flat)
	assert_lt(editor._panel.scale.x, 1.5, "ve 1080p už okno není obří")
	editor.close()


func test_grimoire_reference_filters_and_inserts_at_caret() -> void:
	var made := _editor_in(Vector2i(1920, 1080))
	var editor: SpellEditor = made[1]
	await wait_process_frames(2)
	editor.open(0)
	editor.code_panel.set_code("void cast(Mage& me, World& world) {\n    \n}")
	var entries := editor.reference_entries()
	assert_true(entries.any(func(e): return str(e[1]).begins_with("me.shoot(")))
	assert_true(entries.any(func(e): return str(e[1]).begins_with("world.nearestEnemy(")))
	editor._filter_reference("heal")
	var visible_buttons: Array = editor._reference_list.get_children().filter(func(c): return c is Button and c.visible)
	assert_gt(visible_buttons.size(), 0)
	assert_true(visible_buttons.all(func(b): return str(b.get_meta("search")).contains("heal")))
	editor.code_panel.editor.set_caret_line(1)
	editor.code_panel.editor.set_caret_column(4)
	(visible_buttons[0] as Button).pressed.emit()
	assert_string_contains(editor.code_panel.get_code(), "me.heal(")
	editor.close()


func test_summary_is_one_line_with_dots() -> void:
	var made := _editor_in(Vector2i(1920, 1080))
	var editor: SpellEditor = made[1]
	await wait_process_frames(2)
	editor.open(0)
	editor.code_panel.set_code("void cast(Mage& me, World& world) { me.shoot(Element::Fire, me.facing(), 5); }")
	var text := editor.refresh_summary()
	assert_true(text.begins_with("✓ "))
	assert_string_contains(text, "  ·  ")
	assert_false(text.contains("|"))
	assert_false(text.contains("\n"))
	editor.code_panel.set_code("void cast(Mage& me, World& world) { int x = 3 }")
	text = editor.refresh_summary()
	assert_true(text.begins_with("✗"), "chyba je hned vidět ve stavovém řádku")
	editor.close()


func test_insert_menu_replaces_snippet_row() -> void:
	var cp := CodePanel.new()
	add_child_autofree(cp)
	cp.flags = {"phase": 3}
	cp.refresh_palette()
	var menu := cp.find_child("InsertMenu", true, false) as MenuButton
	assert_true(menu.visible)
	assert_false(cp.find_child("PaletteScroll", true, false).visible)
	assert_gt(menu.get_popup().item_count, 3)
	cp.editor.text = ""
	menu.get_popup().id_pressed.emit(0)
	assert_eq(cp.editor.text, str(menu.get_popup().get_item_metadata(0)))


func test_inline_error_message_is_short() -> void:
	var d := {"line": 2, "col": 5, "length": 1, "severity": "error", "code": "expected_semicolon", "message": "chybí středník ';' za výrazem\npodrobnosti", "hint": ""}
	var text := CodePanel.inline_message(d)
	assert_false(text.is_empty())
	assert_false(text.contains("\n"))


func test_quest_window_fits_screen_during_lesson() -> void:
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1920, 1080)
	add_child_autofree(viewport)
	var editor := QuestEditor.new()
	viewport.add_child(editor)
	Quests.start("r1_q01")
	editor.open_quest("r1_q01")
	await wait_process_frames(4)
	var bounds := editor.panel.get_global_transform() * Rect2(Vector2.ZERO, editor.panel.size)
	assert_gte(bounds.position.x, -1.0)
	assert_lte(bounds.end.x, 1921.0, "minilekce už nepřetéká přes pravý okraj")
	assert_lte(bounds.end.y, 1081.0)
	editor.close()


func test_quest_results_start_with_test_count() -> void:
	var editor := QuestEditor.new()
	add_child_autofree(editor)
	editor.open_quest("r1_q03")
	var wrong := editor.format_results(Quests.evaluate("r1_q03", "int prumer(int a, int b) {\n    return a;\n}\n"))
	assert_true(wrong.begins_with("[b]Testy "), wrong.substr(0, 40))
	assert_string_contains(wrong, "✗")
	var broken := editor.format_results(Quests.evaluate("r1_q03", "int prumer(int a, int b) {\n    return a\n}\n"))
	assert_string_contains(broken, "Kód se nezkompiloval")
	assert_string_contains(broken, "pod kódem", "dlouhé vysvětlení je pod editorem, ne dvakrát")
	editor.close()


func test_windows_share_slim_frame_and_save_list() -> void:
	var pause = load("res://scripts/ui/pause_menu.gd").new()
	add_child_autofree(pause)
	var box := pause.panel.get_theme_stylebox("panel") as StyleBoxTexture
	assert_not_null(box)
	var names: Array = UiTheme._style_sources.filter(func(s): return (s[0] as WeakRef).get_ref() == box).map(func(s): return s[1])
	assert_eq(names, ["frame"], "okna mají jednotný štíhlý rám")
	assert_not_null(pause.find_child("NewSave", true, false), "nové uložení je nahoře v pauze")


func test_skill_tree_keeps_reaction_table_in_tooltip() -> void:
	var ui := SkillTreeUI.new()
	add_child_autofree(ui)
	ui.open()
	await wait_process_frames(1)
	assert_string_contains(ui._help.tooltip_text, "=")
	assert_false(ui._skill_card.visible, "karta se ukáže až po najetí na dovednost")
	ui.close()


func test_whole_code_line_is_visible_and_help_gives_way() -> void:
	var before := Settings.grimoire_font_size
	Settings.grimoire_font_size = 33
	for wide: Array in [[Vector2i(1280, 720), false], [Vector2i(1280, 853), false], [Vector2i(1920, 1080), true]]:
		var editor: SpellEditor = _editor_in(wide[0])[1]
		await wait_process_frames(2)
		editor.open(0)
		await wait_process_frames(2)
		assert_eq(editor._api_column.visible, wide[1], "%s: nápověda vedle kódu" % wide[0])
		assert_eq(editor._api_button.visible, not wide[1], "%s: tlačítko nápovědy" % wide[0])
		var edit := editor.code_panel.editor
		var line := "    me.shoot(Element::Fire, me.facing(), sila);"
		var width := edit.get_theme_font("font").get_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, -1, 33).x
		assert_gt(edit.size.x - edit.get_total_gutter_width(), width, "%s: řádek se vejde celý" % wide[0])
		if not wide[1]:
			editor._api_button.pressed.emit()
			assert_true(editor._api_column.visible, "nápověda jde otevřít")
			editor.insert_snippet("me.heal(10)")
			assert_true(editor._main_column.visible, "po vložení je zase vidět kód")
			assert_string_contains(editor.code_panel.get_code(), "me.heal(10)")
		editor.close()
	Settings.grimoire_font_size = before


func test_spell_summary_speaks_the_chosen_language() -> void:
	var before := Loc.language
	var spell := SpellData.new()
	spell.code = "void cast(Mage& me, World& world) { me.shoot(Element::Fire, me.facing(), 5); }"
	spell.compile(GameState.feature_flags(), GameState.language)
	Loc.set_language("en")
	assert_string_contains(spell.summary(5), "Type: Reflex  ·  Power ×1.0  ·  Cooldown 0.5 s")
	assert_string_contains(SpellRules.explain("reflex", {}), "loop")
	Loc.set_language("cs")
	assert_string_contains(spell.summary(5), "Typ: Reflex  ·  Síla ×1,0  ·  Cooldown 0,5 s")
	Loc.set_language(before)

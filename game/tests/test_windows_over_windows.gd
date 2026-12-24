extends GutTest
## Okno otevřené nad jiným oknem: hra stojí, dokud je spodní otevřené, psaní nekončí v zakrytém kódu a rozepsaný
## kód přežije odskok do jiného oddílu.

var game: Node


func before_each() -> void:
	GameState.new_game()
	game = preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(3)


func after_each() -> void:
	get_tree().paused = false
	Settings.keyboard_overrides = {}
	Controls.apply_keyboard_overrides({})


func test_game_stays_paused_while_the_window_below_is_open() -> void:
	Quests.start("r1_q01")
	game.quest_editor.open_quest("r1_q01")
	game._open_codex(Codex.visible_entries()[0].id)
	game.journal.sections.go_to("knowledge")
	assert_true(get_tree().paused)
	game.knowledge_tree.close()
	assert_true(get_tree().paused, "úkol je pořád otevřený")
	game.quest_editor.close()
	assert_false(get_tree().paused)


func test_grimoire_under_codex_keeps_the_game_paused() -> void:
	game.spell_editor.open(0)
	var editor: Control = game.spell_editor.code_panel.editor
	assert_eq(get_viewport().gui_get_focus_owner(), editor)
	game._open_codex(Codex.visible_entries()[0].id)
	assert_ne(get_viewport().gui_get_focus_owner(), editor, "psaní nesmí končit v zakrytém kódu")
	game.journal.sections.go_to("map")
	game.region_map.close()
	assert_true(get_tree().paused)
	assert_eq(get_viewport().gui_get_focus_owner(), editor, "kurzor je zpátky v kódu")
	game.spell_editor.close()
	assert_false(get_tree().paused)


func test_unsaved_gear_and_build_code_survives_a_look_into_the_guide() -> void:
	game.inventory.open()
	var inventory: InventoryUI = game.inventory
	var armor: ItemData = Equipment.equipped.armor
	inventory._open_code(armor)
	inventory.code_panel.editor.text = "// rozepsáno"
	game.character_menu.sections.go_to("guide")
	game.guide_book.sections.go_to("character")
	assert_true(inventory.is_editing(), "editor zůstal otevřený")
	assert_eq(inventory.code_panel.get_code(), "// rozepsáno")
	inventory._back_to_bag()
	inventory._open_code(armor)
	assert_eq(inventory.code_panel.get_code(), "// rozepsáno")
	game.character_menu.close()
	game.build_editor.open_altar()
	game.build_editor.code_panel.editor.text = "// jiný build"
	game.character_menu.sections.go_to("guide")
	game.guide_book.close()
	game.build_editor.open_altar()
	assert_eq(game.build_editor.code_panel.get_code(), "// jiný build")
	game.character_menu.close()


func test_guide_search_accepts_the_letter_that_opens_the_guide() -> void:
	game.guide_book.open()
	game.guide_book._search.grab_focus()
	var press := InputEventKey.new()
	press.physical_keycode = KEY_B
	press.keycode = KEY_B
	press.unicode = 98
	press.pressed = true
	get_viewport().push_input(press)
	assert_true(game.guide_book.visible)
	assert_eq(game.guide_book._search.text, "b")
	game.guide_book.close()


## Starší nastavení mohlo mít F9 na úskoku; nesmí tím přijít o postup.
func test_quick_keys_give_way_to_keys_the_player_chose() -> void:
	Controls.apply_keyboard_overrides({"dash": KEY_F9, "jump": KEY_F5})
	var press := InputEventKey.new()
	press.physical_keycode = KEY_F9
	press.pressed = true
	assert_true(press.is_action_pressed("dash"))
	assert_false(press.is_action_pressed("quick_load"))
	assert_eq(Controls.key_caption("quick_load"), "")
	assert_eq(Controls.key_caption("quick_save"), "")
	Controls.apply_keyboard_overrides({})
	assert_true(press.is_action_pressed("quick_load"))

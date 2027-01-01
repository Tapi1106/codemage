extends GutTest


func test_first_person_uses_eye_height_and_can_aim_spells_up() -> void:
	var original_fov := Settings.first_person_fov
	var original_mode := Settings.first_person
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(1)
	var camera: FollowCamera = game.camera
	Settings.first_person_fov = 85.0
	Settings.first_person = true
	game._set_camera_perspective(true)
	assert_false(game.player.sprite.visible)
	assert_true(game._first_person_hands.visible)
	assert_almost_eq(camera.global_position.y - game.player.global_position.y, FollowCamera.EYE_HEIGHT, 0.001)
	assert_eq(camera.fov, 85.0)
	camera.look_with_mouse(0.0, -180.0)
	camera._process(0.0)
	assert_gt((-camera.global_basis.z).y, 0.1)
	assert_eq(game.player.facing_vector().y, 0.0)
	var crosshair := camera.aim_screen_position()
	var uphill_aim: Vector3 = game.player.spell_aim_direction(12.0)
	assert_gt(uphill_aim.y, 0.1)
	assert_almost_eq(uphill_aim, camera.project_ray_normal(crosshair), Vector3.ONE * 0.001)
	var host := SpellHost.new(game.player)
	host.call_api("Mage.shoot", [0, 1, SpellHost.to_vec2(game.player.facing_vector()), 5, 12.0])
	game.player.perform_action(host.actions[0])
	var shot: Projectile
	for node in game.player.get_parent().get_children():
		if node is Projectile and node.source == game.player:
			shot = node
	assert_not_null(shot)
	if shot:
		assert_almost_eq(shot.global_position, camera.project_ray_origin(crosshair), Vector3.ONE * 0.001)
	camera.look_with_mouse(0.0, 360.0)
	camera._process(0.0)
	assert_lt(camera.project_ray_normal(crosshair).y, -0.1)
	assert_lt(game.player.spell_aim_direction(12.0).y, -0.1)
	assert_eq(camera.aim_screen_position(), crosshair)
	# ruce v první osobě: log zpráv končí před levou rukou, ve třetí osobě má zase plnou šířku
	game._first_person_hands.queue_redraw()
	await wait_frames(2)
	var console: Control = game.hud.find_child("Console", true, false)
	assert_lt(console.size.x, game.hud.layout.messages.size.x)
	game.pause_menu.open()
	assert_false(game._first_person_hands.visible)
	assert_eq(console.size.x, game.hud.layout.messages.size.x)
	game.pause_menu.close()
	assert_true(game._first_person_hands.visible)
	var perspective_button: Button = game.hud.find_child("CameraPerspective", true, false)
	assert_string_contains(perspective_button.text, "1")
	perspective_button.pressed.emit()
	assert_false(Settings.first_person)
	assert_string_contains(perspective_button.text, "3")
	assert_true(game.player.sprite.visible)
	assert_false(game._first_person_hands.visible)
	assert_eq(camera.fov, camera.perspective_fov)
	Settings.first_person_fov = original_fov
	Settings.first_person = original_mode


func test_side_mouse_button_can_cast_without_losing_keyboard() -> void:
	Controls.apply_keyboard_overrides({"cast_2": -MOUSE_BUTTON_XBUTTON1})
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_XBUTTON1
	event.pressed = true
	assert_true(event.is_action_pressed("cast_2"))
	assert_eq(Controls.conflicting_action("cast_1", -MOUSE_BUTTON_XBUTTON1), "cast_2")
	assert_eq(Controls.keyboard_keys("cast_2"), [KEY_2, KEY_8])
	Settings.apply()


func test_mouse_look_turns_the_camera_and_spell_direction() -> void:
	var saved := Quests.states.duplicate()
	Quests.states.clear()
	for id in ["r1_main", "r2_main"]:
		Quests.states[id] = "active"
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(1)
	game.player.mouse_look = true
	var starting_yaw: float = game.camera.yaw_degrees
	var initial_transform: Transform3D = game.camera.global_transform
	game.camera.look_with_mouse(250.0)
	assert_eq(game.camera.global_transform, initial_transform)
	game.camera._process(0.0)
	assert_almost_eq(game.camera.global_position.y, initial_transform.origin.y, 0.001)
	assert_almost_eq(game.camera.global_basis.z.y, initial_transform.basis.z.y, 0.001)
	assert_almost_eq(game.camera.yaw_degrees, starting_yaw - 45.0, 0.01)
	assert_almost_eq(game.player.facing_vector(), Vector3(1, 0, -1).normalized(), Vector3.ONE * 0.001)
	assert_eq(game.player.facing_vector(), game.player.screen_to_world(Vector2.UP))
	var rows: VBoxContainer = game._quest_scrolls._rows
	assert_eq(rows.get_child_count(), 2)
	if rows.get_child_count() == 2:
		for row in rows.get_children():
			assert_false(row.get_child(1).visible)
		rows.get_child(0).get_child(0).set_pressed_no_signal(true)
		rows.get_child(0).get_child(0).toggled.emit(true)
		var first: Control = rows.get_child(0).get_child(1)
		first._tween.pause()
		first._tween.custom_step(0.10)
		assert_between(first._reveal, 0.01, 0.99)
		first._tween.custom_step(0.25)
		assert_true(first.visible)
		assert_almost_eq(first._reveal, 1.0, 0.001)
		rows.get_child(0).get_child(0).toggled.emit(false)
		first._tween.pause()
		first._tween.custom_step(0.10)
		assert_between(first._reveal, 0.01, 0.99)
		first._tween.custom_step(0.25)
		assert_false(first.visible)
		assert_false(rows.get_child(1).get_child(1).visible)
	game.pause_menu.open()
	assert_false(game._quest_scrolls.visible)
	game.pause_menu.close()
	assert_true(game._quest_scrolls.visible)
	Quests.states = saved


func test_keyboard_override_keeps_alternatives_and_gamepad() -> void:
	var saved: Dictionary = Settings.keyboard_overrides
	Settings.keyboard_overrides = {"move_left": KEY_Z, "interact": KEY_U}
	Settings.apply()
	assert_eq(Controls.keyboard_keys("move_left"), [KEY_Z, KEY_LEFT])
	assert_eq(Controls.conflicting_action("move_up", KEY_Z), "move_left")
	var keys := InputMap.action_get_events("interact")
	assert_true(keys.any(func(event): return event is InputEventKey and event.physical_keycode == KEY_U))
	assert_true(keys.any(func(event): return event is InputEventJoypadButton and event.button_index == JOY_BUTTON_A))
	assert_eq(Settings.to_dict().keyboard_overrides["interact"], KEY_U)
	assert_eq(Tutorial.txt("{key:interact}"), Controls.key_caption("interact"))
	Settings.keyboard_overrides = saved
	Settings.apply()
	assert_eq(Controls.keyboard_keys("interact")[0], int(saved.get("interact", KEY_E)))


func test_gamepad_can_close_pause_window() -> void:
	var window := GameWindow.new()
	add_child_autofree(window)
	window.open()
	var start := InputEventJoypadButton.new()
	start.button_index = JOY_BUTTON_START
	start.pressed = true
	assert_true(start.is_action_pressed("pause"))
	window._input(start)
	assert_false(window.visible)
	assert_false(get_tree().paused)


func test_shortcuts_refresh_after_a_hud_is_freed() -> void:
	var old_hud := Hud.new()
	add_child(old_hud)
	old_hud.free()
	var hud := Hud.new()
	add_child_autofree(hud)
	Controls.apply_keyboard_overrides({"cast_1": KEY_U})
	assert_eq(hud._slots[0].key.text.strip_edges(), Controls.key_caption("cast_1"))
	Settings.apply()


func test_map_opens_and_closes_with_bound_action() -> void:
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(1)
	assert_not_null(game.region_map)
	assert_true(game._minimap.visible)
	var key := InputEventAction.new()
	key.action = "toggle_map"
	key.pressed = true
	Input.parse_input_event(key.duplicate())
	await wait_process_frames(1)
	assert_true(game.region_map.visible)
	assert_true(get_tree().paused)
	assert_false(game._minimap.visible)
	key.pressed = false
	Input.parse_input_event(key.duplicate())
	key.pressed = true
	Input.parse_input_event(key.duplicate())
	await wait_process_frames(1)
	assert_false(game.region_map.visible)
	assert_false(get_tree().paused)
	key.pressed = false
	Input.parse_input_event(key.duplicate())


func test_performance_profile_updates_world_and_viewport() -> void:
	var initial := Settings.graphics_quality
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	Settings.graphics_quality = Settings.Graphics.PERFORMANCE
	Settings.apply()
	assert_eq(get_viewport().msaa_3d, Viewport.MSAA_DISABLED)
	assert_almost_eq(get_viewport().scaling_3d_scale, 0.65, 0.001)
	assert_false(game._sun.shadow_enabled)
	assert_false(game._environment.glow_enabled)
	Settings.graphics_quality = Settings.Graphics.HIGH
	Settings.apply()
	assert_eq(get_viewport().msaa_3d, Viewport.MSAA_4X)
	assert_almost_eq(get_viewport().scaling_3d_scale, 1.0, 0.001)
	assert_true(game._sun.shadow_enabled)
	assert_true(game._environment.glow_enabled)
	Settings.graphics_quality = initial
	Settings.apply()


func test_main_menu_rescales_with_the_viewport() -> void:
	var viewport := SubViewport.new()
	viewport.size = Vector2i(640, 480)
	add_child_autofree(viewport)
	var menu := preload("res://scenes/main/main_menu.tscn").instantiate()
	viewport.add_child(menu)
	await wait_process_frames(2)
	var panel: Control = menu.get_node("MenuPanel")
	var compact_scale := panel.scale.x
	assert_true(menu.pages.compact)
	menu.pages.open("settings")
	assert_false(menu.pages.nav.visible, "na úzké obrazovce oddíl nahradí nabídku")
	menu.pages.close()
	assert_true(menu.pages.nav.visible)
	viewport.size = Vector2i(1600, 900)
	await wait_process_frames(2)
	assert_false(menu.pages.compact)
	assert_gt(panel.scale.x, compact_scale)
	var bounds := panel.get_global_transform() * Rect2(Vector2.ZERO, panel.size)
	assert_gte(bounds.position.x, 0.0)
	assert_gte(bounds.position.y, 0.0)
	assert_lte(bounds.end.x, float(viewport.size.x))
	assert_lte(bounds.end.y, float(viewport.size.y))


func test_camera_turn_actions_keep_gamepad_without_keyboard() -> void:
	Controls.apply_keyboard_overrides({"camera_left": KEY_Q, "camera_right": KEY_R})
	for action in ["camera_left", "camera_right"]:
		var events := InputMap.action_get_events(action)
		assert_eq(events.size(), 1)
		assert_true(events[0] is InputEventJoypadButton)
		assert_false(KeyboardSettings.LABELS.has(action))
	Settings.apply()


func test_grimoire_text_preference_and_responsive_layout() -> void:
	var viewport := SubViewport.new()
	viewport.size = Vector2i(640, 480)
	add_child_autofree(viewport)
	var spell_editor := SpellEditor.new()
	viewport.add_child(spell_editor)
	spell_editor.show()
	await wait_process_frames(4)
	assert_true(spell_editor._api_button.visible)
	var compact_scale := spell_editor._panel.scale.x
	var before := Settings.grimoire_font_size
	Settings.grimoire_font_size = 55
	Settings.apply()
	assert_eq(spell_editor.code_panel.editor.get_theme_font_size("font_size"), 55)
	assert_eq(Settings.to_dict().grimoire_font_size, 55)
	Settings.grimoire_font_size = before
	Settings.apply()
	viewport.size = Vector2i(1920, 1080)
	await wait_process_frames(4)
	assert_true(spell_editor._api_column.visible)
	assert_false(spell_editor._api_button.visible)
	assert_gt(spell_editor._panel.scale.x, compact_scale)
	var bounds := spell_editor._panel.get_global_transform() * Rect2(Vector2.ZERO, spell_editor._panel.size)
	assert_lte(bounds.end.x, float(viewport.size.x))
	assert_lte(bounds.end.y, float(viewport.size.y))


func test_font_choices_keep_small_and_large_sizes_after_reload() -> void:
	var panel := SettingsPanel.new()
	add_child_autofree(panel)
	var before := Settings.to_dict()
	var keys := ["editor_font_size", "grimoire_font_size", "dialogue_font_size"]
	for i in keys.size():
		var option := panel.find_child(keys[i], true, false) as OptionButton
		assert_eq(option.item_count, Settings.FONT_SIZES.size())
		var selected := option.get_item_index([16, 64, 50][i])
		option.select(selected)
		option.item_selected.emit(selected)
	for key in keys:
		Settings.set(key, 33)
	Settings.load_settings()
	for i in keys.size():
		assert_eq(Settings.get(keys[i]), [16, 64, 50][i])
	for key in keys:
		Settings.set(key, before[key])
	Settings.save_settings()
	Settings.apply()


func test_controls_are_embedded_in_pause_and_escape_returns_to_slots() -> void:
	var menu := PauseMenu.new()
	add_child_autofree(menu)
	menu.open()
	menu.pages.open("settings")
	menu.pages.open("keys")
	assert_false(menu.settings_panel.is_visible_in_tree())
	assert_true(menu._keyboard.is_visible_in_tree())
	assert_same(menu._keyboard.get_viewport(), menu.get_viewport())
	menu._keyboard._begin_capture("cast_1")
	var escape := InputEventKey.new()
	escape.keycode = KEY_ESCAPE
	escape.physical_keycode = KEY_ESCAPE
	escape.pressed = true
	menu._keyboard._input(escape)
	assert_true(menu.pages.is_open("keys"))
	assert_eq(menu._keyboard._capturing, "")
	menu._keyboard._input(escape)
	assert_false(menu.pages.is_open("keys"))
	assert_true(menu.visible)
	assert_true(menu.pages.is_open("saves") or menu.pages.compact)
	menu.close()


func test_map_routes_to_active_boss_gate_and_names_the_quest() -> void:
	var saved := Quests.states.duplicate()
	Quests.states.clear()
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	Quests.start("r1_boss")
	var routes: Array = game._quest_navigation.routes().filter(func(route): return not route.available)
	assert_eq(routes.size(), 1)
	if routes.size() == 1:
		var route: Dictionary = routes[0]
		assert_eq(route.id, "r1_boss")
		for tile in route.points:
			assert_true(game.world.is_walkable(Vector2i(tile)))
		var exit: Vector3 = game.world.portals[0]
		assert_almost_eq(route.points[-1], Vector2(exit.x, exit.z), Vector2.ONE)
		game.region_map.open()
		await wait_process_frames(2)
		var view = game.region_map._local
		view.size = Vector2(640, 400)
		var map: Rect2 = view._map_rect()
		var marker: Vector2 = map.position + route.points[-1] * (map.size.x / game.world.map_size.x)
		assert_string_contains(view._get_tooltip(marker), Quests.title("r1_boss"))
		game.region_map.close()
	Quests.states = saved


func test_journal_fits_small_viewport() -> void:
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1280, 720)
	add_child_autofree(viewport)
	var journal := Journal.new()
	viewport.add_child(journal)
	journal.open()
	await wait_process_frames(2)
	assert_true(journal.get_viewport_rect().encloses(journal.panel.get_global_rect()))
	journal.close()


func test_map_shows_regions_and_toggles_offer_from_zoomed_marker() -> void:
	GameState.reset()
	var game := preload("res://scenes/main/forest.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	game.region_map.open()
	var view = game.region_map._local
	var tabs: TabContainer = game.region_map.body.get_child(1)
	tabs.current_tab = 1
	await wait_process_frames(2)
	var world_page := tabs.get_tab_control(1).get_child(0)
	var atlas := world_page.get_child(0) as Control
	assert_eq(atlas.get_script().resource_path, "res://scripts/ui/world_atlas.gd")
	assert_gt(atlas.size.x, 100.0)
	assert_true(world_page.get_child(1) is Label)
	tabs.current_tab = 0
	await wait_process_frames(2)
	var routes: Array = game._quest_navigation.routes().filter(func(route): return route.available)
	assert_true(routes.any(func(route): return route.id == "r2_main" and route.main))
	assert_eq(game._quest_navigation.main_route().id, "r2_main")
	var offer: Dictionary = routes.filter(func(route): return route.id == "r2_main")[0]
	var rect: Rect2 = view._map_rect()
	assert_gt(rect.size.y, 0.0)
	view.zoom_at(2.0, rect.position + offer.marker * (rect.size.x / game.world.map_size.x))
	rect = view._map_rect()
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	click.pressed = true
	click.position = rect.position + offer.marker * (rect.size.x / game.world.map_size.x)
	view._gui_input(click)
	assert_eq(game._quest_navigation.selected_id, "r2_main")
	assert_eq(game._quest_navigation.visible_routes(false)[0].id, "r2_main")
	view._gui_input(click)
	assert_eq(game._quest_navigation.selected_id, "")
	game.region_map.close()


func test_return_from_guardian_opens_outskirts_with_three_quests_and_distant_portal() -> void:
	var saved := Quests.states.duplicate()
	Quests.states = {"r1_main": "done", "r1_boss": "done"}
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	assert_gt(game.world.map_size.x, 100)
	assert_true(game.world.is_walkable(Vector2i(20, 31)))
	var gates: Array = game.root3d.get_children().filter(func(node): return node is Portal)
	assert_eq(gates.size(), 1)
	if gates.size() == 1:
		assert_eq(gates[0].target_scene, "res://scenes/main/forest.tscn")
		assert_gt(gates[0].position.x, 100.0)
	var routes: Array = game._quest_navigation.routes()
	for id in ["r1_meadow_patrol", "r1_road_lanterns", "r1_shrine_ward"]:
		assert_true(routes.any(func(route): return route.id == id and route.available), id)
	assert_false(routes.any(func(route): return route.id == "r1_boss"))
	assert_true(routes.any(func(route): return route.id == "res://scenes/main/forest.tscn"))
	Quests.states = saved


func test_font_choices_reach_tiny_and_huge_and_keep_old_values() -> void:
	assert_eq(Settings.FONT_SIZES.min(), 12)
	assert_eq(Settings.FONT_SIZES.max(), 80)
	for old in [16, 18, 20, 22, 26, 30, 33, 38, 44, 50, 55, 64]:
		assert_has(Settings.FONT_SIZES, old)
	var sorted := Settings.FONT_SIZES.duplicate()
	sorted.sort()
	assert_eq(Settings.FONT_SIZES, sorted)


func test_key_buttons_show_whole_key_name() -> void:
	var keyboard := KeyboardSettings.new()
	keyboard.theme = UiTheme.get_theme()
	add_child_autofree(keyboard)
	for action in keyboard._buttons:
		var button: Button = keyboard._buttons[action]
		var font := button.get_theme_font("font")
		var font_size := button.get_theme_font_size("font_size")
		var width := font.get_string_size(button.text, HORIZONTAL_ALIGNMENT_LEFT, -1, font_size).x
		var padding := button.get_theme_stylebox("normal").get_minimum_size().x
		assert_lte(width + padding, button.custom_minimum_size.x, "%s: %s" % [action, button.text])


func test_pause_marks_open_section_and_settings_start_at_top() -> void:
	var menu := PauseMenu.new()
	add_child_autofree(menu)
	menu.open()
	var item := func(id: String) -> Button: return menu.pages.nav.get_node(id)
	item.call("settings").pressed.emit()
	assert_true(item.call("settings").button_pressed)
	assert_false(item.call("keys").button_pressed)
	assert_eq(menu.pages.scroll_of("settings").scroll_vertical, 0)
	item.call("keys").pressed.emit()
	assert_false(item.call("settings").button_pressed)
	assert_true(item.call("keys").button_pressed)
	item.call("saves").pressed.emit()
	assert_false(item.call("keys").button_pressed)
	menu.close()


## D-174: pozice jsou schované pod tlačítkem Uložené hry, každá s datem a časem uložení.
func test_skip_test_reuses_feedback_after_repeated_clicks() -> void:
	var menu := preload("res://scenes/main/main_menu.tscn").instantiate()
	add_child_autofree(menu)
	for language in ["cpp", "python"]:
		menu._new_game_language = language
		menu._show_skip_test()
		var panel: VBoxContainer = menu._skip
		var go: Button = panel.get_node("Evaluate")
		go.pressed.emit()
		var count := panel.get_child_count()
		go.pressed.emit()
		assert_eq(panel.get_child_count(), count)
		var feedback: Control = panel.get_child(-1)
		assert_true(feedback.visible)
		panel.find_children("*", "CheckBox", false, false)[0].button_pressed = true
		assert_false(feedback.visible)
		go.pressed.emit()
		assert_true(feedback.visible)
		assert_eq(panel.get_child_count(), count)


func test_main_menu_hides_saves_under_saved_games_button() -> void:
	var menu := preload("res://scenes/main/main_menu.tscn").instantiate()
	add_child_autofree(menu)
	await wait_process_frames(1)
	var button: Button = menu.pages.nav.get_node("saves")
	assert_false(menu.saves_browser.is_visible_in_tree())
	button.pressed.emit()
	assert_true(menu.saves_browser.is_visible_in_tree())
	assert_true(button.button_pressed)
	assert_eq(menu.saves_browser._list.get_child_count(), GameState.saves().size())
	button.pressed.emit()
	assert_false(menu.saves_browser.is_visible_in_tree())
	assert_false(button.button_pressed)


func test_saved_games_can_rename_and_confirm_deletion() -> void:
	var slot := 902
	var path := GameState.save_path(slot)
	assert_true(GameState.save_game(slot, "Před bojem"))
	var before: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	var original_modified: float = GameState.save_slot_info(slot).modified
	var menu := preload("res://scenes/main/main_menu.tscn").instantiate()
	add_child_autofree(menu)
	menu.pages.open("saves")
	var browser: SaveBrowser = menu.saves_browser
	browser.select(slot)
	browser.find_child("Rename", true, false).pressed.emit()
	var rename: ConfirmationDialog = browser.get_node("RenameSaveDialog")
	var field: LineEdit = rename.get_node("SaveName")
	assert_eq(field.text, "Před bojem")
	field.text = "Po boji"
	field.text_submitted.emit(field.text)
	await wait_process_frames(1)
	var after: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	before.save_name = "Po boji"
	assert_eq(after, before)
	assert_eq(GameState.save_slot_info(slot).modified, original_modified)
	browser.find_child("Delete", true, false).pressed.emit()
	var deletion: ConfirmationDialog = browser.get_node("DeleteSaveDialog")
	assert_string_contains(deletion.dialog_text, "Po boji")
	deletion.get_cancel_button().pressed.emit()
	await wait_process_frames(1)
	assert_true(GameState.has_save(slot))
	browser.find_child("Delete", true, false).pressed.emit()
	browser.get_node("DeleteSaveDialog").get_ok_button().pressed.emit()
	assert_false(GameState.has_save(slot))
	assert_null(browser.find_child("Save%d" % slot, true, false))


func test_save_file_info_reads_date_time_region_and_level() -> void:
	var path := "user://test_save_info.json"
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify({"time": "2026-12-03T16:20:45", "region": 3, "level": 7}))
	f.close()
	var info := GameState.save_file_info(path)
	assert_true(info.exists)
	assert_eq(info.region, 3)
	assert_eq(info.level, 7)
	assert_eq(info.time, "16:20")
	assert_string_contains(str(info.date), "2026")
	DirAccess.remove_absolute(ProjectSettings.globalize_path(path))
	assert_false(GameState.save_file_info(path).exists)


func test_named_save_is_optional_and_visible_in_both_menus() -> void:
	var pause := PauseMenu.new()
	add_child_autofree(pause)
	pause.open()
	pause.pages.open("saves")
	var browser: SaveBrowser = pause.saves_browser
	var slot := GameState.next_slot()
	browser.open_new_save()
	var field: LineEdit = browser._name_field
	field.text = "  Před Strážcem  "
	field.text_submitted.emit(field.text)
	assert_eq(GameState.save_slot_info(slot).save_name, "Před Strážcem")
	var title: Label = browser.find_child("Save%d" % slot, true, false).find_child("Title", true, false)
	assert_eq(title.text, "Před Strážcem")
	var main := preload("res://scenes/main/main_menu.tscn").instantiate()
	add_child_autofree(main)
	main.pages.open("saves")
	assert_not_null(main.saves_browser.find_child("Save%d" % slot, true, false))
	browser.open_new_save()
	var escape := InputEventKey.new()
	escape.keycode = KEY_ESCAPE
	escape.pressed = true
	pause._input(escape)
	assert_true(pause.visible, "Escape nejdřív zavře zadávání názvu")
	assert_false(browser._editor.visible)
	browser.open_new_save()
	field.text = "  "
	field.text_submitted.emit(field.text)
	assert_eq(GameState.save_slot_info(slot + 1).save_name, "")
	pause.close()
	GameState.delete_save(slot)
	GameState.delete_save(slot + 1)


func test_python_quest_draft_survives_escape_and_reopening() -> void:
	GameState.new_game("python")
	GameState.set_phase(4)
	var game := preload("res://scenes/main/city.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	Quests.start("r4_program")
	game.quest_editor.open_quest("r4_program")
	var draft := "def main():\n    print(42)\n"
	game.quest_editor.code_panel.set_code(draft)
	game.quest_editor.close()
	assert_eq(Quests.solutions.get("r4_program"), draft)
	var save = JSON.parse_string(FileAccess.get_file_as_string(GameState.save_path(GameState.PYTHON_AUTOSAVE)))
	assert_eq(save.quests.solutions.get("r4_program"), draft)
	game.quest_editor.open_quest("r4_program")
	assert_eq(game.quest_editor.current_code(), draft)
	game.quest_editor.close()
	GameState.new_game()


func test_journal_tracks_an_available_main_quest_on_map() -> void:
	GameState.new_game()
	GameState.flags.append("prologue_done")
	var game := preload("res://scenes/main/forest.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	game.journal.open()
	game.journal.show_quest("r2_main")
	assert_true(game.journal._track_btn.visible)
	game.journal._track_btn.pressed.emit()
	assert_true(game.region_map.visible)
	assert_eq(game._quest_navigation.selected_id, "r2_main")
	game.region_map.close()


func test_tools_and_tests_never_touch_player_saves() -> void:
	# D-263: testy i měření běží se skriptem (-s) a ukládají stranou; hráčovy pozice leží v user://saves/
	for slot: int in [GameState.PYTHON_AUTOSAVE, 0, 1, 2, 3]:
		assert_false(GameState.save_path(slot).begins_with("user://saves/"), "slot %d" % slot)
	assert_false(CompilerBackend.project_dir("test_isolation").contains("/CodeMage/projects/"))


## D-298: notebook vypíná touchpad, dokud hráč drží klávesy. Chůze, míření i kouzla proto musí jít bez něj.
func test_walk_aim_and_cast_without_mouse() -> void:
	var game: Node = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	var before: Vector3 = game.player.facing_vector()
	Input.action_press("move_up")
	Input.action_press("turn_right")
	await wait_seconds(0.5)
	var after: Vector3 = game.player.facing_vector()
	assert_gt(before.angle_to(after), deg_to_rad(20.0), "pohled se otáčí i za chůze")
	assert_gt(game.player.move_input.length(), 0.5, "hráč přitom dál jde")
	assert_almost_eq(game.player.spell_aim_direction(8.0).normalized().dot(after), 1.0, 0.1, "kouzlo letí novým směrem")
	var casts := []
	game.player.caster.cast_result.connect(func(slot, _result): casts.append(slot))
	for key in [KEY_7, KEY_8, KEY_9, KEY_0]:
		var event := InputEventKey.new()
		event.physical_keycode = key
		event.pressed = true
		get_viewport().push_input(event)
	assert_eq(casts, [0, 1, 2, 3], "7 až 0 sešlou kouzla 1 až 4, i když hráč jde a otáčí se")
	game.spell_editor.open(0)
	var still: float = game.camera._target_yaw
	await wait_process_frames(3)
	assert_eq(game.camera._target_yaw, still, "psaní v editoru pohledem neotáčí")
	game.spell_editor.close()
	Input.action_release("move_up")
	Input.action_release("turn_right")


func test_new_keys_respect_older_choices() -> void:
	Controls.apply_keyboard_overrides({"dash": KEY_Q, "jump": KEY_7})
	assert_eq(Controls.keyboard_keys("turn_left"), [], "Q si hráč dal dřív na úskok")
	assert_eq(Controls.keyboard_keys("turn_right"), [KEY_R])
	assert_eq(Controls.keyboard_keys("cast_1"), [KEY_1])
	assert_eq(Controls.conflicting_action("dash", KEY_Q), "")
	Settings.apply()

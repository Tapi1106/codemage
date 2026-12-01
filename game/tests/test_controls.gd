extends GutTest


func test_side_mouse_button_can_cast_without_losing_keyboard() -> void:
	Controls.apply_keyboard_overrides({"cast_2": -MOUSE_BUTTON_XBUTTON1})
	var event := InputEventMouseButton.new()
	event.button_index = MOUSE_BUTTON_XBUTTON1
	event.pressed = true
	assert_true(event.is_action_pressed("cast_2"))
	assert_eq(Controls.conflicting_action("cast_1", -MOUSE_BUTTON_XBUTTON1), "cast_2")
	assert_eq(Controls.keyboard_keys("cast_2"), [KEY_2])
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
	game.camera.look_with_mouse(Vector2(250, -20))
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
		assert_true(rows.get_child(0).get_child(1).visible)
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

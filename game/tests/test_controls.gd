extends GutTest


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

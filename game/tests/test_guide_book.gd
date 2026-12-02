extends GutTest


func test_guide_opens_from_game_and_illustrates_every_equipment_slot() -> void:
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	var key := InputEventAction.new()
	key.action = "guide_book"
	key.pressed = true
	game._unhandled_input(key)
	var guide: GuideBook = game.guide_book
	assert_true(guide.visible)
	assert_true(get_tree().paused)
	assert_true(guide._chapters.any(func(chapter): return chapter.get("title_cs", "") == "Bestiář"))
	guide._buttons[1].pressed.emit()
	var pictures := guide._page.find_children("*", "TextureRect", true, false)
	assert_eq(pictures.size(), ItemData.SLOTS.size())
	for picture: TextureRect in pictures:
		assert_not_null(picture.texture)
		if picture.texture:
			assert_gt(picture.texture.get_width(), 0)
	guide._input(key)
	assert_false(guide.visible)
	assert_false(get_tree().paused)


func test_guide_preserves_older_save_binding_for_b() -> void:
	Controls.apply_keyboard_overrides({"cast_1": KEY_B})
	assert_eq(Controls.keyboard_keys("cast_1"), [KEY_B])
	assert_eq(Controls.keyboard_keys("guide_book"), [KEY_F1])
	Settings.apply()

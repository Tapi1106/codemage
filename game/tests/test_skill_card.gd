extends GutTest

var _viewport: SubViewport
var _tree: SkillTreeUI
var _old_language: String
var _old_readable: bool


func before_each() -> void:
	_old_language = Loc.language
	_old_readable = Settings.readable_font
	Loc.set_language("cs")
	GameState.new_game()
	GameState.level = 2
	_viewport = SubViewport.new()
	_viewport.size = Vector2i(1280, 720)
	add_child_autofree(_viewport)
	_tree = SkillTreeUI.new()
	_viewport.add_child(_tree)
	_tree.open()
	await wait_process_frames(3)


func after_each() -> void:
	_tree.close()
	get_tree().paused = false
	Loc.set_language(_old_language)
	Settings.readable_font = _old_readable
	UiTheme.refresh_appearance()


func _move(point: Vector2) -> void:
	var motion := InputEventMouseMotion.new()
	motion.position = point
	_viewport.push_input(motion, true)


func _click(point: Vector2) -> void:
	var press := InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.position = point
	press.pressed = true
	_viewport.push_input(press, true)
	press.pressed = false
	_viewport.push_input(press, true)


func _press(keycode: Key) -> void:
	var press := InputEventKey.new()
	press.keycode = keycode
	press.pressed = true
	_viewport.push_input(press, true)
	press.pressed = false
	_viewport.push_input(press, true)


func test_hover_crosses_the_gap_and_closes_after_leaving_both_controls() -> void:
	var node := _tree.buttons.fire_heat as Button
	_move(node.get_global_rect().get_center())
	assert_true(_tree._skill_card.visible)
	assert_false(_tree._pinned)
	assert_eq(node.tooltip_text, "")
	_move(Vector2(4, 4))
	await get_tree().create_timer(0.06).timeout
	assert_true(_tree._skill_card.visible, "prodleva při přechodu z uzlu")
	var card_rect := _tree._skill_card.get_global_rect()
	_move(card_rect.get_center())
	await get_tree().create_timer(SkillTreeUI.CARD_GRACE + 0.06).timeout
	assert_true(_tree._skill_card.visible)
	assert_eq(_tree._skill_card.get_global_rect(), card_rect)
	_move(Vector2(4, 4))
	await get_tree().create_timer(SkillTreeUI.CARD_GRACE + 0.06).timeout
	assert_false(_tree._skill_card.visible)


func test_click_pins_replaces_and_dismisses_the_card() -> void:
	var first := (_tree.buttons.fire_ground as Button).get_global_rect().get_center()
	_move(first)
	_click(first)
	_move(Vector2(4, 4))
	await get_tree().create_timer(SkillTreeUI.CARD_GRACE + 0.06).timeout
	assert_true(_tree._pinned)
	assert_eq(_tree._selected, "fire_ground")
	# Karta s videem zakryje část stromu: vezmi viditelný uzel mimo ni.
	var card := _tree._skill_card.get_global_rect()
	var other := ""
	for id: String in _tree.buttons:
		var center: Vector2 = _tree.buttons[id].get_global_rect().get_center()
		if id != "fire_ground" and _tree.buttons[id].is_visible_in_tree() and not card.grow(8.0).has_point(center) and _tree._graph.get_global_rect().has_point(center):
			other = id
			break
	assert_ne(other, "", "mimo kartu zůstává aspoň jeden uzel")
	var next: Vector2 = _tree.buttons[other].get_global_rect().get_center()
	_move(next)
	_click(next)
	assert_true(_tree._pinned)
	assert_eq(_tree._selected, other)
	_move(Vector2(4, 4))
	_click(Vector2(4, 4))
	assert_false(_tree._skill_card.visible)
	assert_true(_tree.visible)


func test_keyboard_previews_pins_and_learns_then_escape_closes_one_layer_at_a_time() -> void:
	var node := _tree.buttons.fire_heat as Button
	node.grab_focus()
	assert_true(_tree._skill_card.visible)
	assert_false(_tree._pinned)
	_press(KEY_ENTER)
	assert_true(_tree._pinned)
	assert_eq(_viewport.gui_get_focus_owner(), _tree._skill_card.learn_button)
	_press(KEY_ENTER)
	assert_true(Skills.has("fire_heat"))
	assert_true(_tree._skill_card.learn_button.disabled)
	_press(KEY_ESCAPE)
	assert_false(_tree._skill_card.visible)
	assert_true(_tree.visible)
	assert_eq(_viewport.gui_get_focus_owner(), node)
	_press(KEY_ESCAPE)
	assert_false(_tree.visible)


func test_controller_can_read_a_locked_card_and_dismiss_it() -> void:
	var node := _tree.buttons.fire_inferno as Button
	node.grab_focus()
	var press := InputEventJoypadButton.new()
	press.button_index = JOY_BUTTON_A
	press.pressed = true
	_viewport.push_input(press, true)
	assert_true(_tree._pinned)
	assert_eq(_viewport.gui_get_focus_owner(), _tree._skill_card._scroll)
	press.button_index = JOY_BUTTON_B
	_viewport.push_input(press, true)
	assert_false(_tree._skill_card.visible)
	assert_true(_tree.visible)


func test_card_explains_requirements_power_and_usage_in_both_languages() -> void:
	_tree.select("fire_inferno")
	var card := _tree._skill_card
	var description := card._text.get_parsed_text()
	assert_string_contains(description, "Potřebuješ úroveň")
	assert_string_contains(description, "máš 2")
	assert_string_contains(description, Skills.txt(Skills.by_id.fire_ground.name))
	assert_string_contains(description, Skills.txt(Skills.by_id.fire_explosion.name))
	assert_string_contains(description, "Použití")
	assert_true(card.learn_button.disabled)
	assert_eq(card._clip.visible, card._clip.stream != null)
	Loc.set_language("en")
	_tree.select("unlock_lightning")
	description = card._text.get_parsed_text()
	assert_string_contains(description, "Requires level 3 (yours: 2)")
	assert_string_contains(description, "Cost: 2 points (available: 2)")
	assert_string_contains(description, "Base element power")
	assert_string_contains(description, str(Skills.by_id.unlock_lightning.code))


func test_card_fits_without_covering_the_node_and_the_code_can_be_scrolled_to() -> void:
	Settings.readable_font = true
	UiTheme.refresh_appearance()
	var card := _tree._skill_card
	for canvas: Vector2i in [Vector2i(1024, 768), Vector2i(1280, 720), Vector2i(1920, 1200), Vector2i(853, 480)]:
		_viewport.size = canvas
		await wait_process_frames(2)
		for id: String in ["fire_heat", "fire_inferno", "unlock_shadow"]:
			_tree.select(id)
			await wait_process_frames(2)
			var bounds := Rect2(Vector2.ZERO, Vector2(canvas))
			assert_true(bounds.encloses(card.get_global_rect()), "%s %s karta v okně" % [canvas, id])
			assert_true(_tree.panel.get_global_rect().encloses(card.get_global_rect()))
			var node := _tree.buttons[id] as Button
			assert_false(card.get_global_rect().intersects(node.get_global_rect()), "%s %s uzel se nezakryl" % [canvas, id])
	assert_true(card._scroll.get_v_scroll_bar().visible)
	assert_gt(card._scroll.get_v_scroll_bar().max_value, card._scroll.get_v_scroll_bar().page)
	card._scroll.scroll_vertical = 10000
	assert_gt(card._scroll.scroll_vertical, 0)
	_tree._graph.focus_point(_tree._graph._positions.unlock_shadow, 4.0)
	await wait_process_frames(2)
	var zoomed := (_tree.buttons.unlock_shadow as Button).get_global_rect()
	assert_true(_tree.panel.get_global_rect().encloses(card.get_global_rect()))
	assert_false(card.get_global_rect().intersects(zoomed))
	var outside := _tree.buttons.shadow_dread as Button
	assert_false(_tree._graph.get_global_rect().intersects(outside.get_global_rect()))
	outside.grab_focus()
	assert_eq(_tree._selected, "shadow_dread")
	assert_true(_tree._graph.get_global_rect().intersects(outside.get_global_rect()))


func test_reactions_button_keeps_the_table_and_opens_mixing_in_the_guide() -> void:
	_tree.close()
	var game := preload("res://scenes/main/village.tscn").instantiate()
	_viewport.add_child(game)
	await wait_process_frames(2)
	var tree: SkillTreeUI = game.skill_tree_ui
	tree.open()
	for reaction: Dictionary in Skills.reaction_list():
		assert_string_contains(tree._help.tooltip_text, Skills.txt(reaction.name))
	tree._help.pressed.emit()
	assert_false(tree.visible)
	var guide: GuideBook = game.guide_book
	assert_true(guide.visible)
	assert_eq(guide._chapters[guide._selected].title_en, "Mixing spells")
	guide.close()


func test_gamepad_reaches_the_first_node_without_a_mouse() -> void:
	var press := InputEventJoypadButton.new()
	press.button_index = JOY_BUTTON_DPAD_DOWN
	press.pressed = true
	_viewport.gui_release_focus()
	_viewport.push_input(press, true)
	assert_true(_viewport.gui_get_focus_owner() in _tree.buttons.values())
	assert_true(_tree._skill_card.visible)

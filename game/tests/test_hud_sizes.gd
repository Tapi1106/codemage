extends GutTest

const PARTS := ["status", "spells", "map", "quest", "messages"]
const RESOLUTIONS := [
	Vector2(800, 900), Vector2(1280, 720), Vector2(1280, 853),
	Vector2(1720, 720), Vector2(1920, 1080), Vector2(2560, 720),
]


func test_hud_parts_fit_at_each_requested_size() -> void:
	for view in RESOLUTIONS:
		var screen := Rect2(Vector2.ZERO, view)
		for factor in [0.5, 1.0, 2.0]:
			var factors := {}
			for part in PARTS:
				factors[part] = factor
			_assert_layout(screen, Hud.calculate_layout(view, factors))
		for part in PARTS:
			_assert_layout(screen, Hud.calculate_layout(view, {part: 2.0}))


func _assert_layout(screen: Rect2, layout: Dictionary) -> void:
	var keys := PARTS + ["boss", "banner", "prompt"]
	for i in keys.size():
		var rect: Rect2 = layout[keys[i]]
		assert_true(rect.has_area(), keys[i])
		assert_true(screen.encloses(rect), "%s %s uvnitř %s" % [keys[i], rect, screen])
		for j in range(i):
			assert_false(rect.intersects(layout[keys[j]]), "%s %s × %s %s" % [keys[i], rect, keys[j], layout[keys[j]]])


func test_live_hud_updates_without_scaling_pixel_fonts() -> void:
	var old_sizes := Settings.hud_sizes.duplicate()
	GameState.new_game()
	GameState.wand_tier = "legendary"
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1280, 720)
	add_child_autofree(viewport)
	var game := preload("res://scenes/main/village.tscn").instantiate()
	viewport.add_child(game)
	for id in ["r1_q01", "r1_q02", "r1_q03"]:
		Quests.start(id)
	game.hud.log_message("Zkušební výstup konzole")
	game.hud.show_banner("Kouzlo rozbito!")
	game.hud.set_prompt("[E] Promluvit")
	await wait_process_frames(4)
	var original_map: Vector2 = game._minimap.size
	for part in PARTS:
		Settings.set_hud_size(part, 2.0)
	await wait_process_frames(4)
	assert_gt(game._minimap.size.x, original_map.x)
	assert_eq(game._minimap.get_theme_default_font_size(), 22)
	for resolution in [Vector2i(1280, 720), Vector2i(800, 900), Vector2i(1920, 1080)]:
		viewport.size = resolution
		await wait_process_frames(5)
		var names := ["Vitals", "Slots", "HudMap", "HudQuests", "Console", "Banner"]
		var rectangles: Array[Rect2] = []
		for part in names:
			var control: Control = game.hud.find_child(part, true, false)
			var rect := control.get_global_rect()
			assert_true(Rect2(Vector2.ZERO, Vector2(resolution)).encloses(rect), "%s %s" % [part, rect])
			assert_eq(control.scale, Vector2.ONE)
			for other in rectangles:
				assert_false(rect.intersects(other), "%s %s × %s" % [part, rect, other])
			rectangles.append(rect)
	Settings.hud_sizes = old_sizes
	Settings.hud_changed.emit()

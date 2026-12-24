extends GutTest
## D-267: části herní obrazovky mají velikost podle Nastavení, nikdy se nepřekryjí a zůstanou na obrazovce.

const PARTS := ["status", "spells", "map", "quest", "messages"]
const RESOLUTIONS := [
	Vector2(800, 560), Vector2(800, 900), Vector2(960, 600), Vector2(1080, 1920), Vector2(1280, 720), Vector2(1280, 853),
	Vector2(1366, 768), Vector2(1706, 960), Vector2(1720, 720), Vector2(1920, 1080), Vector2(1920, 1280),
	Vector2(2293, 960), Vector2(2560, 720), Vector2(3413, 960),
]


func test_hud_parts_fit_at_each_requested_size() -> void:
	for view in RESOLUTIONS:
		var screen := Rect2(Vector2.ZERO, view)
		for unlocked in [1, 2, 4]:
			for factor: float in Settings.HUD_SIZES:
				var factors := {}
				for part in PARTS:
					factors[part] = factor
				_assert_layout(screen, Hud.calculate_layout(view, factors, true, unlocked))
				for part in PARTS:
					_assert_layout(screen, Hud.calculate_layout(view, {part: factor}, true, unlocked))


## Číslo v Nastavení musí odpovídat tomu, co hráč uvidí: na 1920×1080 je místo na skutečný dvojnásobek.
func test_doubled_part_is_twice_as_large() -> void:
	var view := Vector2(1920, 1080)
	var plain := Hud.calculate_layout(view, {}, true, 2)
	for part in ["status", "spells", "map"]:
		var doubled: Rect2 = Hud.calculate_layout(view, {part: 2.0}, true, 2)[part]
		var before: Rect2 = plain[part]
		assert_almost_eq(doubled.size.y / before.size.y, 2.0, 0.05, part)
		assert_gt(doubled.size.x / before.size.x, 1.7, part)
		var halved: Rect2 = Hud.calculate_layout(view, {part: 0.5}, true, 2)[part]
		assert_lt(halved.get_area(), before.get_area() * 0.55, part)
	assert_eq(Hud.calculate_layout(view, {"quest": 2.0}).quest_font, 44)
	assert_eq(Hud.calculate_layout(view, {"messages": 1.5}).message_font, 33)


## Když není místo, žádná část nesmí skončit menší, než jakou měla v základní velikosti.
func test_growing_everything_never_shrinks_a_part() -> void:
	for view in [Vector2(1280, 720), Vector2(1280, 853), Vector2(1920, 1080), Vector2(2293, 960)]:
		var plain := Hud.calculate_layout(view, {})
		var large := {}
		for part in PARTS:
			large[part] = 2.0
		var grown := Hud.calculate_layout(view, large)
		for part in PARTS:
			assert_gte(grown.fit[part], plain.fit[part], "%s %s" % [view, part])


func _assert_layout(screen: Rect2, layout: Dictionary) -> void:
	var keys := PARTS + ["boss", "banner", "prompt"]
	for i in keys.size():
		var rect: Rect2 = layout[keys[i]]
		assert_true(rect.has_area(), "%s %s" % [keys[i], rect])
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
	Settings.set_hud_size("map", 1.5)
	await wait_process_frames(4)
	assert_gt(game._minimap.size.x, original_map.x)
	for part in PARTS:
		Settings.set_hud_size(part, 2.0)
	await wait_process_frames(4)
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


## Svitek Ady zabírá půlku úzké obrazovky, výzva „[E] Mluvit“ se vedle něj musí dát přečíst.
func test_prompt_stays_readable_beside_a_scroll() -> void:
	var viewport := SubViewport.new()
	add_child_autofree(viewport)
	var hud := Hud.new()
	viewport.add_child(hud)
	for size: Vector2i in [Vector2i(960, 600), Vector2i(1024, 768), Vector2i(1280, 720)]:
		viewport.size = size
		await wait_process_frames(2)
		var scroll := Rect2(size.x - 548.0, 150.0, 530.0, size.y - 300.0)
		hud.set_side_panel(scroll)
		var prompt: Rect2 = hud.layout.prompt
		assert_gte(prompt.size.x, 240.0, str(size))
		assert_false(prompt.intersects(scroll), str(size))
		assert_true(Rect2(Vector2.ZERO, size).encloses(prompt), str(size))
		assert_false(prompt.intersects(hud.layout.messages), str(size))
		hud.set_side_panel(Rect2())

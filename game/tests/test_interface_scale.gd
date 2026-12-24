extends GutTest
## D-267: rozhraní se samo přizpůsobí každému monitoru a hráč si zvětší jednotlivé části obrazovky.


func after_each() -> void:
	Settings.reset_hud_sizes()
	Settings.ui_scale = 0.0
	Settings.fit_interface()


func test_interface_follows_the_screen() -> void:
	for row in [
			# šířka, výška, DPI, očekávané zvětšení
			[1280, 720, 96, 1.0], [1366, 768, 96, 1.0], [1920, 1080, 96, 1.0], [1920, 1200, 96, 1.0],
			[1920, 1280, 144, 1.5],      # Latitude 7320 Detachable: 13" displej se zvětšením 150 %
			[1920, 1080, 120, 1.0], [2560, 1440, 96, 1.5], [3440, 1440, 96, 1.5], [5120, 1440, 96, 1.5],
			[2560, 1600, 144, 1.5], [3840, 2160, 96, 2.0], [3840, 2160, 288, 3.0], [5120, 2880, 96, 2.5],
			[7680, 4320, 96, 4.0], [1280, 720, 288, 1.0], [800, 600, 96, 1.0], [1080, 1920, 96, 1.0]]:
		assert_eq(Settings.interface_factor(Vector2(row[0], row[1]), row[2]), row[3], str(row))


## Ani ručně zvolená velikost nesmí nechat oknům míň místa, než kolik potřebují – jinak by nešla vrátit zpátky.
func test_chosen_size_always_leaves_room_for_windows() -> void:
	for size in [Vector2(1280, 720), Vector2(1920, 1080), Vector2(1920, 1280), Vector2(2560, 1440), Vector2(3840, 2160)]:
		for chosen: float in Settings.UI_SCALES:
			var room: Vector2 = size / Settings.interface_factor(size, 96, chosen)
			assert_gte(room.x, 1280.0, "%s × %s" % [size, chosen])
			assert_gte(room.y, 720.0, "%s × %s" % [size, chosen])
	assert_eq(Settings.interface_factor(Vector2(3840, 2160), 96, 1.5), 1.5, "Menší volba platí.")


func test_part_sizes_survive_saving_and_bad_file() -> void:
	watch_signals(Settings)
	Settings.set_hud_size("map", 1.5)
	assert_signal_emitted(Settings, "hud_changed")
	Settings.save_settings()
	Settings.reset_hud_sizes()
	Settings.load_settings()
	assert_eq(Settings.hud_size("map"), 1.5)
	assert_eq(Settings.hud_size("spells"), 1.0)
	var f := FileAccess.open(Settings.file_path, FileAccess.WRITE)
	f.store_string('{"ui_scale": 1.3, "hud_sizes": {"map": 90, "status": "velký", "neznámé": 1}}')
	f.close()
	Settings.load_settings()
	assert_eq(Settings.hud_size("map"), 2.0)
	assert_eq(Settings.hud_size("status"), 1.0)
	assert_false(Settings.hud_sizes.has("neznámé"))
	assert_eq(Settings.ui_scale, 0.0)
	DirAccess.remove_absolute(ProjectSettings.globalize_path(Settings.file_path))


func test_size_tab_controls_and_resets_each_hud_part() -> void:
	var panel := SettingsPanel.new()
	add_child_autofree(panel)
	var tab := panel._tabs.get_node("settings_size") as Button
	tab.button_pressed = true
	tab.pressed.emit()

	var sliders := panel.find_children("HUDSize_*", "HSlider", true, false)
	assert_eq(sliders.size(), Settings.HUD_PARTS.size())
	watch_signals(Settings)
	for part: String in Settings.HUD_PARTS:
		var slider := panel.find_child("HUDSize_" + part, true, false) as HSlider
		assert_true(slider.is_visible_in_tree())
		assert_eq(slider.step, 0.25)
		slider.value = 1.5
		assert_eq(Settings.hud_size(part), 1.5)
	assert_signal_emit_count(Settings, "hud_changed", Settings.HUD_PARTS.size())

	var map_slider := panel.find_child("HUDSize_map", true, false) as HSlider
	map_slider.grab_focus()
	assert_eq(panel._hud_preview._highlighted, "map")
	var spells_slider := panel.find_child("HUDSize_spells", true, false) as HSlider
	spells_slider.mouse_entered.emit()
	assert_eq(panel._hud_preview._highlighted, "spells")
	spells_slider.mouse_exited.emit()
	assert_eq(panel._hud_preview._highlighted, "map")

	Settings.ui_scale = 1.5
	var reset := panel.find_child("ResetSizes", true, false) as Button
	reset.pressed.emit()
	assert_eq(Settings.ui_scale, 0.0)
	for part: String in Settings.HUD_PARTS:
		var slider := panel.find_child("HUDSize_" + part, true, false) as HSlider
		assert_eq(slider.value, 1.0)
		assert_eq(Settings.hud_size(part), 1.0)


func test_interface_options_include_only_sizes_that_fit_this_window() -> void:
	var panel := SettingsPanel.new()
	add_child_autofree(panel)
	var pick := panel.find_child("InterfaceScale", true, false) as OptionButton
	var window := get_window()
	var dpi := DisplayServer.screen_get_dpi(window.current_screen)
	var automatic := Settings.interface_factor(window.size, dpi)
	assert_eq(pick.get_item_id(0), 0)
	assert_eq(pick.get_item_text(0), Loc.t("ui.interface_automatic") % roundi(automatic * 100.0))
	for index in range(1, Settings.UI_SCALES.size()):
		var factor: float = Settings.UI_SCALES[index]
		var fits := is_equal_approx(factor, Settings.interface_factor(window.size, dpi, factor))
		assert_eq(pick.get_item_index(index) >= 0, fits, str(factor))


func test_window_starts_large_enough_but_inside_the_screen() -> void:
	assert_eq(Settings.window_size(Vector2i(3840, 2080)), Vector2i(2773, 1560))
	assert_eq(Settings.window_size(Vector2i(1366, 728)), Vector2i(1280, 720))
	for screen: Vector2i in [Vector2i(1920, 1040), Vector2i(1920, 1240), Vector2i(3440, 1400), Vector2i(1080, 1880), Vector2i(5120, 2840)]:
		var size: Vector2i = Settings.window_size(screen)
		assert_lte(size.y, screen.y, str(screen))
		assert_lte(size.x, screen.x, str(screen))
		assert_gte(size.x, mini(1280, screen.x))
	assert_eq(Settings.window_size(Vector2i(1024, 728)), Vector2i(1024, 600), "malý monitor")


func test_moving_to_a_monitor_with_another_zoom_refits_the_interface() -> void:
	var dpi := DisplayServer.screen_get_dpi(get_window().current_screen)
	Settings.follow_screen()
	watch_signals(Settings)
	Settings.follow_screen()
	assert_signal_not_emitted(Settings, "screen_changed", "stejný monitor nic nemění")
	Settings.follow_screen(dpi * 2)
	assert_signal_emitted(Settings, "screen_changed")
	Settings.follow_screen()


## Náhled kreslí totéž rozvržení, které potom uvidí hráč, a řekne, když se nastavená velikost nevejde.
func test_preview_uses_the_real_layout_and_tells_what_does_not_fit() -> void:
	var viewport := SubViewport.new()
	viewport.size = Vector2i(1280, 720)
	add_child_autofree(viewport)
	var panel := SettingsPanel.new()
	viewport.add_child(panel)
	assert_false(panel._hud_limit.visible)
	for part: String in Settings.HUD_PARTS:
		Settings.set_hud_size(part, 2.0)
	var expected := Hud.calculate_layout(panel.get_viewport_rect().size, Settings.hud_sizes, true, GameState.wand_slot_count())
	assert_eq(panel._hud_preview.layout().map, expected.map)
	assert_true(panel._hud_limit.visible)
	assert_string_contains(panel._hud_limit.text, Loc.t("ui.hud_size_map"))
	Settings.reset_hud_sizes()
	assert_false(panel._hud_limit.visible)

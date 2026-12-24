extends GutTest
## D-267: rozhraní se samo přizpůsobí každému monitoru a hráč si zvětší jednotlivé části obrazovky.


func after_each() -> void:
	Settings.reset_hud_sizes()
	Settings.ui_scale = 0.0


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


func test_window_starts_large_enough_but_inside_the_screen() -> void:
	assert_eq(Settings.window_size(Vector2i(3840, 2080)), Vector2i(2773, 1560))
	assert_eq(Settings.window_size(Vector2i(1366, 728)), Vector2i(1280, 720))
	for screen: Vector2i in [Vector2i(1920, 1040), Vector2i(1920, 1240), Vector2i(3440, 1400), Vector2i(1080, 1880), Vector2i(5120, 2840)]:
		var size: Vector2i = Settings.window_size(screen)
		assert_lte(size.y, screen.y, str(screen))
		assert_gte(size.x, 1280)

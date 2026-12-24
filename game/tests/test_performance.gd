extends GutTest
## D-264: kvalita grafiky, udržení plynulosti a úspory, které nesmějí změnit hru.


func after_each() -> void:
	GraphicsDetail.level = Settings.graphics_quality


func test_every_quality_defines_the_same_values() -> void:
	assert_eq(GraphicsDetail.LEVELS.size(), Settings.Graphics.size())
	for level: Dictionary in GraphicsDetail.LEVELS:
		assert_eq(level.keys(), GraphicsDetail.LEVELS[0].keys())
	for key in ["scale", "chunks", "tree_chunks", "trees", "grass", "grass_range", "small", "people"]:
		assert_lte(float(GraphicsDetail.LEVELS[0][key]), float(GraphicsDetail.LEVELS[1][key]), key)
		assert_lte(float(GraphicsDetail.LEVELS[1][key]), float(GraphicsDetail.LEVELS[2][key]), key)


func test_integrated_graphics_start_in_performance_mode() -> void:
	var weak := RenderingDevice.DEVICE_TYPE_INTEGRATED_GPU
	assert_eq(Settings.detected_quality(Settings.Graphics.BALANCED, weak), Settings.Graphics.PERFORMANCE)
	assert_eq(Settings.detected_quality(Settings.Graphics.HIGH, weak), Settings.Graphics.HIGH, "vědomou volbu hráče nemění")
	assert_eq(Settings.detected_quality(Settings.Graphics.BALANCED, RenderingDevice.DEVICE_TYPE_DISCRETE_GPU), Settings.Graphics.BALANCED)


func test_resolution_drops_only_when_the_graphics_card_is_late() -> void:
	assert_eq(SmoothFrames.next_scale(0.65, 0.65, 8.0, 60.0, 60.0), 0.65, "stíhá")
	assert_eq(SmoothFrames.next_scale(0.65, 0.65, 15.5, 60.0, 60.0), 0.65, "na hraně, ale plynule")
	assert_eq(SmoothFrames.next_scale(0.65, 0.65, 6.0, 30.0, 60.0), 0.65, "brzdí procesor, horší obraz by nepomohl")
	var lower := SmoothFrames.next_scale(0.65, 0.65, 25.0, 38.0, 60.0)
	assert_lt(lower, 0.65)
	assert_gte(lower, SmoothFrames.LOWEST)
	assert_eq(SmoothFrames.next_scale(0.5, 0.65, 90.0, 10.0, 60.0), SmoothFrames.LOWEST, "níž už ne")
	assert_almost_eq(SmoothFrames.next_scale(0.5, 0.65, 5.0, 60.0, 60.0), 0.55, 0.001, "s rezervou zpátky nahoru")
	assert_eq(SmoothFrames.next_scale(0.5, 0.65, 11.0, 60.0, 60.0), 0.5, "bez rezervy nahoru nejde")


func test_resolution_settles_instead_of_jumping() -> void:
	for full_cost in [20.0, 30.0, 45.0]:      # ms při plném rozlišení, cena roste s počtem bodů
		var scale := 1.0
		var changes := 0
		for second in 40:
			var gpu: float = full_cost * scale * scale
			var next := SmoothFrames.next_scale(scale, 1.0, gpu, minf(60.0, 1000.0 / gpu), 60.0)
			changes += int(next != scale)
			scale = next
		assert_lt(changes, 6, "%.0f ms" % full_cost)
		assert_lt(full_cost * scale * scale, 1000.0 / 60.0)


func test_settings_keep_new_values_and_ignore_nonsense() -> void:
	var before := Settings.to_dict()
	Settings.fps_limit = 30
	Settings.adaptive_resolution = false
	Settings.show_fps = true
	Settings.save_settings()
	Settings.fps_limit = 0
	Settings.adaptive_resolution = true
	Settings.show_fps = false
	Settings.load_settings()
	assert_eq([Settings.fps_limit, Settings.adaptive_resolution, Settings.show_fps], [30, false, true])
	var file := FileAccess.open(Settings.file_path, FileAccess.WRITE)
	file.store_string('{"fps_limit": 7, "show_fps": "ano", "graphics_quality": "x", "language": 5, "music": null, "neznamy": 1}')
	file.close()
	Settings.load_settings()
	assert_eq([Settings.fps_limit, Settings.show_fps, Settings.graphics_quality, Settings.language],
		[0, true, before.graphics_quality, before.language])
	for key in before:
		Settings.set(key, before[key])
	Settings.save_settings()
	Settings.apply()


func test_settings_panel_offers_performance_options() -> void:
	var panel := SettingsPanel.new()
	add_child_autofree(panel)
	var limit := panel.find_child("fps_limit", true, false) as OptionButton
	assert_eq(limit.item_count, 3)
	limit.select(1)
	limit.item_selected.emit(1)
	assert_eq(Settings.fps_limit, 30)
	assert_eq(Engine.max_fps, 30)
	limit.item_selected.emit(0)
	assert_eq(Engine.max_fps, 0)


func test_far_enemies_rest_and_wake_near_the_player() -> void:
	var player := Player.new()
	add_child_autofree(player)
	player.set_physics_process(false)
	var enemy := Enemy.new()
	enemy.kind = "slime"
	add_child_autofree(enemy)
	enemy.set_physics_process(false)
	enemy.target = player
	player.global_position = Vector3(Enemy.SLEEP_DISTANCE + 5.0, 0, 0)
	assert_true(enemy._asleep(0.016), "daleko od hráče odpočívá")
	assert_false(enemy.sprite.is_playing(), "v dálce se nestřídají ani snímky")
	player.global_position = Vector3(5, 0, 0)
	for i in 40:
		enemy._asleep(0.016)
	assert_false(enemy._asleep(0.016), "do půl vteřiny si hráče všimne")
	assert_true(enemy.sprite.is_playing())
	player.global_position = Vector3(Enemy.SLEEP_DISTANCE + 5.0, 0, 0)
	enemy.burn_time = 2.0
	assert_false(enemy._asleep(0.016), "hořící nepřítel hoří dál i v dálce")
	enemy.burn_time = 0.0
	enemy.mark_time = 2.0
	assert_false(enemy._asleep(0.016), "elementární značka mezitím vyprší")
	enemy.mark_time = 0.0
	enemy.state = Enemy.State.CHASE
	assert_false(enemy._asleep(0.016), "pronásledování se nepřeruší")


func test_lamps_split_the_ground_into_small_parts() -> void:
	var dark := GridWorld.new()
	add_child_autofree(dark)
	dark.load_text("\n".join(range(24).map(func(_i): return ".".repeat(24))))
	var lit := GridWorld.new()
	add_child_autofree(lit)
	lit.load_text("\n".join(range(24).map(func(i): return ("t....t...." + ".".repeat(14)) if i % 6 == 0 else ".".repeat(24))))
	assert_eq(dark.find_children("Ground_grass*", "MeshInstance3D", false, false).size(), 1)
	var parts := lit.get_children().filter(func(n): return n is MeshInstance3D and n.position == Vector3.ZERO and n.cast_shadow == GeometryInstance3D.SHADOW_CASTING_SETTING_OFF and n.name != "Flowers")
	assert_gte(parts.size(), 9)
	for part: MeshInstance3D in parts:
		assert_lte(part.get_aabb().get_longest_axis_size(), 8.0)


## Změna kvality se propíše i do sdílených materiálů, které zrovna nikdo nepoužívá, a dohled trávy.
func test_quality_change_updates_shared_materials() -> void:
	var before := GraphicsDetail.level
	GraphicsDetail.level = 0
	var field := Visual.vanishing(Visual.world_material(), "fields")
	Visual.refit(get_tree())
	assert_eq(field.get_shader_parameter("vanish"), GraphicsDetail.value("fields"))
	assert_eq(Visual.grass_material().get_shader_parameter("grass_range"), GraphicsDetail.value("grass_range"))
	GraphicsDetail.level = 2
	Visual.refit(get_tree())
	assert_eq(field.get_shader_parameter("vanish"), 0.0)
	assert_eq(Visual.grass_material().get_shader_parameter("grass_range"), 90.0)
	GraphicsDetail.level = before
	Visual.refit(get_tree())


## Lampa těsně za hranicí osvětluje i tento blok, proto se počítá do dělení země.
func test_ground_counts_lamps_of_neighbouring_blocks() -> void:
	var grid := GridWorld.new()
	add_child_autofree(grid)
	grid.streamed_tile = func(x: int, z: int) -> String: return "t" if z == -2 and x in [2, 8, 14, 20] else "."
	grid.load_text("\n".join(range(24).map(func(_i): return ".".repeat(24))))
	assert_eq(grid._ground_cell(), 8)


func test_settings_sections_keep_hidden_controls_and_wrap_tabs() -> void:
	var panel := SettingsPanel.new()
	panel.theme = UiTheme.get_theme()
	panel.size.x = 540
	add_child_autofree(panel)
	await wait_process_frames(3)
	var graphics := panel.find_child("graphics_quality", true, false) as OptionButton
	var difficulty := panel.find_child("difficulty", true, false) as OptionButton
	assert_true(graphics.is_visible_in_tree())
	assert_false(difficulty.is_visible_in_tree())
	assert_gt(panel._tabs.get_line_count(), 1)

	var game_tab := panel._tabs.get_node("settings_game") as Button
	game_tab.button_pressed = true
	game_tab.pressed.emit()
	assert_true(difficulty.is_visible_in_tree())
	assert_false(graphics.is_visible_in_tree())
	assert_false(panel._tabs.get_child(0).button_pressed)


## Kopie materiálu ve vlákně se ptá vykreslovače v hlavním vlákně. Obyčejné čekání při odchodu z oblasti hru zastavilo navždy.
func test_waiting_for_a_worker_answers_its_questions() -> void:
	var base := Visual.world_material(0, 0.0)
	var copies := []
	var task := WorkerThreadPool.add_task(func() -> void: copies.append(base.duplicate()))
	var deadline := Time.get_ticks_msec() + 5000
	WorldTerrain._serve_until(func() -> bool: return WorkerThreadPool.is_task_completed(task) or Time.get_ticks_msec() > deadline)
	assert_true(WorkerThreadPool.is_task_completed(task))
	WorkerThreadPool.wait_for_task_completion(task)
	assert_eq(copies.size(), 1)

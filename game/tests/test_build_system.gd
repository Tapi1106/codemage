extends GutTest
## DESIGN 3.8–3.9: Stats build(), cena bodů s klesajícím výnosem, stropy, level(), úrovně a škálování magií.


func before_each() -> void:
	Settings.difficulty = "kouzelnik"   # testy pravidel počítají se standardní obtížností
	GameState.new_game()


func _code(hp: int, speed: int, magic: int, mana: int, regen: int) -> String:
	return "Stats build() {\n    Stats s;\n    s.hp = %d;\n    s.speed = %d;\n    s.magic = %d;\n    s.mana = %d;\n    s.regen = %d;\n    return s;\n}\n" % [hp, speed, magic, mana, regen]


func test_point_cost_brackets() -> void:
	assert_eq(BuildSystem.point_cost(0), 0)
	assert_eq(BuildSystem.point_cost(5), 5)
	assert_eq(BuildSystem.point_cost(6), 7)
	assert_eq(BuildSystem.point_cost(10), 15)
	assert_eq(BuildSystem.point_cost(11), 18)
	assert_eq(BuildSystem.point_cost(16), 34)


func test_default_and_examples_fit_start_points() -> void:
	for code in [Balance.build.default_code, Balance.build.examples.tank, Balance.build.examples.runner, Balance.build.examples.mage]:
		var r := BuildSystem.evaluate(code, int(Balance.build.start_points))
		assert_true(r.ok, str(r.errors))


func test_over_budget_is_rejected() -> void:
	var r := BuildSystem.evaluate(_code(10, 0, 0, 0, 0), 10)
	assert_false(r.ok, "10 bodů do HP stojí 15")
	assert_string_contains(str(r.errors), "chybí 5 bodů")


func test_negative_points_rejected() -> void:
	var r := BuildSystem.evaluate(_code(12, -2, 0, 0, 0), 30)
	assert_false(r.ok)


func test_final_stats_table_and_caps() -> void:
	var f := BuildSystem.final_stats({"hp": 4, "speed": 2, "magic": 3, "mana": 1, "regen": 2})
	assert_eq(f.max_hp, 140)
	assert_almost_eq(float(f.speed), 3.4, 0.001)
	assert_eq(int(f.magic), 3)
	assert_eq(f.max_mana, 110)
	assert_almost_eq(float(f.regen), 3.0, 0.001)
	var capped := BuildSystem.final_stats({"hp": 99, "speed": 99})
	assert_eq(capped.max_hp, 400)
	assert_almost_eq(float(capped.speed), 6.0, 0.001)


func test_build_can_read_level_only() -> void:
	GameState.level = 4
	GameState.set_phase(2)
	var code := "Stats build() {\n    Stats s;\n    s.hp = level() >= 4 ? 6 : 1;\n    return s;\n}\n"
	var r := BuildSystem.evaluate(code)
	assert_true(r.ok, str(r.errors))
	assert_eq(int(r.points.hp), 6)
	var cheat := BuildSystem.evaluate("Stats build() {\n    Stats s;\n    s.hp = 1;\n    print(1);\n    return s;\n}\n")
	assert_false(cheat.ok, "build() nesmí volat nic kromě level()")


func test_step_limit_500() -> void:
	GameState.set_phase(3)
	var r := BuildSystem.evaluate("Stats build() {\n    Stats s;\n    for (int i = 0; i < 1000; i++) s.hp = 1;\n    return s;\n}\n")
	assert_false(r.ok)


func test_levels_from_xp_and_points_per_level() -> void:
	assert_eq(GameState.level, 1)
	assert_eq(GameState.build_points(), 10)
	GameState.add_xp(int(Balance.levels.xp_to_next[0]))
	assert_eq(GameState.level, 2)
	assert_eq(GameState.build_points(), 13)
	GameState.add_xp(int(Balance.levels.xp_to_next[1]))
	assert_eq(GameState.level, 3)


func test_magic_scaling() -> void:
	assert_almost_eq(Balance.magic_scale(0), 1.0, 0.001)
	assert_almost_eq(Balance.magic_scale(10), 1.4, 0.001)
	assert_eq(Balance.extra_item_lines(5), 0)
	assert_eq(Balance.extra_item_lines(12), 2)
	assert_eq(Balance.extra_item_lines(30), 5)


func test_apply_changes_live_player() -> void:
	var game = load("res://scenes/main/game.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var r := BuildSystem.evaluate(Balance.build.examples.tank, 10)
	BuildSystem.apply(r)
	assert_eq(game.player.max_hp, int(r.final.max_hp))
	assert_almost_eq(game.player.speed, float(r.final.speed), 0.001)


func test_altar_editor_applies_build() -> void:
	var game = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var altars := get_tree().get_nodes_in_group("interactable").filter(func(n): return n is InteractPoint and n.kind == "altar")
	assert_eq(altars.size(), 1, "Oltář Sebe ve vesnici")
	altars[0].interact(game)
	assert_true(game.build_editor.visible)
	game.build_editor.code_panel.set_code(Balance.build.examples.mage)
	assert_true(game.build_editor.apply_build())
	assert_eq(GameState.build_code, Balance.build.examples.mage)
	assert_eq(int(game.player.magic), 5)
	game.build_editor.close()


func test_stat_button_spends_one_level_point_and_saves_it() -> void:
	var game = load("res://scenes/main/forest.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	game.hud.character_stats_requested.emit()
	assert_true(game.build_editor.visible)
	assert_eq(GameState.unspent_level_stat_points(), 0)
	assert_false(BuildSystem.spend_level_point("hp"))
	game.build_editor.close()
	GameState.add_xp(int(Balance.levels.xp_to_next[0]))
	assert_eq(GameState.unspent_level_stat_points(), 1)
	assert_eq(GameState.build_points(), 13)
	game.hud.character_stats_requested.emit()
	assert_true(game.build_editor.visible)
	game.build_editor._bonus_buttons[0].pressed.emit()
	assert_eq(GameState.unspent_level_stat_points(), 0)
	assert_eq(GameState.level_stat_points.hp, 1)
	assert_eq(game.player.max_hp, 150)
	assert_false(BuildSystem.spend_level_point("hp"))
	game.build_editor.close()
	assert_true(GameState.load_data(0))
	assert_eq(GameState.level_stat_points.hp, 1)
	assert_eq(GameState.player_stats.max_hp, 150)

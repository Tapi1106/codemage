extends GutTest
## M5: boss s 3 hackovatelnými kouzly, zpomalení času, zamčené řádky, Hack Points, vyhodnocení.

const Arena := preload("res://scenes/main/boss_r1.tscn")

var game: Node
var boss: Boss
var player: Player


func before_each() -> void:
	GameState.reset()
	game = Arena.instantiate()
	add_child_autofree(game)
	Equipment.reset()   # testy počítají s hráčem bez brnění
	await wait_physics_frames(2)
	boss = game.boss
	player = game.player
	boss.set_physics_process(false)    # boss sesílá jen na pokyn testu


func after_each() -> void:
	Engine.time_scale = 1.0


func _cast(id: String) -> BossProjectile:
	return boss.cast_spell(id)


func _hack(p: BossProjectile, find: String, replace: String) -> Dictionary:
	game.hack_system.start(p)
	var code: String = game.hack_editor.code_panel.get_code().replace(find, replace)
	game.hack_editor.code_panel.set_code(code)
	return game.hack_editor.submit()


func test_boss_spell_sources_compile_in_phase_1() -> void:
	for id in ["r1_int_strike", "r1_divide", "r1_self_heal"]:
		var d := BossSpellDef.load_def(id)
		var rt := CppLiteRuntime.new()
		assert_true(rt.compile(d.source, d.flags()).ok, id)
		assert_false(d.editable_lines.is_empty(), id + " má editovatelné řádky")


func test_boss_is_immune_to_normal_spells() -> void:
	assert_eq(boss.take_hit(50, 1, player), 0)
	assert_eq(boss.hp, boss.max_hp)


func test_unhacked_spell_hits_player() -> void:
	_cast("r1_int_strike")
	await wait_seconds(3.5)
	assert_eq(player.hp, player.max_hp - 30)
	assert_eq(boss.hp, boss.max_hp)


func test_hack_slows_time_and_restores_it() -> void:
	var p := _cast("r1_int_strike")
	game.hack_system.start(p)
	assert_almost_eq(Engine.time_scale, 0.05, 0.001)
	assert_true(game.hack_editor.is_open())
	game.hack_editor.submit()
	assert_almost_eq(Engine.time_scale, 1.0, 0.001)


func test_hack_hit_false_makes_spell_miss() -> void:
	var p := _cast("r1_int_strike")
	var r := _hack(p, "s.hit = true;", "s.hit = false;")
	assert_eq(r.outcome, "applied")
	await wait_seconds(3.5)
	assert_eq(player.hp, player.max_hp)


func test_hack_target_caster_reflects_to_boss() -> void:
	var p := _cast("r1_int_strike")
	var r := _hack(p, "s.target = target;", "s.target = caster;")
	assert_eq(r.outcome, "applied")
	await wait_seconds(2.0)
	assert_eq(boss.hp, boss.max_hp - 30)
	assert_eq(player.hp, player.max_hp)


func test_negative_damage_heals_player() -> void:
	player.hp = 50
	var p := _cast("r1_int_strike")
	_hack(p, "s.damage = 30;", "s.damage = -30;")
	await wait_seconds(3.5)
	assert_eq(player.hp, 80)


func test_editing_locked_line_is_rejected() -> void:
	var p := _cast("r1_divide")
	var r := _hack(p, "s.target = target;", "s.target = caster;")
	assert_eq(r.outcome, "locked_violation")


func test_too_many_hack_points_is_rejected() -> void:
	var p := _cast("r1_int_strike")
	game.hack_system.start(p)
	var code: String = game.hack_editor.code_panel.get_code()
	code = code.replace("s.hit = true;", "s.hit = false;").replace("s.damage = 30;", "s.damage = -1;").replace("s.target = target;", "s.target = caster;")
	game.hack_editor.code_panel.set_code(code)
	var r: Dictionary = game.hack_editor.submit()
	assert_eq(r.outcome, "too_many_points")


func test_division_by_zero_crashes_spell_and_hurts_boss() -> void:
	var p := _cast("r1_divide")
	var r := _hack(p, "int parts = 3;", "int parts = 0;")
	assert_eq(r.outcome, "crash")
	assert_eq(boss.hp, boss.max_hp - 30)


func test_integer_division_to_zero_gives_bonus() -> void:
	player.mana = 10
	var p := _cast("r1_divide")
	_hack(p, "int parts = 3;", "int parts = 500;")
	await wait_seconds(4.0)
	assert_eq(player.hp, player.max_hp, "120 / 500 = 0 → žádné poškození")
	assert_gt(player.mana, 40.0, "bonus many")


func test_self_heal_turned_into_damage() -> void:
	boss.hp = 200
	var p := _cast("r1_self_heal")
	var r := _hack(p, "double factor = 1.5;", "double factor = -1.5;")
	assert_eq(r.outcome, "applied")
	await wait_seconds(3.5)
	assert_eq(boss.hp, 140, "léčba −60 → poškození 60")


func test_timeout_keeps_original_spell() -> void:
	game.hack_system.difficulty_time_scale = 0.01   # 0,2 s
	var p := _cast("r1_int_strike")
	game.hack_system.start(p)
	await wait_seconds(0.4, "reálný čas")
	await wait_process_frames(2)
	assert_false(game.hack_editor.is_open())
	assert_almost_eq(Engine.time_scale, 1.0, 0.001)


func test_boss_can_only_be_defeated_by_hacking() -> void:
	# bez hackování: 6 kouzel, boss má pořád plné HP
	for i in 6:
		player.hp = player.max_hp
		boss.take_hit(40, 1, player)
		_cast("r1_int_strike")
		await wait_seconds(0.2)
	assert_eq(boss.hp, boss.max_hp)
	# s hackováním: odrážej kouzla, dokud boss nepadne
	for p in get_tree().get_nodes_in_group("hackable"):
		p.queue_free()
	var casts := 0
	while boss.is_alive() and casts < 12:
		var p := _cast("r1_int_strike")
		_hack(p, "s.target = target;", "s.target = caster;")
		await wait_seconds(1.2)
		casts += 1
	assert_false(boss.is_alive(), "boss poražen po %d odražených kouzlech" % casts)


func test_boss_bar_is_in_hud_top_and_camera_frames_boss() -> void:
	var bar: Control = game.hud.get_node("BossBar")
	assert_not_null(bar)
	assert_lt(bar.get_global_rect().position.y, 30.0, "lišta je nahoře")
	assert_eq(game.camera.secondary_target, boss)

extends GutTest
## Strážce Typů (DESIGN 5 + D-025, D-119): kouzla tlak / obr / přesná rána / dvojitý náboj. Rozbité kouzlo
## (poškození ≤ 0, přetečení / dělení nulou, minutí) se jen zruší; omráčí ho až odražené kouzlo
## (s.target = strazce), které mu ubere svou sílu. Během omráčení hráč útočí plnou silou.

const Arena := preload("res://scenes/main/boss_r1.tscn")

var game: Node
var boss: Boss
var player: Player


func before_each() -> void:
	Settings.difficulty = "kouzelnik"   # testy pravidel počítají se standardní obtížností
	GameState.reset()
	game = Arena.instantiate()
	add_child_autofree(game)
	Equipment.reset()   # testy počítají s hráčem bez brnění
	await wait_physics_frames(2)
	boss = game.boss
	player = game.player
	boss.set_physics_process(false)    # boss sesílá jen na pokyn testu
	if game.guardian_guide:
		game.guardian_guide.close()     # návod při prvním příchodu – testy ho zavřou


func after_each() -> void:
	Engine.time_scale = 1.0


func _cast(id: String) -> BossProjectile:
	return boss.cast_spell(id)


func _hack(p: BossProjectile, find: String, replace: String) -> Dictionary:
	game.hack_system.start(p)
	var code: String = game.hack_editor.code_panel.get_code()
	assert_true(code.contains(find), "kód obsahuje " + find)
	game.hack_editor.code_panel.set_code(code.replace(find, replace))
	return game.hack_editor.submit()


func test_boss_spell_sources_compile_and_are_valid() -> void:
	for id in ["r1_tlak", "r1_obr", "r1_presnost", "r1_naboj"]:
		var d := BossSpellDef.load_def(id)
		assert_true(CppLiteRuntime.new().compile(d.source, d.flags()).ok, id)
		assert_false(d.editable_lines.is_empty(), id + " má editovatelné řádky")
		var r := d.evaluate(d.source, 1, func(_f, _a): return null)
		assert_true(r.ok, id + ": původní kouzlo běží bez chyby (žádné UB)")
		assert_eq(BossProjectile.broken_reason(r.spell), "", id + ": původní kouzlo není rozbité")


func test_guardian_shield_reduces_damage_and_updates_percentage() -> void:
	assert_eq(boss.take_hit(50, 1, player), 10)
	assert_eq(boss.hp, boss.max_hp - 10)
	assert_string_contains(game.hud.get_node("BossBar").find_child("BossName", true, false).text, "96 % HP")


func test_unhacked_tlak_hits_player_for_33() -> void:
	_cast("r1_tlak")
	await wait_seconds(4.0)
	assert_eq(player.hp, player.max_hp - 33, "100 / 3 = 33 (celočíselné dělení)")


func test_helmet_hook_filters_boss_spell_with_tier_cap() -> void:
	var helmet := ItemData.create("helmet", "common")
	helmet.code = "void onSpellIncoming(Spell& s, Mage& me) { s.damage = 0; }"
	assert_true(helmet.compile())
	Equipment.equip(helmet)
	var p := _cast("r1_tlak")
	p._land(player)
	assert_eq(player.hp, player.max_hp - 27, "běžná helma sníží poškození nejvýše o 20 %")
	Equipment.unequip("helmet")


func test_hack_slows_time_and_restores_it() -> void:
	var p := _cast("r1_tlak")
	game.hack_system.start(p)
	assert_almost_eq(Engine.time_scale, 0.05, 0.001)
	game.hack_editor.submit()
	assert_almost_eq(Engine.time_scale, 1.0, 0.001)


func test_integer_division_to_zero_cancels_spell_without_stun() -> void:
	var p := _cast("r1_tlak")
	var r := _hack(p, "int stit = 3;", "int stit = 200;")
	assert_eq(r.outcome, "broken", "100 / 200 = 0 → poškození 0")
	assert_false(boss.is_stunned(), "rozbité kouzlo se jen zruší, štít drží")
	assert_eq(boss.hp, boss.max_hp)
	await wait_seconds(1.0)
	assert_eq(player.hp, player.max_hp)


func _await_resolved(p: BossProjectile) -> void:
	for i in 120:
		if not is_instance_valid(p):
			return
		await wait_physics_frames(1)


func test_reflected_spell_hits_guardian_and_stuns() -> void:
	var p := _cast("r1_tlak")
	var r := _hack(p, "s.target = t;", "s.target = strazce;")
	assert_eq(r.outcome, "reflected", "jediná změna: cíl = sesílatel")
	await _await_resolved(p)
	assert_true(boss.is_stunned(), "odraz omráčí")
	assert_eq(boss.hp, boss.max_hp - 33, "vlastní kouzlo mu ubere svou sílu (100 / 3) mimo štít")
	assert_eq(game.hud.banner_text(), "Odraženo!")
	assert_eq(player.hp, player.max_hp)


func test_division_by_zero_breaks_spell() -> void:
	var p := _cast("r1_tlak")
	var r := _hack(p, "int stit = 3;", "int stit = 0;")
	assert_eq(r.outcome, "broken")
	assert_eq(r.reason, "division_by_zero")
	assert_false(boss.is_stunned())


func test_overflow_is_undefined_behaviour_and_breaks_spell() -> void:
	var p := _cast("r1_obr")
	var r := _hack(p, "int rana = 25;", "int rana = 100;")
	assert_eq(r.outcome, "broken")
	assert_eq(r.reason, "overflow", "přetečení signed int = UB → běhová chyba")
	assert_string_contains(str(r.message), "Přetečení")
	assert_false(boss.is_stunned())


func test_obr_small_change_still_hits() -> void:
	var p := _cast("r1_obr")
	var r := _hack(p, "int rana = 25;", "int rana = 40;")
	assert_eq(r.outcome, "applied", "2147483600 + 40 se do intu vejde")
	assert_false(boss.is_stunned())


func test_bool_condition_makes_spell_miss_without_stun() -> void:
	var p := _cast("r1_presnost")
	var r := _hack(p, "s.hit = vzdalenost < 5;", "s.hit = vzdalenost > 5;")
	assert_eq(r.outcome, "broken")
	assert_false(boss.is_stunned())


func test_stunned_boss_takes_player_damage_then_recovers() -> void:
	var p := _cast("r1_tlak")
	_hack(p, "s.target = t;", "s.target = strazce;")
	await _await_resolved(p)
	assert_true(boss.is_stunned())
	var hp_before := boss.hp
	assert_eq(boss.take_hit(20, 1, player), 20)
	assert_eq(boss.hp, hp_before - 20)
	boss._cast_timer = 99.0
	boss.set_physics_process(true)
	await wait_seconds(float(Balance.boss.stun_seconds) + 0.3)
	assert_false(boss.is_stunned())
	assert_eq(boss.take_hit(20, 1, player), 4, "po omráčení se obnoví štít")


func test_editing_locked_line_is_rejected() -> void:
	var p := _cast("r1_tlak")
	var r := _hack(p, "s.element = Element::Earth;", "s.element = Element::Ice;")
	assert_eq(r.outcome, "locked_violation", "element je zamčený řádek")


func test_too_many_hack_points_is_rejected() -> void:
	var p := _cast("r1_tlak")
	game.hack_system.start(p)
	var code: String = game.hack_editor.code_panel.get_code()
	code = code.replace("int stit = 3;", "double stit = 3.5 * 2;").replace("s.damage = 100 / stit;", "s.damage = (100 - 99) / stit;")
	game.hack_editor.code_panel.set_code(code)
	assert_eq(game.hack_editor.submit().outcome, "too_many_points")


func test_timeout_keeps_original_spell() -> void:
	game.hack_system.difficulty_time_scale = 0.01   # 0,2 s
	var p := _cast("r1_tlak")
	game.hack_system.start(p)
	await wait_seconds(0.4, "reálný čas")
	await wait_process_frames(2)
	assert_false(game.hack_editor.is_open())
	assert_almost_eq(Engine.time_scale, 1.0, 0.001)


func test_boss_defeated_by_reflecting_spells_and_hitting_while_stunned() -> void:
	for i in 6:
		boss.take_hit(40, 1, player)
	assert_eq(boss.hp, boss.max_hp - 48, "štít tlumí běžné zásahy")
	var rounds := 0
	while boss.is_alive() and rounds < 20:
		var p := _cast(["r1_tlak", "r1_obr", "r1_presnost"][rounds % 3])
		_hack(p, "s.target = t;", "s.target = strazce;")
		await _await_resolved(p)
		if boss.is_alive():
			assert_true(boss.is_stunned())
			boss.take_hit(30, 1, player)
		await wait_seconds(0.2)
		rounds += 1
	assert_false(boss.is_alive(), "boss poražen po %d odražených kouzlech" % rounds)


func test_boss_bar_is_in_hud_top_and_camera_frames_boss() -> void:
	var bar: Control = game.hud.get_node("BossBar")
	assert_lt(bar.get_global_rect().position.y, 30.0, "lišta je nahoře")
	assert_eq(game.camera.secondary_target, boss)


func test_build_simulation_region1_is_balanced() -> void:
	var times := {}
	for b in ["tank", "runner", "mage"]:
		times[b] = BalanceSim.kill_time(Balance.build.examples[b])
		assert_lt(times[b], float(Balance.boss.simulation.max_kill_seconds), "%s porazí bosse v rozumném čase (%.0f s)" % [b, times[b]])
	var lo: float = times.values().min()
	var hi: float = times.values().max()
	assert_lt(hi / lo, float(Balance.boss.simulation.max_build_ratio), "žádný build není výrazně silnější: %s" % str(times))
	gut.p("Simulace R1: " + str(times))

func test_direct_shot_keeps_aim_while_homing_shot_turns() -> void:
	var straight := _cast("r1_tlak")
	var guided := _cast("r1_obr")
	await wait_physics_frames(2)
	assert_false(straight.def.meta.projectile.homing)
	assert_true(guided.def.meta.projectile.homing)
	var aim := straight._direction
	var prior := guided.global_position
	player.global_position.x += 3.0
	await wait_physics_frames(3)
	assert_eq(straight._direction, aim)
	assert_gt(guided.global_position.x, prior.x)
	assert_eq(player.hp, player.max_hp)


func test_charge_is_hackable_and_needs_both_divisors() -> void:
	var p := _cast("r1_naboj")
	assert_true(p.is_charging())
	var one := p.code.replace("levy = 10", "levy = 241")
	var both := one.replace("pravy = 12", "pravy = 241")
	var result := p.def.evaluate(one, Entities.id_of(player), func(_name, _args): return null)
	assert_true(result.ok)
	assert_eq(int(result.spell.damage), 20)
	game.hack_system.start(p)
	game.hack_editor.code_panel.set_code(both)
	assert_eq(game.hack_editor.submit().outcome, "broken")
	assert_false(boss.is_stunned(), "zneškodněný náboj se jen zruší")


func test_charge_reflects_only_when_weakened() -> void:
	var p := _cast("r1_naboj")
	var reflect_only := p.code.replace("s.target = t;               // [EDIT]", "s.target = strazce;         // [EDIT]")
	var host := func(_name, _args): return null
	var r1 := p.def.evaluate(reflect_only, Entities.id_of(player), host, Entities.id_of(boss))
	assert_eq(int(r1.spell.target), Entities.id_of(player), "přetížený náboj (44) se neodrazí")
	var weakened := reflect_only.replace("levy = 10", "levy = 12")
	var r2 := p.def.evaluate(weakened, Entities.id_of(player), host, Entities.id_of(boss))
	assert_eq(int(r2.spell.damage), 40)
	assert_eq(int(r2.spell.target), Entities.id_of(boss))
	game.hack_system.start(p)
	game.hack_editor.code_panel.set_code(weakened)
	assert_eq(game.hack_editor.submit().outcome, "reflected", "dvě úpravy = odraz")
	await wait_seconds(float(p.def.meta.projectile.charge_seconds) + 0.5)
	assert_true(boss.is_stunned())
	assert_eq(boss.hp, boss.max_hp - 40)
	assert_false(boss._shield_crystal.visible)
	assert_eq(player.hp, player.max_hp)


func test_guide_shows_on_first_arrival_and_boss_waits() -> void:
	GameState.reset()
	var g = Arena.instantiate()
	add_child_autofree(g)
	await wait_physics_frames(2)
	assert_not_null(g.guardian_guide)
	assert_true(g.guardian_guide.visible, "návod při prvním příchodu")
	assert_true(g.boss.hold, "boss čeká, než si hráč návod přečte")
	g.guardian_guide.close()
	assert_false(g.boss.hold)
	assert_true(GameState.flags.has("guardian_guide_seen"))
	var again = Arena.instantiate()
	add_child_autofree(again)
	await wait_physics_frames(2)
	assert_null(again.guardian_guide, "podruhé se návod neukáže")


func test_death_screen_keeps_game_paused_until_a_choice() -> void:
	player.take_damage(player.max_hp + 1, 0, null)
	assert_true(player.is_dead)
	assert_true(game.death_screen.visible)
	assert_true(get_tree().paused)
	var esc := InputEventKey.new()
	esc.keycode = KEY_ESCAPE
	esc.pressed = true
	game.death_screen._input(esc)
	assert_true(game.death_screen.visible)
	game.death_screen.close()

func test_unchanged_charge_releases_one_strong_straight_shot() -> void:
	var p := _cast("r1_naboj")
	await wait_seconds(1.0)
	assert_true(p.is_charging())
	assert_eq(player.hp, player.max_hp)
	await wait_seconds(3.0)
	assert_eq(player.hp, player.max_hp - 44)
	assert_eq(boss.spell_log.back().outcome, "hit")


func test_death_screen_shows_the_three_latest_combat_events() -> void:
	var language := Loc.language
	Loc.language = "cs"
	game._record_combat_event("Stará událost")
	boss.take_hit(50, 1, player)
	game._on_cast_result(0, {"ok": false, "reason": "mana"})
	player.take_damage(player.max_hp + 1, 0, boss)
	var summary: String = game._death_summary.text
	assert_false(summary.contains("Stará událost"))
	assert_string_contains(summary, "štít zeslabil")
	assert_string_contains(summary, "nestačila mana")
	assert_string_contains(summary, boss.display_name + " ti ubral")
	game.death_screen.close()
	Loc.language = language


func test_performance_charge_still_warns_and_can_be_hacked() -> void:
	var previous := Settings.graphics_quality
	Settings.graphics_quality = Settings.Graphics.PERFORMANCE
	var p := _cast("r1_naboj")
	assert_true(p.is_charging())
	assert_null(boss._charge_fx, "bez světla a částic v režimu Výkon")
	assert_gt(boss._charge_left, 0.0, "animace nabíjení stále běží")
	game.hack_system.start(p)
	assert_true(game.hack_editor.visible)
	game.hack_editor._end("abort")
	Settings.graphics_quality = previous


func test_boss_chest_effect_expires_even_when_world_is_paused() -> void:
	boss.on_spell_reflected(boss.max_hp, 1)
	assert_false(game.hud.get_node("BossBar").visible)
	assert_false(boss._shield_crystal.visible)
	var chests := get_tree().get_nodes_in_group("chests")
	var chest: Chest = chests.filter(func(c): return c.kind == "boss")[0]
	assert_not_null(chest.open_now(game))
	var burst := chest.get_node("ChestReward")
	var hinge: Node3D = chest._model.get_node("Lid")
	assert_almost_eq(hinge.rotation_degrees.x, 0.0, 0.01)
	get_tree().paused = true
	# Měří se po snímcích s limitem reálného času: při pomalém softwarovém vykreslování (Linux bez GPU)
	# trvá jeden snímek i 0,3 s a pevný časovač doběhl dřív, než tween vůbec udělal krok.
	var moved := false
	var start := Time.get_ticks_msec()
	while Time.get_ticks_msec() - start < 3000 and is_instance_valid(burst):
		await get_tree().process_frame
		if is_instance_valid(burst) and burst.get_child_count() > 0 and burst.get_child(0).position.length() > 0.2:
			moved = true
			break
	assert_true(moved, "jiskry odměny se rozletí i v pozastaveném světě")
	start = Time.get_ticks_msec()
	while Time.get_ticks_msec() - start < 5000 and (is_instance_valid(burst) or absf(hinge.rotation_degrees.x - Chest.OPEN_ANGLE) > 0.01):
		await get_tree().process_frame
	assert_almost_eq(hinge.rotation_degrees.x, Chest.OPEN_ANGLE, 0.01)
	get_tree().paused = false
	assert_false(is_instance_valid(burst))


func test_defeat_tip_distinguishes_canceling_from_reflecting() -> void:
	var boss := Boss.new()
	boss.boss_id = "type_guardian"
	boss.spell_log = [{"spell": "r1_tlak", "outcome": "broken"}]
	assert_string_contains(boss.defeat_tip(), "s.target = strazce")
	boss.spell_log.append({"spell": "r1_tlak", "outcome": "reflected"})
	assert_false(boss.defeat_tip().contains("s.target = strazce"))
	assert_false(boss.defeat_tip().is_empty())
	boss.free()


func test_projectile_hack_highlight_matches_the_interaction_range() -> void:
	var shot := _cast("r1_tlak")
	shot.global_position = player.global_position + Vector3(0, 0.6, -15.0)
	shot._refresh_combat_signs()
	assert_false(shot.aura.visible)
	assert_true(shot._aim.visible)
	shot.global_position = player.global_position + Vector3(0, 0.6, -3.0)
	shot._refresh_combat_signs()
	assert_true(shot.is_within_hack_range(player))
	assert_true(shot.aura.visible)
	assert_eq(game.hack_system.nearest_hackable(), shot)
	shot.hacked = true
	shot._refresh_combat_signs()
	assert_false(shot.aura.visible)
	assert_null(game.hack_system.nearest_hackable())

extends GutTest
## M4: grimoár, sesílání kouzel, ActionQueue, projektily, mana, nepřítel s HP.

const GameScene := preload("res://scenes/main/game.tscn")
const LOOP_SPELL := """void cast(Mage& me, World& world) {
    for (int i = 0; i < 5; i++) {
        Enemy* e = world.nearestEnemy();
        if (e == nullptr) return;
        me.shoot(Element::Arcane, e->pos() - me.pos(), 8);
        wait(0.15);
    }
}
"""

var game: Node


func before_each() -> void:
	Settings.difficulty = "kouzelnik"   # testy pravidel počítají se standardní obtížností
	GameState.language_phase = 3
	GameState.wand_tier = "rare"
	GameState.reset()
	game = GameScene.instantiate()
	add_child_autofree(game)
	Equipment.reset()   # testy počítají s hráčem bez brnění
	await wait_physics_frames(2)
	BuildSystem.apply_neutral()   # hp 100, mana 100, magie 0


func after_all() -> void:
	GameState.language_phase = 1
	GameState.wand_tier = "common"
	GameState.reset()


func _near_first_enemy(offset := Vector3(-3, 0, 0)) -> Enemy:
	var e: Enemy = game.enemies[0]
	game.player.global_position = e.global_position + offset
	e.set_physics_process(false)   # ať neuteče
	return e


func test_acceptance_loop_spell_kills_enemy() -> void:
	var e := _near_first_enemy()
	GameState.set_spell(2, "Salva", LOOP_SPELL)
	assert_true(GameState.grimoire[2].ok, str(GameState.grimoire[2].diagnostics))
	var r: Dictionary = game.player.caster.cast_slot(2)
	assert_true(r.ok, str(r))
	assert_eq(r.type, "ritual", "cyklus s akcemi = Rituál")
	assert_eq(r.actions, 5, "5 střel na časové ose")
	var hp_before := e.hp
	await wait_seconds(1.6)
	assert_false(is_instance_valid(e) and e.is_alive(), "nepřítel zemřel (HP před: %d)" % hp_before)



func test_familiar_lives_for_60_updates_and_fires_from_its_position() -> void:
	GameState.language_phase = 7
	GameState.wand_tier = "mythic"
	GameState.set_spell(0, "Sova", """class Sova : public Familiar {
    int volani = 0;
public:
    void update(World& world) override {
        if (++volani == 2) shoot(Element::Arcane, Vec2(1, 0), 5);
        if (volani == 60) print(60);
    }
    ~Sova() { print(99); }
};
void cast(Mage& me, World& world) { world.summon(new Sova()); }
""")
	assert_true(GameState.grimoire[0].ok, str(GameState.grimoire[0].diagnostics))
	var result: Dictionary = game.player.caster.cast_slot(0)
	assert_true(result.ok, str(result))
	var helper: Node3D = game.player.caster._familiar
	assert_not_null(helper)
	if helper == null:
		return
	helper.set_process(false)
	var messages: Array[String] = []
	helper.message.connect(func(line: String, _kind: String): messages.append(line))
	var mana: float = game.player.mana
	helper._process(0.25)
	assert_eq(game.player.mana, mana)
	helper._process(0.25)
	assert_eq(game.player.mana, mana - 7.0)
	var shots: Array = game.root3d.get_children().filter(func(node): return node is Projectile)
	assert_eq(shots.size(), 1)
	if shots.size() == 1:
		assert_eq(shots[0].global_position, helper.global_position)
	assert_not_null(helper.session)
	helper._process(14.5)
	assert_eq(messages, ["60", "99"])
	assert_null(helper.session)
	assert_true(helper.is_queued_for_deletion())


func test_mana_is_charged_for_actions_and_steps() -> void:
	_near_first_enemy()
	GameState.set_spell(2, "Salva", LOOP_SPELL)
	var before: float = game.player.mana
	var r: Dictionary = game.player.caster.cast_slot(2)
	assert_eq(r.cost, 5 * (2 + 8) + int(ceil(r.steps / 100.0)), "5 střel × (2 + síla) + ceil(kroky / 100)")
	assert_almost_eq(game.player.mana, before - r.cost, 1.0)


func test_not_enough_mana() -> void:
	GameState.set_spell(2, "Salva", LOOP_SPELL)
	_near_first_enemy()
	game.player.mana = 3
	var r: Dictionary = game.player.caster.cast_slot(2)
	assert_false(r.ok)
	assert_eq(r.reason, "mana")


func test_weakness_doubles_damage() -> void:
	var e: Enemy = game.enemies[0]
	var hp := e.hp
	var dealt := e.take_hit(5, e.weakness, null)
	assert_eq(dealt, 10)
	assert_eq(e.hp, hp - 10)


func test_infinite_loop_spell_is_penalized() -> void:
	GameState.set_spell(1, "Smyčka", "void cast(Mage& me, World& world) { while (true) { } }")
	var before: float = game.player.mana
	var r: Dictionary = game.player.caster.cast_slot(1)
	assert_false(r.ok)
	assert_eq(r.reason, "step_limit")
	assert_lt(game.player.mana, before - 10.0)


func test_segfault_spell_hurts_caster() -> void:
	for e in game.enemies:
		e.queue_free()
	await wait_process_frames(2)
	GameState.set_spell(1, "Nullptr", "void cast(Mage& me, World& world) { Enemy* e = world.nearestEnemy(); me.shoot(Element::Fire, e->pos(), 5); }")
	var r: Dictionary = game.player.caster.cast_slot(1)
	assert_eq(r.reason, "segfault")
	assert_eq(game.player.hp, game.player.max_hp - 10)


func test_heal_and_shield_actions() -> void:
	game.player.hp = 50
	GameState.set_spell(1, "Obrana", "void cast(Mage& me, World& world) { me.heal(20); me.shield(15, 2.0); }")
	var r: Dictionary = game.player.caster.cast_slot(1)
	assert_true(r.ok, str(r))
	await wait_process_frames(2)
	assert_eq(game.player.hp, 70)
	assert_eq(game.player.shield_points, 15)
	game.player.take_damage(10, 0, null)
	assert_eq(game.player.hp, 70, "štít pohltil zásah")
	assert_eq(game.player.shield_points, 5)


func test_wait_spreads_actions_over_time() -> void:
	game.player.hp = 10
	GameState.set_spell(1, "Pomalé léčení", "void cast(Mage& me, World& world) { me.heal(5); wait(0.5); me.heal(5); }")
	game.player.caster.cast_slot(1)
	await wait_process_frames(2)
	assert_eq(game.player.hp, 15)
	await wait_seconds(0.6)
	assert_eq(game.player.hp, 20)


func test_spell_with_errors_cannot_be_cast() -> void:
	GameState.set_spell(1, "Rozbité", "void cast(Mage& me, World& world) { me.heal(5) }")
	assert_false(GameState.grimoire[1].ok)
	var r: Dictionary = game.player.caster.cast_slot(1)
	assert_eq(r.reason, "compile_error")


func test_locked_language_feature_blocks_spell() -> void:
	GameState.set_phase(2)
	GameState.set_spell(1, "Cyklus", LOOP_SPELL)
	assert_false(GameState.grimoire[1].ok)
	assert_eq(GameState.grimoire[1].errors()[0].code, "feature_locked.loops")


func test_wand_slot_limit() -> void:
	GameState.wand_tier = "common"
	var r: Dictionary = game.player.caster.cast_slot(2)
	assert_eq(r.reason, "slot_locked")


func test_wand_statement_limit_blocks_cast() -> void:
	GameState.wand_tier = "common"   # 5 příkazů
	GameState.set_spell(0, "Salva", LOOP_SPELL)   # 6 příkazů
	var r: Dictionary = game.player.caster.cast_slot(0)
	assert_eq(r.reason, "wand_limit")


func test_editor_refuses_to_save_over_limit() -> void:
	GameState.wand_tier = "common"
	var ed: SpellEditor = game.spell_editor
	ed.open(1)
	ed.code_panel.set_code(LOOP_SPELL)
	assert_false(ed.save())
	assert_true(get_tree().paused)
	ed.close()
	assert_false(get_tree().paused)


func test_editor_save_compiles_into_grimoire() -> void:
	var ed: SpellEditor = game.spell_editor
	ed.open(1)
	ed.code_panel.set_code("void cast(Mage& me, World& world) { me.heal(1); }")
	assert_true(ed.save())
	ed.close()
	assert_true(GameState.grimoire[1].ok)
	assert_string_contains(GameState.grimoire[1].code, "heal")


func test_editor_shows_errors_with_line() -> void:
	var ed: SpellEditor = game.spell_editor
	ed.open(1)
	ed.code_panel.set_code("void cast(Mage& me, World& world) {\n  me.heal(5)\n}")
	assert_eq(ed.code_panel.error_count(), 1)
	assert_string_contains(ed.code_panel.diagnostics_view.get_parsed_text(), "Řádek 2")
	ed.close()


func test_print_goes_to_console() -> void:
	GameState.set_spell(1, "Ladění", "void cast(Mage& me, World& world) { print(\"hp=\", me.hp()); }")
	game.player.caster.cast_slot(1)
	assert_string_contains(game.hud.console_text(), "hp=100")


func test_enemy_attacks_player() -> void:
	var e: Enemy = game.enemies[0]
	game.player.global_position = e.global_position + Vector3(0.5, 0, 0)
	await wait_seconds(1.2)
	assert_lt(game.player.hp, game.player.max_hp)


func test_requested_power_over_limit_is_visible_in_preview() -> void:
	var spell := SpellData.new()
	spell.code = "void cast(Mage& me, World& world) { me.shoot(Element::Fire, me.facing(), 100000); }"
	assert_true(spell.compile(GameState.feature_flags()))
	assert_true(spell.analysis.power_was_limited)
	var host := SpellHost.new(null)
	host.call_api("Mage.shoot", [1, 0, Vector2.UP, 100000])
	assert_eq(host.actions[0].args[2], GameState.wand_power_limit())

func test_grimoire_saves_and_exports_only_shots_within_wand_limit() -> void:
	GameState.wand_tier = "common"
	var editor: SpellEditor = game.spell_editor
	editor.open(0)
	var prefix := "void cast(Mage& me, World& world) { me.shoot(Element::Ice, me.facing(), %d); }"
	editor.code_panel.set_code(prefix % 10)
	assert_string_contains(editor.summary_text(), "Mana 13")
	editor.code_panel.set_code(prefix % 25)
	assert_string_contains(editor.summary_text(), "Mana 28")
	assert_true(editor.save())
	var path := GrimoireExport.DIR + "grimoar.cpp"
	var saved_export := FileAccess.get_file_as_string(path)
	assert_string_contains(saved_export, "me.facing(), 25")
	editor.code_panel.set_code(prefix % 1000)
	assert_false(editor.save())
	assert_string_contains(editor.summary_text(), "1000")
	assert_eq(GameState.grimoire[0].code, prefix % 25)
	assert_eq(FileAccess.get_file_as_string(path), saved_export)
	editor.close()


func test_wand_power_is_rechecked_when_casting_existing_spell() -> void:
	GameState.wand_tier = "rare"
	GameState.set_spell(0, "Test", "void cast(Mage& me, World& world) { int power = 35; me.shoot(Element::Fire, me.facing(), power); }")
	GameState.wand_tier = "common"
	var before: float = game.player.mana
	var r: Dictionary = game.player.caster.cast_slot(0)
	assert_false(r.ok)
	assert_eq(r.reason, "wand_power")
	assert_eq(game.player.mana, before)
	GameState.wand_tier = "rare"
	r = game.player.caster.cast_slot(0)
	assert_true(r.ok, str(r))
	if r.ok:
		assert_eq(r.action_list[0].args[2], 35)
		assert_eq(r.cost, 38)
		assert_eq(game.player.mana, before - float(r.cost))


func _equip_trait_wand(style: int, power := -1) -> void:
	Equipment.equip(ItemData.create("wand", "common", false, 0, style))
	var requested := GameState.wand_power_limit() if power < 0 else power
	GameState.set_spell(0, "Test", "void cast(Mage& me, World& world) { me.shoot(Element::Fire, me.facing(), %d); }" % requested)


func _last_shot() -> Projectile:
	return game.root3d.get_children().filter(func(node): return node is Projectile).back()


func test_ember_boosts_strong_shots_and_adds_recovery_to_rapid_casts() -> void:
	_equip_trait_wand(ItemData.WandStyle.EMBER)
	var caster: SpellCaster = game.player.caster
	var first := caster.cast_slot(0)
	assert_true(first.ok, str(first))
	if not first.ok:
		return
	assert_eq(_last_shot().damage, roundi(GameState.wand_power_limit() * first.multiplier * 1.15))
	caster.cooldowns[0] = 0.0
	var second := caster.cast_slot(0)
	assert_true(second.ok)
	assert_almost_eq(second.cooldown - first.cooldown, 0.25, 0.001)


func test_crown_boosts_next_shot_after_dash_once() -> void:
	_equip_trait_wand(ItemData.WandStyle.CROWN, 20)
	var caster: SpellCaster = game.player.caster
	game.player.start_dash(Vector3.FORWARD)
	var first := caster.cast_slot(0)
	assert_true(first.ok, str(first))
	if not first.ok:
		return
	assert_eq(_last_shot().damage, roundi(20 * first.multiplier * 1.15))
	caster.cooldowns[0] = 0.0
	var second := caster.cast_slot(0)
	assert_true(second.ok)
	assert_eq(_last_shot().damage, roundi(20 * second.multiplier))


func test_eclipse_refunds_only_at_range_and_once_per_cast() -> void:
	_equip_trait_wand(ItemData.WandStyle.ECLIPSE, 10)
	var result: Dictionary = game.player.caster.cast_slot(0)
	assert_true(result.ok)
	var p := _last_shot()
	var after_cast: float = game.player.mana
	p._refund_at_range()
	assert_eq(game.player.mana, after_cast)
	p._remaining = p._range * 0.2
	p._refund_at_range()
	assert_eq(game.player.mana, after_cast + 4.0)
	p._refund_at_range()
	assert_eq(game.player.mana, after_cast + 4.0)


func test_range_compares_draft_with_saved_spell_without_spending_real_mana() -> void:
	_equip_trait_wand(ItemData.WandStyle.BASIC, 8)
	var before_mana: float = game.player.mana
	var editor: SpellEditor = game.spell_editor
	editor.open()
	editor.code_panel.set_code("void cast(Mage& me, World& world) { me.shoot(Element::Fire, me.facing(), 14); }")
	editor._open_range()
	var range_ui = editor._range
	assert_true(range_ui.visible)
	assert_string_contains(range_ui._lanes[0].text, "1/1")
	assert_ne(range_ui._lanes[0].text.get_slice("\n", 1), range_ui._lanes[1].text.get_slice("\n", 1))
	range_ui._distance.value = 20
	assert_string_contains(range_ui._lanes[0].text, "0/1")
	range_ui._mana.value = 0
	assert_string_contains(range_ui._lanes[0].text, "Nedostatek many")
	assert_eq(game.player.mana, before_mana)
	range_ui.close()
	editor.close()



func test_programmed_range_limits_both_languages() -> void:
	var range_script = load("res://scripts/ui/spell_range.gd")
	var previous := GameState.coding_language
	for language in ["cpp", "python"]:
		GameState.coding_language = language
		var code := "def cast(me, world):\n    me.shoot(Element.FIRE, me.facing(), 5, 3)\n" if language == "python" else \
			"void cast(Mage& me, World& world) { me.shoot(Element::Fire, me.facing(), 5, 3); }"
		var short: Dictionary = range_script.measure(code, 0, 6.0, 0, 100)
		var long: Dictionary = range_script.measure(code, 0, 2.0, 0, 100)
		assert_eq(short.get("hits", -1), 0, language)
		assert_eq(long.get("hits", -1), 1, language)
	GameState.coding_language = previous


func test_third_person_shot_keeps_its_launch_slope_past_the_crest() -> void:
	var terrain := GridWorld.new()
	autofree(terrain)
	terrain.map_size = Vector2i(3, 1)
	terrain._heights = PackedFloat32Array([0, 0.5, 0.5, 0, 0, 0.5, 0.5, 0])
	var player: Player = game.player
	player.world = terrain
	game._set_camera_perspective(false)
	var start := Vector3(0.5, 12.0, 0.5)
	player.global_position = start
	var host := SpellHost.new(player)
	host.call_api("Mage.shoot", [0, 1, Vector2.RIGHT, 5, 12.0])
	var uphill := Vector3(1, 0.5, 0).normalized()
	assert_almost_eq(host.actions[0].args[4], uphill, Vector3.ONE * 0.001)
	var projectile := Projectile.spawn(game.root3d, player, start, host.actions[0].args[4], 5, 1, "player", 12.0)
	projectile.set_physics_process(false)
	projectile._physics_process(0.25)
	assert_gt(projectile.global_position.x, 2.0)
	assert_almost_eq(projectile.global_position - start, uphill * Projectile.SPEED * 0.25, Vector3.ONE * 0.001)

	player.global_position.x = 1.5
	assert_eq(player.terrain_spell_direction(Vector3.RIGHT), Vector3.RIGHT)
	player.global_position.x = 2.5
	assert_lt(player.terrain_spell_direction(Vector3.RIGHT).y, 0.0)


func test_fast_projectile_hits_visible_upper_body_between_physics_ticks() -> void:
	var enemy: Enemy = game.spawn_enemy("bandit", Vector3(5, 12, 4))
	enemy.global_position = Vector3(5, 12, 4)
	enemy.set_physics_process(false)
	await wait_physics_frames(2)
	var hp := enemy.hp
	var projectile := Projectile.spawn(game.root3d, game.player, Vector3(3, 13.6, 4), Vector3.RIGHT, 5, 1, "player")
	projectile.set_physics_process(false)
	projectile._physics_process(0.5)
	assert_lt(enemy.hp, hp)
	assert_true(projectile.is_queued_for_deletion())


func test_projectile_fades_after_exact_range() -> void:
	var start: Vector3 = game.player.global_position + Vector3.UP * 4.0
	var projectile := Projectile.spawn(game.root3d, game.player, start, Vector3.UP, 5, 1, "player", 2.0)
	projectile.set_physics_process(false)
	projectile._physics_process(2.0)
	assert_almost_eq(projectile.global_position.distance_to(start), 2.0, 0.001)
	projectile._physics_process(1.0 / 60.0)
	assert_true(projectile._fading)
	assert_true(is_instance_valid(projectile))
	await get_tree().create_timer(0.35).timeout
	assert_false(is_instance_valid(projectile))

extends GutTest
## M6: loot, vybavení s kódem, questy, dialogy, lokalizace, ukládání.


func before_each() -> void:
	Settings.difficulty = "kouzelnik"   # testy pravidel počítají se standardní obtížností
	GameState.language_phase = 1
	GameState.reset()
	Equipment.reset()
	Quests.reset()


# ---------------------------------------------------------------- loot

func test_loot_table_rows_sum_to_100() -> void:
	var t := LootSystem.tables()
	for src in t.sources:
		var sum := 0.0
		for v in t.sources[src].tiers:
			sum += float(v)
		assert_almost_eq(sum, 100.0, 0.001, src)
	var slots := 0.0
	for k in t.slots:
		slots += float(t.slots[k])
	assert_almost_eq(slots, 100.0, 0.001, "sloty")


func test_region_bonus_keeps_sum_and_shifts_up() -> void:
	var w := LootSystem.tier_weights("chest_wood", 5)
	var sum := 0.0
	for v in w:
		sum += float(v)
	assert_almost_eq(sum, 100.0, 0.001)
	assert_gt(float(w[3]), 1.0, "Epic posílen bonusem regionu")


func test_loot_is_deterministic_for_seed() -> void:
	var a := {"seed": 7}
	var b := {"seed": 7}
	for i in 5:
		var x := LootSystem.roll("chest_iron", 1, a)
		var y := LootSystem.roll("chest_iron", 1, b)
		assert_eq(x.tier + x.slot, y.tier + y.slot)


func test_pity_guarantees_rare_after_ten_chests() -> void:
	var st := {"seed": 1, "since_rare": 9, "since_legendary": 0}
	var it := LootSystem.roll("chest_wood", 1, st)
	assert_true(it.tier in ["rare", "epic", "legendary", "mythic"])
	assert_eq(int(st.since_rare), 0)


func test_boss_chest_has_minimum_rare() -> void:
	var st := {"seed": 3}
	for i in 20:
		var it := LootSystem.roll("boss_chest", 1, st)
		assert_true(it.tier in ["rare", "epic", "legendary", "mythic"])


# ---------------------------------------------------------------- vybavení

func _player_scene() -> Node:
	var v = load("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(v)
	await wait_physics_frames(2)
	Equipment.reset()
	BuildSystem.apply_neutral()
	return v


func test_armor_onhit_with_own_code_works() -> void:
	var v = await _player_scene()
	var armor := ItemData.create("armor", "rare")
	armor.code = "Damage onHit(Damage incoming, Mage& me) {\n    incoming.amount = incoming.amount / 2;\n    return incoming;\n}\n"
	assert_true(armor.compile(), str(armor.diagnostics))
	Equipment.equip(armor)
	v.player.take_damage(40, 1, null)
	# rare: strop snížení 40 % → místo 20 se uplatní 24
	assert_eq(v.player.hp, 100 - 24)



func test_regional_set_increases_limit_and_survives_reload() -> void:
	var armor := ItemData.create("armor", "common", false, 3)
	var helmet := ItemData.create("helmet", "common", true, 3)
	var gloves := ItemData.create("gloves", "common", true, 2)
	armor.code = "Damage onHit(Damage d, Mage& me) { d.amount -= 1; d.amount -= 1; d.amount -= 1; return d; }"
	assert_false(armor.compile())
	Equipment.equip(armor)
	Equipment.equip(gloves)
	assert_eq(Equipment.set_bonus(armor), 0)
	Equipment.equip(helmet)
	assert_eq(Equipment.set_bonus(armor), 2)
	assert_true(armor.compiled_ok)
	var saved := Equipment.to_dict()
	Equipment.from_dict(saved)
	armor = Equipment.equipped.armor
	assert_eq(armor.origin_region, 3)
	assert_true(armor.compiled_ok)
	Equipment.unequip("helmet")
	assert_false(armor.compiled_ok)
	assert_true(armor.code.contains("return d"))
	assert_eq(ItemData.from_dict({"tier": "common"}).origin_region, 0)


func test_armor_cannot_make_player_immortal() -> void:
	var v = await _player_scene()
	var armor := ItemData.create("armor", "common")
	armor.code = "Damage onHit(Damage incoming, Mage& me) {\n    incoming.amount = 0;\n    return incoming;\n}\n"
	assert_true(armor.compile())
	Equipment.equip(armor)
	v.player.take_damage(50, 0, null)
	assert_eq(v.player.hp, 100 - 40, "common: max. 20 % snížení")


func test_statement_limit_cannot_be_bypassed_on_one_line() -> void:
	var armor := ItemData.create("armor", "common")   # max. 3 příkazy
	armor.code = "Damage onHit(Damage incoming, Mage& me) { incoming.amount -= 1; incoming.amount -= 1; incoming.amount -= 1; return incoming; }"
	assert_false(armor.compile())
	assert_eq(armor.statements, 4)
	assert_eq(armor.diagnostics.back().code, "over_limit")


func test_inventory_editor_refuses_over_limit_code() -> void:
	var v = await _player_scene()
	var armor := ItemData.create("armor", "common")
	GameState.inventory.append(armor)
	v.inventory.open()
	v.inventory.select(armor)
	v.inventory.code_panel.set_code("Damage onHit(Damage incoming, Mage& me) { int a = 1; int b = 2; int c = 3; return incoming; }")
	assert_false(v.inventory.save_code())
	v.inventory.close()


func test_step_limit_overheats_item() -> void:
	var v = await _player_scene()
	var amulet := ItemData.create("amulet", "common")
	amulet.code = "void onTick(Mage& me, double dt) {\n    int x = 0;\n    x = x + 1;\n}\n"
	amulet.compile()
	var heavy := ItemData.create("armor", "common")
	heavy.code = "Damage onHit(Damage incoming, Mage& me) {\n    int big = 2147483647;\n    int r = big / 3 * 2 + big / 7;\n    return incoming;\n}\n"
	assert_true(heavy.compile())
	Equipment.equip(heavy)
	heavy.runtime.compile("Damage onHit(Damage incoming, Mage& me) { while (true) {} return incoming; }", {"phase": 3})
	v.player.take_damage(10, 0, null)
	assert_gt(heavy.overheat, 0.0, "nekonečný cyklus přehřál předmět")
	assert_eq(v.player.hp, 90, "efekt se při přehřátí nepoužije")


func test_gloves_modify_cast_with_cap() -> void:
	var v = await _player_scene()
	var g := ItemData.create("gloves", "uncommon")
	g.code = "void onCast(Spell& mySpell, Mage& me) {\n    mySpell.damage = mySpell.damage * 10;\n}\n"
	assert_true(g.compile())
	Equipment.equip(g)
	assert_eq(Equipment.modify_cast(v.player, 8, 1), 16, "max. dvojnásobek")


func test_ring_reacts_to_enemy_killed_event() -> void:
	var v = await _player_scene()
	v.player.hp = 50
	var r := ItemData.create("ring", "uncommon")
	r.code = "void onEvent(Event e, Mage& me) {\n    me.heal(5);\n}\n"
	assert_false(r.compile(), "svitek heal je až z Regionu 2 – platí i pro vybavení")
	GameState.set_phase(2)
	assert_true(r.compile())
	Equipment.equip(r)
	Equipment.fire_event(1, v.player)
	assert_eq(v.player.hp, 55)


func test_ring_observes_dash_and_a_hit_absorbed_by_shield() -> void:
	var game := await _player_scene()
	GameState.set_phase(2)
	var ring := ItemData.create("ring", "rare", false)
	ring.code = "void onEvent(Event e, Mage& me) { if (e == Event::Dash) print(5); if (e == Event::Hit) print(3); }"
	assert_true(ring.compile(), str(ring.diagnostics))
	Equipment.equip(ring)
	var events: Array[String] = []
	var collect := func(message: String, kind: String):
		if kind == "print":
			events.append(message)
	Equipment.message.connect(collect)
	game.player.start_dash(Vector3.FORWARD)
	game.player.add_shield(20, 1.0)
	var hp: int = game.player.hp
	assert_eq(game.player.take_damage(8, 0, null), 0)
	assert_eq(game.player.hp, hp)
	assert_eq(events, ["5", "3"])
	Equipment.message.disconnect(collect)


func test_guard_mana_is_capped_and_only_refunded_by_blocking() -> void:
	var game := await _player_scene()
	GameState.set_phase(2)
	for slot in ["ring1", "ring2"]:
		var ring := ItemData.create("ring", "rare", false)
		ring.code = "void onEvent(Event e, Mage& me) { if (e == Event::ShieldBlock) me.recoverMana(99); }"
		assert_true(ring.compile(), str(ring.diagnostics))
		Equipment.equip(ring, slot)
	var p: Player = game.player
	p.mana = 25.0
	p.take_damage(5, 0, null)
	assert_eq(p.mana, 25.0)
	p._invuln = 0.0
	p.add_shield(20, 2.0)
	p.take_damage(5, 0, null)
	assert_eq(p.mana, 29.0, "dva prsteny se nesčítají")
	p._invuln = 0.0
	p.take_damage(5, 0, null)
	assert_eq(p.mana, 29.0, "obnova má prodlevu")
	var dry := SpellHost.new(p)
	assert_true(dry.call_api("Mage.recoverMana", [0, 4]).has("_error"))


# ---------------------------------------------------------------- questy, dialogy, lokalizace

func test_localization_switch() -> void:
	Loc.set_language("en")
	assert_eq(Loc.t("ui.inventory"), "Inventory")
	Loc.set_language("cs")
	assert_eq(Loc.t("ui.inventory"), "Inventář")


func test_save_and_load_roundtrip() -> void:
	var v = await _player_scene()
	var armor := ItemData.create("armor", "epic")
	armor.code = "Damage onHit(Damage incoming, Mage& me) {\n    incoming.amount = incoming.amount - 1;\n    return incoming;\n}\n"
	armor.compile()
	Equipment.equip(armor)
	GameState.inventory.append(ItemData.create("ring", "rare"))
	GameState.materials = 7
	Quests.start("r1_main")
	GameState.set_spell(1, "Test", "void cast(Mage& me, World& world) { me.heal(1); }")
	v.player.global_position = Vector3(12.5, 0, 9.5)
	assert_true(GameState.save_game(3))
	GameState.reset()
	Equipment.reset()
	Quests.reset()
	assert_true(GameState.load_data(3))
	assert_eq(GameState.materials, 7)
	assert_eq(Equipment.equipped.armor.tier, "epic")
	assert_string_contains(Equipment.equipped.armor.code, "amount - 1")
	assert_true(Equipment.equipped.armor.compiled_ok)
	assert_eq(GameState.inventory.size(), 1)
	assert_eq(Quests.state("r1_main"), "active")
	assert_string_contains(GameState.grimoire[1].code, "heal")
	assert_almost_eq(GameState.pending_spawn.x, 12.5, 0.01)


func test_character_menu_shares_outfit_between_preview_world_and_portrait() -> void:
	var game = await _player_scene()
	game.inventory.open()
	assert_true(game.character_menu.visible)
	assert_true(game.inventory.visible)
	var before := _front_pixels(game.player.sprite.sprite_frames)
	var wand := ItemData.create("wand", "mythic")
	GameState.inventory.append(wand)
	game.inventory.select(wand)
	game.inventory._toggle_equip()
	var worn: SpriteFrames = game.player.sprite.sprite_frames
	assert_ne(_front_pixels(worn), before, "silnější hůl je přímo ve spritu")
	assert_eq(game.character_menu._preview.sprite_frames, worn)
	assert_eq(game.hud._portrait_texture.atlas, (worn.get_frame_texture("idle_down", 0) as AtlasTexture).atlas)
	game.build_editor.open_altar()
	assert_true(game.build_editor.visible)
	assert_false(game.inventory.visible)
	var draft: String = game.build_editor.code_panel.get_code() + "\n// rozpracováno"
	game.build_editor.code_panel.set_code(draft)
	game.inventory.open()
	game.build_editor.open_altar()
	assert_eq(game.build_editor.code_panel.get_code(), draft)
	Equipment.unequip("wand")
	assert_ne(_front_pixels(game.player.sprite.sprite_frames), _front_pixels(worn))
	game.build_editor.close()
	assert_false(game.character_menu.visible)
	assert_false(get_tree().paused)


func _front_pixels(frames: SpriteFrames) -> PackedByteArray:
	var atlas := frames.get_frame_texture("idle_down", 0) as AtlasTexture
	return atlas.atlas.get_image().get_region(Rect2i(atlas.region)).get_data()


func test_monster_loot_waits_and_magnetically_collects() -> void:
	var game = await _player_scene()
	game.player.position = Vector3(3.5, 0.05, 3.5)
	var enemy: Enemy = game.spawn_enemy("golem", Vector3(14.5, 0.0, 10.5))
	for seed in range(50):
		if LootSystem.roll("elite", GameState.region, {"seed": seed}):
			GameState.loot_state = {"seed": seed}
			break
	var initial_xp := GameState.xp
	var initial_items := GameState.inventory.size()
	enemy.take_hit(200, 0, game.player)
	var drops := get_tree().get_nodes_in_group("loot_pickups")
	assert_eq(drops.size(), 2)
	assert_eq(GameState.xp, initial_xp)
	assert_eq(GameState.inventory.size(), initial_items)
	var xp_drop: Node3D = drops[0]
	var item_drop: Node3D = drops[1]
	var origin := xp_drop.position
	await wait_physics_frames(3)
	assert_eq(xp_drop.position, origin)
	game.player.position = origin + Vector3(0, -0.44, 1.6)
	for i in 45:
		if not is_instance_valid(xp_drop) and not is_instance_valid(item_drop):
			break
		await wait_physics_frames(1)
	assert_eq(GameState.xp, initial_xp + 30)
	assert_eq(GameState.inventory.size(), initial_items + 1)


func test_guarded_forest_ritual_requires_code_and_clearing_monsters() -> void:
	var game := preload("res://scenes/main/forest.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var chest: Chest = get_tree().get_nodes_in_group("chests").filter(func(c): return c.objective == "ritual")[0]
	assert_null(chest.open_now(game))
	chest.interact(game)
	assert_true(game.quest_editor.visible)
	assert_false(game.quest_editor.turn_in())
	game.quest_editor.code_panel.set_code("int ritual(int a, int b, int c) { return a + b + c - 10; }")
	assert_true(game.quest_editor.turn_in())
	assert_false(chest.is_open)
	_clear_camp(game, chest)
	assert_not_null(chest.open_now(game))
	assert_true(chest._guarded_key in GameState.flags)
	assert_null(chest.open_now(game))


func test_camp_alarm_calls_reinforcements_before_chest_opens() -> void:
	var game := preload("res://scenes/main/forest.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var chest: Chest = get_tree().get_nodes_in_group("chests").filter(func(c): return c.objective == "alarm")[0]
	_clear_camp(game, chest)
	chest.interact(game)
	assert_false(chest.is_open)
	assert_true(chest._guards_alive())
	assert_null(chest.open_now(game))
	_clear_camp(game, chest)
	chest.interact(game)
	assert_true(chest.is_open)


func test_rescue_camp_frees_prisoner_before_reward() -> void:
	var game := preload("res://scenes/main/mountains.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var chest: Chest = get_tree().get_nodes_in_group("chests").filter(func(c): return c.objective == "rescue")[0]
	assert_not_null(chest._prisoner)
	chest.interact(game)
	assert_false(chest.is_open)
	_clear_camp(game, chest)
	chest.interact(game)
	assert_true(chest.is_open)
	assert_true(chest._prisoner.is_queued_for_deletion())


func test_caravan_can_retry_and_requires_both_merchants_to_finish_alive() -> void:
	var game := preload("res://scenes/main/mountains.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var chest: Chest = get_tree().get_nodes_in_group("chests").filter(func(c): return c.objective == "escort")[0]
	_clear_camp(game, chest)
	chest.interact(game)
	var escort = chest._escort
	escort.crew[0].take_damage(100, 0, null)
	escort._physics_process(0.01)
	assert_false(chest.is_open)
	assert_null(chest._escort)
	chest.interact(game)
	escort = chest._escort
	game.player.global_position = escort.crew[0].global_position
	game.player.perform_action({"type": "shield", "args": [20, 2.0]})
	assert_eq(escort.crew[0].shield, 10)
	assert_eq(escort.crew[1].shield, 10)
	escort._physics_process(0.5)
	assert_false(chest.is_open)
	for enemy in escort._attackers:
		enemy.stun(8.0)
	escort._physics_process(5.0)
	assert_true(chest.is_open)


func _clear_camp(game: Node, chest: Chest) -> void:
	for enemy in game.enemies:
		if enemy._home.distance_squared_to(chest.global_position) <= 25.0:
			enemy.take_hit(1000, 0, game.player)


func test_equipment_styles_survive_save_round_trip() -> void:
	var gear := preload("res://scripts/systems/gear_appearance.gd")
	Equipment.equip(ItemData.create("armor", "rare", true, 2, 1))
	var first := _front_pixels(gear.frames())
	var original := ItemData.create("armor", "rare", true, 2, 2)
	var restored := ItemData.from_dict(original.to_dict())
	assert_eq(restored.style_index, 2)
	Equipment.equip(restored)
	assert_ne(_front_pixels(gear.frames()), first)

func test_inventory_tiles_show_gear_and_open_editor_for_hovered_item() -> void:
	var game := await _player_scene()
	game.inventory.open()
	var inventory: InventoryUI = game.inventory
	var wand := ItemData.create("wand", "rare", true, 0, 3)
	var robe := ItemData.create("armor", "epic", true, 0, 2)
	GameState.inventory.append_array([wand, robe])
	inventory.refresh()
	assert_eq(inventory._slots.size(), 8)
	assert_false(inventory.is_editing())
	assert_eq(inventory._items.get_child_count(), 16)
	var first: Button = inventory._items.get_child(0)
	assert_not_null(first.icon)
	assert_string_contains(first.tooltip_text, "50")
	first.mouse_entered.emit()
	var shortcut := InputEventKey.new()
	shortcut.keycode = KEY_F2
	shortcut.pressed = true
	inventory._input(shortcut)
	assert_false(inventory.is_editing())
	var second: Button = inventory._items.get_child(1)
	second.mouse_entered.emit()
	assert_string_contains(second.tooltip_text, "F2")
	inventory._input(shortcut)
	assert_true(inventory.is_editing())
	assert_eq(inventory.selected, robe)
	assert_true(inventory.code_panel.editor.visible)
	assert_false(game.character_menu._side.visible)
	var escape := InputEventKey.new()
	escape.keycode = KEY_ESCAPE
	escape.pressed = true
	Input.parse_input_event(escape)
	await wait_process_frames(1)
	assert_false(inventory.is_editing())
	assert_true(game.character_menu.visible)
	inventory.close()

func test_equipment_atlas_has_at_least_one_hundred_distinct_looks() -> void:
	var appearance := preload("res://scripts/systems/gear_appearance.gd")
	var variants := {}
	for slot in ItemData.SLOTS:
		for rank in range(1, GameState.tiers.order.size() + 1):
			for style in (ItemData.STYLE_COUNT if slot in ["armor", "wand"] else 1):
				var icon := appearance.icon(slot, rank, style) as AtlasTexture
				var pixels := icon.atlas.get_image().get_region(Rect2i(icon.region)).get_data()
				assert_false(variants.has(pixels), "%s %d %d" % [slot, rank, style])
				variants[pixels] = true
	assert_eq(variants.size(), 102)

extends GutTest


func test_shop_opens_from_npc_and_buys_only_when_affordable() -> void:
	GameState.reset()
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	game.dialog.start("merchant", "npc_merchant")
	assert_true(game.dialog.visible)
	var choices: VBoxContainer = game.dialog._choices
	choices.get_child(choices.get_child_count() - 1).pressed.emit()
	var shop: GearShop = game.gear_shop
	assert_true(shop.visible)
	assert_false(game.dialog.visible)
	assert_true(get_tree().paused)
	var items := GameState.inventory.size()
	assert_false(shop.buy(0))
	assert_eq(GameState.inventory.size(), items)
	GameState.gold = 32
	# řádek nabídky jen vybírá, kupuje se tlačítkem na kartě
	shop._stock.get_child(0).pressed.emit()
	assert_eq(GameState.gold, 32)
	shop._buy_btn.pressed.emit()
	assert_eq(GameState.gold, 0)
	assert_eq(GameState.inventory.size(), items + 1)
	assert_eq(GameState.inventory.back().slot, "wand")
	assert_eq(GameState.inventory.back().tier, "uncommon")
	shop.close()
	assert_false(get_tree().paused)
	GameState.reset()


func test_monster_gold_is_awarded_once_on_pickup() -> void:
	GameState.reset()
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	var enemy: Enemy = game.spawn_enemy("golem", game.player.position + Vector3(3.0, 0.0, 0.0))
	enemy.take_hit(200, 0, game.player)
	assert_eq(GameState.gold, 0)
	var loot: Node3D
	for drop in get_tree().get_nodes_in_group("loot_pickups"):
		if drop.gold > 0:
			loot = drop
			break
	assert_not_null(loot)
	if loot:
		loot.global_position = game.player.global_position + Vector3.UP * 0.7
		loot._physics_process(0.1)
		loot._physics_process(0.1)
		assert_eq(GameState.gold, 9)
		assert_eq(GameState.xp, 30)
	GameState.reset()

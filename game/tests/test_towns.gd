extends GutTest
## D-273: města žijí – obyvatelé, obchodníci s vlastní nabídkou a městské úkoly.

const TownLife = preload("res://scripts/world/town_life.gd")
const CITIES := {"city": 4, "citadel": 7, "headers_city": 11}


func before_each() -> void:
	GameState.new_game()
	GameState.flags.append("prologue_done")


func after_each() -> void:
	get_tree().paused = false
	GameState.new_game()


func _finish(regions: int) -> void:
	for region in range(1, regions + 1):
		Quests.states["r%d_main" % region] = "done"


func _reachable(world: GridWorld) -> Dictionary:
	var start := Vector2i(int(world.player_start.x), int(world.player_start.z))
	var seen := {start: true}
	var queue: Array[Vector2i] = [start]
	while not queue.is_empty():
		var at: Vector2i = queue.pop_back()
		for side in [Vector2i.RIGHT, Vector2i.DOWN, Vector2i.LEFT, Vector2i.UP]:
			if not seen.has(at + side) and world.is_walkable(at + side):
				seen[at + side] = true
				queue.append(at + side)
	return seen


func test_everybody_in_town_stands_where_the_player_can_walk() -> void:
	for map in TownLife.data().maps:
		var town: Dictionary = TownLife.data().maps[map]
		var world := GridWorld.new()
		world.load_file("res://data/maps/%s.txt" % map)
		var reached := _reachable(world)
		var spots := {}
		for who in town.vendors + town.folk:
			var cell := Vector2i(int(who.cell[0]), int(who.cell[1]))
			assert_true(reached.has(cell), "%s: %s" % [map, cell])
			assert_false(spots.has(cell), "%s: dva na jednom místě %s" % [map, cell])
			spots[cell] = true
		for quest in Quests.field_by_map.get(map, []):
			if not quest.get("town", false):
				continue
			var site := Vector2i(int(quest.site[0]), int(quest.site[1]))
			assert_true(reached.has(Vector2i(int(quest.contact[0]), int(quest.contact[1]))), quest.id + ": zadavatel")
			assert_true(reached.has(site), quest.id + ": cíl")
			# monstra jen za hradbami, ostatní práce je ve městě nebo u cesty
			if quest.action == "hunt":
				for dx in range(-2, 3):
					for dz in range(-2, 3):
						assert_false(world.is_settled(site.x + dx, site.y + dz), quest.id + ": lov je mimo město")
		world.free()
	for city in CITIES:
		assert_gt(TownLife.data().maps[city].vendors.size(), 12, city)
		assert_gt(TownLife.data().maps[city].folk.size(), 80, city)


func test_a_newcomer_from_the_village_finds_work_in_every_city() -> void:
	for city in CITIES:
		GameState.region = CITIES[city]
		var open: Array = Quests.field_by_map[city].filter(func(q): return q.get("town", false) and Quests.available(q.id))
		assert_gt(open.size(), 5, city)
		for quest in open:
			for text in ["title_cs", "title_en", "story_cs", "story_en"]:
				assert_ne(str(quest[text]), "", quest.id)
			assert_gt(int(quest.rewards.gold), 0, quest.id)


func test_town_quests_can_be_finished() -> void:
	for city in CITIES:
		GameState.region = CITIES[city]
		var game: Node = load("res://scenes/main/%s.tscn" % city).instantiate()
		add_child(game)
		await wait_process_frames(2)
		game.player.set_physics_process(false)
		for quest in Quests.field_by_map[city].filter(func(q): return q.get("town", false)):
			var id: String = quest.id
			assert_true(Quests.available(id), id)
			Quests.start(id)
			var site: Node = get_tree().get_nodes_in_group("field_sites").filter(func(node): return node.quest.id == id)[0]
			for i in 12:
				if Quests.state(id) != "active":
					break
				if quest.action == "gather":
					site._pieces[0].interact(game)
				elif quest.action == "hunt":
					for foe in game.enemies.duplicate():
						if is_instance_valid(foe) and foe.is_alive() and foe.global_position.distance_to(site.global_position) < 8.0:
							foe.take_hit(99999, 0, game.player)
					await wait_process_frames(1)
				else:
					site.interact(game)
			var gold := GameState.gold
			if Quests.state(id) == "ready":
				Quests.complete(id)
				assert_eq(GameState.gold, gold + int(quest.rewards.gold), id)
			assert_eq(Quests.state(id), "done", id)
		game.free()
		await wait_process_frames(1)


func test_people_appear_around_the_player_and_walk() -> void:
	GameState.region = 4
	var game: Node = load("res://scenes/main/city.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	game.player.set_physics_process(false)
	game.player.global_position = game.world.grounded(Vector3(84.5, 0, 200.5))
	var life = game.root3d.get_node("TownLife")
	for i in 40:
		life._process(0.5)
	var limit: int = TownLife.LIMIT[Settings.graphics_quality]
	assert_gt(life.people.size(), 7)
	assert_lte(life.people.size(), limit)
	var before := {}
	for index in life.people:
		before[index] = life.people[index].global_position
	for i in 600:
		for index in life.people:
			life.people[index]._process(0.05)
	var moved := 0
	for index in before:
		var who = life.people[index]
		moved += int(who.global_position.distance_to(before[index]) > 0.8)
		assert_true(game.world.is_walkable(Vector2i(floori(who.position.x), floori(who.position.z))), "nikdo nechodí skrz domy")
		assert_false(who.lines.is_empty())
	assert_gt(moved, 3)
	game.player.global_position = game.world.grounded(Vector3(20.5, 0, 20.5))
	life._update()
	assert_true(life.people.is_empty(), "lidé daleko od hráče nic nestojí")


func test_later_cities_sell_stronger_and_dearer_gear() -> void:
	var order: Array = GameState.tiers.order
	var best := -1
	var dearest := 0
	for region in [1, 4, 7, 11]:
		var npc := "merchant" if region == 1 else "shop_armorer"
		var gear: Array = Market.offers(npc, region)
		var top: int = gear.map(func(o): return order.find(o.tier)).max()
		var price: int = gear.map(func(o): return int(o.price)).max()
		assert_gt(top, best, str(region))
		assert_gt(price, dearest, str(region))
		best = top
		dearest = price
	assert_eq(order[best], "mythic")


func test_strongest_pieces_wait_for_the_story() -> void:
	GameState.gold = 100000
	var mythic: Dictionary = Market.offers("shop_armorer", 11).filter(func(o): return o.tier == "mythic")[0]
	assert_ne(Market.refusal(mythic), "")
	_finish(11)
	assert_eq(Market.refusal(mythic), "")


func test_every_vendor_has_its_own_goods_and_deal() -> void:
	var deals := {}
	for kind in Market.KINDS:
		var npc: String = Market.PREFIX + kind
		assert_true(Market.is_vendor(npc))
		assert_true(ResourceLoader.exists("res://assets/sprites/characters/%s.png" % Market.KINDS[kind].sprite), kind)
		deals[Market.deal(npc)] = true
		for region in range(1, 18):
			var list := Market.offers(npc, region)
			assert_false(list.is_empty(), kind)
			assert_eq(list, Market.offers(npc, region), kind + ": nabídka se sama nemění")
			for offer in list:
				assert_ne(int(offer.price), 0, kind)
				if offer.has("was"):
					assert_lt(int(offer.price), int(offer.was), kind + ": sleva je opravdu sleva")
	assert_eq(deals.size(), Market.KINDS.size(), "každý má jinou výhodu")


func test_offer_changes_with_time() -> void:
	var before := Market.offers("shop_smuggler", 4)
	var changed := false
	for i in 5:
		GameState.play_time += Market.ROTATION
		changed = changed or Market.offers("shop_smuggler", 4) != before
	assert_true(changed)


## Nic se nedá koupit a hned prodat dráž, ani u jiného obchodníka a s nejlepší slevou.
func test_gold_cannot_be_made_by_trading() -> void:
	var best := {}
	for slot in Market.STORY_STOCK:
		best[slot] = 0.35
		for kind in Market.KINDS:
			if slot in Market.KINDS[kind].buys:
				best[slot] = maxf(best[slot], Market.KINDS[kind].rate)
	for turn in 8:
		GameState.play_time = turn * Market.ROTATION
		for region in range(1, 18):
			Market.remember("armorer_%d" % region)
			for kind in Market.KINDS:
				for offer in Market.offers(Market.PREFIX + kind, region):
					if offer.type in ["gear", "pair"]:
						var back := 0.0
						for slot in ["boots", "gloves"] if offer.type == "pair" else [offer.slot]:
							back += floorf(Market.value(slot, offer.tier) * best[slot])
						assert_gt(float(offer.price), back, "%s %d %s" % [kind, region, offer])
			var ore: Array = Market.offers("shop_miner", region)
			assert_gt(int(ore[0].price), -int(ore[2].price))
	for done in [0, 4, 7, 11, 17]:
		_finish(done)
		for region in range(1, 18):
			var expected := 0.0
			for slot in Market.STORY_STOCK:
				for roll in 100:
					expected += Market.value(slot, Market.sack_tier(region, roll / 100.0)) * best[slot] / 700.0
			assert_gt(float(Market.sack_price(region)), expected, "pytel %d" % region)


func test_buying_potions_and_selling_gear_in_the_shop_window() -> void:
	GameState.region = 4
	var game: Node = load("res://scenes/main/city.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	var shop: GearShop = game.gear_shop
	GameState.gold = 1000
	shop.open_for("shop_alchemist")
	assert_true(shop.visible)
	assert_true(shop.buy(0))
	assert_eq(GameState.potions.health, 1)
	assert_true(shop.buy(2), "balení po třech")
	assert_eq(GameState.potions.health, 4)
	assert_false(shop.buy(2), "víc než pět se nevejde")
	shop.close()
	# lektvar opravdu léčí
	game.player.hp = 10
	game.player.drink("health")
	assert_gt(game.player.hp, 10)
	assert_eq(GameState.potions.health, 3)
	var after: int = game.player.hp
	game.player.hp = 10
	game.player.drink("health")
	assert_eq(game.player.hp, 10, "další lektvar až za chvíli")
	assert_gt(after, 0)
	# zbrojíř: po prvním kusu jsou další levnější
	shop.open_for("shop_armorer")
	var before := int(shop.offers()[1].price)
	assert_true(shop.buy(0))
	assert_lt(int(shop.offers()[1].price), before)
	# prodej; předmět s vlastním kódem chce potvrdit
	GameState.inventory.clear()
	var plain := ItemData.create("armor", "rare")
	var own := ItemData.create("helmet", "rare")
	own.code = "void onSpellIncoming(Spell& s, Mage& me) {\n    s.damage = 1;\n}\n"
	var ring := ItemData.create("ring", "rare")
	GameState.inventory.append_array([plain, own, ring])
	shop.show_mode(true)
	assert_eq(shop.sellable(), [plain, own], "prsten zbrojíř nechce")
	var gold := GameState.gold
	assert_true(shop.sell(0))
	assert_eq(GameState.gold, gold + Market.pays("shop_armorer", plain))
	assert_false(shop.sell(0), "vlastní kód: napřed potvrdit")
	assert_true(shop.sell(0))
	assert_eq(GameState.inventory, [ring])
	shop.close()
	shop.open_for("shop_innkeeper")
	game.player.hp = 1
	assert_true(shop.buy(0))
	assert_eq(game.player.hp, game.player.max_hp)
	shop.close()


func test_scroll_of_wisdom_is_one_per_town_and_survives_saving() -> void:
	GameState.gold = 5000
	var scroll: Dictionary = Market.offers("shop_bookseller", 4)[2]
	assert_eq(scroll.type, "wisdom")
	Market.remember(scroll.key, true)
	GameState.play_time += Market.ROTATION * 3
	assert_true(Market.sold_out(scroll))
	GameState.potions.mana = 2
	GameState.save_game(3)
	GameState.new_game()
	assert_false(Market.sold_out(scroll))
	assert_true(GameState.load_data(3))
	assert_true(Market.sold_out(scroll))
	assert_eq(GameState.potions, {"health": 0, "mana": 2})


func test_old_or_damaged_save_keeps_working() -> void:
	assert_eq(GameState._saved_market("nesmysl"), {})
	assert_eq(GameState._saved_market({"rotation": 2.0, "bought": {"a": 1.0, "b": "x"}, "forever": []}), {"rotation": 2, "bought": {"a": 1}, "forever": {}})

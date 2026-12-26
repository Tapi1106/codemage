extends GutTest
## D-121: velké oblasti – ručně navržené jádro vlevo nahoře a kolem divočina, plocha ≈ 10× větší.
## Všechno v divočině (bedny, nepřátelé) musí jít dojít z místa, kde hráč začíná.

const REGIONS := ["village", "forest", "mountains", "city", "swamp", "abyss", "citadel", "tower", "compiler_gate",
	"headers_city", "warehouses", "memory_forge", "court", "tool_workshop", "academy"]


func _reachable(map: GridWorld, start: Vector2i) -> Dictionary:
	var seen := {start: true}
	var stack: Array[Vector2i] = [start]
	while not stack.is_empty():
		var c: Vector2i = stack.pop_back()
		for d in [Vector2i.LEFT, Vector2i.RIGHT, Vector2i.UP, Vector2i.DOWN]:
			var n: Vector2i = c + d
			if not seen.has(n) and map.is_walkable(n):
				seen[n] = true
				stack.append(n)
	return seen


func test_regions_are_large_and_everything_is_reachable() -> void:
	for name in REGIONS:
		var map := GridWorld.new()
		map.load_text(FileAccess.get_file_as_string("res://data/maps/%s.txt" % name))
		assert_gte(map.map_size.x * map.map_size.y, 40 * 30 * 10, name + ": aspoň 10× plocha původní oblasti")
		var start := Vector2i(floori(map.player_start.x), floori(map.player_start.z))
		var seen := _reachable(map, start)
		var lost: Array = []
		for item in map.chests + map.spawns:
			var cell := Vector2i(floori(item.pos.x), floori(item.pos.z))
			if not seen.has(cell):
				lost.append([item.get("kind", ""), cell])
		assert_eq(lost, [], name + ": nedosažitelné bedny / nepřátelé")
		assert_gt(map.chests.size(), 8, name + ": v divočině jsou bedny")
		map.free()


func test_travel_chain_runs_across_regions_and_reaches_each_obelisk() -> void:
	var travel: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/travel.json"))
	var route = preload("res://scripts/world/region_travel.gd")
	for i in route.MAPS.size():
		var map_name: String = route.MAPS[i]
		var world := GridWorld.new()
		world.load_file("res://data/maps/%s.txt" % map_name)
		var start := Vector2i(floori(world.player_start.x), floori(world.player_start.z))
		var seen := _reachable(world, start)
		var data: Dictionary = travel[map_name]
		assert_true(seen.has(Vector2i(data.stone[0], data.stone[1])), map_name + ": obelisk reachable")
		for destination in data.gates:
			var point: Array = data.gates[destination]
			assert_true(seen.has(Vector2i(point[0], point[1])), map_name + ": route to " + destination)
			if destination in route.MAPS:
				var arrival: Vector2i = Vector2i.ZERO
				var coordinates: Array = data.arrivals.get(destination, [])
				if coordinates.size() == 2:
					arrival = Vector2i(coordinates[0], coordinates[1])
				assert_true(seen.has(arrival), map_name + ": inward arrival from " + destination)
				assert_ne(arrival, Vector2i(point[0], point[1]), map_name + ": arrival must clear the gate")
		if i > 0 and i + 1 < route.MAPS.size():
			var west: Array = data.gates[route.MAPS[i - 1]]
			var east: Array = data.gates[route.MAPS[i + 1]]
			assert_lt(west[0], east[0], map_name + ": west entry before east exit")
		world.free()


func test_town_enclosures_have_only_walk_through_gates() -> void:
	var enclosures := {
		"village_core": [0, 1, 31, 31, 0], "village": [0, 1, 31, 31, 2],
		"city": [0, 1, 39, 29, 2], "compiler_gate": [1, 3, 36, 26, 5],
		"memory_forge": [2, 1, 37, 29, 4], "tool_workshop": [1, 1, 39, 29, 4],
	}
	for name in enclosures:
		var world := GridWorld.new()
		world.load_file("res://data/maps/%s.txt" % name)
		var bounds: Array = enclosures[name]
		var gates: Array[Vector2i] = []
		for z in range(bounds[1], bounds[3] + 1):
			for x in range(bounds[0], bounds[2] + 1):
				var side := x in [bounds[0], bounds[2]]
				if not side and z not in [bounds[1], bounds[3]]:
					continue
				var tile := world.cell_char(x, z)
				assert_true(tile in ["#", "Q", "\uE16B"], "%s: enclosure at %s" % [name, Vector2i(x, z)])
				if tile == "\uE16B":
					gates.append(Vector2i(x, z))
					var direction := Vector2i.RIGHT if side else Vector2i.DOWN
					assert_true(world.is_walkable(Vector2i(x, z) - direction), name + ": gate has an approach")
					assert_true(world.is_walkable(Vector2i(x, z) + direction), name + ": gate leads outside")
		assert_eq(gates.size(), bounds[4], name + ": gate count")
		world.free()


func test_all_prop_models_have_surface_textures() -> void:
	var model_count := 0
	for file in DirAccess.get_files_at("res://assets/models"):
		if not file.ends_with(".glb"):
			continue
		model_count += 1
		assert_gt(Visual.prop_surface(file.get_basename()), 0, file + ": surface texture")
	assert_gt(model_count, 0, "The model catalog was scanned")


func test_rural_plots_and_town_houses_keep_different_footprints() -> void:
	var village := GridWorld.new()
	village.load_file("res://data/maps/village_core.txt")
	assert_eq(village.ground_char(3, 3), "\uE19A")
	assert_true(village.is_walkable(Vector2i(3, 3)))
	village.free()
	for region in ["city", "headers_city"]:
		var map := GridWorld.new()
		map.load_file("res://data/maps/%s.txt" % region)
		var houses := 0
		for z in range(2, 29):
			for x in range(2, 38):
				if map.cell_char(x, z) == "\uE198":
					houses += 1
					assert_false(map.is_walkable(Vector2i(x, z)))
		assert_gt(houses, 5, region + ": taller urban street frontage")
		map.free()


func test_three_kingdoms_have_reachable_hill_castles() -> void:
	# D-223: obří království – hrad na kopci nad řekou (Město Funkcí), hradní skála se třemi prstenci hradeb
	# (Citadela) a palác na ostrově v jezeře (Město Hlaviček); ke každému vede cesta od vstupu do regionu
	var hills := {"city": 6.5, "citadel": 13.0, "headers_city": -1.0}
	for name in hills:
		var map := GridWorld.new()
		map.load_file("res://data/maps/%s.txt" % name)
		var castle := Vector2i(-1, -1)
		for z in map.map_size.y:
			for x in map.map_size.x:
				if map.cell_char(x, z) == "\uE1A2":
					castle = Vector2i(x, z)
		assert_ne(castle, Vector2i(-1, -1), name + ": velký hrad")
		assert_gt(map.height_at(castle.x + 0.5, castle.y + 0.5), float(hills[name]), name)
		var start := Vector2i(int(map.player_start.x), int(map.player_start.z))
		var reached := _reachable(map, start)
		var near := 0
		for dz in range(-14, 15):
			for dx in range(-14, 15):
				near += int(reached.has(castle + Vector2i(dx, dz)))
		assert_gt(near, 40, name + ": k hradu se dojde")
		map.free()


func test_field_quests_cover_each_region_with_reachable_sites_and_working_lessons() -> void:
	var route = preload("res://scripts/world/region_travel.gd")
	for name in route.MAPS:
		var world := GridWorld.new()
		world.load_file("res://data/maps/%s.txt" % name)
		var quests: Array = Quests.field_by_map.get(name, []).filter(func(q): return not q.get("town", false))   # městské hlídá test_towns
		var count := 21 if name in ["forest", "mountains"] else 20
		assert_eq(quests.size(), count, name + ": quest count")
		var contacts := {}
		var sites := {}
		for quest in quests:
			if quest.action == "repair" or quest.get("trial", "") == "beacons":
				world.field_blockers[Vector2i(int(quest.site[0]), int(quest.site[1]))] = true
		var reached := _reachable(world, Vector2i(int(world.player_start.x), int(world.player_start.z)))
		for quest in quests:
			var contact := Vector2i(int(quest.contact[0]), int(quest.contact[1]))
			var site := Vector2i(int(quest.site[0]), int(quest.site[1]))
			contacts[contact] = true
			sites[site] = true
			assert_true(reached.has(contact), quest.id + ": reachable giver")
			if quest.action == "repair" or quest.get("trial", "") == "beacons":
				assert_true(reached.has(site + Vector2i.RIGHT), quest.id + ": reachable mage")
			else:
				assert_true(reached.has(site), quest.id + ": reachable objective")
			if quest.has("lesson"):
				var lesson: Dictionary = quest.lesson.duplicate()
				lesson.type = "write_function"
				assert_true(Quests.evaluate_def(lesson, lesson.solution).passed, quest.id + ": solution")
				assert_false(Quests.evaluate_def(lesson, lesson.template).passed, quest.id + ": broken code")
		assert_eq(contacts.size(), 9 if name == "forest" else 8, name + ": field contacts")
		assert_eq(sites.size(), count, name + ": separate objectives")
		world.free()


func test_forest_scenery_does_not_add_collision() -> void:
	var stage := Node3D.new()
	add_child_autofree(stage)
	var backdrop = preload("res://scripts/world/region_backdrop.gd")
	backdrop.add(stage, Vector2i(128, 96), "forest", Color("#556654"))
	var scenery := stage.get_node_or_null("DistantLandscape")
	assert_not_null(scenery)
	if scenery:
		assert_eq(scenery.find_children("*", "CollisionObject3D", true, false).size(), 0)
		# vzdálené jehličnany + blízký pás keřů (D-181)
		assert_gt(scenery.find_children("*", "MultiMeshInstance3D", true, false).size(), 1)
		var underlay := scenery.get_node_or_null("LandscapeUnderlay") as MeshInstance3D
		assert_not_null(underlay)
		if underlay:
			assert_gt(underlay.mesh.get_aabb().size.x, 360.0)

func test_dark_regions_get_an_edge_backdrop_too() -> void:
	var stage := Node3D.new()
	add_child_autofree(stage)
	var backdrop = preload("res://scripts/world/region_backdrop.gd")
	for map in ["abyss", "core", "council_hall"]:
		backdrop.add(stage, Vector2i(64, 64), map, Color("#101020"))
	assert_eq(stage.get_child_count(), 3, "D-181: i temné regiony mají kraj (krystaly)")


func test_every_boss_arena_has_a_noncolliding_surrounding_landscape() -> void:
	var stage := Node3D.new()
	add_child_autofree(stage)
	var backdrop = preload("res://scripts/world/region_backdrop.gd")
	for region in range(1, 10):
		backdrop.add(stage, Vector2i(21, 16), "boss_r%d" % region, Color("#48404e"))
	assert_eq(stage.get_child_count(), 9)
	assert_eq(stage.find_children("*", "CollisionObject3D", true, false).size(), 0)


func test_village_wilderness_has_only_weak_enemies() -> void:
	var map := GridWorld.new()
	map.load_text(FileAccess.get_file_as_string("res://data/maps/village.txt"))
	var kinds := {}
	for s in map.spawns:
		kinds[s.kind] = true
	for strong in ["wolf", "bandit", "golem", "skeleton"]:
		assert_false(kinds.has(strong), "ve Vesnici není " + strong)
	map.free()

func test_new_guarded_camps_cover_the_whole_bestiary() -> void:
	var catalog: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/bestiary.json"))
	var placed := {}
	var camps := 0
	for name in REGIONS:
		var map := GridWorld.new()
		map.load_file("res://data/maps/%s.txt" % name)
		var guards := map.spawns.filter(func(spawn): return spawn.has("variant"))
		for spawn in guards:
			assert_false(placed.has(spawn.variant), name + " · totéž monstrum ve dvou táborech")
			placed[spawn.variant] = true
			assert_true(ResourceLoader.exists("res://assets/sprites/bestiary/%s.png" % catalog[spawn.variant].id))
		for chest in map.chests:
			if chest.kind != "guarded":
				continue
			var nearby := guards.filter(func(guard): return guard.pos.distance_squared_to(chest.pos) <= 25.0)
			if not nearby.is_empty():
				assert_eq(nearby.size(), 4)
				assert_eq(map.spawns.filter(func(spawn): return spawn.pos.distance_squared_to(chest.pos) <= 25.0).size(), 4)
				camps += 1
		map.free()
	assert_eq(placed.size(), 96)
	assert_eq(placed.size(), catalog.keys().filter(Enemy.Bestiary.is_marker).size(), "divočina (D-270) má podoby bez značky v mapě")
	assert_eq(camps, 24)


func test_night_ruins_respond_only_to_their_element_and_pay_once() -> void:
	for area in [["swamp", 2], ["abyss", 7]]:
		GameState.reset()
		var scene: Node = load("res://scenes/main/%s.tscn" % area[0]).instantiate()
		add_child_autofree(scene)
		await wait_physics_frames(2)
		var seal: StaticBody3D = scene.root3d.get_children().filter(func(node): return node.is_in_group("exploration_seals"))[0]
		var before := GameState.inventory.size()
		var shot := Projectile.spawn(scene.root3d, scene.player, seal.global_position + Vector3.UP, Vector3.FORWARD, 5, 1, "player")
		shot._on_body_entered(seal)
		assert_false(seal.opened)
		shot = Projectile.spawn(scene.root3d, scene.player, seal.global_position + Vector3.UP, Vector3.FORWARD, 5, area[1], "player")
		shot._on_body_entered(seal)
		assert_true(seal.opened)
		assert_true(GameState.flags.has(seal._key))
		assert_true(seal._bridge.visible)
		assert_eq(GameState.inventory.size(), before)
		scene.player.global_position = seal.global_position + Vector3(0, 0, -2)
		await wait_physics_frames(3)
		assert_eq(GameState.inventory.size(), before + 1)
		seal._collect(scene.player)
		assert_eq(GameState.inventory.size(), before + 1)
		scene.queue_free()
		await wait_physics_frames(2)


func test_board_hunt_updates_map_then_rewards_the_kill() -> void:
	GameState.reset()
	var board := NoticeBoardUI.new()
	add_child_autofree(board)
	board.refresh()
	assert_true(board._hunt_button.visible)
	board._hunt_button.pressed.emit()
	assert_true(board._hunt_button.disabled)
	var scene := preload("res://scenes/main/forest.tscn").instantiate()
	add_child_autofree(scene)
	await wait_physics_frames(2)
	var hunt: Node3D = scene.hunt_trail
	assert_true(scene._quest_navigation.routes().any(func(route): return route.id == "silver_wolf"))
	var first: Vector3 = hunt.route().position
	hunt.inspect(2)
	assert_eq(hunt.route().position, first, "nesmí se přeskakovat stopy")
	hunt.inspect(0)
	assert_ne(hunt.route().position, first)
	hunt.inspect(1)
	hunt.inspect(2)
	assert_not_null(hunt._target)
	var coins := GameState.gold
	hunt._target.take_hit(1000, 0, scene.player)
	assert_eq(GameState.gold, coins + 35)
	assert_true(hunt.route().is_empty())
	assert_false(scene._quest_navigation.routes().any(func(route): return route.id == "silver_wolf"))


func test_ada_golem_teaches_three_steps_with_layered_hints() -> void:
	GameState.reset()
	var game := preload("res://scenes/main/forest.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var golem: Node3D = get_tree().get_first_node_in_group("ada_workshop")
	var editor: QuestEditor = game.quest_editor
	var solutions := [
		"int kroky() { return 10; }",
		"bool stit(int hp) { return hp < 30; }",
		"int reaguj(int hp, int mana) { if (mana < 6) { return 0; } if (hp < 30) { return 1; } return 2; }",
	]
	var alternate := "int reaguj(int hp, int mana) { if (mana >= 6) { if (hp >= 30) { return 2; } return 1; } return 0; }"
	for i in solutions.size():
		golem.interact(game)
		assert_true(editor.visible)
		assert_false(editor.turn_in(), "rozbitý start lekce nesmí projít")
		var hints: Array[String] = [editor.take_hint(), editor.take_hint(), editor.take_hint()]
		assert_eq(hints.filter(func(h): return not h.is_empty()).size(), 3)
		assert_eq(editor.take_hint(), "")
		if i == 2:
			assert_true(Quests.evaluate_def(editor.qdef, alternate).passed)
		editor.code_panel.set_code(solutions[i])
		assert_true(editor.turn_in())
		assert_eq(golem._stage, i + 1)
	assert_eq(golem.prompt(), "")
	assert_true(GameState.flags.has("ada_golem_stage_2"))



## D-173: řetězce, odměny a cvičení terénních questů.
func test_field_chains_rewards_and_lessons() -> void:
	var by_giver := {}
	var lessons_per_region := {}
	var with_items := 0
	for id in Quests.defs:
		var q: Dictionary = Quests.defs[id]
		if q.type != "field" or q.get("town", false):
			continue
		var chain_giver: String = q.get("chain_giver", q.giver)
		if not by_giver.has(chain_giver):
			by_giver[chain_giver] = []
		by_giver[chain_giver].append(q)
		assert_gt(int(q.rewards.xp), 0, id + ": XP")
		assert_gt(int(q.rewards.gold), 0, id + ": zlato")
		if q.rewards.has("items"):
			with_items += 1
			for it in q.rewards.items:
				assert_has(ItemData.SLOTS, it.slot, id)
				assert_true(GameState.tiers.tiers.has(it.tier), id)
		if q.has("lesson"):
			# úlohy sledují látku oblasti (D-288); reference se učí ve 4. oblasti, ale interpret je zapíná až od fáze 6
			var top: int = maxi(mini(int(q.region), 8), 6 if "references" in q.concepts else 1)
			assert_lte(int(q.lesson.phase), top, id + ": cvičení odpovídá tomu, co hráč v regionu umí")
			var flags: Dictionary = CppLiteRuntime.flags_for_phase(int(q.lesson.phase))
			var r: Dictionary = CppLiteRuntime.new().compile(q.lesson.template, flags, "cs")
			assert_true(bool(r.ok), id + ": chybné kouzlo jde přeložit, jen počítá špatně " + str(r.diagnostics))
			if not lessons_per_region.has(q.region):
				lessons_per_region[q.region] = {}
			assert_false(lessons_per_region[q.region].has(q.lesson.entry), id + ": cvičení se v regionu neopakuje")
			lessons_per_region[q.region][q.lesson.entry] = true
		if q.action in ["cache", "hunt"]:
			assert_gt(int(q.guards), 0, id)
	assert_eq(by_giver.size(), 17 * 8)
	assert_gt(with_items, 17 * 8 - 1, "konec každého řetězce dává předmět")
	for giver in by_giver:
		var chain: Array = by_giver[giver]
		for k in range(1, chain.size()):
			assert_has(chain[k].prerequisites, chain[k - 1].id, giver + ": kroky navazují")
		assert_true(chain[-1].rewards.has("items"), giver + ": poslední krok dává předmět")


class FakeHud extends Node:
	var last := ""
	func log_message(m: String) -> void:
		last = m


class FakeGame extends Node:
	var hud := FakeHud.new()


func test_woodland_patrol_hands_off_cache_in_the_field() -> void:
	var dispatch: Dictionary = Quests.defs["field_02_2_1"]
	var cache: Dictionary = Quests.defs["field_02_2_2"]
	assert_eq(cache.giver, dispatch.handoff_giver)
	assert_eq(cache.contact, dispatch.site)
	assert_has(cache.prerequisites, dispatch.id)
	assert_true(cache.reward_at_site)


func test_hunt_reports_ready_after_last_monster() -> void:
	Quests.reset()
	var q: Dictionary = Quests.defs["field_01_4_1"]
	assert_eq(q.action, "hunt")
	Quests.states["field_01_4_1"] = "active"
	var game := FakeGame.new()
	add_child_autofree(game)
	game.add_child(game.hud)
	var site = preload("res://scripts/world/field_site.gd").new()
	site.quest = q
	site.game = game
	site._guards_spawned = true
	add_child_autofree(site)
	for i in int(q.guards) - 1:
		site._guard_down()
	assert_eq(Quests.state("field_01_4_1"), "active")
	assert_string_contains(game.hud.last, "Zbývá")
	site._guard_down()
	assert_eq(Quests.state("field_01_4_1"), "ready")
	assert_string_contains(game.hud.last, "Vrať se")
	Quests.reset()


func test_repaired_crossing_opens_and_patrol_returns_after_reload() -> void:
	GameState.new_game()
	GameState.flags.append("prologue_done")
	Quests.states["r1_boss"] = "done"
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	var matches := get_tree().get_nodes_in_group("field_sites").filter(func(site): return site.quest.has("patrol_crossing"))
	assert_eq(matches.size(), 1)
	if matches.is_empty():
		return
	var site = matches[0]
	var cell: Vector2i = site._cell()
	assert_false(game.world.is_walkable(cell))
	Quests.start(site.quest.id)
	site._solved()
	await wait_seconds(1.05)
	assert_true(game.world.is_walkable(cell))
	assert_not_null(site.get_node_or_null("CrossingPatrol"))
	var returned := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(returned)
	await wait_process_frames(2)
	assert_true(returned.world.is_walkable(cell))
	assert_eq(returned.find_children("CrossingPatrol", "Node3D", true, false).size(), 1)
	GameState.new_game()

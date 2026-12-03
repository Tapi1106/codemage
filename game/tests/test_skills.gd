extends GutTest
## D-122: elementy (start se dvěma), svitky, Strom dovedností, reakce (mixování), jmenovky NPC.

const GameScene := preload("res://scenes/main/game.tscn")


func before_each() -> void:
	Settings.difficulty = "kouzelnik"
	GameState.reset()


func after_all() -> void:
	GameState.language_phase = 1
	GameState.wand_tier = "common"
	GameState.reset()


func test_player_starts_with_two_elements_plus_arcane() -> void:
	assert_eq(GameState.known_elements, ["fire", "ice"])
	assert_true(Skills.knows_element(0), "Arkána je vždy")
	assert_true(Skills.knows_element(1))
	assert_true(Skills.knows_element(2))
	for i in range(3, 9):
		assert_false(Skills.knows_element(i), "element %d je na začátku zamčený" % i)
	assert_eq(Skills.element_ids.size(), 9, "9 elementů = enum Element v cpplite")


func test_tree_is_large_and_consistent() -> void:
	assert_gte(Skills.data.nodes.size(), 40)
	assert_gte(Skills.data.branches.size(), 10)
	assert_gte(Skills.reaction_list().size(), 12)
	for n in Skills.data.nodes:
		for r in n.requires:
			assert_true(Skills.by_id.has(r), "%s → %s existuje" % [n.id, r])
	for r in Skills.reaction_list():
		for e in r.pair:
			assert_gte(Skills.element_index(e), 0, "reakce %s používá známý element" % r.id)


func test_points_per_level_and_learning_rules() -> void:
	assert_eq(Skills.free_points(), 0, "úroveň 1 = 0 bodů")
	assert_ne(Skills.blocked_reason("fire_heat"), "")
	GameState.level = 3
	assert_eq(Skills.total_points(), 4, "2 body za každou úroveň")
	assert_true(Skills.learn("fire_heat"))
	assert_false(Skills.learn("fire_heat"), "podruhé ne")
	assert_ne(Skills.blocked_reason("lightning_arc"), "", "větev Blesku vyžaduje znát Blesk")
	assert_true(Skills.learn("unlock_lightning"), "Elementální brána odemkne Blesk")
	assert_true(Skills.knows_element(3))
	assert_eq(Skills.free_points(), 1)
	assert_ne(Skills.blocked_reason("fire_inferno"), "", "vyšší uzel chce úroveň i předchozí uzly")


func test_scrolls_unlock_elements_and_give_points() -> void:
	assert_eq(Skills.roll_scroll("boss", 0.99, 0.99), "element", "boss vždy pustí svitek elementu")
	assert_eq(Skills.roll_scroll("chest", 0.0, 0.99), "element")
	assert_eq(Skills.roll_scroll("chest", 0.99, 0.0), "wisdom")
	assert_eq(Skills.roll_scroll("enemy", 0.5, 0.5), "")
	var text := Skills.grant_scroll("element")
	assert_string_contains(text, "Element::Lightning")
	assert_true(Skills.knows_element(3))
	Skills.grant_scroll("wisdom")
	assert_eq(GameState.bonus_skill_points, 1)
	assert_eq(Skills.free_points(), 1)
	assert_ne(Skills.blocked_reason("unlock_lightning"), "", "element ze svitku už nejde koupit")


func test_known_elements_survive_save_and_load() -> void:
	GameState.level = 5
	Skills.grant_scroll("element")
	Skills.learn("fire_heat")
	GameState.bonus_skill_points = 2
	var snap := GameState.snapshot()
	assert_true("lightning" in snap.known_elements)
	assert_true("fire_heat" in snap.skills)
	assert_eq(int(snap.bonus_skill_points), 2)


func test_reactions_work_from_start() -> void:
	assert_false(Skills.reaction(1, 2).is_empty(), "D-165: reakce fungují i bez uzlu v Alchymii")
	var steam := Skills.reaction(2, 1)
	assert_eq(steam.get("id", ""), "steam", "oheň + led = pára (pořadí nehraje roli)")
	assert_true(Skills.reaction(1, 1).is_empty())


func test_enemy_reaction_and_fire_zone_in_game() -> void:
	GameState.level = 5
	GameState.bonus_skill_points = 10
	assert_true(Skills.learn("alchemy_mix"))
	assert_true(Skills.learn("fire_heat"))
	assert_true(Skills.learn("fire_ground"))
	var game: Node = GameScene.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var e: Enemy = game.enemies[0]
	e.set_physics_process(false)
	e.max_hp = 1000
	e.hp = 1000
	var plain := e.take_hit(10, 1, game.player)   # oheň bez značky
	e.mark_element = -1
	e.mark_time = 0.0
	e.take_hit(10, 2, game.player)
	assert_eq(e.mark_element, 2, "led označí cíl")
	var mixed := e.take_hit(10, 1, game.player)
	assert_gt(mixed, plain, "pára: oheň na ledem označený cíl dá víc (%d > %d)" % [mixed, plain])
	assert_eq(e.mark_element, -1, "reakce značku spotřebuje")
	await wait_physics_frames(1)
	var zones := game.get_tree().get_nodes_in_group("element_zones")
	assert_gt(zones.size(), 0, "Hořící zem pod nepřítelem")
	var clouds := game.get_tree().get_nodes_in_group("steam_clouds")
	assert_eq(clouds.size(), 1)
	assert_gt(e.wet_time, 0.0)
	var cloud: Node3D = clouds[0]
	var pos := cloud.global_position
	assert_true(e._steam_obscures(pos + Vector3.FORWARD * 3.0))
	var wind := Projectile.spawn(game.root3d, game.player, pos + Vector3.UP, Vector3.RIGHT, 5, 6, "player")
	wind._physics_process(0.01)
	assert_eq(cloud._drift, Vector3.RIGHT * 3.2)


func test_locked_element_cannot_be_cast() -> void:
	GameState.language_phase = 3
	var game: Node = GameScene.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	GameState.set_spell(0, "Blesk", """void cast(Mage& me, World& world) {
    me.shoot(Element::Lightning, me.facing(), 5);
}
""")
	assert_true(GameState.grimoire[0].ok, str(GameState.grimoire[0].diagnostics))
	var r: Dictionary = game.player.caster.cast_slot(0)
	assert_false(r.ok)
	assert_eq(r.get("reason", ""), "element_locked")
	Skills.grant_scroll("element")
	game.player.caster.cooldowns[0] = 0.0
	r = game.player.caster.cast_slot(0)
	assert_true(r.ok, "po svitku Blesku už jde: %s" % str(r))


func test_skill_tree_window_and_npc_names() -> void:
	var game: Node = preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	GameState.level = 2
	game.skill_tree_ui.open()
	assert_true(game.skill_tree_ui.visible)
	assert_true(game.skill_tree_ui.buttons.has("fire_heat"))
	var graph = game.skill_tree_ui._graph
	await wait_process_frames(2)
	assert_eq(graph.buttons.size(), Skills.data.nodes.size())
	assert_lt(graph._positions["unlock_lightning"].x, graph._positions["lightning_arc"].x)
	var point: Vector2 = graph.size / 2.0
	var world_point: Vector2 = (point - graph._canvas.position) / graph._scale()
	graph.zoom_at(2.0, point)
	assert_almost_eq((point - graph._canvas.position) / graph._scale(), world_point, Vector2.ONE)
	var down := InputEventMouseButton.new()
	down.button_index = MOUSE_BUTTON_RIGHT
	down.pressed = true
	graph._gui_input(down)
	var drag := InputEventMouseMotion.new()
	drag.relative = Vector2(-60, -40)
	graph._gui_input(drag)
	assert_ne(graph._pan, Vector2.ZERO)
	down.pressed = false
	graph._gui_input(down)
	graph.reset_zoom()
	assert_eq(graph._pan, Vector2.ZERO)
	assert_eq(graph._zoom, 1.0)
	assert_true(game.skill_tree_ui.learn("fire_heat"))
	assert_true(Skills.has("fire_heat"))
	game.skill_tree_ui.close()
	var npcs := game.get_tree().get_nodes_in_group("npcs")
	assert_gt(npcs.size(), 0)
	var named := 0
	for n in npcs:
		var l := n.get_node_or_null("NameLabel") as Label3D
		if l and l.text != "":
			named += 1
	assert_gt(named, 0, "NPC mají jmenovky nad hlavou")


func test_two_shots_in_one_spell_make_a_reaction() -> void:
	GameState.reset()
	var game: Node = GameScene.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(3)
	var p: Player = game.player
	var e: Enemy = game.enemies[0]
	e.set_physics_process(false)
	e.max_hp = 500
	e.hp = 500
	p.mouse_look = false
	p.facing = "down"
	p.global_position = e.global_position - p.facing_vector() * 3.0
	await wait_physics_frames(2)
	GameState.set_spell(0, "Pára", "void cast(Mage& me, World& world) {\n    me.shoot(Element::Ice, me.facing(), 5);\n    me.shoot(Element::Fire, me.facing(), 5);\n}\n")
	assert_true(GameState.grimoire[0].ok, str(GameState.grimoire[0].diagnostics))
	var r: Dictionary = p.caster.cast_slot(0)
	assert_true(r.ok, str(r))
	await wait_seconds(1.5)
	assert_true(GameState.flags.has("first_reaction"), "dvě střely v jednom kouzle (led, pak oheň) = Pára")

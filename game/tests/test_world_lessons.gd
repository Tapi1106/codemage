extends GutTest
## D-149 až D-154: porouchané věci, světluška a noc, ochoz s návodem, reakce, runa nabíjení, PreciseHit.

const Village := preload("res://scenes/main/village.tscn")
const Forest := preload("res://scenes/main/forest.tscn")
const Swamp := preload("res://scenes/main/swamp.tscn")


func before_each() -> void:
	GameState.reset()


func after_all() -> void:
	GameState.reset()


func _thing(kind: String) -> Node:
	for t in get_tree().get_nodes_in_group("broken_things"):
		if t.kind == kind:
			return t
	return null


func test_bell_needs_loops_and_fix_rewards() -> void:
	var game: Node = Village.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var bell := _thing("bell")
	assert_not_null(bell, "zvon je na tržišti")
	bell.interact(game)
	assert_false(game.quest_editor.visible, "bez cyklů jen hláška")
	GameState.set_phase(3)
	bell.interact(game)
	var editor: QuestEditor = game.quest_editor
	assert_true(editor.visible)
	assert_false(editor.turn_in(), "nekonečný cyklus neprojde")
	assert_true(Quests.evaluate_def(editor.qdef, "int uderu(int h) { int n = 0; for (int i = 0; i < h; i++) { n++; } return n; }").passed,
		"i jiné řešení je správně")
	editor.code_panel.set_code("int uderu(int hodina) { int pocet = 0; while (pocet < hodina) { pocet++; } return pocet; }")
	var gold := GameState.gold
	assert_true(editor.turn_in())
	assert_true(bell.fixed)
	assert_eq(GameState.gold, gold + 30)
	assert_eq(bell.prompt(), "")


func test_bridge_opens_shortcut_and_golem_learns_friends() -> void:
	GameState.set_phase(3)
	var game: Node = Forest.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var bridge := _thing("bridge")
	var golem := _thing("guard_golem")
	assert_not_null(bridge)
	assert_not_null(golem)
	var editor: QuestEditor = game.quest_editor
	bridge.interact(game)
	editor.code_panel.set_code("int prkna(int delka) { int p = 0; for (int i = 0; i < delka; i++) { p++; } return p; }")
	assert_true(editor.turn_in())
	await wait_physics_frames(2)
	assert_true(bridge._gap.visible, "chybějící prkno je zpět")
	assert_true(bridge._blocker.get_child(0).disabled, "přes most se dá projít")
	golem.interact(game)
	assert_false(Quests.evaluate_def(editor.qdef, golem._lesson.template).passed, "zmatený golem neprojde")
	editor.code_panel.set_code("bool utocit(bool pritel, int hp) { return !pritel && hp > 0; }")
	assert_true(editor.turn_in())
	assert_true(GameState.flags.has("broken:%s:guard_golem" % GameState.region_scene))


func test_swamp_wisp_trail_night_and_manual() -> void:
	var game: Node = Swamp.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	assert_true(GameState.is_night(), "Bažina je noční oblast")
	var trail: Node = get_tree().get_first_node_in_group("wisp_trails")
	assert_not_null(trail, "světluška má noru a hnízdo")
	assert_gt(trail.path.size(), 10, "stopa vede přes oblast")
	var pts := GameState.bonus_skill_points
	trail.collect()
	trail.collect()
	assert_eq(GameState.bonus_skill_points, pts + 1, "hnízdo dá Svitek vědění jen jednou")
	# světlo tě v noci prozradí
	var e: Enemy = game.spawn_enemy("slime", game.player.global_position + Vector3(6, 0, 0))
	e.target = game.player
	var dark := e.sight_range()
	game.player.note_cast_element(1)
	assert_gt(e.sight_range(), dark * 2.0, "po ohnivém kouzle tě vidí z dálky")
	# ochoz vystoupá až po zamrazení přepadu
	var walk: Node = get_tree().get_first_node_in_group("sunken_walkways")
	assert_not_null(walk)
	assert_false(walk.risen)
	var seal: Node = null
	for s in get_tree().get_nodes_in_group("exploration_seals"):
		if s.kind == "floodgate":
			seal = s
	seal.receive_element(2)
	await wait_seconds(0.6)
	assert_true(walk.risen, "voda stoupla jinudy a ochoz je venku")
	walk.interact(game)
	assert_true(GameState.flags.has("manual:hydra"))


func test_hydra_manual_bonus_when_stunned() -> void:
	GameState.flags.append("manual:hydra")
	var b := Boss.new()
	b.boss_id = "hydra"
	b.sprite_name = "hydra"
	b.max_hp = 1000
	add_child_autofree(b)
	await wait_physics_frames(1)
	b._stun = 2.0
	var with_manual := b.take_hit(100, 0, null)
	GameState.flags.erase("manual:hydra")
	var without := b.take_hit(100, 0, null)
	assert_gt(with_manual, without, "návod přidá poškození omráčené Hydře")


func test_reactions_have_sound_and_shape() -> void:
	for r in Skills.reaction_list():
		assert_true(r.has("sound") and r.has("shape"), r.id)
		assert_true(ResourceLoader.exists("res://assets/audio/sfx_rx_%s.wav" % r.sound), r.sound)


func test_precise_hit_event_reaches_rings() -> void:
	assert_eq(Equipment.RingEvent.PRECISE_HIT, 8, "pořadí shodné s Event::PreciseHit v interpretu")
	assert_string_contains(FileAccess.get_file_as_string("res://scripts/systems/grimoire_export.gd"), "PreciseHit")

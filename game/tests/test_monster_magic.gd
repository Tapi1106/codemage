extends GutTest

var field: Node3D
var player: Player
var shooter: Enemy


func before_each() -> void:
	GameState.reset()
	Equipment.reset()
	field = Node3D.new()
	add_child_autofree(field)
	player = Player.new()
	field.add_child(player)
	player.set_physics_process(false)
	shooter = Enemy.new()
	shooter.kind = "phoenix"
	shooter.story = 0
	shooter.position.x = 5.0
	field.add_child(shooter)
	shooter.target = player
	shooter.set_physics_process(false)


func _zone(element: int, mix := -1) -> MonsterMagic:
	return MonsterMagic.spawn(field, Vector3.ZERO, element, mix, 20, shooter)


func _zones() -> Array:
	return get_tree().get_nodes_in_group(MonsterMagic.GROUP)


func test_all_elements_and_reactions_have_visible_effects() -> void:
	var textures := {}
	for i in 9:
		var zone := _zone(i)
		assert_eq(zone.kind, Skills.element_id(i))
		textures[zone._mat.albedo_texture] = true
		zone.free()
	assert_eq(textures.size(), 9)
	assert_eq(Skills.reaction_list().size(), 16)
	for reaction: Dictionary in Skills.reaction_list():
		var a := Skills.element_index(reaction.pair[0])
		var b := Skills.element_index(reaction.pair[1])
		var zone := _zone(b, a)
		assert_eq(zone.kind, str(reaction.id))
		if reaction.shape in ["cloud", "vortex"]:      # mrak a smršť skládají pixelové díly
			assert_gt(zone.find_children("*", "AnimatedSprite3D", false, false).size(), 3, reaction.id)
		else:
			assert_true(zone.has_node("Reaction_" + reaction.shape), reaction.id)
		assert_eq(zone.find_children("*", "Label3D", true, false).size(), 0, "kouzlo monstra je bez popisku")
		assert_not_null(zone._mat.albedo_texture)
		zone.free()


func test_inside_only_after_half_a_second_and_not_in_midair() -> void:
	var zone := _zone(1)
	var hp := player.hp
	zone._physics_process(0.45)
	assert_eq(player.hp, hp)
	zone._physics_process(0.06)
	assert_eq(player.hp, hp - 4)
	player._tick_stats(0.5)
	player.position.x = zone.radius + 0.01
	zone._physics_process(0.5)
	assert_eq(player.hp, hp - 4)
	player.position = Vector3.ZERO
	assert_true(player.jump())
	player.position.y = Player.JUMP_CLEAR
	zone._physics_process(0.5)
	assert_eq(player.hp, hp - 4)
	zone._physics_process(zone.seconds)
	assert_eq(_zones().size(), 0)


func test_steam_blocks_sight_without_damage_and_can_be_blown_away() -> void:
	var cloud := _zone(1, 2)
	cloud.position.x = 1.0
	assert_true(shooter._steam_obscures(player.position))
	cloud.push_cloud(Vector3.RIGHT)
	cloud._physics_process(0.5)
	assert_gt(cloud.position.x, 1.0)
	assert_eq(player.hp, player.max_hp)
	assert_eq(player.slow_time, 0.0)


func test_ice_blizzard_and_bog_slow_wind_pushes() -> void:
	for pair in [[2, -1], [6, 2], [4, 5]]:
		var zone := _zone(pair[0], pair[1])
		zone._physics_process(0.5)
		assert_gt(player.slow_time, 0.0)
		player._tick_stats(1.0)
		assert_eq(player.slow_time, 0.0)
		zone.free()
	player.position.x = 0.2
	_zone(6)._physics_process(0.5)
	assert_gt(player.gust.x, 0.0)


func test_limit_evicts_oldest_even_within_one_frame() -> void:
	var first := _zone(1, 2)
	for i in 6:
		MonsterMagic.spawn(field, Vector3(i + 1, 0, 0), i, -1, 20, shooter)
	assert_eq(_zones().size(), 6)
	assert_true(first.is_queued_for_deletion())
	assert_false(first.is_in_group("steam_clouds"))


func test_new_zone_replaces_the_one_beneath() -> void:
	var first := _zone(1)
	var second := _zone(2)
	assert_true(first.is_queued_for_deletion())
	assert_eq(_zones(), [second])


func test_sector_origin_protects_village_and_hamlets() -> void:
	assert_true(WorldTerrain.load_data())
	var grid := GridWorld.new()
	grid.name = "Grid"
	field.add_child(grid)
	var village := WorldTerrain.sector_named("village")
	var origin := Vector2i(village.origin[0], village.origin[1])
	grid.set_meta(&"world_origin", origin)
	assert_null(_zone(1))
	var hamlet: Array = WorldTerrain.meta.hamlets[0]
	var pos := Vector3(hamlet[0] - origin.x, 0, hamlet[1] - origin.y)
	assert_null(MonsterMagic.spawn(field, pos, 1, 2, 20, shooter))
	assert_eq(_zones().size(), 0)
	for x in range(420, 700, 8):
		var wild := Vector3(x - origin.x, 0, 1150 - origin.y)
		if MonsterMagic.spawn(field, wild, 1, -1, 20, shooter) != null:
			assert_eq(_zones().size(), 1)
			return
	fail_test("V otevřené krajině má střela zanechat stopu.")


func test_volley_leaves_one_zone_at_wall_player_or_range_limit() -> void:
	var wall := StaticBody3D.new()
	field.add_child(wall)
	for target in [wall, player, null]:
		shooter._salvo = 1
		shooter._shoot(Vector3.LEFT)
		var shots := 0
		for shot in field.get_children():
			if shot is Projectile and not shot.is_queued_for_deletion():
				shots += 1
				assert_true(shot.has_node("Mix"))
				if target == null:
					shot._remaining = 0.0
					shot._physics_process(0.02)
				else:
					shot._on_body_entered(target)
				shot.free()
		assert_eq(shots, 3)
		assert_eq(_zones().size(), 1)
		var zone: MonsterMagic = _zones()[0]
		assert_eq(zone.kind, "firestorm")
		zone.free()


func _hackable() -> BossProjectile:
	shooter._salvo = 0
	shooter._shoot(Vector3.LEFT)
	var bolt := get_tree().get_first_node_in_group("hackable") as BossProjectile
	assert_not_null(bolt)
	return bolt


func test_hackable_monster_shot_lands_or_expires() -> void:
	var bolt := _hackable()
	assert_true(bolt.has_node("Mix"))
	bolt._land(player)
	assert_eq(_zones().size(), 1)
	bolt.free()
	_zones()[0].free()
	bolt = _hackable()
	bolt._life = 0.0
	bolt._physics_process(0.02)
	assert_eq(_zones().size(), 1)


func test_hackable_volley_hits_real_wall() -> void:
	var wall := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(0.25, 3.0, 8.0)
	shape.shape = box
	wall.add_child(shape)
	wall.position.x = 3.0
	field.add_child(wall)
	_hackable()
	await wait_physics_frames(25)
	assert_eq(_zones().size(), 1)
	var zone: MonsterMagic = _zones()[0]
	assert_almost_eq(zone.global_position.x, 3.125, 0.01)
	assert_eq(player.hp, player.max_hp)


func test_story_monster_outside_wilderness_keeps_original_shot() -> void:
	shooter.story = -1
	_hackable()._land(player)
	assert_eq(_zones().size(), 0)


func test_defused_and_reflected_shots_leave_nothing() -> void:
	var bolt := _hackable()
	var defused := bolt.code.replace("return s;", "s.damage = 0; return s;")
	assert_eq(bolt.apply_hack(defused).outcome, "broken")
	bolt._land(player)
	assert_eq(_zones().size(), 0)
	bolt.free()
	bolt = _hackable()
	assert_eq(bolt.apply_hack(bolt.code.replace("s.target = t;", "s.target = monstrum;")).outcome, "reflected")
	bolt._land(shooter)
	assert_eq(_zones().size(), 0)
	assert_eq(player.hp, player.max_hp)


func test_boss_spell_does_not_create_monster_magic() -> void:
	var boss := Boss.new()
	field.add_child(boss)
	boss.set_physics_process(false)
	var bolt := BossProjectile.new()
	bolt.setup(BossSpellDef.load_def("r1_tlak"), boss, player)
	field.add_child(bolt)
	bolt._land(player)
	assert_eq(player.hp, player.max_hp - 33)
	assert_eq(_zones().size(), 0)


func test_player_and_monster_zones_hit_only_the_other_side() -> void:
	shooter.position = Vector3.ZERO
	_zone(1)._physics_process(0.5)
	assert_eq(shooter.hp, shooter.max_hp)
	player._tick_stats(0.5)
	var before := player.hp
	var fire := SpellEffects.zone(field, Vector3.ZERO, "fire", 1.5, 3.0, player)
	fire._physics_process(0.5)
	assert_eq(player.hp, before)
	assert_lt(shooter.hp, shooter.max_hp)


func test_performance_omits_lights() -> void:
	var previous := Settings.graphics_quality
	Settings.graphics_quality = Settings.Graphics.PERFORMANCE
	for zone: MonsterMagic in [_zone(1), _zone(6, 3)]:
		assert_true(zone.find_children("*", "Light3D", true, false).is_empty())
	Settings.graphics_quality = previous


func test_overlapping_traces_hurt_as_often_as_one() -> void:
	for i in 3:
		MonsterMagic.spawn(field, Vector3(0.7, 0, 0).rotated(Vector3.UP, TAU / 3.0 * i), 1, -1, 20, shooter)
	assert_eq(_zones().size(), 3)
	var hp := player.hp
	for zone: MonsterMagic in _zones():
		zone._physics_process(0.51)
		player._tick_stats(0.5)      # nezranitelnost po zásahu už vypršela
	assert_eq(player.hp, hp - 4)


func test_trace_on_uneven_ground_replaces_the_one_below() -> void:
	MonsterMagic.spawn(field, Vector3.ZERO, 1, -1, 20, shooter)
	MonsterMagic.spawn(field, Vector3(0, 1.5, 0), 2, -1, 20, shooter)
	assert_eq(_zones().size(), 1)

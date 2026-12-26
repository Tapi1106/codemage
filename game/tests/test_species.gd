extends GutTest
## D-279: přes 150 druhů monster, víc než polovina nových střílí a každý někde opravdu žije.

const WildSpawner = preload("res://scripts/world/wild_spawner.gd")


func before_all() -> void:
	assert_true(WorldTerrain.load_data())


func test_species_are_complete_and_their_strike_matches_the_drawing() -> void:
	var rows := Enemy.species()
	assert_gte(Enemy.KINDS.size() - 1, 150, "druhů bez cvičného panáka")
	var names := {}
	for kind: String in Enemy.KINDS:
		var config: Dictionary = Enemy.KINDS[kind]
		assert_false(names.has(config.name), "%s: jméno %s se opakuje" % [kind, config.name])
		names[config.name] = true
	for kind: String in rows:
		var config: Dictionary = rows[kind]
		assert_false(Enemy.BASE_KINDS.has(kind), kind)
		assert_ne(str(config.name_en), "", kind)
		var frames := Enemy._load_frames(config.sprite)
		for animation in ["idle_down", "move_down", "attack_down", "hit_down", "death_down"]:
			assert_true(frames.has_animation(animation), "%s: %s" % [kind, animation])
		assert_eq(frames.get_frame_texture("idle_down", 0).get_width(), config.size, kind + ": velikost rámečku")
		assert_almost_eq(4.0 / frames.get_animation_speed("attack_down"), float(config.windup), 0.01, kind + ": rána padne na snímek úderu")


func test_shooters_cover_every_element_and_some_mix_two() -> void:
	var by_element := {}
	var mixed := 0
	for config: Dictionary in Enemy.species().values():
		if config.has("ranged"):
			by_element[config.ranged] = int(by_element.get(config.ranged, 0)) + 1
		if config.has("mix"):
			mixed += 1
			assert_true(config.has("ranged"), config.name)
			assert_false(Skills.reaction(config.ranged, config.mix).is_empty(), "%s: elementy %d a %d spolu reagují" % [config.name, config.ranged, config.mix])
	for element in 9:
		assert_gte(int(by_element.get(element, 0)), 3, "střelci elementu %d" % element)
	assert_gte(mixed, 20)


func test_every_species_lives_in_the_world() -> void:
	var met := {}
	for z in WorldTerrain.size.y / WildSpawner.CELL:
		for x in WorldTerrain.size.x / WildSpawner.CELL:
			for member: Dictionary in WildSpawner.pack_of(Vector2i(x, z)):
				met[member.kind] = int(met.get(member.kind, 0)) + 1
				if member.story == 0 and Enemy.species().has(member.kind):
					assert_eq(Enemy.KINDS[member.kind].tier, 1, "%s u první vesnice" % member.kind)
	for kind: String in Enemy.KINDS:
		if kind != "dummy":
			assert_gt(int(met.get(kind, 0)), 0, kind + " se dá potkat")


## Monstrum nemá stejný element jako slabinu i odolnost a svou slabinou samo nestřílí.
func test_weakness_and_resistance_differ() -> void:
	for config: Dictionary in Enemy.species().values():
		assert_ne(config.weakness, config.resist, config.name)
		assert_ne(int(config.get("ranged", -2)), config.weakness, config.name + " nestřílí vlastní slabinou")


func test_monsters_use_every_reaction() -> void:
	var used := {}
	for kind: String in Enemy.KINDS:
		var config: Dictionary = Enemy.KINDS[kind]
		if config.has("mix"):
			used[Skills.reaction(int(config.ranged), int(config.mix)).id] = true
	assert_eq(used.size(), Skills.reaction_list().size())

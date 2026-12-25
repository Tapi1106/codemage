extends GutTest
## D-270: nová monstra a zalidněná divočina.

const WildSpawner = preload("res://scripts/world/wild_spawner.gd")
const NEW_KINDS := ["boar", "spider", "mushroom", "treant", "bat", "scorpion", "crab", "snake", "toad", "wisp", "ghost",
	"harpy", "imp", "salamander", "gargoyle", "yeti", "ogre", "mimic", "armor", "bear", "mantis", "eyeball"]
const World := preload("res://scenes/main/world.tscn")


func before_each() -> void:
	GameState.reset()
	WildSpawner.forget()
	assert_true(WorldTerrain.load_data())


func test_every_kind_has_all_animations_names_and_looks() -> void:
	for kind: String in NEW_KINDS + ["bug", "wolf", "golem", "skeleton", "goblin"]:
		var config: Dictionary = Enemy.KINDS[kind]
		var frames := Enemy._load_frames(config.sprite)
		for animation in ["idle_down", "move_down", "attack_down", "hit_down", "death_down"]:
			assert_true(frames.has_animation(animation), kind + ": " + animation)
		assert_eq(int(frames.get_frame_texture("idle_down", 0).get_width()), int(config.size), kind + ": velikost rámečku")
		var looks: Array = Enemy.Bestiary.of_family(kind)
		assert_gte(looks.size(), 3, kind)
		for look: Dictionary in looks:
			assert_true(ResourceLoader.exists("res://assets/sprites/bestiary/%s.png" % look.id), str(look.id))
	for kind: String in NEW_KINDS:
		assert_ne(str(Enemy.KINDS[kind].get("name_en", "")), "", kind + ": anglické jméno")


func test_every_new_kind_lives_somewhere() -> void:
	var seen := {}
	for biome: String in WildSpawner.BIOMES:
		assert_true(WildSpawner.BIOMES[biome].any(func(e: Array) -> bool: return int(e[1]) == 1), biome + ": i u Vesnice tu někdo žije")
		for entry: Array in WildSpawner.BIOMES[biome]:
			assert_true(Enemy.KINDS.has(entry[0]), str(entry[0]))
			seen[entry[0]] = true
	for kind: String in NEW_KINDS:
		assert_true(seen.has(kind), kind)


## Jde se rovně přes celý svět mimo cesty: nikde nesmí být dlouhý kus pustiny.
func test_wilderness_is_populated_over_the_whole_map() -> void:
	var cells := Vector2i(WorldTerrain.size.x / WildSpawner.CELL, WorldTerrain.size.y / WildSpawner.CELL)
	var packs := {}
	var land := {}
	var kinds := {}
	for z in cells.y:
		for x in cells.x:
			var cell := Vector2i(x, z)
			var pack: Array = WildSpawner.pack_of(cell)
			var free := 0
			for dz in range(2, WildSpawner.CELL, 5):
				for dx in range(2, WildSpawner.CELL, 5):
					var p := cell * WildSpawner.CELL + Vector2i(dx, dz)
					if WildSpawner.is_free(p.x, p.y):
						free += 1
			if free >= 8 and not WildSpawner.is_peaceful(cell.x * WildSpawner.CELL + 12, cell.y * WildSpawner.CELL + 12):
				land[cell] = true
			if pack.is_empty():
				continue
			packs[cell] = pack
			for member: Dictionary in pack:
				kinds[member.kind] = int(kinds.get(member.kind, 0)) + 1
				var at := Vector2i(floori(member.pos.x), floori(member.pos.y))
				if not WildSpawner.is_free(at.x, at.y):
					fail_test("%s stojí v překážce %s" % [member.kind, at])
	var lonely := 0
	for cell: Vector2i in land:
		var near := false
		for dz in range(-2, 3):
			for dx in range(-2, 3):
				near = near or packs.has(cell + Vector2i(dx, dz))
		if not near:
			lonely += 1
	gut.p("políčka %d, volná krajina %d, smečky %d, pustina %d, druhy %s" % [cells.x * cells.y, land.size(), packs.size(), lonely, kinds])
	assert_gt(packs.size(), 2000)
	assert_lt(float(lonely) / land.size(), 0.01, "z divočiny je do 60 m vždy nějaká smečka")
	for kind: String in NEW_KINDS:
		assert_gt(int(kinds.get(kind, 0)), 12, kind + " se v krajině opravdu vyskytuje")


func test_packs_are_stable_and_weak_near_the_village() -> void:
	var village: Dictionary = WorldTerrain.sector_named("village")
	var middle := WildSpawner.cell_of(Vector2(float(village.origin[0]) + float(village.size[0]) / 2.0, float(village.origin[1]) + float(village.size[1]) / 2.0))
	assert_eq(WildSpawner.pack_of(middle), [], "ve vesnici je klid")
	for dz in range(-7, 8):
		for dx in range(-7, 8):
			var cell := middle + Vector2i(dx, dz)
			var pack: Array = WildSpawner.pack_of(cell)
			assert_eq(pack, WildSpawner.pack_of(cell))
			for member: Dictionary in pack:
				if WorldTerrain.sector_index_at(member.pos.x, member.pos.y) == 0:
					assert_false(member.kind in ["wolf", "bandit", "golem", "skeleton", "ogre", "yeti", "bear"], str(member.kind))
					assert_eq(member.variant, "")


func _wild_spot() -> Vector2:
	for x in range(420, 700, 8):
		for z in range(1150, 1400, 8):
			if WildSpawner.is_free(x, z) and not WildSpawner.is_peaceful(x, z) and WildSpawner.pack_of(WildSpawner.cell_of(Vector2(x + 48, z))).size() > 1:
				return Vector2(x + 0.5, z + 0.5)
	return Vector2.ZERO


func test_player_far_from_roads_meets_monsters_and_killed_ones_stay_dead() -> void:
	var game: Node = World.instantiate()
	add_child_autofree(game)
	await wait_physics_frames(4)
	var spot := _wild_spot()
	assert_ne(spot, Vector2.ZERO)
	game.set_process(false)
	var spawner: Node = game.wild_spawner
	spawner.set_process(false)
	game.player.set_physics_process(false)
	game.player.global_position = game.world.grounded(Vector3(spot.x, 0, spot.y) - game.sector_origin, 0.1)
	game.terrain.ensure_around(Vector3(spot.x, 0, spot.y), 3)
	var slowest := 0
	for i in 260:
		var start := Time.get_ticks_usec()
		spawner._process(0.05)
		slowest = maxi(slowest, Time.get_ticks_usec() - start)
	gut.p("živých %d, nejdelší snímek %.1f ms" % [spawner.alive(), slowest / 1000.0])
	assert_gt(spawner.alive(), 8, "v divočině je kolem hráče plno monster")
	assert_lte(spawner.alive(), 45)
	var victim: Enemy
	for pack: Array in spawner.packs.values():
		for e: Enemy in pack:
			var d := e.global_position.distance_to(game.player.global_position)
			assert_gt(Vector2(e.global_position.x - game.player.global_position.x, e.global_position.z - game.player.global_position.z).length(), 18.0, "nikdo se neobjeví hned u hráče")
			assert_almost_eq(e.global_position.y, game.world.height_at(e.global_position.x, e.global_position.z), 1.5, "stojí na zemi")
			if victim == null or d < victim.global_position.distance_to(game.player.global_position):
				victim = e
	var before: int = spawner.alive()
	var id: Array = []
	for key: Vector2i in spawner.packs:
		if victim in spawner.packs[key]:
			id = [key]
	victim.take_hit(9999, 0, game.player)
	spawner._update()
	assert_eq(spawner.alive(), before - 1)
	assert_eq(WildSpawner._killed.size(), 1, "zabité monstrum se hned nevrátí")
	# odchod: monstra zůstanou vzadu a zmizí
	game.player.global_position += Vector3(400, 0, 0)
	spawner._update()
	assert_false(spawner.packs.has(id[0]))


func test_ranged_monster_shoots_and_side_view_faces_the_player() -> void:
	var player := Player.new()
	add_child_autofree(player)
	player.set_physics_process(false)
	for kind: String in ["snake", "wisp", "imp", "eyeball"]:
		var shooter := Enemy.new()
		shooter.kind = kind
		add_child_autofree(shooter)
		shooter.set_physics_process(false)
		shooter.global_position = Vector3(4, 0, 0)
		shooter.target = player
		shooter._salvo = 1          # tahle salva je obyčejná, hacknutelnou zkouší jiný test
		shooter._begin_attack(Vector3(-4, 0, 0))
		assert_true(shooter.sprite.flip_h, kind + " se otočí k hráči")
		shooter._strike()
		var shots := get_children().filter(func(n: Node) -> bool: return n is Projectile and not n.is_queued_for_deletion())
		assert_eq(shots.size(), 1, kind)
		assert_eq(shots[0].team, "enemy")
		assert_lt(shots[0].direction.x, -0.9)
		shots[0].free()


## D-274: každá oblast má vlastní monstrum, žije jen v ní a s příběhem je silnější.
func test_every_region_has_its_own_stronger_native() -> void:
	var known := {}
	var last := 0.0
	for sector: Dictionary in WorldTerrain.sectors():
		assert_true(WildSpawner.NATIVES.has(sector.name), str(sector.name))
		var kind: String = WildSpawner.NATIVES[sector.name][0]
		assert_false(known.has(kind), kind + ": patří jen jedné oblasti")
		known[kind] = sector.name
		for biome: String in WildSpawner.BIOMES:
			assert_false(WildSpawner.BIOMES[biome].any(func(e: Array) -> bool: return e[0] == kind), kind)
		var config: Dictionary = Enemy.KINDS[kind]
		var power := sqrt(float(config.hp) * float(config.damage))
		assert_gt(power, last * 0.93, "%s: příběhem síla roste" % kind)
		last = maxf(last, power)
		assert_ne(str(config.name_en), "", kind)
		var frames := Enemy._load_frames(config.sprite)
		for animation in ["idle_down", "move_down", "attack_down", "death_down"]:
			assert_eq(frames.get_frame_count(animation), 8, "%s: %s" % [kind, animation])
		assert_eq(int(frames.get_frame_texture("idle_down", 0).get_width()), int(config.size), kind + ": velikost rámečku")
		assert_almost_eq(4.0 / frames.get_animation_speed("attack_down"), float(config.windup), 0.01, kind + ": rána padne na snímek úderu")
	var met := {}
	for z in range(0, WorldTerrain.size.y / WildSpawner.CELL):
		for x in range(0, WorldTerrain.size.x / WildSpawner.CELL):
			for member: Dictionary in WildSpawner.pack_of(Vector2i(x, z)):
				if known.has(member.kind):
					met[member.kind] = int(met.get(member.kind, 0)) + 1
					var pack_cell: Vector2 = Vector2(x + 0.5, z + 0.5) * WildSpawner.CELL
					if member.id[1] == 0:
						assert_eq(str(WorldTerrain.sectors()[WorldTerrain.sector_index_at(floori(member.pos.x), floori(member.pos.y))].name), str(known[member.kind]), "%s %s" % [member.kind, pack_cell])
	gut.p("domácí monstra: %s" % met)
	for kind: String in known:
		assert_gt(int(met.get(kind, 0)), 15, kind + " svou oblast opravdu obývá")


func test_later_regions_drop_better_loot() -> void:
	GameState.reset()
	GameState.region = 5
	var e := Enemy.new()
	assert_eq(e.loot_region(), 5, "mimo divočinu platí příběh")
	e.story = 1
	assert_eq(e.loot_region(), 5, "slabší oblast kořist nezhorší")
	e.story = 6
	assert_eq(e.loot_region(), 7)
	e.story = 16
	assert_eq(e.loot_region(), 8, "nejvýš o tři oblasti napřed")
	e.free()
	var chance := func(source: String, region: int) -> float:
		var w := LootSystem.tier_weights(source, region)
		return w[3] + w[4] + w[5]
	assert_gt(chance.call("elite", 8), chance.call("elite", 5))
	assert_gt(chance.call("elite", 5), chance.call("enemy", 5), "silnější druh dává lepší kořist")


func test_common_monsters_grow_with_the_story_and_bolts_can_be_hacked() -> void:
	var weak := Enemy.new()
	var strong := Enemy.new()
	strong.grade = 12
	for e: Enemy in [weak, strong]:
		e.kind = "wolf"
		add_child_autofree(e)
		e.set_physics_process(false)
	assert_eq(weak.max_hp, int(Enemy.KINDS.wolf.hp))
	assert_gt(strong.max_hp, weak.max_hp * 3 / 2)
	assert_gt(int(strong.config.damage), int(weak.config.damage))
	var player := Player.new()
	add_child_autofree(player)
	player.set_physics_process(false)
	GameState.reset()
	var hack := HackSystem.new()
	hack.player = player
	var shooter := _shooter("tome", player)
	shooter._salvo = 0
	shooter._begin_attack(Vector3(-5, 0, 0))
	shooter._strike()
	var bolts := get_children().filter(func(n: Node) -> bool: return n is BossProjectile)
	assert_eq(bolts.size(), 1, "první střela jde hacknout")
	var bolt: BossProjectile = bolts[0]
	assert_true(bolt.is_hackable())
	assert_eq(bolt.target_node(), player)
	assert_almost_eq(float(bolt.spell.damage), float(shooter.config.damage), 1.0)
	hack.free()
	var before := shooter.hp
	var turned := bolt.code.replace("s.target = t;", "s.target = monstrum;")
	assert_true(bolt.def.respects_locks(turned))
	assert_lte(bolt.def.hack_points_used(turned), int(bolt.def.meta.hack_points))
	assert_eq(bolt.apply_hack(turned).outcome, "reflected")
	bolt.set_physics_process(false)
	for i in 200:
		if is_instance_valid(bolt) and not bolt.is_queued_for_deletion():
			bolt._physics_process(0.02)
	assert_lt(shooter.hp, before, "vrácená střela monstrum zraní")
	assert_gt(shooter.stun_time, 0.0)
	shooter.stun_time = 0.0
	shooter.on_spell_broken("")
	assert_eq(shooter.stun_time, 0.0, "zneškodněná střela neomráčí, jen odraz")


func _shooter(kind: String, player: Player) -> Enemy:
	var e := Enemy.new()
	e.kind = kind
	add_child_autofree(e)
	e.set_physics_process(false)
	e.global_position = Vector3(5, 0, 0)
	e.target = player
	return e


## Každá střela monster ve všech jazycích: neupravená zasáhne naplno a úprava cíle ji vrátí.
func test_monster_bolts_work_in_every_language() -> void:
	var host := func(_name, _args): return null
	for language: String in ["cpp", "c", "csharp", "java", "javascript", "python", "sql"]:
		GameState.new_game(language)
		for id: String in BossSpellDef.monster_spells(99):
			var def := BossSpellDef.for_monster(id, 21, 3)
			var plain := def.evaluate(def.source, 80, host, 81)
			assert_true(plain.ok, "%s %s: %s" % [language, id, plain])
			if not plain.ok:
				continue
			assert_eq([plain.spell.hit, int(plain.spell.damage), int(plain.spell.element), int(plain.spell.target)], [true, 21, 3, 80], "%s %s" % [language, id])
			assert_gte(def.editable_lines.size(), 2, "%s %s: jde zrušit i odrazit" % [language, id])
			var turned: String = def.source
			for change: Array in [["s.target = t;", "s.target = monstrum;"], ["Target cil = t;", "Target cil = monstrum;"], ["target: t,", "target: monstrum,"],
					["cil = t  #", "cil = monstrum  #"], ["target = 'player'", "target = 'guardian'"]]:
				turned = turned.replace(change[0], change[1])
			var back := def.evaluate(turned, 80, host, 81)
			assert_true(back.ok and int(back.spell.target) == 81, "%s %s: odraz %s" % [language, id, back])
			assert_lte(def.hack_points_used(turned), 3, "%s %s" % [language, id])
	GameState.new_game()


func test_volley_spreads() -> void:
	var player := Player.new()
	add_child_autofree(player)
	player.set_physics_process(false)
	var wyrm := _shooter("triwyrm", player)
	wyrm._salvo = 1
	wyrm._begin_attack(Vector3(-5, 0, 0))
	wyrm._strike()
	var shots := get_children().filter(func(n: Node) -> bool: return n is Projectile and not n.is_queued_for_deletion())
	assert_eq(shots.size(), 3)
	for shot: Node in shots:
		shot.free()

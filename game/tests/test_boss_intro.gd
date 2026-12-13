extends GutTest
## D-190: cinematic příchodu bosse a vlastní hudba každého bosse.

const ARENAS := ["boss_r1", "boss_r2", "boss_r3", "boss_r4", "boss_r5", "boss_r6", "boss_r7", "boss_r8", "boss_r9"]

var game: Node


func before_each() -> void:
	GameState.reset()
	Settings.first_person = false


func _arena(name: String) -> Node:
	game = load("res://scenes/main/%s.tscn" % name).instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	return game


func _intro() -> BossIntro:
	var intro := BossIntro.new()
	intro.setup(game)
	game.add_child(intro)
	intro.set_process(false)
	return intro


func test_every_boss_has_entrance_title_and_music() -> void:
	var ids := []
	for arena in ARENAS:
		var scene: PackedScene = load("res://scenes/main/%s.tscn" % arena)
		var state := scene.get_state()
		var cfg: Dictionary = {}
		for i in state.get_node_property_count(0):
			if state.get_node_property_name(0, i) == "boss_config":
				cfg = state.get_node_property_value(0, i)
		ids.append(str(cfg.get("boss_id", "type_guardian")))
	assert_eq(ids.size(), 9)
	for id in ids:
		assert_true(BossIntro.STYLE.has(id), id + " má styl příchodu")
		assert_true(BossIntro.EPITHET.has(id), id + " má titulek")
		assert_true(Audio.has_music("boss_" + id), id + " má vlastní skladbu")
	assert_eq(ids.size(), Array(ids).filter(func(x): return ids.count(x) == 1).size(), "každý boss je jiný")


func test_arena_plays_its_own_boss_track() -> void:
	await _arena("boss_r3")
	assert_eq(game._scene_music(), "boss_avalanche_golem")
	GameState.flags.append("arena_reward:boss_r3")
	assert_eq(game._scene_music(), game.music, "po vítězství hraje zase hudba scény")


func test_intro_is_not_started_inside_tests() -> void:
	await _arena("boss_r2")
	assert_null(game.cinematic, "v testech není aréna aktuální scénou → bez cinematicu")
	assert_false(BossIntro.wanted(game))


func test_golem_rises_from_ground_and_hands_over_to_third_person_camera() -> void:
	await _arena("boss_r3")
	game.cinematic = _intro()
	var intro: BossIntro = game.cinematic
	assert_eq(intro.style, "rise")
	assert_false(game.player.is_physics_processing(), "hráč během cinematicu stojí")
	assert_false(game.boss.is_physics_processing(), "boss během cinematicu neútočí")
	assert_false(game.hud.visible)
	assert_true(game.any_window_open(), "vstupy hry jsou během cinematicu blokované")
	assert_true(intro.cam.current)
	assert_lt(game.boss.sprite.position.y, intro._sprite_base.y - 1.0, "golem je ještě pod zemí")
	intro.advance(BossIntro.ENTRANCE + 0.6)
	var mid: float = game.boss.sprite.position.y
	assert_between(mid, intro._sprite_base.y - intro._height, intro._sprite_base.y - 0.05, "golem se vynořuje")
	intro.advance(BossIntro.BLEND - BossIntro.ENTRANCE - 0.6 + BossIntro.BLEND_TIME - 0.02)
	assert_false(intro.done)
	var goal: Vector3 = game.camera.global_position
	assert_lt(intro.cam.global_position.distance_to(goal), 0.15, "kamera dojela do pohledu hráče (3. osoba)")
	var base: Vector3 = intro._sprite_base
	intro.advance(0.1)
	assert_true(intro.done)
	await wait_process_frames(1)
	assert_true(game.camera.current)
	assert_true(game.hud.visible)
	assert_true(game.player.is_physics_processing())
	assert_true(game.boss.is_physics_processing())
	assert_almost_eq(game.boss.sprite.position.y, base.y, 0.001)
	assert_true(GameState.flags.has(BossIntro.flag_for("avalanche_golem")))
	assert_false(game.any_window_open())


func test_intro_ends_in_first_person_view() -> void:
	await _arena("boss_r2")
	game._set_camera_perspective(true)
	await wait_process_frames(2)
	game.cinematic = _intro()
	var intro: BossIntro = game.cinematic
	intro.advance(BossIntro.BLEND + BossIntro.BLEND_TIME - 0.02)
	var eye: Vector3 = game.camera.global_position
	assert_lt(intro.cam.global_position.distance_to(eye), 0.1, "kamera skončí v očích postavy")
	assert_almost_eq(intro.cam.fov, game.camera.fov, 0.5)
	intro.advance(0.1)
	assert_true(intro.done)
	assert_true(game.camera.first_person)
	game._set_camera_perspective(false)


func test_leap_boss_falls_from_the_sky() -> void:
	await _arena("boss_r2")
	game.cinematic = _intro()
	var intro: BossIntro = game.cinematic
	assert_eq(intro.style, "leap")
	assert_false(game.boss.sprite.visible, "vlk ještě není v záběru")
	intro.advance(BossIntro.ENTRANCE + 0.2)
	assert_gt(game.boss.sprite.position.y, intro._sprite_base.y + 3.0, "vlk padá z výšky")
	intro.advance(0.5)
	assert_almost_eq(game.boss.sprite.position.y, intro._sprite_base.y, 0.01, "dopadl")


func test_skip_finishes_quickly_and_repeat_visit_is_short() -> void:
	await _arena("boss_r4")
	game.cinematic = _intro()
	var intro: BossIntro = game.cinematic
	intro.advance(1.0)
	intro.skip()
	assert_true(game.boss.sprite.visible, "po přeskočení je boss hned na místě")
	intro.advance(0.6)
	assert_true(intro.done, "přeskočení dojede za půl vteřiny")
	await wait_process_frames(1)
	var again := BossIntro.new()
	again.setup(game)
	assert_true(again.short, "při dalším příchodu se hraje zkrácená verze")
	assert_almost_eq(again.t, BossIntro.SHORT_OFFSET, 0.001)
	again.free()


func test_title_shows_name_and_epithet() -> void:
	await _arena("boss_r5")
	game.cinematic = _intro()
	var intro: BossIntro = game.cinematic
	assert_eq(intro._title.text, "HYDRA")
	assert_eq(intro._subtitle.text, BossIntro.EPITHET.hydra[0] if Loc.language == "cs" else BossIntro.EPITHET.hydra[1])
	intro.advance(BossIntro.ROAR + 0.5)
	assert_gt(intro._title.modulate.a, 0.9, "titulek se ukáže po řevu")
	intro.finish()


func test_flyover_is_smooth_without_jumps_in_every_arena() -> void:
	# D-192: kamera nesmí „kousnout a poskočit“ – zrychlení (druhá diference polohy) i změna FOV jsou malé
	for arena in ARENAS:
		GameState.reset()
		await _arena(arena)
		var intro := _intro()
		intro.shake_scale = 0.0
		var dt := 1.0 / 60.0
		var pos: Array[Vector3] = []
		var look: Array[Vector3] = []
		var fovs: Array[float] = []
		while intro.t < BossIntro.BLEND - dt:
			intro.advance(dt)
			pos.append(intro.cam.global_position)
			look.append(-intro.cam.global_basis.z)
			fovs.append(intro.cam.fov)
		var worst_acc := 0.0
		var worst_turn := 0.0
		var worst_fov := 0.0
		for i in range(1, pos.size() - 1):
			worst_acc = maxf(worst_acc, (pos[i + 1] - 2.0 * pos[i] + pos[i - 1]).length())
			worst_turn = maxf(worst_turn, rad_to_deg(look[i].angle_to(look[i + 1])))
			worst_fov = maxf(worst_fov, absf(fovs[i + 1] - fovs[i]))
		assert_lt(worst_acc, 0.01, arena + ": bez skoku v dráze kamery")
		assert_lt(worst_turn, 1.5, arena + ": bez trhnutí ve směru pohledu")
		assert_lt(worst_fov, 0.3, arena + ": zorný úhel se mění plynule")
		intro.finish()
		game.queue_free()
		await wait_process_frames(2)

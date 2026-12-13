extends GutTest
## D-195: hudba (vlastní skladby regionů, srovnaná hlasitost, prolínání, ztišení), nové zvuky a zpětná vazba v boji.

const REGION_TRACKS := ["village", "forest", "mountains", "swamp", "tower", "abyss", "core", "council", "workshop", "realm"]
const NEW_SFX := ["quest_accept", "quest_done", "coin", "item", "chest_open", "skill_learn", "tests_pass", "tests_fail",
	"hurt", "heartbeat", "ui_click", "page_open", "page_close", "voice_low", "voice_mid", "voice_high", "enemy_poof"]


func test_every_region_has_its_own_music_and_ambience() -> void:
	for track in REGION_TRACKS:
		assert_true(Audio.has_music(track), track)
	for scene in ["swamp", "tower", "abyss", "core"]:
		var text := FileAccess.get_file_as_string("res://scenes/main/%s.tscn" % scene)
		assert_string_contains(text, 'music = "%s"' % scene, "%s má vlastní skladbu" % scene)
	for amb in Audio.AMBIENCE.values():
		assert_true(ResourceLoader.exists("res://assets/audio/amb_%s.ogg" % amb), amb)


func test_long_boss_track_is_a_short_loop() -> void:
	var stream: AudioStreamOggVorbis = load("res://assets/music/boss.ogg")
	assert_lt(stream.get_length(), 240.0, "dřív 43 min / 28 MB")


func test_new_sound_effects_exist() -> void:
	for name in NEW_SFX:
		assert_true(ResourceLoader.exists("res://assets/audio/sfx_%s.wav" % name), name)


func test_music_crossfades_and_ducks() -> void:
	assert_eq(Audio.CROSSFADE > 0.5, true)
	Audio.ducked = false
	var normal := Audio.music_level_db()
	Audio.set_ducked(true)
	assert_almost_eq(Audio.music_level_db(), normal + Audio.DUCK_DB, 0.01)
	Audio.set_ducked(false)
	Audio.play_music("forest")
	assert_eq(Audio.current_ambience, "forest", "s hudbou regionu přijde i zvuková kulisa")
	Audio.play_music("realm")
	assert_eq(Audio.current_ambience, "city")
	Audio.stop_music()
	assert_eq(Audio.current_ambience, "")


func test_spatial_sound_pool() -> void:
	assert_eq(Audio._pool3d.size(), Audio.SFX_POOL_3D)
	assert_true(Audio._pool3d[0] is AudioStreamPlayer3D)


func test_dialog_voices_by_character() -> void:
	assert_eq(DialogBox.voice_for("npc_elder"), "voice_low")
	assert_eq(DialogBox.voice_for("npc_villager"), "voice_high")
	assert_eq(DialogBox.voice_for("npc_messenger"), "voice_mid")


func test_low_health_danger_level() -> void:
	assert_eq(DangerOverlay.danger_for(100, 100), 0.0)
	assert_eq(DangerOverlay.danger_for(40, 100), 0.0)
	assert_gt(DangerOverlay.danger_for(15, 100), 0.4)
	assert_gt(DangerOverlay.danger_for(3, 100), DangerOverlay.danger_for(20, 100), "čím méně životů, tím silnější")
	assert_eq(DangerOverlay.danger_for(0, 100), 0.0, "mrtvý hráč už tep nemá")


func test_enemy_shows_health_bar_and_damage_number() -> void:
	var game := preload("res://scenes/main/forest.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(2)
	var enemy: Enemy = game.spawn_enemy("goblin", game.player.global_position + Vector3(4, 0, 0))
	await wait_process_frames(1)
	assert_not_null(enemy.health_bar)
	assert_false(enemy.health_bar.visible, "bez zásahu je skrytý")
	var labels_before: int = game.root3d.find_children("*", "Label3D", true, false).size()
	enemy.take_hit(5, 1, game.player)
	await wait_process_frames(1)
	assert_true(enemy.health_bar.visible)
	assert_lt(enemy.health_bar.fraction, 1.0)
	assert_gt(game.root3d.find_children("*", "Label3D", true, false).size(), labels_before, "vyskočí číslo poškození")


func test_health_bar_fill_is_left_aligned() -> void:
	var bar := HealthBar3D.new()
	add_child_autofree(bar)
	bar.show_hit(25, 100)
	assert_almost_eq(bar.fraction, 0.25, 0.001)
	assert_lt(bar._fill_mesh.center_offset.x, 0.0)
	assert_true(bar.visible)
	bar.show_hit(0, 100)
	assert_false(bar.visible)

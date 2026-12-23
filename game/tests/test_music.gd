extends GutTest
## D-123: hudba oblastí je v repu a hraje ve smyčce.


func test_region_music_comes_from_repo_and_loops() -> void:
	for track in ["village", "forest", "mountains", "council", "workshop", "realm"]:
		assert_true(ResourceLoader.exists("res://assets/music/%s.ogg" % track), track)
		var st := Audio.music_stream(track)
		assert_true(st is AudioStreamOggVorbis, "%s je ogg ze složky music" % track)
		if st is AudioStreamOggVorbis:
			assert_true(st.loop, "%s hraje ve smyčce" % track)


func test_boss_music_is_available_in_public_assets() -> void:
	var track := load("res://assets/music/boss.ogg") as AudioStreamOggVorbis
	assert_not_null(track)
	if track:
		# D-195: dřív celá 43min nahrávka (28 MB), teď bezešvá 3min smyčka
		assert_between(track.get_length(), 120.0, 240.0)


func test_boss_themes_loop_and_cities_use_realm_track() -> void:
	# D-190: každý boss má vlastní skladbu, města a citadela hrají „realm“ (zadavatelova předloha Hra)
	for id in ["type_guardian", "two_headed_wolf", "avalanche_golem", "archivist", "hydra", "dangling_shadow",
			"inheritance_knight", "generic_mage", "undefined_behavior"]:
		var st := Audio.music_stream("boss_" + id)
		assert_true(st is AudioStreamOggVorbis, id)
		if st is AudioStreamOggVorbis:
			assert_true(st.loop, id + " hraje ve smyčce")
			assert_gt(st.get_length(), 75.0, id + " je dost dlouhá")
	for scene in ["city", "citadel", "court", "warehouses", "headers_city", "compiler_gate"]:
		var state := (load("res://scenes/main/%s.tscn" % scene) as PackedScene).get_state()
		var music := ""
		for i in state.get_node_property_count(0):
			if state.get_node_property_name(0, i) == "music":
				music = state.get_node_property_value(0, i)
		assert_eq(music, "realm", scene)

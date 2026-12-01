extends GutTest
## D-123: hudba oblastí je v repu a hraje ve smyčce.


func test_region_music_comes_from_repo_and_loops() -> void:
	for track in ["village", "forest", "mountains", "council", "workshop"]:
		assert_true(ResourceLoader.exists("res://assets/music/%s.ogg" % track), track)
		var st := Audio.music_stream(track)
		assert_true(st is AudioStreamOggVorbis, "%s je ogg ze složky music" % track)
		if st is AudioStreamOggVorbis:
			assert_true(st.loop, "%s hraje ve smyčce" % track)


func test_boss_music_falls_back_without_local_file() -> void:
	assert_not_null(Audio.music_stream("boss"), "boss má vždy aspoň vestavěnou hudbu")

extends GutTest
## Filmové předěly (Cinematics, docs/CINEMATICS.md): seznam, pořadí, značky viděno, galerie.
## Testy nepotřebují skutečná videa – náhradní správce předstírá, které video ve hře je, a místo
## přehrání si jen zapíše, co by pustil.

const LIST := "user://cinematics_test.json"


class FakeCinematics extends "res://scripts/autoload/cinematics.gd":
	var videos: Array = []
	var shown: Array = []

	func has_video(id: String) -> bool:
		return films.has(id) and id in videos

	func can_show() -> bool:
		return true

	func _show(ids: Array) -> void:
		shown.append(Array(ids))


var cine: FakeCinematics
var _seen_before: Array
var _enabled_before: bool


func before_each() -> void:
	GameState.reset()
	_seen_before = Settings.seen_cinematics.duplicate()
	_enabled_before = Settings.cinematics
	Settings.seen_cinematics = []
	Settings.cinematics = true
	cine = autofree(FakeCinematics.new())


func after_each() -> void:
	Settings.seen_cinematics = _seen_before
	Settings.cinematics = _enabled_before
	DirAccess.remove_absolute(ProjectSettings.globalize_path(LIST))


func _write(data) -> void:
	var f := FileAccess.open(LIST, FileAccess.WRITE)
	f.store_string(data if data is String else JSON.stringify(data))
	f.close()


func _list() -> Dictionary:
	return {
		"ada_wake": {"title": {"cs": "Ada tě budí", "en": "Ada wakes you"}, "duration": 20, "order": 2, "trigger": "new_game",
			"captions": [{"from": 1.0, "to": 3.5, "cs": "Vstávej.", "en": "Wake up."}]},
		"intro_world": {"title": {"cs": "Svět kódu", "en": "World of code"}, "duration": 30, "order": 1, "trigger": "new_game", "captions": []},
		"boss_hydra": {"title": {"cs": "Hydra", "en": "Hydra"}, "duration": 12, "order": 30, "trigger": "boss:hydra", "captions": []},
		"extra": {"title": {"cs": "Navíc", "en": "Extra"}, "duration": 5, "order": 99, "trigger": "", "captions": []},
	}


func _load_all() -> void:
	_write(_list())
	cine.load_list(LIST)
	cine.videos = cine.films.keys()


func test_list_is_loaded_in_story_order() -> void:
	_load_all()
	assert_eq(cine.films.keys(), ["intro_world", "ada_wake", "boss_hydra", "extra"])
	assert_eq(cine.title("ada_wake"), "Ada tě budí" if Loc.language == "cs" else "Ada wakes you")


func test_missing_or_broken_list_means_no_films() -> void:
	cine.load_list("user://does_not_exist.json")
	assert_true(cine.films.is_empty())
	_write("{ tohle není JSON")
	cine.load_list(LIST)
	assert_true(cine.films.is_empty())
	_write({"bad": 5, "ok": {"trigger": "act2", "order": 1}})
	cine.load_list(LIST)
	assert_eq(cine.films.keys(), ["ok"], "neplatná položka se vynechá")


func test_trigger_plays_unseen_films_in_order_and_marks_them() -> void:
	_load_all()
	assert_true(cine.has_pending("new_game"))
	await cine.play_trigger("new_game")
	assert_eq(cine.shown, [["intro_world", "ada_wake"]], "oba filmy po sobě v jednom přehrávači")
	assert_has(GameState.flags, "cine:intro_world")
	assert_has(GameState.flags, "cine:ada_wake")
	assert_has(Settings.seen_cinematics, "ada_wake")
	cine.shown.clear()
	await cine.play_trigger("new_game")
	assert_eq(cine.shown, [], "viděný film se znovu nepouští")
	assert_false(cine.has_pending("new_game"))


func test_trigger_without_films_returns_at_once() -> void:
	_load_all()
	await cine.play_trigger("boss:archivist")
	await cine.play_trigger("")
	assert_eq(cine.shown, [])
	assert_false(cine.has_pending("act2"))
	var before := GameState.flags.duplicate()
	await Cinematics.play_trigger("new_game")   # skutečný správce v testech nic nepouští ani neznačí
	assert_eq(GameState.flags, before)
	assert_false(Cinematics.has_pending("new_game"))


func test_first_skill_of_an_element_branch_asks_for_its_film() -> void:
	var fire := ""
	var other := ""
	for id: String in Skills.by_id:
		var branch := str(Skills.by_id[id].branch)
		if branch == "fire" and fire.is_empty():
			fire = id
		elif Skills.element_index(branch) < 0 and other.is_empty():
			other = id
	assert_eq(cine.trigger_for_skill(fire), "element:fire", "dovednost ohně pustí film ohně")
	assert_eq(cine.trigger_for_skill(other), "", "větev mimo živly žádný film nemá")
	assert_eq(cine.trigger_for_skill("neexistuje"), "")


func test_missing_video_is_skipped_quietly() -> void:
	_load_all()
	cine.videos = ["ada_wake"]
	await cine.play_trigger("new_game")
	assert_eq(cine.shown, [["ada_wake"]])
	assert_does_not_have(GameState.flags, "cine:intro_world", "film bez videa zůstane neviděný")
	assert_has(Settings.seen_cinematics, "intro_world", "v galerii bude po stažení odemčený")


func test_disabled_cinematics_play_nothing_but_gallery_still_works() -> void:
	_load_all()
	Settings.cinematics = false
	assert_false(cine.has_pending("boss:hydra"))
	await cine.play_trigger("boss:hydra")
	assert_eq(cine.shown, [])
	await cine.play("boss_hydra")
	assert_eq(cine.shown, [["boss_hydra"]], "galerie pustí film i s vypnutými předěly")


func test_gallery_unlocks_only_seen_films() -> void:
	_load_all()
	cine.videos.erase("extra")
	await cine.play_trigger("boss:hydra")
	var gallery := cine.gallery()
	assert_eq(gallery.map(func(e): return e.id), ["intro_world", "ada_wake", "boss_hydra"], "jen filmy, které ve hře jsou")
	assert_eq(gallery.map(func(e): return e.seen), [false, false, true])
	GameState.reset()   # jiná hra: galerie si viděné filmy pamatuje dál
	assert_true(cine.gallery()[2].seen)
	assert_false(cine.seen("boss_hydra"))


func test_gallery_page_locks_unseen_films() -> void:
	var real: Dictionary = Cinematics.films   # test nesmí záviset na tom, jestli ve hře skutečné filmy jsou
	Cinematics.films = {}
	var menu := preload("res://scenes/main/main_menu.tscn").instantiate()
	add_child_autofree(menu)
	await wait_process_frames(1)
	Cinematics.films = real
	assert_false(menu.pages.nav.has_node("cinematics"), "bez filmů v menu položka Filmy není")
	var page: Control = autofree(menu._cinematics_page([
		{"id": "intro_world", "title": "Svět kódu", "seen": true},
		{"id": "ada_wake", "title": "Ada tě budí", "seen": false}]))
	var open: Button = page.get_node("Film_intro_world")
	var locked: Button = page.get_node("Film_ada_wake")
	assert_false(open.disabled)
	assert_string_contains(open.text, "Svět kódu")
	assert_true(locked.disabled)
	assert_false(locked.text.contains("Ada"), "název neviděného filmu se neprozradí")


func test_captions_follow_time_and_language() -> void:
	var player := preload("res://scripts/ui/cinematic_player.gd")
	var captions: Array = _list().ada_wake.captions
	assert_eq(player.caption_at(captions, 0.5, "cs"), "")
	assert_eq(player.caption_at(captions, 1.0, "cs"), "Vstávej.")
	assert_eq(player.caption_at(captions, 3.0, "en"), "Wake up.")
	assert_eq(player.caption_at(captions, 3.5, "en"), "")


func test_film_volume_follows_game_settings() -> void:
	var player := preload("res://scripts/ui/cinematic_player.gd")
	var music := Settings.music
	var sfx := Settings.sfx
	Settings.music = 1.0
	Settings.sfx = 0.2
	assert_almost_eq(player.volume_db(), -4.0, 0.01)
	Settings.music = 0.0
	Settings.sfx = 0.0
	assert_lt(player.volume_db(), -50.0, "ztlumená hra = ztlumený film")
	Settings.music = music
	Settings.sfx = sfx


func test_player_skips_only_after_guard_and_restores_the_game() -> void:
	var player = preload("res://scripts/ui/cinematic_player.gd").new()
	player.films = [{"id": "chybi", "path": "user://chybi.ogv"}]
	get_tree().paused = false
	add_child_autofree(player)
	assert_true(get_tree().paused, "hra po dobu filmu stojí")
	assert_true(Audio.film_hold)
	await wait_for_signal(player.finished, 3.0)
	assert_false(get_tree().paused, "po filmu hra běží jako předtím")
	assert_false(Audio.film_hold)
	player._ended = false
	player._t = 0.2
	player.skip()
	assert_false(player._ended, "v první chvíli stisk film nepřeskočí")
	player._t = 1.0
	player.skip()
	assert_true(player._ended)
	var ref: WeakRef = weakref(player)
	await wait_until(func(): return ref.get_ref() == null, 3.0)   # po zatmívačce se přehrávač sám uklidí
	assert_null(ref.get_ref())


func test_old_save_unlocks_films_of_passed_story() -> void:
	var list := _list()
	list["memory_guardian"] = {"title": {}, "order": 40, "trigger": "boss_defeated:type_guardian"}
	list["wolf"] = {"title": {}, "order": 41, "trigger": "boss:two_headed_wolf"}
	list["gate"] = {"title": {}, "order": 42, "trigger": "act2"}
	list["ending"] = {"title": {}, "order": 43, "trigger": "ending"}
	list["earth"] = {"title": {}, "order": 44, "trigger": "element:earth"}
	_write(list)
	cine.load_list(LIST)
	cine.unlock_past()
	assert_eq(Settings.seen_cinematics, [], "nová hra nic neodemkne")
	GameState.flags.append_array(["prologue_done", "arena_reward:boss_r1", "boss_intro:two_headed_wolf"])
	cine.unlock_past()
	assert_eq(Settings.seen_cinematics, ["intro_world", "ada_wake", "memory_guardian", "wolf"])
	GameState.flags.append("act2_done")
	GameState.known_elements.append("earth")
	cine.unlock_past()
	assert_eq(Settings.seen_cinematics.slice(4), ["gate", "ending", "earth"])
	assert_eq(cine.shown, [], "nic se nepřehraje")


func test_boss_order_matches_arenas() -> void:
	for i in BossIntro.EPITHET.size():
		var scene: PackedScene = load("res://scenes/main/boss_r%d.tscn" % (i + 1))
		var state := scene.get_state()
		var boss_id := "type_guardian"   # první aréna nechává výchozího bosse
		for p in state.get_node_property_count(0):
			if state.get_node_property_name(0, p) == "boss_config":
				boss_id = state.get_node_property_value(0, p).boss_id
		assert_eq(boss_id, BossIntro.EPITHET.keys()[i])


func test_windows_under_a_film_get_no_input() -> void:
	var player = load("res://scripts/ui/cinematic_player.gd").new()
	add_child(player)
	assert_true(get_viewport().is_input_disabled(), "klávesa nesmí zavřít okno pod filmem")
	await wait_for_signal(player.finished, 3.0)
	assert_false(get_viewport().is_input_disabled())
	assert_false(get_tree().paused)
	player.queue_free()

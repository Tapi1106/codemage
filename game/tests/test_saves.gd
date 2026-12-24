extends GutTest
## Uložené hry: neomezené sloty, starší autosave, rychlé uložení a společný seznam (SaveBrowser).


func before_each() -> void:
	assert_string_contains(GameState.save_dir(), "nastroje", "testy nesmí sahat na hráčova uložení")
	GameState.flush_thumbnails()
	var folder := DirAccess.open(GameState.save_dir())
	if folder:
		for file in folder.get_files():
			folder.remove(file)
	GameState.new_game()


func after_all() -> void:
	before_each()


func _data(slot: int) -> Dictionary:
	return JSON.parse_string(FileAccess.get_file_as_string(GameState.save_path(slot)))


func _write(path: String, text: String) -> void:
	DirAccess.make_dir_recursive_absolute(GameState.save_dir())
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text)
	file.close()


## Posune čas uložení do minulosti (stejný klíč, jaký zapisuje přejmenování).
func _age(slot: int, seconds: int) -> void:
	var data := _data(slot)
	data["original_modified"] = int(Time.get_unix_time_from_system()) - seconds
	_write(GameState.save_path(slot), JSON.stringify(data))


func _image() -> Image:
	var image := Image.create(960, 640, false, Image.FORMAT_RGBA8)
	image.fill(Color.FOREST_GREEN)
	return image


func _browser(in_game := false) -> SaveBrowser:
	var browser := SaveBrowser.new(in_game)
	add_child_autofree(browser)
	return browser


func test_saves_are_sorted_typed_and_skip_foreign_files() -> void:
	for slot in [1, 0, GameState.PYTHON_AUTOSAVE, GameState.QUICK_SAVE, -2, 12]:
		assert_true(GameState.save_game(slot))
	var age := {1: 500, 0: 100, -1: 400, -5: 200, -2: 300, 12: 600}
	for slot in age:
		_age(slot, age[slot])
	_write(GameState.save_dir() + "slot_7.json.123.456.tmp", "{}")
	_write(GameState.save_dir() + "slot_abc.json", "{}")
	_write(GameState.save_dir() + "slot_07.json", "{}")
	_write(GameState.save_dir() + "poznamky.txt", "x")
	var list := GameState.saves()
	assert_eq(list.map(func(e): return e.slot), [0, -5, -2, -1, 1, 12])
	assert_eq(list.map(func(e): return e.kind), ["auto", "quick", "old", "auto", "manual", "manual"])
	assert_eq(GameState.next_slot(), 13)


func test_any_number_of_manual_saves() -> void:
	for i in 6:
		assert_true(GameState.save_game(GameState.next_slot(), "č. %d" % i))
	assert_eq(GameState.saves().size(), 6)
	assert_eq(GameState.next_slot(), 7)
	assert_true(GameState.delete_save(3))
	assert_eq(GameState.next_slot(), 7, "číslo se neodvíjí od počtu")


func test_old_save_without_new_keys_loads() -> void:
	GameState.gold = 77
	assert_true(GameState.save_game(1, "Stará"))
	var data := _data(1)
	data.erase("game_id")
	data.erase("play_time")
	data["neznamy_klic"] = 5
	_write(GameState.save_path(1), JSON.stringify(data))
	GameState.gold = 0
	var info := GameState.save_slot_info(1)
	assert_false(info.damaged)
	assert_eq(info.play_time, 0)
	assert_eq(SaveBrowser.format_played(info.play_time), "")
	assert_true(GameState.load_data(1))
	assert_eq(GameState.gold, 77)
	assert_ne(GameState.game_id, "")


func test_new_game_keeps_previous_autosave_aside() -> void:
	GameState.gold = 500
	GameState.autosave()   # bez hráče ve scéně nic neukládá
	assert_false(GameState.has_save(0))
	assert_true(GameState.save_game(0))
	assert_true(GameState.save_game(0))
	assert_false(GameState.has_save(-2), "stejná čerstvá hra se jen přepíše")
	var first_id := GameState.game_id
	GameState._store_thumbnail(0, _image())
	GameState.new_game()
	assert_ne(GameState.game_id, first_id)
	assert_true(GameState.save_game(0))
	assert_eq(_data(-2).gold, 500.0)
	assert_eq(_data(-2).game_id, first_id)
	assert_true(FileAccess.file_exists(GameState.thumbnail_path(-2)), "náhled se přesunul s uložením")
	assert_false(FileAccess.file_exists(GameState.thumbnail_path(0)))


func test_autosave_older_than_ten_minutes_is_kept_at_most_three_times() -> void:
	for gold in [1, 2, 3, 4, 5]:
		GameState.gold = gold
		assert_true(GameState.save_game(0))
		_age(0, GameState.AUTOSAVE_KEEP_SECONDS + 60)
	assert_eq([_data(-2).gold, _data(-3).gold, _data(-4).gold], [4.0, 3.0, 2.0])
	assert_eq(GameState.saves().size(), 4)
	# smazané starší uložení se jen zaplní, nic dalšího nezmizí
	assert_true(GameState.delete_save(-2))
	GameState.gold = 6
	assert_true(GameState.save_game(0))
	assert_eq([_data(-2).gold, _data(-3).gold, _data(-4).gold], [5.0, 3.0, 2.0])


## Tři hry po sobě: místo uvolní hra, která má záloh víc, ne jediná záloha té nejstarší.
func test_only_copy_of_another_game_survives() -> void:
	for gold in [1000, 1, 2, 51, 52]:
		if gold in [1000, 1, 51]:
			GameState.new_game()
		GameState.gold = gold
		assert_true(GameState.save_game(0))
		_age(0, GameState.AUTOSAVE_KEEP_SECONDS + 60)
	var kept := GameState.saves().map(func(entry): return int(_data(entry.slot).gold))
	assert_has(kept, 1000, "první hra má pořád svou zálohu")
	assert_has(kept, 2, "druhá hra má pořád nejnovější zálohu")
	assert_has(kept, 52)


## Soubor zálohy drží jiný program: pozice jiné hry se nesmí přepsat, vlastní hra se uloží dál.
func test_autosave_of_another_game_is_not_overwritten_when_it_cannot_be_moved() -> void:
	GameState.gold = 200
	assert_true(GameState.save_game(0))
	var blocked := GameState.save_path(GameState.OLD_AUTOSAVES[0])
	DirAccess.make_dir_recursive_absolute(blocked + "/x")      # složka téhož jména přejmenování zablokuje
	GameState.new_game()
	GameState.gold = 300
	assert_false(GameState.save_game(0))
	assert_push_warning("nepodařilo odložit")
	assert_eq(_data(0).gold, 200.0, "cizí hra zůstala na místě")
	DirAccess.remove_absolute(blocked + "/x")
	DirAccess.remove_absolute(blocked)
	assert_true(GameState.save_game(0))
	assert_eq(_data(-2).gold, 200.0)
	assert_eq(_data(0).gold, 300.0)


## Pozice z verzí bez čísla hry patří různým hrám, i když mají číslo prázdné.
func test_saves_without_a_game_id_are_different_games() -> void:
	for language in ["cpp", "python"]:
		GameState.new_game(language)
		GameState.gold = 100 if language == "cpp" else 200
		assert_true(GameState.save_game(GameState.current_autosave_slot()))
		var data := _data(GameState.current_autosave_slot())
		data.erase("game_id")
		_write(GameState.save_path(GameState.current_autosave_slot()), JSON.stringify(data))
	GameState.new_game()
	for gold in [1, 2, 3]:
		GameState.gold = gold
		assert_true(GameState.save_game(0))
		_age(0, GameState.AUTOSAVE_KEEP_SECONDS + 60)
	GameState.new_game("python")
	assert_true(GameState.save_game(GameState.current_autosave_slot()))
	var kept := GameState.saves().map(func(entry): return int(_data(entry.slot).gold))
	assert_has(kept, 100, "stará hra v C++ má pořád svou jedinou zálohu")
	assert_has(kept, 200, "stará hra v Pythonu také")
	GameState.new_game()


func test_saves_within_one_second_keep_their_order() -> void:
	assert_true(GameState.save_game(4))
	assert_true(GameState.save_game(GameState.QUICK_SAVE))
	assert_eq(GameState.latest_save_slot(), GameState.QUICK_SAVE)
	assert_true(GameState.rename_save(4, "Přejmenovaná"))
	assert_eq(GameState.latest_save_slot(), GameState.QUICK_SAVE, "přejmenování pořadí nezmění")
	# starší uložení nemá vlastní čas, přejmenování do něj zapíše čas souboru
	var data := _data(4)
	data.erase("saved_at")
	_write(GameState.save_path(4), JSON.stringify(data))
	var modified := FileAccess.get_modified_time(GameState.save_path(4))
	assert_true(GameState.rename_save(4, "Znovu"))
	assert_eq(int(_data(4).original_modified), modified)


func test_autosave_keeps_its_name_after_ten_minutes() -> void:
	assert_true(GameState.save_game(0))
	assert_true(GameState.rename_save(0, "Priorita"))
	_age(0, GameState.AUTOSAVE_KEEP_SECONDS + 60)
	assert_true(GameState.save_game(0))
	assert_eq(GameState.save_slot_info(0).save_name, "Priorita")
	assert_eq(GameState.save_slot_info(-2).save_name, "Priorita")


func test_overwritten_picture_is_not_shown_from_memory() -> void:
	assert_true(GameState.save_game(1))
	var path := GameState.thumbnail_path(1)
	var colors := []
	for color in [Color.RED, Color.BLUE]:
		var image := Image.create(32, 18, false, Image.FORMAT_RGB8)
		image.fill(color)
		image.save_jpg(path)
		colors.append(SaveBrowser._load_picture(path).get_image().get_pixel(5, 5).b > 0.5)
	assert_eq(colors, [false, true])


## Každý klíč uložení zkusíme odebrat a poškodit. Pozice se buď načte celá, nebo se rozehraná hra nezmění.
func test_damaged_save_never_changes_the_running_game() -> void:
	GameState.new_game("python")
	GameState.gold = 12345
	assert_true(GameState.save_game(1))
	var original := _data(1)
	GameState.new_game()
	var paths: Array = original.keys().map(func(key): return [key])
	for key in original:
		if original[key] is Dictionary:
			paths.append_array(original[key].keys().slice(0, 12).map(func(inner): return [key, inner]))
	for path in paths:
		for damage in ["missing", null, "text", 5.0, [1.0], {"x": 1.0}]:
			var data := original.duplicate(true)
			var place: Dictionary = data if path.size() == 1 else data[path[0]]
			if damage is String and damage == "missing":
				place.erase(path[-1])
			else:
				place[path[-1]] = damage
			_write(GameState.save_path(1), JSON.stringify(data))
			GameState.new_game()
			GameState.gold = 33
			var id := GameState.game_id
			if not GameState.load_data(1):
				assert_eq([GameState.gold, GameState.game_id, GameState.coding_language], [33, id, "cpp"], "%s = %s" % [path, damage])
	GameState.new_game()


func test_python_autosave_shares_the_old_pool() -> void:
	GameState.new_game("python")
	assert_true(GameState.save_game(GameState.current_autosave_slot()))
	GameState.new_game("python")
	assert_true(GameState.save_game(GameState.current_autosave_slot()))
	assert_eq(_data(-2).coding_language, "python")
	GameState.new_game()


func test_continue_takes_newest_valid_save_of_any_kind() -> void:
	assert_eq(GameState.latest_save_slot(), GameState.NO_SAVE)
	var menu := preload("res://scenes/main/main_menu.tscn").instantiate()
	add_child_autofree(menu)
	assert_true(menu._continue_button.disabled)
	assert_true(GameState.save_game(0))
	_age(0, 300)
	assert_true(GameState.save_game(4))
	_age(4, 100)
	_write(GameState.save_path(9), "{rozbité")
	assert_eq(GameState.latest_save_slot(), 4)
	menu._refresh_continue()
	assert_false(menu._continue_button.disabled)


func test_thumbnail_is_scaled_and_deleted_with_the_save() -> void:
	assert_true(GameState.save_game(2))
	assert_eq(GameState.saves()[0].thumbnail, "", "headless nefotí")
	GameState._store_thumbnail(2, _image())
	var entry: Dictionary = GameState.saves()[0]
	assert_eq(entry.thumbnail, GameState.thumbnail_path(2))
	var image := Image.new()
	assert_eq(image.load_jpg_from_buffer(FileAccess.get_file_as_bytes(entry.thumbnail)), OK)
	assert_eq(image.get_size(), GameState.THUMBNAIL_SIZE)
	assert_true(GameState.delete_save(2))
	assert_false(FileAccess.file_exists(entry.thumbnail))
	assert_false(GameState.delete_save(-99))


func test_browser_empty_state() -> void:
	var browser := _browser()
	assert_true(browser._empty.visible)
	assert_false(browser._scroll.visible)
	assert_false(browser._detail.visible)
	assert_false(browser._head.visible)
	assert_null(browser.find_child("NewSave", true, false), "v hlavním menu se jen načítá")


func test_browser_creates_overwrites_renames_and_deletes() -> void:
	GameState.gold = 10
	var browser := _browser(true)
	browser.open_new_save()
	assert_eq(browser._name_field.text, LearningProgress.region_name(GameState.region))
	browser._name_field.text = "  Před bojem  "
	browser._name_field.text_submitted.emit(browser._name_field.text)
	assert_eq(browser.selected_slot, 1)
	assert_eq(GameState.save_slot_info(1).save_name, "Před bojem")
	GameState.gold = 20
	browser.request_overwrite()
	var dialog: ConfirmationDialog = browser.get_node("OverwriteSaveDialog")
	dialog.get_cancel_button().pressed.emit()
	assert_eq(_data(1).gold, 10.0)
	browser.request_overwrite()
	browser.get_node("OverwriteSaveDialog").get_ok_button().pressed.emit()
	assert_eq(_data(1).gold, 20.0)
	assert_eq(_data(1).save_name, "Před bojem")
	browser.request_rename()
	dialog = browser.get_node("RenameSaveDialog")
	var field: LineEdit = dialog.get_node("SaveName")
	assert_eq(field.text, "Před bojem")
	field.text = "Po boji"
	field.text_submitted.emit(field.text)
	assert_eq(GameState.save_slot_info(1).save_name, "Po boji")
	browser.request_load()
	assert_not_null(browser.get_node_or_null("LoadSaveDialog"), "z rozehrané hry se načtení potvrzuje")
	assert_true(browser.handle_escape())
	assert_null(browser.get_node_or_null("LoadSaveDialog"))
	var erase := InputEventKey.new()
	erase.keycode = KEY_DELETE
	erase.pressed = true
	browser.find_child("Save1", true, false).gui_input.emit(erase)
	browser.get_node("DeleteSaveDialog").get_ok_button().pressed.emit()
	assert_false(GameState.has_save(1))
	assert_true(browser._empty.visible)


func test_browser_damaged_save_can_only_be_deleted() -> void:
	_write(GameState.save_path(3), "{rozbité")
	var browser := _browser(true)
	assert_eq(browser.selected_slot, 3)
	assert_true((browser.find_child("Load", true, false) as Button).disabled)
	assert_true((browser.find_child("Rename", true, false) as Button).disabled)
	browser.request_load()
	assert_null(browser.get_node_or_null("LoadSaveDialog"))
	browser.request_delete()
	browser.get_node("DeleteSaveDialog").get_ok_button().pressed.emit()
	assert_false(GameState.has_save(3))


func test_browser_filters_long_lists() -> void:
	for slot in [1, 2, 3, 4, 5]:
		GameState.save_game(slot)
	GameState.save_game(0)
	var browser := _browser()
	assert_true(browser._filters.visible)
	browser.find_child("Filter_auto", true, false).pressed.emit()
	assert_eq(browser._list.get_child_count(), 1)
	assert_eq(browser.selected_slot, 0)
	browser.find_child("Filter_manual", true, false).pressed.emit()
	assert_eq(browser._list.get_child_count(), 5)
	assert_null(browser.find_child("Overwrite", true, false))


func test_time_is_written_for_humans() -> void:
	assert_true(GameState.save_game(1))
	var entry := GameState.save_slot_info(1)
	assert_string_starts_with(SaveBrowser.format_when(entry), "dnes " if Loc.language == "cs" else "today ")
	entry.day = "2020-01-05"
	entry.date = "5. 1. 2020"
	entry.time = "09:05"
	assert_eq(SaveBrowser.format_when(entry), "5. 1. 2020 9:05")
	assert_eq(SaveBrowser.format_played(8100), "2 h 15 min")
	assert_eq(SaveBrowser.format_played(900), "15 min")


func test_quick_keys_and_play_time_in_game() -> void:
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	await wait_process_frames(3)
	var before := GameState.play_time
	await wait_process_frames(5)
	assert_gt(GameState.play_time, before)
	game.pause_menu.open()
	before = GameState.play_time
	await wait_process_frames(5)
	assert_eq(GameState.play_time, before, "v pauze čas stojí")
	game.pause_menu.close()

	GameState.delete_save(GameState.QUICK_SAVE)
	game._unhandled_input(_key(KEY_F9))
	assert_string_contains(game.hud.banner_text(), "Žádné" if Loc.language == "cs" else "No quick")
	game.journal.open()
	game._unhandled_input(_key(KEY_F5))
	assert_false(GameState.has_save(GameState.QUICK_SAVE), "s otevřeným oknem se neukládá")
	game.journal.close()
	GameState.gold = 41
	game._unhandled_input(_key(KEY_F5))
	assert_eq(_data(GameState.QUICK_SAVE).gold, 41.0)
	assert_eq(GameState.saves().filter(func(e): return e.kind == "quick").size(), 1)
	assert_gt(int(_data(GameState.QUICK_SAVE).play_time), -1)
	GameState.gold = 0
	game._unhandled_input(_key(KEY_F9))
	assert_eq(GameState.gold, 41)
	await get_tree().scene_changed
	await wait_process_frames(2)
	get_tree().current_scene.queue_free()
	await wait_process_frames(2)


func _key(code: int) -> InputEventKey:
	var event := InputEventKey.new()
	event.keycode = code
	event.physical_keycode = code
	event.pressed = true
	return event

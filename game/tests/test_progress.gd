extends GutTest
## D-168: Postup – co smí hráč v kódu používat, co je zamčené a kde se to naučí; přehled regionů.


func before_each() -> void:
	GameState.reset()
	GameState.set_phase(1)
	Quests.reset()
	Knowledge.reset()


func after_all() -> void:
	GameState.reset()
	Quests.reset()
	Knowledge.reset()


func test_new_game_can_use_variables_but_conditions_are_locked_in_forest() -> void:
	var rows := LearningProgress.language_rows()
	assert_eq(rows.size(), 8)
	assert_true(rows[0].unlocked)
	assert_false(rows[1].unlocked)
	assert_string_contains(rows[1].what, "if")
	assert_eq(rows[1].region, 2)
	assert_string_contains(rows[1].where, "Les Podmínek")
	assert_string_contains(rows[1].where, "ještě jsi tam nebyl")


func test_phase_unlock_follows_game_state() -> void:
	GameState.set_phase(3)
	var rows := LearningProgress.language_rows()
	assert_true(rows[1].unlocked)
	assert_true(rows[2].unlocked)
	assert_false(rows[3].unlocked)


func test_region_rows_cover_all_regions_and_mark_where_player_is() -> void:
	var rows := LearningProgress.region_rows()
	assert_eq(rows.size(), 17)
	assert_eq(rows[0].status, "here")
	assert_eq(rows[1].status, "unvisited")
	assert_eq(rows[0].name, "Vesnice Proměnných")
	assert_gt(rows[0].quests_total, 10)
	assert_eq(rows[0].quests_done, 0)
	assert_gt(rows[0].concepts_total, 0)


func test_finished_quests_and_visits_are_counted() -> void:
	Quests.start("r1_q01")
	Quests.complete("r1_q01")
	Quests.states["r2_main"] = "active"
	var rows := LearningProgress.region_rows()
	assert_eq(rows[0].quests_done, 1)
	assert_eq(rows[1].status, "visited")
	assert_false(rows[0].boss_done)
	Quests.states["r1_boss"] = "done"
	assert_true(LearningProgress.region_rows()[0].boss_done)


func test_progress_text_lists_locked_and_unlocked_and_regions() -> void:
	var text := LearningProgress.bbcode()
	assert_string_contains(text, "Odemčeno")
	assert_string_contains(text, "Zamčeno")
	assert_string_contains(text, "Smyčkové hory")
	assert_string_contains(text, "Akademie Moderního C++")


func test_knowledge_window_has_progress_tab() -> void:
	var tree := KnowledgeTree.new()
	add_child_autofree(tree)
	tree.open()
	tree.show_progress(true)
	assert_true(tree.progress_view.visible)
	assert_false(tree._scroll.visible)
	assert_eq(tree._progress_graph.buttons.size(), LearningProgress.REGION_COUNT)
	tree._progress_graph.buttons["3"].pressed.emit()
	assert_eq(tree._selected_region, 3)
	assert_string_contains(tree.progress_view.text, "Smyčkové hory")
	assert_string_contains(tree.progress_view.text, "Zamčeno")
	assert_false(tree.progress_view.text.contains("Akademie Moderního C++"))
	tree._zoom_progress("+")
	assert_gt(tree._progress_graph._zoom, 1.0)
	tree._zoom_progress("1×")
	assert_eq(tree._progress_graph._zoom, 1.0)
	tree.show_progress(false)
	assert_false(tree.progress_view.visible)
	assert_true(tree._scroll.visible)
	tree.close()


func test_settings_offer_difficulty() -> void:
	var before := Settings.difficulty
	var panel := SettingsPanel.new()
	add_child_autofree(panel)
	var pick := panel.find_child("difficulty", true, false) as OptionButton
	assert_not_null(pick)
	assert_eq(pick.item_count, Balance.difficulty.order.size())
	var index: int = Balance.difficulty.order.find("arcimag")
	pick.select(index)
	pick.item_selected.emit(index)
	assert_eq(Settings.difficulty, "arcimag")
	assert_eq(int(Settings.mode().max_hint_level), 1)
	Settings.difficulty = before
	Settings.save_settings()

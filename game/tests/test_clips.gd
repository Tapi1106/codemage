extends GutTest
## Ukázky v kartách dovedností a v kapitole Míchání kouzel (D-282).


func test_every_skill_reaction_and_element_has_a_clip() -> void:
	for node: Dictionary in Skills.data.nodes:
		assert_true(ResourceLoader.exists(ClipPlayer.path_of("skills", node.id)), node.id)
	for reaction: Dictionary in Skills.reaction_list():
		assert_true(ResourceLoader.exists(ClipPlayer.path_of("reactions", reaction.id)), reaction.id)
	for id: String in Skills.element_ids:
		assert_true(ResourceLoader.exists(ClipPlayer.path_of("elements", id)), id)


func test_guide_teaches_every_mix_in_every_language() -> void:
	var original: String = GameState.coding_language
	for language: String in CodeLanguage.IDS:
		GameState.coding_language = language
		var book := GuideBook.new()
		add_child(book)
		book.open_at("Mixing spells")
		var chapter: Dictionary = book._chapters[book._selected]
		assert_eq(chapter.title_en, "Mixing spells", language)
		assert_eq(chapter.sections.size(), Skills.reaction_list().size() + 2, language)
		assert_eq(book._page.find_children("Clip", "ClipPlayer", true, false).size() + book._page.find_children("*Clip*", "VideoStreamPlayer", true, false).size() > 0, true)
		for i in Skills.reaction_list().size():
			var section: Dictionary = chapter.sections[i + 1]
			for element: String in section.pair:
				assert_string_contains(section.code.to_lower(), element)
			assert_false(section.code.contains("<"), section.code)
			assert_ne(str(section.text_en), "")
		book.close()
		book.free()
	GameState.coding_language = original
	get_tree().paused = false


func test_burning_frozen_and_stunned_monsters_show_it() -> void:
	var enemy := Enemy.new()
	enemy.kind = "slime"
	add_child_autofree(enemy)
	enemy.burn_time = 1.0
	enemy._tick_elements(0.01)
	assert_eq(enemy._status, "burn")
	assert_eq(enemy._status_look.get_child_count(), 5)
	enemy.stun(1.0)
	enemy._tick_elements(0.01)
	assert_eq(enemy._status, "stun")
	enemy.freeze(1.0)
	enemy._tick_elements(0.01)
	assert_eq(enemy._status, "frozen")
	enemy.stun_time = 0.0
	enemy.burn_time = 0.0
	enemy._tick_elements(0.01)
	assert_null(enemy._status_look)

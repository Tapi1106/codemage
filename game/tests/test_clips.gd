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


func test_skill_examples_compile_in_every_language() -> void:
	for language: String in CodeLanguage.IDS:
		if language == "cpp":
			continue
		var lang := CodeLanguage.of(language)
		for node: Dictionary in Skills.data.nodes:
			var code := str(node.codes.get(language, ""))
			assert_eq(code.is_empty(), str(node.code).is_empty(), node.id)
			if code.is_empty():
				continue
			assert_false(code.contains("::"), code)
			var program := code if language == "sql" else ("def cast(me, world):\n%s\n" if language == "python" else "%s {\n%s\n}\n" % [
				{"javascript": "function cast(me, world)", "java": "void cast(Mage me, World world)", "csharp": "void Cast(Mage me, World world)",
				"c": "void cast(Mage *me, World *world)"}.get(language, ""), "%s"]) % code.indent("    ")
			var result: Dictionary = lang.runtime().compile(program)
			assert_true(result.ok, "%s %s\n%s\n%s" % [language, node.id, program, result.diagnostics])


func test_card_speaks_the_chosen_language() -> void:
	var original: String = GameState.coding_language
	GameState.coding_language = "python"
	var card: SkillCard = autofree(SkillCard.new())
	card.show_skill("unlock_lightning")
	var text := card._text.get_parsed_text()
	assert_string_contains(text, "Element.LIGHTNING")
	assert_false(text.contains("::"), text)
	GameState.coding_language = original

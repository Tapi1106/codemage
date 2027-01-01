extends GutTest


func test_guide_opens_from_game_and_illustrates_every_equipment_slot() -> void:
	var game := preload("res://scenes/main/village.tscn").instantiate()
	add_child_autofree(game)
	var key := InputEventAction.new()
	key.action = "guide_book"
	key.pressed = true
	game._unhandled_input(key)
	var guide: GuideBook = game.guide_book
	assert_true(guide.visible)
	assert_true(get_tree().paused)
	assert_true(guide._chapters.any(func(chapter): return chapter.get("title_cs", "") == "Bestiář"))
	var gear := guide._chapters.find_custom(func(chapter): return chapter.get("title_cs", "") == "Výbava")
	guide._buttons[gear].pressed.emit()
	var pictures := guide._page.find_children("*", "TextureRect", true, false)
	assert_eq(pictures.size(), ItemData.SLOTS.size())
	for picture: TextureRect in pictures:
		assert_not_null(picture.texture)
		if picture.texture:
			assert_gt(picture.texture.get_width(), 0)
	guide._input(key)
	assert_false(guide.visible)
	assert_false(get_tree().paused)


func test_guide_preserves_older_save_binding_for_b() -> void:
	Controls.apply_keyboard_overrides({"cast_1": KEY_B})
	assert_eq(Controls.keyboard_keys("cast_1"), [KEY_B, KEY_7])
	assert_eq(Controls.keyboard_keys("guide_book"), [KEY_F1])
	Settings.apply()


## D-168: příručka popisuje všechny herní systémy – kontrola úplnosti podle dat hry.
func _all_text(lang := "cs") -> String:
	var chapters: Array = JSON.parse_string(FileAccess.get_file_as_string(GuideBook.CONTENT))
	var parts: Array = []
	for c in chapters:
		parts.append(c["title_" + lang])
		for s in c.sections:
			parts.append(s["heading_" + lang])
			parts.append(s["text_" + lang])
			parts.append(s.get("code", ""))
	return "\n".join(parts)


func test_guide_has_chapters_for_every_system() -> void:
	var chapters: Array = JSON.parse_string(FileAccess.get_file_as_string(GuideBook.CONTENT))
	var titles: Array = chapters.map(func(c): return c.title_cs)
	for t in ["Postup", "Ovládání", "Úkoly a učení", "Svět a průzkum", "Výbava", "Bestiář", "Kouzlení",
			"Elementy", "Strom dovedností", "Statistiky", "Pokročilé a 2. dějství", "Programování výbavy"]:
		assert_has(titles, t)
	for c in chapters:
		for s in c.sections:
			assert_ne(str(s.text_en), "", "%s: anglický text" % s.heading_cs)


func test_guide_mentions_all_game_data() -> void:
	var cs := _all_text()
	for region in range(1, 18):
		assert_string_contains(cs, LearningProgress.region_name(region))
	for event in ["LowHp", "EnemyKilled", "ManaEmpty", "Hit", "Cast", "Dash", "LevelUp", "ShieldBlock", "PreciseHit"]:
		assert_string_contains(cs, event)
	for tier in ["Běžná", "Neobvyklá", "Vzácná", "Epická", "Legendární", "Mýtická"]:
		assert_string_contains(cs, tier)
	for mode in Balance.difficulty.order:
		assert_string_contains(cs, Tutorial.txt(Balance.difficulty.modes[mode].name))
	for type in Balance.spells.type_rank:
		assert_string_contains(cs.to_lower(), str(Balance.spells.types[type].name_cs).to_lower())
	for entry in ["onHit", "onSpellIncoming", "onCast", "onDash", "onTick", "onEvent"]:
		assert_string_contains(cs, entry)
	for phase in Balance.scrolls.by_phase:
		for scroll in Balance.scrolls.by_phase[phase]:
			var name := str(scroll).get_slice(".", 1) if "." in str(scroll) else str(scroll)
			assert_string_contains(cs, name, "svitek %s" % scroll)


func test_every_key_action_is_in_the_guide() -> void:
	var cs := _all_text()
	Controls.apply_keyboard_overrides({})   # výchozí klávesy, ne hráčovo nastavení
	for action in KeyboardSettings.LABELS:
		var caption := Controls.key_caption(action)
		if action.begins_with("camera"):
			continue
		assert_string_contains(cs, caption, action)
	Settings.apply()


func test_guide_code_examples_compile() -> void:
	GameState.set_phase(8)
	var chapters: Array = JSON.parse_string(FileAccess.get_file_as_string(GuideBook.CONTENT))
	for c in chapters:
		for s in c.sections:
			var code := str(s.get("code", ""))
			if code == "":
				continue
			var body := code if code.contains("Mage& me") or code.contains("Spell tlak") else "void cast(Mage& me, World& world) {\n%s\n}\n" % code
			var rt := CppLiteRuntime.new()
			var flags := GameState.feature_flags()
			flags.api = flags.api.duplicate()
			flags.api.append("Mage.recoverMana")   # prsten
			flags.api.append("Target.isBoss")      # kouzlo bosse: hackování svitky nevyžaduje
			var r: Dictionary = rt.compile(body, flags, "cs")
			assert_true(bool(r.ok), "%s: %s" % [s.heading_cs, str(r.diagnostics)])
	GameState.set_phase(1)

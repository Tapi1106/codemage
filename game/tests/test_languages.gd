extends GutTest
## Obsah jazyků z game/data/languages: každé vzorové řešení projde, šablona ne, a hra nabídne všechno, co jazyk potřebuje.
## Totéž proti skutečným překladačům dělá tools/data/languages/verify.py.


func after_each() -> void:
	GameState.new_game()


func _languages() -> Array:
	return CodeLanguage.playable().filter(func(id): return id not in ["cpp", "python"])


func _why(result: Dictionary) -> String:
	var errors: Array = result.compile_errors.map(func(d): return "%d:%d %s" % [d.line, d.col, d.message])
	var failed: Array = result.results.filter(func(r): return not r.passed).map(
		func(r): return "%s → %s, čekáno %s" % [r.args if not r.has("tables") else r.tables, r.actual, r.expect])
	return ", ".join(errors + result.violations + failed)


func _exercise(language: String, entry: String, tests: Array) -> Dictionary:
	return {"type": "write_function", "code_language": language, "entry": entry, "tests": tests}


func test_every_quest_solution_passes_and_template_fails() -> void:
	for language in _languages():
		GameState.new_game(language)
		for id in Quests.defs:
			if not Quests.is_code_quest(id):
				continue
			var quest: Dictionary = Quests.defs[id]
			assert_eq(str(quest.get("code_language", "")), language, id)
			var solved := Quests.evaluate_def(quest, quest.solution)
			assert_true(solved.passed, "%s %s: %s" % [language, id, _why(solved)])
			if quest.type not in ["demo", "predict_output", "parsons"]:
				assert_false(Quests.evaluate_def(quest, quest.starter_code).passed, "%s %s: šablona projde" % [language, id])


func test_field_lessons_and_repairs() -> void:
	for language in _languages():
		GameState.new_game(language)
		for quest in Quests.defs.values():
			var lesson: Dictionary = quest.get("lesson", {})
			if lesson.is_empty():
				continue
			assert_eq(str(lesson.get("code_language", "")), language, quest.id)
			var exercise := _exercise(language, lesson.entry, lesson.tests)
			var solved := Quests.evaluate_def(exercise, lesson.solution)
			assert_true(solved.passed, "%s %s: %s" % [language, quest.id, _why(solved)])
			assert_false(Quests.evaluate_def(exercise, lesson.template).passed, "%s %s: šablona projde" % [language, quest.id])
		var things: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/tutorial/broken_things.json"))
		var workshop: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/tutorial/forest_golem.json"))
		for original in things.values() + workshop:
			var repair := Tutorial.repair_lesson(original)
			assert_eq(str(repair.get("code_language", "")), language, repair.entry)
			var exercise := _exercise(language, repair.entry, repair.tests)
			var solved := Quests.evaluate_def(exercise, repair.solution)
			assert_true(solved.passed, "%s %s: %s" % [language, repair.entry, _why(solved)])
			assert_false(Quests.evaluate_def(exercise, repair.template).passed, "%s %s: šablona projde" % [language, repair.entry])


func test_field_quests_wait_at_other_places() -> void:
	var field: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/field_quests.json"))
	for language in _languages():
		GameState.new_game(language)
		for on in [false, true]:
			Quests.use_world_sites(on)
			var moved := 0
			var places := {}
			for original in field:
				var quest: Dictionary = Quests.defs[original.id]
				places[[quest.map, quest.site]] = true
				if quest.site != original.site or quest.contact != original.contact:
					moved += 1
			assert_gt(moved, field.size() * 0.5, language)
			assert_eq(places.size(), _site_count(field, on), "%s: dva úkoly na jednom místě" % language)
	Quests.use_world_sites(false)


func _site_count(field: Array, world: bool) -> int:
	var sites: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/maps/world_field_sites.json")) if world else {}
	var places := {}
	for quest in field:
		places[[quest.map, sites.get(quest.id, quest.site)]] = true
	return places.size()


func test_boss_spells_keep_the_original_fight() -> void:
	var names: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/boss_spells/python.json"))
	var host := func(_name, _args): return null
	var cpp := {}
	for id in names:
		var definition := BossSpellDef.load_def(id)
		cpp[id] = definition.evaluate(definition.source, 80, host, 81)
	for language in _languages():
		GameState.new_game(language)
		for id in names:
			var definition := BossSpellDef.load_def(id)
			assert_eq(definition.language.id, language, id)
			var result := definition.evaluate(definition.source, 80, host, 81)
			assert_true(result.ok, "%s %s: %s" % [language, id, result])
			if result.ok and cpp[id].ok:
				for key in ["hit", "damage", "element", "target"]:
					assert_eq(result.spell[key], cpp[id].spell[key], "%s %s %s" % [language, id, key])
			assert_true(definition.source.contains("[EDIT]"), id)


func test_lessons_board_and_codex() -> void:
	for language in _languages():
		GameState.new_game(language)
		assert_eq(LearningProgress.region_rows().size(), 17)
		assert_false(LearningProgress.bbcode().contains("C++"), language)
		var rng := RandomNumberGenerator.new()
		rng.seed = 312
		for template in Knowledge.templates:
			var topic: String = template.concepts[0]
			var lesson := Lessons.lesson(topic)
			var output := Lessons.run_example(topic, lesson.example.start)
			assert_true(output.ok, "%s %s: %s" % [language, topic, output.text])
			assert_eq(output.text, str(lesson.question.options[lesson.question.correct]), "%s %s" % [language, topic])
			assert_true(Codex.has_entry(topic), topic)
			for attempt in 3:
				var challenge := Knowledge.instantiate(template, rng)
				var solved := Quests.evaluate_def(challenge, challenge.solution)
				assert_true(solved.passed, "%s %s: %s" % [language, topic, _why(solved)])
				assert_false(Quests.evaluate_def(challenge, challenge.starter_code).passed, "%s %s: šablona projde" % [language, topic])
			Lessons.mark_seen(topic)
		assert_eq(Knowledge.refresh_board(3).size(), 3)
		assert_eq(str(Knowledge.make_duel(4).code_language), language)


func test_master_rounds() -> void:
	for language in _languages():
		GameState.new_game(language)
		assert_eq(MasterMode.challenges().size(), 8, language)
		for challenge in MasterMode.challenges():
			for seed_value in [3, 184, 991]:
				var play := MasterMode.make_round(challenge.id, seed_value)
				assert_false(play.has("error"), "%s %s: %s" % [language, challenge.id, play.get("error", "")])
				if play.has("error"):
					continue
				assert_eq(play.code_language, language)
				var solved := Quests.evaluate_def(play, play.solution)
				assert_true(solved.passed, "%s %s: %s" % [language, challenge.id, _why(solved)])
				assert_false(Quests.evaluate_def(play, play.starter_code).passed, "%s %s: šablona projde" % [language, challenge.id])


func test_master_expects_the_same_answers_in_every_language() -> void:
	GameState.new_game("python")
	var expected := {}
	for challenge in MasterMode.challenges():
		expected[challenge.id] = MasterMode.make_round(challenge.id, 184).tests.map(func(t): return t.expect)
	for language in _languages():
		if language == "sql":
			continue   # SQL vrací řádky, hodnotu kontroluje předchozí test
		GameState.new_game(language)
		for challenge in MasterMode.challenges():
			var answers: Array = MasterMode.make_round(challenge.id, 184).tests.map(func(t): return t.expect)
			assert_true(Quests.same_value(expected[challenge.id], answers), "%s %s: %s" % [language, challenge.id, answers])


## Řetězec úkolů jde projít celý: podmínky se dají splnit a zadavatel je v oblasti.
func test_campaign_can_be_finished() -> void:
	for language in _languages():
		GameState.new_game(language)
		for region in range(1, 18):
			var main: Dictionary = Quests.defs["r%d_main" % region]
			assert_false(main.requires.is_empty(), "%s %s" % [language, main.id])
			var done := {}
			var pending: Array = Quests.defs.values().filter(func(q): return int(q.region) == region and q.has("code_language"))
			while not pending.is_empty():
				var open := pending.filter(func(q): return q.get("prerequisites", []).all(
					func(id): return done.has(id) or not Quests.defs[id].has("code_language") or int(Quests.defs[id].region) != region))
				assert_false(open.is_empty(), "%s: %s na sebe čekají" % [language, pending.map(func(q): return q.id)])
				if open.is_empty():
					break
				for quest in open:
					done[quest.id] = true
					pending.erase(quest)
			for id in main.requires:
				assert_true(done.has(id) or Quests.defs[id].type in ["talk", "combat", "boss"], "%s %s" % [language, id])


func test_prologue_and_starting_equipment_compile() -> void:
	for language in _languages():
		GameState.new_game(language)
		assert_true(GameState.grimoire[0].ok, "%s: %s" % [language, GameState.grimoire[0].diagnostics])
		var prologue: Dictionary = CodeLanguage.of(language).data("prologue")
		var sources: Array = [prologue.final_spell.code]
		for step in prologue.steps:
			if step.has("spell"):
				sources.append(step.spell.code)
			if step.has("predict"):
				sources.append_array(step.predict.options.map(func(option): return option.code))
		for source in sources:
			var runtime := CodeLanguage.of(language).runtime()
			var compiled: Dictionary = runtime.compile(source, {}, "cs")
			assert_true(compiled.ok, "%s: %s\n%s" % [language, compiled.diagnostics, source])
		assert_eq(prologue.skip_test.size(), 3, language)

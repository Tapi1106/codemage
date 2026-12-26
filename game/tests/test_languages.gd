extends GutTest
## Obsah jazyků z game/data/languages: každé vzorové řešení projde, šablona ne, a hra nabídne všechno, co jazyk potřebuje.
## Totéž proti skutečným překladačům dělá tools/data/languages/verify.py.


const CheckContent = preload("res://tests/lang/check_content.gd")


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
			if not Quests.is_code_quest(id) or Quests.defs[id].get("project", false):   # Knihu cechu řeší test_project.gd
				continue
			var quest: Dictionary = Quests.defs[id]
			assert_eq(str(quest.get("code_language", "")), language, id)
			var solved := Quests.evaluate_def(quest, quest.solution)
			assert_true(solved.passed, "%s %s: %s" % [language, id, _why(solved)])
			if quest.type not in ["demo", "predict_output", "parsons"]:
				assert_false(Quests.evaluate_def(quest, quest.starter_code).passed, "%s %s: šablona projde" % [language, id])


## Hráč nemusí psát totéž co autor: jiná správná řešení (ověřená skutečným překladačem) musí projít taky.
func test_other_good_solutions_pass_too() -> void:
	for language in _languages():
		GameState.new_game(language)
		var tasks: Dictionary = CodeLanguage.of(language).data("field_quests").tasks
		for pair in CheckContent.alternatives(language):
			var id: String = pair[0]
			var quest: Dictionary = Quests.defs.get(id, {})
			if quest.is_empty():
				var place := id.split("_")
				var task: Dictionary = tasks[str(int(place[1]))][int(place[2]) - 1]
				quest = _exercise(language, task.entry, task.tests)
			var solved := Quests.evaluate_def(quest, pair[1])
			assert_true(solved.passed, "%s %s: %s" % [language, id, _why(solved)])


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


## D-269: druhá hra v jiném jazyce má jiné zadavatele, příběhy i místa.
func test_every_language_has_its_own_field_story() -> void:
	var shared: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/field_quests.json"))
	var places := {}
	var told := {}   # název nebo příběh → kdo ho vypráví
	for original in shared:
		places[original.id] = original
		for key in ["title_cs", "story_cs", "title_en", "story_en"]:
			told[original[key]] = "C++"
	for language in _languages():
		GameState.new_game(language)
		var field: Array = Quests.defs.values().filter(func(q): return q.type == "field" and not q.get("town", false))   # úkoly měst jsou společné
		assert_gt(field.size(), 17 * 12 - 1, language)
		var sites := {}
		var contacts := {}
		for quest in field:
			assert_true(quest.id.begins_with(language), quest.id)
			for key in ["title_cs", "story_cs", "title_en", "story_en"]:
				assert_false(told.has(quest[key]), "%s: stejný text má %s" % [quest.id, told.get(quest[key], "")])
				told[quest[key]] = quest.id
			var place: Dictionary = places[quest.place]
			assert_eq(quest.map, place.map, quest.id)
			assert_eq(quest.site, place.site, quest.id)
			assert_eq(quest.action == "repair", place.action == "repair", quest.id + ": překážka jen tam, kde nezavře cestu")
			assert_false(sites.has([quest.map, quest.site]), quest.id + ": místo už má jiný úkol")
			sites[[quest.map, quest.site]] = true
			assert_eq(contacts.get_or_add([quest.map, quest.contact], quest.giver), quest.giver, quest.id + ": dva zadavatelé na jednom místě")
			for before in quest.prerequisites:
				assert_true(Quests.defs.has(before), "%s: %s" % [quest.id, before])
		var relics := field.filter(func(q): return q.rewards.has("relic"))
		assert_eq(relics.size(), 1, language + ": jeden závěr příběhu")
		Quests.use_world_sites(true)
		var wild := field.filter(func(q): return q.site != q.get("region_site", q.site))
		assert_gt(wild.size(), 17, language + ": část úkolů je v přírodě")
		Quests.use_world_sites(false)


func test_guild_chapters_follow_each_other() -> void:
	for language in _languages():
		GameState.new_game(language)
		Loc.language = "cs"
		var field: Array = Quests.defs.values().filter(func(q): return q.type == "field" and not q.get("town", false))   # úkoly měst jsou společné
		var last: Dictionary = field.filter(func(q): return q.rewards.has("relic"))[0]
		var chapters: Array[String] = []   # od závěru k začátku
		var id: String = last.id
		while Quests.defs.has(id) and Quests.defs[id].type == "field":
			if not Quests.defs[id].giver in chapters:
				chapters.append(Quests.defs[id].giver)
			assert_eq(Quests.defs[id].prerequisites.size(), 1, id)
			id = Quests.defs[id].prerequisites[0]
		assert_eq(chapters.size(), 17, language)
		assert_eq(id, "r1_q02", language)
		# kdo kapitolu přeskočil, dozví se, kam se má vrátit
		var first: Dictionary = field.filter(func(q): return q.giver == chapters[16])[0]
		assert_string_contains(Quests.pick_node(chapters[13]).cs, first.title_cs)
		for quest in field:
			if quest.giver in chapters.slice(14):
				Quests.states[quest.id] = "done"
		GameState.region = 4
		assert_true(str(Quests.pick_node(chapters[13]).id).begins_with("offer_"), language)
		assert_eq(Quests.pick_node(chapters[14]).id, "idle", language)


func test_riddles_print_the_right_answer_and_finish_the_quest() -> void:
	for language in _languages():
		GameState.new_game(language)
		for quest in Quests.defs.values():
			if not quest.has("riddle"):
				continue
			var riddle: Dictionary = quest.riddle
			var shown := CheckContent.riddle_quest(language, riddle)
			assert_true(Quests.evaluate_def(shown, shown.solution).passed, quest.id)
			for i in riddle.answers.size():
				if i != int(riddle.correct):
					assert_false(Quests.evaluate_def(shown, riddle.answers[i]).passed, quest.id + ": druhá správná odpověď")
			Quests.states[quest.id] = "active"
			var ask := Quests.pick_node(Quests.RIDDLE + quest.id)
			assert_eq(ask.choices.size(), riddle.answers.size(), quest.id)
			Quests.run_actions(ask.choices[int(riddle.correct)].action)
			assert_eq(Quests.state(quest.id), "done", quest.id)
			assert_false(Quests.node_by_id(Quests.RIDDLE + quest.id, "right").is_empty(), quest.id)


func test_boss_spells_keep_the_original_fight() -> void:
	var names: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/languages/python/boss_spells.json"))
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


## Strom Znalostí: každá oblast má své téma a úkol procvičuje jen to, co se už učilo.
func test_quests_practise_topics_taught_so_far() -> void:
	for language in _languages():
		GameState.new_game(language)
		var taught := {}
		for topic in Knowledge.concepts:
			taught[topic.id] = Knowledge.region_order.find(topic.region) + 1
			assert_gt(taught[topic.id], 0, "%s %s: oblast %s" % [language, topic.id, topic.region])
		for region in range(1, 18):
			assert_true(taught.values().has(region), "%s: oblast %d nemá téma" % [language, region])
		var practised := {}
		for quest in Quests.defs.values():
			if quest.get("code_language", "") != language or not quest.has("topics"):
				continue
			assert_eq(quest.concepts, quest.topics, quest.id)
			for topic in quest.topics:
				practised[topic] = true
				assert_between(taught.get(topic, 99), 1, int(quest.region), "%s %s %s" % [language, quest.id, topic])
		assert_eq(practised.size(), taught.size(), language + ": každé téma má svůj úkol")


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


## Úkoly oblastí, polní úkoly i příběh cechu se postupně otevřou všechny, žádný nezůstane zamčený.
func test_every_quest_opens_in_the_end() -> void:
	for language in _languages():
		GameState.new_game(language)
		var pending: Array = Quests.defs.keys()
		var open := pending
		while not open.is_empty():
			open = pending.filter(func(id): return Quests.defs[id].get("main", false) or Quests.prerequisites_met(id))
			for id in open:
				if Quests.defs[id].get("requires", []).all(func(other): return Quests.state(other) == "done"):
					Quests.complete(id)
			open = open.filter(func(id): return Quests.state(id) == "done")
			pending = pending.filter(func(id): return Quests.state(id) != "done")
		assert_eq(pending, [], language + ": nikdy se neotevřou")
		assert_eq(GameState.inventory.filter(func(item): return item.relic == ItemData.GUILD_RELIC).size(), 1, language)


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


## Pomocník neházel každý krok stejné číslo a každé vyvolání nezačíná stejně.
func test_familiar_luck_goes_on() -> void:
	var programs := {
		"python": "def cast(m, w):\n    w.summon()\n\ndef update(o, w, s):\n    print(rand(1, 1000000))\n",
		"javascript": "function cast(m, w) { w.summon(); }\nfunction update(o, w, s) { print(Math.random()); }",
	}
	for language in programs:
		var seen := {}
		for luck in [1, 2]:
			var runtime := CodeLanguage.of(language).runtime()
			assert_true(runtime.compile(programs[language], {}, "cs").ok, language)
			runtime.set_host(func(_api, _args): return null)
			var run: Dictionary = runtime.run("cast", [1, Entities.WORLD_ID], {"keep_familiar": true, "seed": luck})
			assert_true(run.has("familiar"), "%s %s" % [language, run.errors])
			for i in 3:
				var step: Dictionary = run.familiar.familiar_step(func(_api, args): seen[str(args)] = true, false)
				assert_true(step.ok, "%s %s" % [language, step.errors])
		assert_eq(seen.size(), 6, language)

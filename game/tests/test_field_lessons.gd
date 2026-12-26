extends GutTest
## Polní úlohy C++ patří k látce své oblasti (tools/data/field_tasks.py).

var lessons := {}   # oblast → úkoly s kódem (bez zkoušek)


func before_all() -> void:
	GameState.new_game()
	Quests.load_defs()
	for q in Quests.defs.values():
		if q.type != "field" or q.get("town", false) or q.action not in ["repair", "cache"]:
			continue
		var region := int(q.region)
		if not lessons.has(region):
			lessons[region] = []
		lessons[region].append(q)


func test_every_region_has_nine_different_problems() -> void:
	var seen := {}
	for region in range(1, 18):
		var own: Array = lessons.get(region, [])
		assert_gte(own.size(), 9, "oblast %d" % region)
		var entries := {}
		for q in own:
			entries[q.lesson.entry] = true
			assert_false(seen.has(q.lesson.solution), "%s: stejná úloha jako %s" % [q.id, seen.get(q.lesson.solution, "")])
			seen[q.lesson.solution] = q.id
		assert_eq(entries.size(), own.size(), "oblast %d: úlohy se neopakují" % region)


func test_problems_practise_the_material_of_their_region() -> void:
	var at := {}   # pojem → pořadí jeho oblasti (1 = první)
	var order: Array = JSON.parse_string(FileAccess.get_file_as_string("res://data/knowledge/concepts.json")).region_order
	for c in Knowledge.concepts:
		at[c.id] = order.find(str(c.region)) + 1
	for region in lessons:
		for q in lessons[region]:
			for c in q.concepts:
				assert_between(int(at.get(c, 99)), 1, region, "%s: pojem %s" % [q.id, c])
			if region < 17:   # poslední oblast opakuje všechno dřívější
				assert_true(q.concepts.any(func(c): return at.get(c, 0) == region), q.id + ": žádný pojem vlastní oblasti")


func test_reference_solutions_pass_and_templates_fail_on_a_visible_test() -> void:
	for region in lessons:
		for q in lessons[region]:
			GameState.language_phase = 1   # rozhoduje jen fáze úlohy
			var lesson: Dictionary = q.lesson.duplicate()
			lesson.type = "write_function"
			assert_gte(lesson.tests.filter(func(t): return t.visible).size(), 2, q.id + ": viditelné testy")
			assert_gte(lesson.tests.filter(func(t): return not t.visible).size(), 1, q.id + ": skrytý test")
			var solved := Quests.evaluate_def(lesson, lesson.solution)
			assert_true(solved.passed, "%s: řešení %s %s" % [q.id, solved.compile_errors, solved.results])
			var broken := Quests.evaluate_def(lesson, lesson.template)
			assert_eq(broken.compile_errors, [], q.id + ": šablona jde přeložit")
			assert_false(broken.passed, q.id + ": šablona neprojde")
			assert_true(broken.results.any(func(t): return t.visible and not t.passed), q.id + ": chybu ukáže viditelný test")
	GameState.new_game()


func test_python_field_lessons_practise_python_topics() -> void:
	GameState.new_game("python")
	var language := CodeLanguage.of("python")
	var variants: Dictionary = language.data("field_lessons")
	var lessons: Dictionary = language.curriculum().lessons
	for id in variants:
		var q: Dictionary = Quests.defs[id]
		assert_eq(q.lesson.tests, variants[id].tests, id)
		assert_eq(q.lesson.code_language, "python", id)
		assert_false(q.concepts.is_empty(), id)
		for topic in q.concepts:
			assert_true(lessons.has(topic), "%s: %s" % [id, topic])
	assert_gt(variants.size(), 100)
	GameState.new_game()

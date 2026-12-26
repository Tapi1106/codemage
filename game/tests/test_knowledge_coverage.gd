extends GutTest
## Zkouška vybírá podle prvního pojmu. Témata spjatá s prostředím potřebují vlastní typ úlohy.
const OUTSIDE_BOARD := ["hacking", "compiler", "compiler_errors", "cin"]

func before_each() -> void:
	GameState.new_game()
	Quests.reset()
	Knowledge.reset()


func test_every_concept_can_be_mastered() -> void:
	var quests := {}
	for id in Quests.defs:
		for c in Quests.defs[id].get("concepts", []):
			quests[c] = int(quests.get(c, 0)) + 1
	var templated := {}
	for t in Knowledge.templates:
		for c in t.concepts:
			templated[c] = true
	var missing: Array = []
	for c in Knowledge.concepts:
		if int(quests.get(c.id, 0)) < Knowledge.mastery_quests and not templated.has(c.id):
			missing.append("%s (%d)" % [c.id, int(quests.get(c.id, 0))])
	assert_eq(missing, [], "pojmy bez cesty ke zvládnutí")


func test_each_examinable_concept_has_three_distinct_problems() -> void:
	GameState.language_phase = 8
	for c: Dictionary in Knowledge.concepts:
		if c.region != "jadro" and (not str(c.region).is_valid_int() or int(c.region) > 9):
			continue
		var problems := {}
		for t: Dictionary in Knowledge.exam_templates(c.id):
			problems[t.story.cs] = true
		if c.id in OUTSIDE_BOARD:
			assert_eq(problems.size(), 0, c.id)
		else:
			assert_gte(problems.size(), 3, c.id)


func test_every_template_solution_passes_and_starter_fails_at_param_boundaries() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 42
	var ids := {}
	for t: Dictionary in Knowledge.templates:
		assert_false(ids.has(t.id), t.id)
		ids[t.id] = true
		GameState.language_phase = int(t.phase)
		var params: Dictionary = t.get("params", {})
		var names := params.keys()
		for mask in 1 << names.size():
			var edge := t.duplicate(true)
			for i in names.size():
				var value: int = int(params[names[i]][(mask >> i) & 1])
				edge.params[names[i]] = [value, value]
			var ch := Knowledge.instantiate(edge, rng)
			var label := "%s %s" % [t.id, edge.params]
			var ok := Quests.evaluate_def(ch, ch.solution)
			assert_true(ok.passed, "%s: řešení projde %s %s" % [label, ok.compile_errors, ok.results])
			var starter := Quests.evaluate_def(ch, ch.starter_code)
			assert_false(starter.passed, label + ": kostra neprojde")
			if starter.compile_errors.is_empty() and not starter.results.is_empty():
				assert_true(starter.results.any(func(test): return not test.visible and not test.passed),
					label + ": skrytý test odhalí chybu v kostře")
			assert_gte(ch.tests.filter(func(test): return test.visible).size(), 2, label)
			assert_gte(ch.tests.filter(func(test): return not test.visible).size(), 2, label)
			for test in ch.tests:
				assert_ne(test.expect, null, label + ": referenční řešení vrátilo hodnotu")


func test_wide_product_requires_exact_coins() -> void:
	var template: Dictionary = Knowledge.templates.filter(func(t): return t.id == "ch_types_wide")[0]
	var ch := Knowledge.instantiate(template, RandomNumberGenerator.new())
	var code := "long long mince(long long a, long long b) { return a * b + a / 50000; }"
	var result := Quests.evaluate_def(ch, code)
	assert_true(result.compile_errors.is_empty(), str(result.compile_errors))
	assert_false(result.passed, str(result.results))

extends GutTest
## D-085: titul „Arcimág C++“ (celý Strom Znalostí zvládnutý) musí jít získat – každý pojem má aspoň 3 questy,
## nebo šablonu výzvy na nástěnce (výzvy se opakují a každá splněná se počítá). Šablony musí fungovat.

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


func test_every_template_solution_passes_and_starter_fails() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 42
	for t in Knowledge.templates:
		var ch := Knowledge.instantiate(t, rng)
		var ok := Quests.evaluate_def(ch, ch.solution)
		assert_true(ok.passed, "%s: řešení projde %s" % [t.id, str(ok.get("compile_errors", ok.get("results", [])))])
		assert_false(Quests.evaluate_def(ch, ch.starter_code).passed, t.id + ": kostra neprojde")
		for test in ch.tests:
			assert_ne(test.expect, null, t.id + ": referenční řešení vrátilo hodnotu")

extends GutTest
## Nepovinné mezikroky 2. dějství C++ (tools/data/act2_practice.py): jen v C++, nic na nich nezávisí a nezakryjí povinný úkol.

func before_each() -> void:
	GameState.new_game("cpp")


func after_all() -> void:
	GameState.new_game("cpp")


func _practice() -> Array:
	return Quests.order.filter(func(id): return Quests.defs[id].get("practice", false))


func _needed_by_story(id: String) -> Array:
	return Quests.defs[id].get("requires", []) + Quests.defs[id].get("prerequisites", [])


func test_only_cpp_has_practice_quests() -> void:
	assert_gt(_practice().size(), 20)
	for language in CodeLanguage.playable():
		if language != "cpp":
			GameState.new_game(language)
			assert_eq(_practice(), [], language)


func test_story_never_depends_on_practice() -> void:
	var practice := _practice()
	for id in Quests.order:
		if id not in practice:
			for needed in _needed_by_story(id):
				assert_false(needed in practice, "%s nesmí čekat na mezikrok %s" % [id, needed])
	for id in practice:
		var q: Dictionary = Quests.defs[id]
		var region := "r%d_" % int(q.region)
		assert_ne(q.giver, Quests.defs[region + "main"].giver, id + ": rozhovor hlavní postavy vede příběh")
		assert_eq(q.type, "native", id)
		assert_eq(q.hints.size(), 3, id)
		for needed: String in q.prerequisites:
			assert_true(needed.begins_with(region), id)
		for key in [q.title_key, q.story_key] + q.hints:
			assert_ne(Loc.t(key), key, id + ": chybí text")


func test_required_quest_comes_first_and_links_to_practice() -> void:
	Quests.states["r12_main"] = "active"
	var node := Quests.pick_node("clerk")
	assert_eq(node.id, "offer_r12_q01")
	assert_eq(node.choices[-1].next, "offer_r12_p1")
	assert_eq(Quests.node_by_id("clerk", node.choices[-1].next).choices[0].action, "start_quest:r12_p1;open_quest:r12_p1")
	for id in ["r12_q01", "r12_q02"]:
		Quests.states[id] = "done"
	assert_eq(Quests.pick_node("clerk").id, "offer_r12_p1", "mezikrok se nabízí, když povinný úkol nečeká")
	Quests.states["r12_p1"] = "done"
	assert_eq(Quests.pick_node("clerk").id, "idle")


## Hráč s dohranou oblastí smí mezikroky dodělat; od začátku až po poslední.
func test_finished_region_still_offers_practice() -> void:
	for id in Quests.order:
		if not Quests.defs[id].get("practice", false):
			Quests.states[id] = "done"
	var left := _practice()
	while not left.is_empty():
		var open := left.filter(func(id): return Quests.available(id))
		assert_false(open.is_empty(), "nedostupné: %s" % [left])
		if open.is_empty():
			return
		for id in open:
			assert_true(Quests.dialog_for(Quests.defs[id].giver).any(func(n): return n.id == "offer_" + id), id)
			Quests.states[id] = "done"
			left.erase(id)


## Pojmy, jejichž lekce dřív neotevřel žádný úkol. Hlavní lekce úkolu zůstává první.
func test_orphan_lessons_open() -> void:
	for pair in [["r1_v1", "semicolon"], ["r1_q03", "functions_basics"], ["r8_q05", "iterators"], ["field_02_8_2", "enum_class"]]:
		assert_true(pair[1] in Lessons.new_concepts(Quests.defs[pair[0]].concepts), str(pair))
	assert_eq(Lessons.new_concepts(Quests.defs.r1_v1.concepts)[0], "variables")
	assert_eq(Lessons.new_concepts(Quests.defs.r8_q05.concepts)[0], "lambdas")

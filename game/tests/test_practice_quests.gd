extends GutTest
## Nepovinné mezikroky 2. dějství: nic na nich nezávisí a nezakryjí povinný úkol. V C++ jsou všechny
## (tools/data/act2_practice.py), Python má vlastní varianty (tools/data/languages/python/mezikroky.py), ostatní jazyky žádné.

const WITH_PRACTICE := ["cpp", "python"]

func before_each() -> void:
	GameState.new_game("cpp")


func after_all() -> void:
	GameState.new_game("cpp")


func _practice() -> Array:
	return Quests.order.filter(func(id): return Quests.defs[id].get("practice", false))


func _needed_by_story(id: String) -> Array:
	return Quests.defs[id].get("requires", []) + Quests.defs[id].get("prerequisites", [])


func test_only_cpp_and_python_have_practice_quests() -> void:
	for language in CodeLanguage.playable():
		GameState.new_game(language)
		if language in WITH_PRACTICE:
			assert_gt(_practice().size(), 20, language)
		else:
			assert_eq(_practice(), [], language)


func test_story_never_depends_on_practice() -> void:
	for language in WITH_PRACTICE:
		GameState.new_game(language)
		var practice := _practice()
		for id in Quests.order:
			if id not in practice:
				for needed in _needed_by_story(id):
					assert_false(needed in practice, "%s: %s nesmí čekat na mezikrok %s" % [language, id, needed])
		for id in practice:
			var q: Dictionary = Quests.defs[id]
			var region := "r%d_" % int(q.region)
			assert_ne(q.giver, Quests.defs[region + "main"].giver, id + ": rozhovor hlavní postavy vede příběh")
			assert_eq(q.hints.size(), 3, id)
			for needed: String in q.prerequisites:
				assert_true(needed.begins_with(region), id)
				assert_true(Quests.defs.has(needed), "%s: %s čeká na úkol, který jazyk nemá" % [language, id])
			if language == "cpp":
				assert_eq(q.type, "native", id)
				for key in [q.title_key, q.story_key] + q.hints:
					assert_ne(Loc.t(key), key, id + ": chybí text")


## Python si píše zadání sám, zadavatel, oblast a odměny zůstanou ze společného slotu.
func test_python_practice_keeps_the_slot() -> void:
	GameState.new_game("python")
	for id in _practice():
		var q: Dictionary = Quests.defs[id]
		var slot: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(Quests.PRACTICE_DIR + id + ".json"))
		assert_eq(q.code_language, "python", id)
		for key in ["giver", "region", "rewards"]:
			assert_eq(q[key], slot[key], "%s: %s" % [id, key])
		assert_ne(q.type, "native", id)
		assert_false(q.concepts.is_empty(), id + ": bez tématu")
		for text in [q.own_title, q.own_story]:
			assert_true(text.cs != "" and text.en != "", id + ": chybí text")


## Další krok Půjčovny otevře hráčovy soubory a přidá jen ty, které ještě nemá.
func test_continued_practice_opens_players_own_files() -> void:
	GameState.new_game("python")
	var q: Dictionary = Quests.defs.r17_p2
	assert_eq(q.continues, "r17_p1")
	assert_eq(Quests.starting_code("r17_p2"), q.starter_code, "bez předchozího řešení se otevře vzorový stav")
	Quests.solutions["r17_p1"] = CompilerBackend.join_files({"main.py": "moje = 1\n", "evidence.py": "vec = 2\n"})
	var files := CompilerBackend.split_files(Quests.starting_code("r17_p2"))
	assert_eq(files["main.py"].strip_edges(), "moje = 1")
	assert_eq(files["evidence.py"].strip_edges(), "vec = 2")
	assert_eq(files["zkousky.py"].strip_edges(), str(CompilerBackend.split_files(q.starter_code)["zkousky.py"]).strip_edges())
	Quests.solutions["r17_p1"] = "vse = 'v jednom souboru'\n"
	files = CompilerBackend.split_files(Quests.starting_code("r17_p2"))
	assert_eq(files["main.py"].strip_edges(), "vse = 'v jednom souboru'")
	assert_false(files.has("main.cpp"))
	Quests.start("r17_p2")
	assert_eq(Quests.solutions["r17_p2"], Quests.starting_code("r17_p2"))


## Mezikrok v Pythonu se odevzdá, odmění a přežije uložení jako každý jiný úkol.
func test_python_practice_is_saved() -> void:
	GameState.new_game("python")
	for id in Quests.order:
		if id.begins_with("r12_") and not Quests.defs[id].get("practice", false):
			Quests.states[id] = "done"
	assert_true(Quests.available("r12_p1"))
	Quests.start("r12_p1")
	var result: Dictionary = Quests.evaluate_def(Quests.defs.r12_p1, Quests.defs.r12_p1.solution)
	assert_true(result.passed)
	Quests.complete("r12_p1")
	Quests.solutions["r12_p1"] = "moje = 1\n"
	var saved: Dictionary = JSON.parse_string(JSON.stringify(Quests.to_dict()))
	GameState.new_game("python")
	assert_ne(Quests.states.get("r12_p1", ""), "done")
	Quests.from_dict(saved)
	assert_eq(Quests.states["r12_p1"], "done")
	assert_eq(Quests.solutions["r12_p1"], "moje = 1\n")


func test_required_quest_comes_first_and_links_to_practice() -> void:
	for language in WITH_PRACTICE:
		GameState.new_game(language)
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
	for language in WITH_PRACTICE:
		GameState.new_game(language)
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

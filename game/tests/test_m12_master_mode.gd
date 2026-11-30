extends GutTest
## M12 (D-084): Režim Mistra – generované algoritmické výzvy po Mistrovském díle, místní žebříček (DESIGN_ONBOARDING §14.5).

func before_each() -> void:
	GameState.new_game()
	Quests.reset()
	MasterMode.save_path = "user://test_master_mode.json"   # skutečný žebříček hráče se nesmí smazat
	if FileAccess.file_exists(MasterMode.save_path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(MasterMode.save_path))


func test_challenges_are_complete() -> void:
	var list := MasterMode.challenges()
	assert_gte(list.size(), 8)
	for ch in list:
		for key in ["id", "title", "story", "starter_code", "solution", "generator", "samples", "difficulty"]:
			assert_true(ch.has(key), "%s má %s" % [ch.get("id", "?"), key])
		assert_false(ch.samples.is_empty(), str(ch.id) + ": ukázkové testy")


func test_unlocked_only_after_masterwork() -> void:
	assert_false(MasterMode.unlocked())
	GameState.flags.append("masterwork_done")
	assert_true(MasterMode.unlocked())


func test_score_and_leaderboard() -> void:
	assert_eq(MasterMode.score(2, 0, 0), 300)
	assert_eq(MasterMode.score(1, 1800, 0), 100, "po 30 minutách zbývá základ")
	assert_eq(MasterMode.score(1, 0, 20), 50, "nejméně polovina základu")
	assert_eq(MasterMode.record("m_primes", 600, 1), 1)
	assert_eq(MasterMode.record("m_primes", 60, 0), 1, "lepší výsledek je první")
	assert_eq(MasterMode.best("m_primes"), MasterMode.score(1, 60, 0))
	for i in 6:
		MasterMode.record("m_primes", 1700, 9)
	assert_eq(MasterMode.load_board().m_primes.size(), MasterMode.TOP, "žebříček drží jen nejlepší")
	assert_eq(MasterMode.record("m_primes", 1790, 30), 0, "slabý výsledek se do žebříčku nevejde")


func test_round_has_generated_hidden_tests_and_reference_passes() -> void:
	if Quests.native_compiler().is_empty():
		pending("v počítači není kompilátor C++")
		return
	var q := MasterMode.make_round("m_pairs", 12345)
	assert_false(q.has("error"), str(q.get("error", "")))
	var hidden: Array = q.tests.filter(func(t): return not t.visible)
	assert_eq(hidden.size(), int(MasterMode.data().hidden_tests))
	assert_ne(hidden[0].input, hidden[1].input, "každý generovaný test je jiný")
	assert_true(Quests.evaluate_def(q, q.solution).passed, "referenční řešení projde")
	assert_false(Quests.evaluate_def(q, q.starter_code).passed, "kostra neprojde")
	var other := MasterMode.make_round("m_pairs", 999)
	assert_ne(other.tests[-1].input, q.tests[-1].input, "jiné kolo = jiné testy")


func test_board_in_council_hall_opens_master_mode() -> void:
	var c = load("res://scenes/main/council_hall.tscn").instantiate()
	add_child_autofree(c)
	await wait_physics_frames(2)
	var boards: Array = get_tree().get_nodes_in_group("interactable").filter(func(n): return n is InteractPoint and n.kind == "master")
	assert_eq(boards.size(), 1, "v Síni Mistrů je Tabule Mistrů")
	boards[0].interact(c)
	assert_true(c.master_mode_ui.visible)
	c.master_mode_ui.close()


func after_all() -> void:
	CompilerBackend.ci_cleanup()   # viz test_m10_compiler.gd
	if FileAccess.file_exists(MasterMode.save_path):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(MasterMode.save_path))
	MasterMode.save_path = "user://master_mode.json"

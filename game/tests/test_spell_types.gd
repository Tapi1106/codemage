extends GutTest
## DESIGN 3.10: typ kouzla podle chování za běhu (Reflex / Rituál / Velký rituál / Prastaré),
## včetně pokusů o obejití prázdnou smyčkou a ručním rozbalením. Mana (3.2), cooldown, sloty.

const HEAD := "void cast(Mage& me, World& world) {\n"


func before_each() -> void:
	Settings.difficulty = "kouzelnik"   # testy pravidel počítají se standardní obtížností
	GameState.new_game()
	GameState.set_phase(4)


func _analyze(body: String, extra := "") -> Dictionary:
	var s := SpellData.new()
	s.code = extra + HEAD + body + "\n}\n"
	assert_true(s.compile(GameState.feature_flags()), "zkompiluje se: " + body)
	return s.analysis


func test_no_loop_is_reflex() -> void:
	var a := _analyze("    me.shoot(Element::Fire, me.facing(), 5);")
	assert_eq(a.type, "reflex")
	assert_almost_eq(float(a.mult), 1.0, 0.001)


func test_loop_with_actions_is_ritual() -> void:
	var a := _analyze("    for (int i = 0; i < 4; i++)\n        me.shoot(Element::Fire, me.facing(), 3);")
	assert_eq(a.type, "ritual")
	assert_almost_eq(float(a.mult), 1.6, 0.001)
	assert_eq(int(a.stats.loop_iterations), 4)


func test_bypass_empty_loop_stays_reflex() -> void:
	var a := _analyze("    for (int i = 0; i < 50; i++) {}\n    me.shoot(Element::Fire, me.facing(), 5);")
	assert_eq(a.type, "reflex", "prázdný cyklus nedělá Rituál")


func test_bypass_loop_with_single_productive_iteration_stays_reflex() -> void:
	var a := _analyze("    for (int i = 0; i < 9; i++) {\n        if (i == 4) me.shoot(Element::Fire, me.facing(), 5);\n    }")
	assert_eq(a.type, "reflex", "akce jen v jedné iteraci")


func test_bypass_unrolling_reflex_is_invalid() -> void:
	var lines := ""
	for i in 6:
		lines += "    me.shoot(Element::Fire, me.facing(), 2);\n"
	var a := _analyze(lines)
	assert_eq(a.type, "reflex")
	assert_ne(str(a.invalid), "", "Reflex s 6 akcemi je neplatný – ruční rozbalení cyklu nic nezíská")
	assert_string_contains(str(a.invalid), "nejvýš 3")


func test_unrolled_spell_cannot_be_cast() -> void:
	var game = load("res://scenes/main/game.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	var code := HEAD
	for i in 5:
		code += "    me.shoot(Element::Fire, me.facing(), 2);\n"
	GameState.set_spell(0, "rozbalené", code + "}\n")
	var r: Dictionary = game.player.caster.cast_slot(0)
	assert_false(r.ok)
	assert_eq(r.reason, "too_many_actions")


func test_nested_loops_are_grand_ritual_only_with_flag() -> void:
	var body := "    for (int i = 0; i < 2; i++)\n        for (int j = 0; j < 2; j++)\n            me.shoot(Element::Fire, me.facing(), 2);"
	assert_eq(_analyze(body).type, "ritual", "bez odemčení se Velký rituál sníží na Rituál")
	GameState.flags.append("grand_ritual")
	assert_eq(_analyze(body).type, "grand_ritual")


func test_recursion_is_ancient_only_with_actions_and_depth() -> void:
	var rec := "void boom(Mage& me, int n) {\n    if (n == 0) return;\n    me.shoot(Element::Arcane, me.facing(), 2);\n    boom(me, n - 1);\n}\n"
	assert_eq(_analyze("    boom(me, 3);", rec).type, "ancient")
	var empty := "int down(int n) {\n    if (n == 0) return 0;\n    return down(n - 1);\n}\n"
	assert_eq(_analyze("    down(8);\n    me.shoot(Element::Fire, me.facing(), 2);", empty).type, "reflex", "prázdná rekurze nic nedává")


func test_types_locked_by_phase() -> void:
	GameState.set_phase(1)
	assert_eq(SpellRules.classify({"loop_iterations": 5, "actions": 5}, 1, []), "reflex")
	assert_eq(SpellRules.classify({"loop_iterations": 5, "actions": 5}, 3, []), "ritual")
	assert_eq(SpellRules.classify({"recursion_depth": 4, "recursive_actions": 3}, 3, []), "ritual")


func test_mana_formula() -> void:
	var acts := [{"type": "shoot", "args": [1, Vector2.ONE, 5]}, {"type": "heal", "args": [10]},
		{"type": "shield", "args": [4, 2.0]}, {"type": "dash", "args": [Vector2.ONE]}]
	# shoot 2+5=7, heal 5, shield 4, dash 5 = 21, kroky 250 → +3
	assert_eq(SpellRules.mana_cost(acts, 250), 24)


func test_cooldown_formula() -> void:
	assert_almost_eq(SpellRules.cooldown("reflex", 0.3, 200), 0.5 + 0.3 + 0.2, 0.001)
	assert_almost_eq(SpellRules.cooldown("ritual", 1.0, 0), 4.0, 0.001)


func test_slot_types_by_wand() -> void:
	assert_eq(SpellRules.slot_types("common"), ["reflex", "reflex"])
	assert_true(SpellRules.slot_allows("ritual", "reflex"))
	assert_false(SpellRules.slot_allows("reflex", "ritual"))
	assert_true(SpellRules.slot_allows("ritual", "grand_ritual"))


func test_editor_summary_line() -> void:
	var game = load("res://scenes/main/game.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	GameState.wand_tier = "rare"
	game.spell_editor.open(2)
	game.spell_editor.code_panel.set_code(HEAD + "    for (int i = 0; i < 8; i++)\n        me.shoot(Element::Fire, me.facing(), 1);\n}\n")
	var t: String = game.spell_editor.refresh_summary()
	assert_string_contains(t, "Typ: Rituál (cyklus, 8 iterací)")
	assert_string_contains(t, "Síla ×1,6")
	assert_string_contains(t, "Cooldown")
	assert_string_contains(t, "Mana")
	assert_ne(game.spell_editor._summary.tooltip_text, "", "vysvětlení v tooltipu")
	game.spell_editor.close()


func test_ritual_is_stronger_and_has_cast_time() -> void:
	var game = load("res://scenes/main/game.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(2)
	GameState.wand_tier = "rare"
	GameState.set_spell(2, "rituál", HEAD + "    for (int i = 0; i < 2; i++)\n        me.shoot(Element::Fire, me.facing(), 5);\n}\n")
	game.player.mana = 100
	var r: Dictionary = game.player.caster.cast_slot(2)
	assert_true(r.ok, str(r))
	assert_eq(r.type, "ritual")
	assert_almost_eq(float(r.multiplier), 1.6 * Balance.magic_scale(GameState.magic()), 0.001, "typ × magie")
	assert_gt(float(r.cooldown), 3.0)
	assert_true(game.player.is_stunned(), "hráč při rituálu stojí")

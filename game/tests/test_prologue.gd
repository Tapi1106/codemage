extends GutTest
## DESIGN_ONBOARDING §11: celý prolog jde projít automatizovaně. Skriptovaný hráč provede referenční
## řešení (solution) každého kroku z data/tutorial/prologue.json stejnými cestami jako hráč
## (editor s okénky, sesílání, skládačka, hack, Oltář Sebe) a ověří, že se krok dokončil.

var game


func before_all() -> void:
	# grimoár / okna pozastavují strom – čekání v testu musí běžet i tak
	gut.process_mode = Node.PROCESS_MODE_ALWAYS
	process_mode = Node.PROCESS_MODE_ALWAYS


func before_each() -> void:
	Settings.difficulty = "ucen"
	GameState.new_game()
	GameState.tutorial_step = 0


func after_each() -> void:
	Engine.time_scale = 1.0
	get_tree().paused = false


func _start_prologue():
	game = load("res://scenes/main/prologue.tscn").instantiate()
	add_child_autofree(game)
	await wait_physics_frames(3)
	return game


## Natočí hráče do směru (x, z) – vybere ze 4 směrů ten nejbližší (jako klávesy W A S D).
func _face(dir: Vector2) -> void:
	var p: Player = game.player
	var best := ""
	var best_dot := -2.0
	for f in [["down", false], ["up", false], ["side", false], ["side", true]]:
		p.facing = f[0]
		p.facing_left = f[1]
		var v := p.facing_vector()
		var d := Vector2(v.x, v.z).normalized().dot(dir.normalized())
		if d > best_dot:
			best_dot = d
			best = "%s|%s" % f
	p.facing = best.get_slice("|", 0)
	p.facing_left = best.get_slice("|", 1) == "true"


func _stand(pos: Array, face: Array) -> void:
	game.player.global_position = Vector3(float(pos[0]), 0.05, float(pos[1]))
	game.player.velocity = Vector3.ZERO
	await wait_physics_frames(2)
	_face(Vector2(float(face[0]), float(face[1])))


func _cast(slot: int) -> Dictionary:
	game.player.mana = game.player.max_mana
	game.player.caster.cooldowns[slot] = 0.0
	var r: Dictionary = game.player.caster.cast_slot(slot)
	assert_true(r.ok, "kouzlo se seslalo: %s" % str(r.get("reason", "")))
	return r


## Editor s okénky: hráč přepíše jen zlatá okénka, uloží a zavře grimoár.
func _edit_holes(values: Array, save: bool) -> void:
	var ed: SpellEditor = game.spell_editor
	await wait_process_frames(2)
	if not ed.visible:
		ed.open(0)
	assert_true(ed.code_panel.has_template(), "v editoru je zamčený kód s okénky")
	for i in values.size():
		assert_true(ed.code_panel.set_hole(i, str(values[i])), "okénko %d → %s" % [i, values[i]])
	ed.code_panel.compile_now()
	if save:
		assert_true(ed.save(), "uloženo")
		ed.close()


func _run_step(i: int) -> void:
	var s: Dictionary = Tutorial.steps[i]
	var sol: Dictionary = s.solution
	gut.p("krok %d: %s" % [i, s.id])
	assert_eq(Tutorial.step, i, "krok %d (%s) je aktivní" % [i, s.id])
	if sol.has("walk_to"):
		game.player.global_position = Vector3(float(sol.walk_to[0]), 0.05, float(sol.walk_to[1]))
		await wait_physics_frames(3)
	if sol.has("holes"):
		await _edit_holes(sol.holes, sol.get("save", false))
	if sol.has("holes_sequence"):
		var ed: SpellEditor = game.spell_editor
		await wait_process_frames(2)
		if not ed.visible:
			ed.open(0)
		for k in sol.holes_sequence.size():
			for h in sol.holes_sequence[k].size():
				assert_true(ed.code_panel.set_hole(h, str(sol.holes_sequence[k][h])))
			ed.code_panel.compile_now()
			if k == 0:
				assert_gt(ed.code_panel.error_count(), 0, "záměrná chyba je vidět")
				assert_string_contains(CodePanel.format_diagnostic(ed.code_panel.diagnostics()[0]), "Jak opravit")
		if sol.get("save", false) and Tutorial.step == i + 1:
			pass
		ed.save()
		ed.close()
	gut.p("  paused=%s ts=%s" % [get_tree().paused, Engine.time_scale])
	if sol.has("stand"):
		gut.p("  stand")
		await _stand(sol.stand, sol.get("face", [0, 1]))
	if sol.has("cast"):
		gut.p("  cast")
		_cast(int(sol.cast))
		await wait_seconds(float(sol.get("wait", 1.0)))
	if sol.has("answer"):
		var panel: TutorialPanel = Tutorial.panel
		assert_true(panel.window_visible(), "okno Předpověz")
		panel._on_predict(int(sol.answer))
		assert_true(panel.predict_answered)
		panel.continue_pressed.emit()
		await wait_process_frames(1)
	if sol.has("order"):
		var panel: TutorialPanel = Tutorial.panel
		assert_true(panel.window_visible(), "okno Skládačka")
		# špatně: s falešným řádkem bez středníku → neprojde, nic se nestane
		var bad := ParsonsPanel.new()
		add_child_autofree(bad)
		panel.parsons.add_line(str(s.parsons.distractors[0]))
		assert_false(panel.check_parsons().ok, "falešný řádek neprojde")
		panel.parsons.remove_line(0)
		panel.parsons.arrange(s.parsons.lines, sol.order)
		assert_true(panel.check_parsons().ok, "seřazená funkce funguje")
		await wait_process_frames(1)
	if sol.get("fight", false):
		var rounds := 0
		while Tutorial.step == i and rounds < 60:
			rounds += 1
			var alive: Array = Tutorial._spawned.filter(func(e): return is_instance_valid(e) and e.is_alive())
			if alive.is_empty():
				await wait_physics_frames(2)
				continue
			var e: Node3D = alive[0]
			# postav se 2 políčka od slizu tam, kde mezi vámi nic nestojí (jako hráč, který obejde bednu)
			var dirs := [Vector2(0, 1), Vector2(0, -1), Vector2(1, 0), Vector2(-1, 0)]
			var pick: Vector2 = dirs[rounds % 4]
			for d in dirs:
				var ok := true
				for k in [1, 2]:
					var c := Vector2i(int(floor(e.global_position.x - d.x * k)), int(floor(e.global_position.z - d.y * k)))
					if not game.world.is_walkable(c):
						ok = false
				if ok:
					pick = d
					break
			await _stand([e.global_position.x - pick.x * 2.0, e.global_position.z - pick.y * 2.0], [pick.x, pick.y])
			e.velocity = Vector3.ZERO
			var rr := _cast(0)
			if rounds % 10 == 1:
				gut.p("   slime hp=%d pos=%s player=%s r=%s" % [e.hp, e.global_position, game.player.global_position, str(rr.get("reason",""))])
			await wait_physics_frames(42)   # ne wait_seconds: při hacku je time_scale 0
		assert_lt(rounds, 60, "slizové poraženi")
	if sol.has("hack_replace"):
		var waited := 0
		while not game.hack_editor.is_open() and waited < 60:
			waited += 1
			await wait_process_frames(1)
		assert_true(game.hack_editor.is_open(), "hack se otevřel sám")
		assert_eq(Engine.time_scale, 0.0, "čas se úplně zastavil")
		assert_eq(game.hack_editor.remaining_seconds(), INF, "bez časového limitu")
		var cp: CodePanel = game.hack_editor.code_panel
		var code := cp.get_code().replace(str(sol.hack_replace[0]), str(sol.hack_replace[1]))
		cp.set_code(code)
		assert_eq(cp.changed_lines().size(), 1, "zvýrazněná změna")
		game.hack_editor.submit()
		await wait_physics_frames(3)
	if sol.get("build", false):
		var altar: Array = get_tree().get_nodes_in_group("interactable").filter(func(n): return n is InteractPoint and n.kind == "altar")
		assert_eq(altar.size(), 1, "Oltář Sebe v prologu")
		altar[0].interact(game)
		assert_true(game.build_editor.visible)
		assert_true(game.build_editor.apply_build(), "build uložen")
		game.build_editor.close()
	if sol.get("leave", false):
		var portals: Array = get_tree().get_nodes_in_group("interactable").filter(func(n): return n is Portal)
		assert_eq(portals.size(), 1)
		assert_true(Quests.check(portals[0].requires), "cesta do vesnice je otevřená")
		Tutorial.on_leave()   # Portal.interact by přepnul scénu (v testu ne)
	await wait_process_frames(1)
	if i + 1 < Tutorial.steps.size():
		assert_eq(Tutorial.step, i + 1, "krok %d (%s) dokončen" % [i, s.id])


func test_every_step_has_reference_solution() -> void:
	assert_eq(Tutorial.steps.size(), 13, "kroky 0–12")
	for s in Tutorial.steps:
		assert_true(s.has("solution") and not s.solution.is_empty(), "%s má referenční řešení" % s.id)
		assert_true(s.has("trigger"), "%s má podmínku dokončení" % s.id)
		var sentences: int = Tutorial.txt(s.ada).count(".") + Tutorial.txt(s.ada).count("!") + Tutorial.txt(s.ada).count("?")
		assert_lte(sentences, 4, "%s: Ada mluví krátce (max. ~3 věty)" % s.id)


func test_scripted_player_completes_the_whole_prologue() -> void:
	await _start_prologue()
	assert_true(Tutorial.active, "prolog běží")
	assert_not_null(Tutorial.panel)
	var done := []
	Tutorial.finished.connect(func(): done.append(true))
	for i in Tutorial.steps.size():
		await _run_step(i)
	assert_eq(done.size(), 1, "prolog skončil")
	assert_true("prologue_done" in GameState.flags)
	assert_eq(GameState.tutorial_step, -1)
	assert_true(GameState.grimoire[0].ok, "ve slotu 1 je funkční kouzlo")
	for id in ["functions_basics", "elements", "semicolon", "variables", "blocks", "hacking", "build"]:
		assert_true(id in GameState.codex, "Kodex: " + id)
	assert_eq(Knowledge.status("variables"), "familiar", "proměnné: seznámen")


## Každý další jazyk má vlastní úvod: stejné kroky, jiný kód.
func test_scripted_player_completes_the_prologue_in_every_language() -> void:
	for language in CodeLanguage.IDS.filter(func(id): return id != "cpp"):
		gut.p("jazyk " + language)
		GameState.new_game(language)
		GameState.tutorial_step = 0
		await _start_prologue()
		assert_true(Tutorial.active, language)
		assert_eq(Tutorial.steps.size(), 13, language)
		for i in Tutorial.steps.size():
			await _run_step(i)
		assert_true("prologue_done" in GameState.flags, language)
		assert_true(GameState.grimoire[0].ok, language)
		assert_eq(Knowledge.status("variables"), "familiar", language)
		game.queue_free()
		await wait_process_frames(2)
	GameState.new_game()


func test_locked_code_only_hole_editable() -> void:
	await _start_prologue()
	Tutorial.enter_step(2)
	await wait_process_frames(2)
	var cp: CodePanel = game.spell_editor.code_panel
	assert_false(game.spell_editor.visible, "grimoár se sám neotevírá")
	game.spell_editor.open(0)
	var before := cp.get_code()
	assert_false(cp.type_text(before.replace("Element::Fire", "Element::Ice")), "zamčená část nejde změnit")
	assert_eq(cp.get_code(), before)
	assert_true(cp.set_hole(0, "10"))
	assert_string_contains(cp.get_code(), "me.facing(), 10);")
	game.spell_editor.close()


func test_help_after_90_seconds() -> void:
	await _start_prologue()
	Tutorial.tick(91.0)
	assert_true(Tutorial.panel._offer.visible, "Ada nabídne pomoc")
	var h := Tutorial.request_help()
	assert_ne(h, "")
	var h2 := Tutorial.request_help()
	assert_string_contains(h2, h, "druhá úroveň přidá ukázku")


func test_skip_test_and_skip() -> void:
	assert_false(Tutorial.check_skip_test([0, 0, 0]))
	assert_true(Tutorial.check_skip_test([0, 1, 1]))
	Tutorial.skip_prologue(false)
	assert_true("prologue_done" in GameState.flags)
	assert_true(GameState.grimoire[0].ok)
	assert_true("variables" in GameState.codex)
	assert_eq(Knowledge.status("variables"), "familiar")


func test_save_and_resume_mid_prologue() -> void:
	await _start_prologue()
	Tutorial.enter_step(5)
	assert_true(GameState.save_game(2))
	GameState.new_game()
	assert_true(GameState.load_data(2))
	assert_eq(GameState.tutorial_step, 5)
	Tutorial.panel._hide_window()


func test_wrapped_shortcuts_fit_above_ada_scroll() -> void:
	# Bez okna (--headless, např. na Windows) má kořenový viewport jen 64×64 px a rozložení HUDu nedává smysl.
	var root := get_tree().root
	var previous_size := root.size
	if root.size.x < 640:
		root.size = Vector2i(1280, 720)
	await _start_prologue()
	var hint: Label = game.hud.shortcut_hint()
	var tab: Button = Tutorial.panel._scroll_tab
	await wait_process_frames(2)
	var original_top := tab.position.y
	hint.size.x = 590.0
	hint.text = "Tab grimoár  Plus/Mouse 4/Mouse 5/Page Down kouzla  Shift úskok  F hack  ·  Myš pohled · Ctrl kurzor\n".repeat(5)
	await wait_process_frames(2)
	assert_gt(hint.get_line_count(), 1)
	assert_ne(tab.position.y, original_top)
	assert_gte(tab.get_global_rect().position.y - hint.get_global_rect().end.y, 12.0)
	root.size = previous_size


func test_q_casts_at_power_step_and_only_tab_opens_grimoire() -> void:
	await _start_prologue()
	Tutorial.enter_step(2)
	Controls.apply_keyboard_overrides({"open_editor": KEY_Q, "cast_1": KEY_Q})
	var event := InputEventKey.new()
	event.physical_keycode = KEY_TAB
	event.pressed = true
	get_viewport().push_input(event)
	assert_true(game.spell_editor.visible)
	assert_true(game.spell_editor.code_panel.set_hole(0, "10"))
	assert_true(game.spell_editor.save())
	game.spell_editor.close()
	var casts := []
	game.player.caster.cast_result.connect(func(_slot, result): casts.append(result))
	event = InputEventKey.new()
	event.physical_keycode = KEY_Q
	event.pressed = true
	get_viewport().push_input(event)
	assert_eq(casts.size(), 1)
	if casts.size() == 1:
		assert_true(casts[0].ok)
	await wait_process_frames(2)
	assert_false(game.spell_editor.visible)
	Settings.apply()

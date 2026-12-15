extends Node
## TutorialSystem (DESIGN_ONBOARDING §3, §11): prolog u věže mistryně Ady řízený daty
## z res://data/tutorial/prologue.json. Každý krok má spouštěč (setup), podmínku dokončení (trigger),
## repliky Ady, nápovědu a referenční řešení (solution) pro skriptovaného hráče v testech.

signal step_changed(index: int)
signal step_completed(index: int)
signal ada_said(text: String)
signal finished

const DATA_PATH := "res://data/tutorial/prologue.json"
const LOG_PATH := "user://playtest_log.jsonl"

var data: Dictionary = {}
var steps: Array = []
var active := false
var step := 0
var game: Node = null
var panel: TutorialPanel = null
var elapsed := 0.0            ## sekundy od začátku kroku / posledního pokroku
var help_level := 0           ## 0 = žádná, 1 = nápověda, 2 = ukázka řešení
var attempts := 0             ## pokusy v kroku (sesílání, překlady) – pro log playtestu
var errors_seen: Array = []
var _saw_error := false
var _spawned: Array = []
var _marker: Node3D = null
var _hack_projectile: BossProjectile = null
var _completing := false
var _step_started_ms := 0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	load_curriculum(false)


func load_curriculum(python: bool) -> void:
	var path := "res://data/tutorial/prologue_python.json" if python else DATA_PATH
	var d = JSON.parse_string(FileAccess.get_file_as_string(path))
	if typeof(d) == TYPE_DICTIONARY:
		data = d
		steps = d.steps


func txt(d) -> String:
	var text := str(d.get(Loc.language, d.get("cs", ""))) if d is Dictionary else str(d)
	if "{key:" in text:
		for action in Controls.DEFAULT_BINDINGS:
			var placeholder := "{key:%s}" % action
			if placeholder in text:
				text = text.replace(placeholder, Controls.key_caption(action))
	return text


func current() -> Dictionary:
	return steps[step] if active and step >= 0 and step < steps.size() else {}


func is_done() -> bool:
	return "prologue_done" in GameState.flags


# ---------------------------------------------------------------- start / přeskočení

## Nová hra s prologem.
func start_new_game(code_language := "cpp") -> void:
	GameState.new_game(code_language)
	load_curriculum(code_language == "python")
	GameState.tutorial_step = 0
	GameState.change_region(str(data.scene))


## „Už znám základy“: test 3 otázek. answers = indexy odpovědí. Vrací true, když prošel.
func check_skip_test(answers: Array, code_language := "cpp") -> bool:
	var qs := skip_questions(code_language)
	if answers.size() != qs.size():
		return false
	for i in qs.size():
		if int(answers[i]) != int(qs[i].correct):
			return false
	return true


func skip_questions(code_language := "cpp") -> Array:
	var path := "res://data/tutorial/prologue_python.json" if code_language == "python" else DATA_PATH
	var curriculum: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(path))
	return curriculum.get("skip_test", [])


## Přeskočení prologu: obsah prologu se odemkne a hra začne ve vesnici.
func skip_prologue(change_scene := true, code_language := "cpp") -> void:
	GameState.new_game(code_language)
	load_curriculum(code_language == "python")
	_unlock_prologue_content()
	if change_scene:
		GameState.change_region(str(data.village_scene), null, true)


func repair_lesson(lesson: Dictionary) -> Dictionary:
	if GameState.coding_language != "python":
		return lesson
	var variants: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/tutorial/python_repairs.json"))
	var result := lesson.duplicate()
	result.merge(variants.get(lesson.entry, {}), true)
	return result


func _unlock_prologue_content() -> void:
	var u: Dictionary = data.get("skip_unlocks", {})
	for id in u.get("codex", []):
		GameState.unlock_codex(id)
	for c in u.get("concepts", []):
		Knowledge.mark_familiar(c)
	var fs: Dictionary = data.get("final_spell", {})
	if not fs.is_empty():   # po resetu je ve slotu 0 startovní kód, spellbook je ale prázdný
		GameState.set_spell(0, _spell_name(fs), str(fs.code))
	if not "prologue_done" in GameState.flags:
		GameState.flags.append("prologue_done")
	GameState.tutorial_step = -1


# ---------------------------------------------------------------- napojení na scénu

func attach(g: Node) -> void:
	if is_done() or GameState.tutorial_step < 0:
		return
	load_curriculum(GameState.coding_language == "python")
	game = g
	active = true
	panel = TutorialPanel.new()
	panel.name = "TutorialPanel"
	g.ui.add_child(panel)
	panel.follow_shortcut_hint(g.hud.shortcut_hint())
	panel.help_pressed.connect(request_help)
	panel.continue_pressed.connect(_on_continue)
	g.player.caster.cast_result.connect(on_cast_result)
	g.spell_editor.code_panel.compiled.connect(on_editor_compiled)
	g.build_editor.build_applied.connect(on_build_applied)
	enter_step(clampi(GameState.tutorial_step, 0, steps.size() - 1))


func detach(g: Node) -> void:
	if g != game:
		return
	active = false
	game = null
	panel = null
	_marker = null
	_spawned.clear()
	_hack_projectile = null


func _process(delta: float) -> void:
	if not active or game == null or not is_instance_valid(game):
		return
	tick(delta)
	var s := current()
	if s.is_empty() or _completing:
		return
	var trig: Dictionary = s.get("trigger", {})
	if trig.get("type", "") == "reach":
		var p: Vector3 = game.player.global_position
		var goal := Vector3(float(trig.pos[0]), 0.0, float(trig.pos[1]))
		if Vector2(p.x, p.z).distance_to(Vector2(goal.x, goal.z)) <= float(trig.get("radius", 1.5)):
			complete_step()


## Čas bez pokroku → Ada nabídne pomoc (DESIGN_ONBOARDING §3: 90 s).
func tick(seconds: float) -> void:
	if game != null and game.get_tree().paused and not game.spell_editor.visible:
		pass
	elapsed += seconds
	var limit := float(data.get("help_after", 90))
	if help_level == 0 and elapsed >= limit and panel:
		panel.offer_help(txt({"cs": "Potřebuješ pomoct? Klikni na „Pomoc“.", "en": "Need help? Click 'Help'."}))


func request_help() -> String:
	var s := current()
	if s.is_empty():
		return ""
	help_level = mini(help_level + 1, 2)
	var t := txt(s.get("help", ""))
	if help_level >= 2 and s.has("show"):
		t = txt(s.help) + "\n" + txt(s.show)
	say(t)
	return t


func say(text: String) -> void:
	if panel:
		panel.say(text)
	ada_said.emit(text)


# ---------------------------------------------------------------- kroky

func enter_step(i: int) -> void:
	step = i
	GameState.tutorial_step = i
	elapsed = 0.0
	help_level = 0
	attempts = 0
	errors_seen = []
	_saw_error = false
	_completing = false
	_step_started_ms = Time.get_ticks_msec()
	var s := current()
	if s.is_empty():
		return
	if panel:
		panel.show_step(i, steps.size(), txt(s.title), txt(s.ada), txt(s.goal))
	if s.has("spell"):
		GameState.set_spell(0, str(s.spell.name), str(s.spell.code))
	if s.has("template"):
		GameState.set_spell(0, GameState.grimoire[0].name if not GameState.grimoire[0].is_empty() else "Kouzlo", template_text(str(s.template)))
	_place_marker(s.get("marker", []))
	if s.has("spawn"):
		_spawned.clear()
		for sp in s.spawn:
			_spawned.append(game.spawn_enemy(str(sp.kind), Vector3(float(sp.pos[0]), 0.0, float(sp.pos[1]))))
	if s.has("hack"):
		_cast_training_spell.call_deferred()
	if s.has("predict") and panel:
		panel.show_predict(s.predict)
	if s.has("parsons") and panel:
		panel.show_parsons(s.parsons)
	if str(s.get("trigger", {}).get("type", "")) == "leave" and not "prologue_done" in GameState.flags:
		GameState.flags.append("prologue_done")
	step_changed.emit(i)


## Šablona bez značek okének: „[[3]]“ → „3“.
static func template_text(template: String) -> String:
	return RegEx.create_from_string("\\[\\[(.*?)\\]\\]").sub(template, "$1", true)


## Nastavení editoru pro aktuální krok: {template, variables} nebo {}.
func editor_config() -> Dictionary:
	var s := current()
	if s.is_empty() or not s.has("template"):
		return {}
	return {"template": str(s.template), "variables": bool(s.get("variables", false))}


func complete_step() -> void:
	if _completing or not active:
		return
	_completing = true
	var s := current()
	for id in s.get("codex", []):
		GameState.unlock_codex(id)
	for c in s.get("concepts", []):
		Knowledge.mark_familiar(c)
	_log_step(s)
	say(txt(s.get("done", "")))
	Audio.play_sfx("level_up", -10.0)
	step_completed.emit(step)
	if _marker and is_instance_valid(_marker):
		_marker.queue_free()
	_marker = null
	if str(s.get("trigger", {}).get("type", "")) == "leave":
		_finish()
		return
	if step + 1 < steps.size():
		enter_step(step + 1)


## Jméno závěrečného kouzla prologu v jazyce hry (data mají „name“ česky a „name_en“).
static func _spell_name(fs: Dictionary) -> String:
	return str(fs.name) if Loc.language == "cs" else str(fs.get("name_en", fs.name))


func _finish() -> void:
	active = false
	GameState.tutorial_step = -1
	if not "prologue_done" in GameState.flags:
		GameState.flags.append("prologue_done")
	var fs: Dictionary = data.get("final_spell", {})
	if not GameState.grimoire[0].ok and not fs.is_empty():
		GameState.set_spell(0, _spell_name(fs), str(fs.code))
	finished.emit()


func _on_continue() -> void:
	var s := current()
	if s.has("predict") and _completing == false and panel and panel.predict_answered:
		complete_step()


func _log_step(s: Dictionary) -> void:
	if not Settings.playtest_log:
		return
	var f := FileAccess.open(LOG_PATH, FileAccess.READ_WRITE if FileAccess.file_exists(LOG_PATH) else FileAccess.WRITE)
	if f == null:
		return
	f.seek_end()
	f.store_line(JSON.stringify({"time": Time.get_datetime_string_from_system(), "step": s.id,
		"seconds": (Time.get_ticks_msec() - _step_started_ms) / 1000.0, "attempts": attempts, "errors": errors_seen,
		"help_level": help_level}))


func _place_marker(pos: Array) -> void:
	if _marker and is_instance_valid(_marker):
		_marker.queue_free()
	_marker = null
	if pos.size() < 2 or game == null:
		return
	_marker = Node3D.new()
	_marker.name = "TutorialMarker"
	_marker.position = Vector3(float(pos[0]), 0.0, float(pos[1]))
	var light := OmniLight3D.new()
	light.light_color = Color("#ffd15c")
	light.light_energy = 2.2
	light.omni_range = 2.6
	light.position = Vector3(0, 1.2, 0)
	_marker.add_child(light)
	var mesh := MeshInstance3D.new()
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.42
	cyl.bottom_radius = 0.42
	cyl.height = 0.04
	mesh.mesh = cyl
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.albedo_color = Color(1.0, 0.82, 0.36, 0.55)
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mesh.material_override = mat
	mesh.position = Vector3(0, 0.03, 0)
	_marker.add_child(mesh)
	game.root3d.add_child(_marker)


func _progress() -> void:
	elapsed = 0.0
	if panel:
		panel.hide_help_offer()


# ---------------------------------------------------------------- události ze hry

func on_cast_result(_slot: int, r: Dictionary) -> void:
	if not active:
		return
	attempts += 1
	var trig: Dictionary = current().get("trigger", {})
	if trig.get("type", "") != "cast" or not r.get("ok", false):
		return
	var shots: Array = r.get("action_list", []).filter(func(a): return a.type == "shoot")
	if shots.is_empty():
		return
	if trig.has("min_power") and not shots.any(func(a): return int(a.args[2]) >= int(trig.min_power)):
		say(txt({"cs": "Koule je pořád malá – síla musí být aspoň %d." % int(trig.min_power), "en": "Still small – power must be at least %d." % int(trig.min_power)}))
		return
	if trig.has("element") and not shots.any(func(a): return int(a.args[0]) == int(trig.element)):
		var fire := "FIRE" if GameState.coding_language == "python" else "Fire"
		var ice := "ICE" if GameState.coding_language == "python" else "Ice"
		say(("Přepiš %s na %s a kouzlo ulož." if Loc.language == "cs" else "Change %s to %s and save.") % [fire, ice])
		return
	if trig.has("code_regex"):
		var code: String = GameState.grimoire[0].code
		if RegEx.create_from_string(str(trig.code_regex)).search(code) == null:
			say(txt({"cs": "Kouzlo funguje, ale krabičku sila v shoot ještě nepoužíváš.", "en": "Works, but shoot doesn't use the box sila yet."}))
			return
	_progress()
	complete_step()


func on_enemy_hit(enemy: Node, _dmg: int, _element: int) -> void:
	if not active:
		return
	var trig: Dictionary = current().get("trigger", {})
	if trig.get("type", "") == "hit" and str(enemy.get("kind")) == str(trig.get("kind", "")):
		_progress()
		complete_step()


func on_enemy_killed(enemy: Node) -> void:
	if not active:
		return
	if enemy in _spawned:
		_spawned.erase(enemy)
		_progress()
		if _spawned.is_empty() and current().get("trigger", {}).get("type", "") == "kill_spawned":
			complete_step()


func on_editor_compiled(r: Dictionary) -> void:
	if not active or game == null or not game.spell_editor.visible:
		return
	attempts += 1
	var trig: Dictionary = current().get("trigger", {})
	match str(trig.get("type", "")):
		"error_fixed":
			var diags: Array = game.spell_editor.code_panel.diagnostics()
			if diags.any(func(d): return str(d.code) == str(trig.code)):
				if not _saw_error:
					_saw_error = true
					errors_seen.append(str(trig.code))
					_progress()
					say(txt(current().get("on_error", "")))
			elif _saw_error and r.get("ok", false):
				complete_step()
		"compiled":
			if r.get("ok", false) and RegEx.create_from_string(str(trig.code_regex)).search(game.spell_editor.code_panel.get_code()) != null:
				_progress()
				complete_step()
		_:
			if not r.get("ok", false):
				for d in game.spell_editor.code_panel.diagnostics():
					if not str(d.code) in errors_seen:
						errors_seen.append(str(d.code))


func answer_predict(index: int) -> bool:
	var s := current()
	if not s.has("predict"):
		return false
	var p: Dictionary = s.predict
	var right := index == int(p.correct)
	say(txt(p.right if right else p.wrong))
	_progress()
	if panel:
		panel.predict_answered = true
		panel.show_continue()
	return right


## Výsledek skládačky: kód z řádků. Ověří se překladem a suchým během cast().
func submit_parsons(code: String) -> Dictionary:
	var s := current()
	attempts += 1
	var rt = GameState.code_runtime()
	var c: Dictionary = rt.compile(code, GameState.feature_flags(), GameState.language)
	if not c.ok or not rt.has_function(str(s.parsons.get("entry", "cast"))):
		var msg := txt({"cs": "Ještě to nedrží pohromadě – funkce se nedá přeložit. Zkontroluj pořadí a falešné řádky.",
			"en": "Not quite – it doesn't compile. Check the order and the fake lines."})
		for d in c.get("diagnostics", []):
			if d.severity == "error":
				msg += "\n" + str(d.message)
				errors_seen.append(str(d.code))
				break
		say(msg)
		return {"ok": false, "message": msg}
	var r := CodePanel.spell_trace(rt)
	if not r.ok:
		say(txt({"cs": "Přeloží se to, ale kouzlo spadne: ", "en": "It compiles, but fails: "}) + str(r.errors[0].message if not r.errors.is_empty() else r.error_kind))
		return {"ok": false}
	GameState.set_spell(0, str(s.parsons.get("spell_name", "Kouzlo")), code)
	_progress()
	complete_step()
	return {"ok": true}


func on_build_applied() -> void:
	if active and current().get("trigger", {}).get("type", "") == "build":
		_progress()
		complete_step()


## Portál z prologu do vesnice.
func on_leave() -> void:
	if active and current().get("trigger", {}).get("type", "") == "leave":
		complete_step()


# ---------------------------------------------------------------- krok 10: cvičný hack bez stresu

func _cast_training_spell() -> void:
	if game == null or not active:
		return
	var s := current()
	var def := BossSpellDef.load_def(str(s.hack))
	var ada := _ada_node()
	var p := BossProjectile.new()
	p.setup(def, ada if ada else game.player, game.player)
	p.position = (ada.global_position if ada else game.player.global_position + Vector3(0, 0, -3)) + Vector3(0, 1.6, 0)
	game.root3d.add_child(p)
	p.resolved.connect(_on_training_resolved)
	_hack_projectile = p
	# čas se zastaví úplně, bez limitu (DESIGN_ONBOARDING §3 krok 10)
	game.hack_system.start(p, true)


func _ada_node() -> Node3D:
	if game == null:
		return null
	for n in game.get_tree().get_nodes_in_group("npcs"):
		if n.get("npc_type") == "ada":
			return n
	return null


func _on_training_resolved(_p: BossProjectile, outcome: String) -> void:
	if not active or current().get("trigger", {}).get("type", "") != "hack_safe":
		return
	_hack_projectile = null
	if outcome in ["broken", "miss"]:
		_progress()
		complete_step()
	else:
		attempts += 1
		say(txt(current().get("on_fail", "")))
		var t := Timer.new()
		t.one_shot = true
		t.wait_time = 2.0
		t.timeout.connect(_cast_training_spell)
		t.timeout.connect(t.queue_free)
		game.add_child(t)
		t.start()


func training_projectile() -> BossProjectile:
	return _hack_projectile if _hack_projectile and is_instance_valid(_hack_projectile) else null

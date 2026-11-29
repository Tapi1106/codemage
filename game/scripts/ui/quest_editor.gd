class_name QuestEditor
extends GameWindow
## Kniha úkolu (DESIGN 2): zadání, editor, spuštění testů s výsledky (viditelné / skryté), nápovědy za runy,
## odevzdání s hvězdami. Typy: napiš / oprav / doplň / předpověz výstup / puzzle / hack.
## Stejné okno slouží pro zámky beden (open_function + on_solved).

var code_panel: CodePanel
var _story: Label
var _meta: Label
var _results: RichTextLabel
var _hints: RichTextLabel
var _answer: LineEdit
var _answer_box: VBoxContainer
var _code_view: CodeEdit
var _turn_in: Button
var _hint_btn: Button
var _run_btn: Button
var _program_console: VBoxContainer
var _program_input: TextEdit
var _program_output: TextEdit
var _program_status: Label
var _parsons: ParsonsPanel
var _choices_box: VBoxContainer
var _choice := -1
var _adaptive: RichTextLabel
var _help_timer: Timer
var on_challenge: Callable
var quest_id := ""
var qdef: Dictionary = {}
var on_solved: Callable
var last_result: Dictionary = {}


func _init() -> void:
	super("", "book", Vector2(1640, 960))
	_story = label("")
	_story.add_theme_color_override("font_color", UiTheme.TEXT)
	body.add_child(_story)
	_meta = label("")
	_meta.add_theme_color_override("font_color", UiTheme.ACCENT)
	body.add_child(_meta)
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 14)
	body.add_child(split)
	var left := VBoxContainer.new()
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	split.add_child(left)
	code_panel = CodePanel.new()
	code_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	code_panel.trace_provider = _quest_trace
	left.add_child(code_panel)
	_parsons = ParsonsPanel.new()
	_parsons.visible = false
	left.add_child(_parsons)
	# předpověz výstup: kód jen ke čtení + pole pro odpověď
	_answer_box = VBoxContainer.new()
	_answer_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_answer_box.visible = false
	left.add_child(_answer_box)
	_code_view = CodeEdit.new()
	_code_view.editable = false
	_code_view.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_code_view.syntax_highlighter = CppHighlighter.new()
	_code_view.gutters_draw_line_numbers = true
	_answer_box.add_child(_code_view)
	var al := label("Co se vypíše?" if Loc.language == "cs" else "What is printed?")
	al.add_theme_color_override("font_color", UiTheme.TEXT)
	_answer_box.add_child(al)
	_answer = LineEdit.new()
	_answer.placeholder_text = "výstup…"
	_answer_box.add_child(_answer)
	_choices_box = VBoxContainer.new()
	_answer_box.add_child(_choices_box)
	var right := VBoxContainer.new()
	right.custom_minimum_size = Vector2(520, 0)
	split.add_child(right)
	_results = RichTextLabel.new()
	_results.bbcode_enabled = true
	_results.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_results.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	_results.add_theme_color_override("default_color", UiTheme.INK)
	right.add_child(_results)
	_add_program_console(right)
	_hints = RichTextLabel.new()
	_hints.bbcode_enabled = true
	_hints.fit_content = true
	_hints.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	_hints.add_theme_color_override("default_color", UiTheme.INK)
	_hints.visible = false
	right.add_child(_hints)
	_adaptive = RichTextLabel.new()
	_adaptive.name = "Adaptive"
	_adaptive.bbcode_enabled = true
	_adaptive.fit_content = true
	_adaptive.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	_adaptive.add_theme_color_override("default_color", UiTheme.INK)
	_adaptive.visible = false
	_adaptive.meta_clicked.connect(_on_adaptive_meta)
	right.add_child(_adaptive)
	_help_timer = Timer.new()
	_help_timer.one_shot = true
	_help_timer.process_callback = Timer.TIMER_PROCESS_IDLE
	_help_timer.timeout.connect(_offer_timed_help)
	add_child(_help_timer)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 12)
	body.add_child(buttons)
	_run_btn = Button.new()
	_run_btn.text = Loc.t("ui.run_tests")
	_run_btn.pressed.connect(run_tests)
	buttons.add_child(_run_btn)
	_turn_in = Button.new()
	_turn_in.text = Loc.t("ui.turn_in")
	_turn_in.disabled = true
	_turn_in.pressed.connect(turn_in)
	buttons.add_child(_turn_in)
	_hint_btn = Button.new()
	_hint_btn.pressed.connect(take_hint)
	buttons.add_child(_hint_btn)


func _add_program_console(parent: VBoxContainer) -> void:
	var cs := Loc.language == "cs"
	_program_console = VBoxContainer.new()
	_program_console.visible = false
	resized.connect(_resize_quest_panel)
	parent.add_child(_program_console)
	_program_console.add_child(label("Vstup (stdin)" if cs else "Input (stdin)"))
	_program_input = TextEdit.new()
	_program_input.placeholder_text = "Např. 3 4" if cs else "E.g. 3 4"
	_program_input.custom_minimum_size.y = 70
	_program_console.add_child(_program_input)
	var run := Button.new()
	run.text = "Spustit program" if cs else "Run program"
	run.pressed.connect(run_program)
	_program_console.add_child(run)
	_program_console.add_child(label("Výstup (stdout)" if cs else "Output (stdout)"))
	_program_output = TextEdit.new()
	_program_output.editable = false
	_program_output.add_theme_font_override("font", UiTheme.font())
	_program_output.add_theme_color_override("font_readonly_color", UiTheme.TEXT)
	_program_output.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	_program_output.custom_minimum_size.y = 96
	_program_console.add_child(_program_output)
	_program_status = label("")
	_program_console.add_child(_program_status)


func run_program() -> Dictionary:
	if qdef.get("type") != "program":
		return {}
	var rt := CppLiteRuntime.new()
	var c := rt.compile(current_code(), Quests.flags_for(qdef), GameState.language)
	_program_output.text = ""
	_program_status.text = ""
	if not c.ok:
		for d in c.diagnostics:
			if d.severity == "error":
				_program_status.text = "%d:%d  %s" % [d.line, d.col, d.message]
				break
		return {"ok": false}
	var r := Quests.run_program(qdef, rt, _program_input.text)
	_program_output.text = r.output
	if not r.ok:
		_program_status.text = Quests.program_error(r)
	return r


func open_quest(id: String) -> void:
	quest_id = id
	var q: Dictionary = Quests.defs[id]
	_open(q, Quests.title(id), Quests.story(id), Quests.solutions.get(id, q.get("starter_code", "")))


## Zámek bedny: {entry, phase, template, tests, desc_*}.
func open_function(title: String, desc: String, fdef: Dictionary, code: String) -> void:
	quest_id = ""
	var q := {"id": "", "type": "write_function", "entry": fdef.entry, "phase": int(fdef.get("phase", 1)),
		"starter_code": fdef.template, "tests": fdef.tests, "constraints": {}}
	_open(q, title, desc, code)


## Výzva z nástěnky (DESIGN_ONBOARDING §7): stejné okno, odměna přes Knowledge.
func open_challenge(ch: Dictionary) -> void:
	quest_id = ""
	on_challenge = func(): Knowledge.on_challenge_completed(ch)
	_open(ch, str(ch.title), str(ch.story), str(ch.starter_code))


func _open(q: Dictionary, title: String, story: String, code: String) -> void:
	qdef = q
	last_result = {}
	title_label.text = title
	_story.text = story
	_meta.text = _meta_line(q)
	var predict: bool = q.type == "predict_output"
	var parsons: bool = q.type == "parsons"
	code_panel.visible = not predict and not parsons
	_parsons.visible = parsons
	_answer_box.visible = predict
	_program_console.visible = q.type == "program"
	_resize_quest_panel()
	_program_input.text = ""
	_program_output.text = ""
	_program_status.text = ""
	_run_btn.text = ("Spustit ukázku" if Loc.language == "cs" else "Run the demo") if q.type == "demo" else Loc.t("ui.run_tests")
	_adaptive.visible = false
	code_panel.original_code = str(q.get("starter_code", "")) if q.type in ["fix_bug", "modify", "hack"] else ""
	code_panel.history.clear()
	var wait := float(Settings.mode().get("help_after", 0))
	if wait > 0.0 and quest_id != "":
		_help_timer.start(wait)
	if parsons:
		_parsons.setup(q.lines, q.get("distractors", []), hash(q.id) % 1000)
	elif predict:
		_code_view.text = q.code
		_answer.text = str(Quests.solutions.get(quest_id, "")) if quest_id != "" else ""
		_answer.visible = not q.has("choices")
		for c in _choices_box.get_children():
			c.queue_free()
		_choice = -1
		if q.has("choices"):
			var group := ButtonGroup.new()
			for i in q.choices.size():
				var b := CheckBox.new()
				b.name = "Choice%d" % i
				b.button_group = group
				b.text = str(q.choices[i]).replace("\n", " / ")
				b.toggled.connect(func(on): if on: _choice = i)
				_choices_box.add_child(b)
	else:
		code_panel.flags = Quests.flags_for(q)
		code_panel.entry_function = q.entry
		code_panel.statement_limit = int(q.get("constraints", {}).get("max_statements", -1))
		code_panel.locked_lines = []
		if q.type == "hack":
			var lines: PackedStringArray = str(q.starter_code).split("\n")
			for i in lines.size():
				if not lines[i].contains("[EDIT]"):
					code_panel.locked_lines.append(i)
		code_panel.set_code(code)
		code_panel.set_variables_visible(q.type not in ["hack", "program"])
		code_panel.refresh_palette()
	_results.text = "[color=#6b3a2e]%s[/color]" % ("Spusť testy – každý řádek je jeden testovací případ. Skryté testy uvidíš jen jako číslo." if Loc.language == "cs" else "Run the tests – each row is one test case. Hidden tests show only as a number.")
	_turn_in.disabled = true
	_refresh_hints()
	open()
	if predict:
		_answer.grab_focus()
	else:
		code_panel.editor.grab_focus()


func _resize_quest_panel() -> void:
	var target := win_size
	if qdef.get("type") == "program":
		var available_size := get_viewport_rect().size - Vector2(36, 36)
		target = target.min(available_size)
	Hud.place(panel, Control.PRESET_CENTER, -target / 2.0, target)


func _meta_line(q: Dictionary) -> String:
	var parts: Array = []
	var type_names := {"write_function": "Napiš funkci", "fix_bug": "Oprav chybu", "fill_blanks": "Doplň kód",
		"predict_output": "Předpověz výstup", "puzzle": "Puzzle", "hack": "Hack", "combat": "Bojová výzva",
		"parsons": "Seřaď řádky", "demo": "Ukázka", "modify": "Uprav kód", "program": "Napiš program" if Loc.language == "cs" else "Write a program"}
	parts.append(type_names.get(q.type, q.type))
	if q.has("signature"):
		parts.append(q.signature)
	var c: Dictionary = q.get("constraints", {})
	if c.has("max_statements"):
		parts.append("max. %d příkazů" % int(c.max_statements))
	if c.has("max_changes"):
		parts.append("max. %d úprav" % int(c.max_changes))
	if q.has("hack_points"):
		parts.append("%d Hack Points" % int(q.hack_points))
	for f in c.get("forbidden", []):
		parts.append("zakázáno: " + {"loops": "cykly", "conditions": "podmínky"}.get(f, f))
	for f in c.get("must_use", []):
		parts.append("použij: " + {"loops": "cyklus", "conditions": "podmínku"}.get(f, f))
	if q.get("stars", {}).has("statements_le"):
		parts.append("★★★ za ≤ %d příkazů" % int(q.stars.statements_le))
	return "  ·  ".join(parts)


func current_code() -> String:
	match qdef.get("type", ""):
		"predict_output":
			if qdef.has("choices"):
				return str(qdef.choices[_choice]).replace("\\n", "\n") if _choice >= 0 else ""
			return _answer.text
		"parsons": return _parsons.code()
	return code_panel.get_code()


## Skriptovaný hráč / testy: vyber odpověď z možností.
func choose(index: int) -> void:
	_choice = index
	var b: CheckBox = _choices_box.get_node_or_null("Choice%d" % index)
	if b:
		b.button_pressed = true


func parsons_panel() -> ParsonsPanel:
	return _parsons


## Panel proměnných v knize úkolu: běh s argumenty prvního viditelného testu.
func _quest_trace(rt: CppLiteRuntime) -> Dictionary:
	if qdef.is_empty() or not qdef.has("entry"):
		return {}
	var args: Array = []
	for t in qdef.get("tests", []):
		if t.get("visible", true):
			args = t.get("args", [])
			break
	rt.set_host(func(_fn, _a): return null)
	return rt.run(str(qdef.entry), args, {"max_steps": 20000, "trace": true, "max_trace": 200})


func run_tests() -> Dictionary:
	if qdef.get("type", "") not in ["predict_output", "parsons"]:
		code_panel.remember()
	var r: Dictionary = Quests.evaluate(quest_id, current_code()) if quest_id != "" else Quests.evaluate_def(qdef, current_code())
	last_result = r
	if not r.passed and quest_id != "":
		Quests.note_test_failure(quest_id)
	_results.text = format_results(r)
	_turn_in.disabled = not r.passed
	if r.passed:
		_help_timer.stop()
	_refresh_adaptive()
	return r


## Adaptivní pomoc: po 3 neúspěších nápověda zdarma, po 5 podobný vyřešený příklad.
func _refresh_adaptive() -> void:
	if quest_id == "":
		_adaptive.visible = false
		return
	match Quests.adaptive_offer(quest_id):
		"hint":
			_adaptive.text = "[b]Nedaří se?[/b] To je normální. [url=hint][color=#7a1f2b]Ukaž první nápovědu (zdarma)[/color][/url]"
			_adaptive.visible = true
		"example":
			var sim: Dictionary = qdef.similar
			_adaptive.text = "[b]Podobný příklad[/b] – jiná úloha, stejný princip:\n%s\n[code]%s[/code]\n[i]%s[/i]" % [
				Tutorial.txt(sim.title), str(sim.code).replace("[", "[lb]"), Tutorial.txt(sim.explain)]
			_adaptive.visible = true
		_:
			_adaptive.visible = false


func _on_adaptive_meta(meta) -> void:
	if str(meta) == "hint" and quest_id != "":
		Quests.reveal_free_hint(quest_id)
		_refresh_hints()
		_adaptive.visible = false


## Režim Učeň: 90 s bez úspěchu → nabídka pomoci.
func _offer_timed_help() -> void:
	if not visible or quest_id == "" or last_result.get("passed", false):
		return
	_adaptive.text = "[b]Potřebuješ pomoct?[/b] [url=hint][color=#7a1f2b]Ukaž nápovědu[/color][/url]  ·  Najeď myší na slova v kódu – každé má vysvětlení."
	_adaptive.visible = true


## Výsledky pro hráče: viditelné testy se vstupem, očekávanou a skutečnou hodnotou, skryté jen číslo + kategorie.
func format_results(r: Dictionary) -> String:
	var lines: Array[String] = []
	if not r.compile_errors.is_empty():
		lines.append("[color=#7a1f2b][b]Kód se nezkompiloval:[/b][/color]")
		for d in r.compile_errors:
			lines.append("řádek %d: %s" % [d.line, str(d.message).replace("[", "[lb]")])
	for v in r.violations:
		lines.append("[color=#7a1f2b]⚠ %s[/color]" % v)
	if qdef.type == "demo":
		for t in r.results:
			lines.append("[b]Výstup:[/b]\n[code]%s[/code]" % str(t.actual).replace("[", "[lb]"))
		lines.append("\n[color=#2f6b3a]Ukázka proběhla. Zkus v kódu něco změnit a spustit znovu – pak odevzdej.[/color]")
		return "\n".join(lines)
	var entry: String = qdef.get("entry", "")
	for t in r.results:
		var ok: bool = t.passed
		var mark := "[color=#2f6b3a]✓[/color]" if ok else "[color=#7a1f2b]✗[/color]"
		if qdef.type == "predict_output":
			lines.append("%s tvoje odpověď: „%s“%s" % [mark, t.actual, "" if ok else "  – zkus kód projít řádek po řádku"])
		elif qdef.type == "hack":
			lines.append("%s %s  (cíl: %s)" % [mark, t.actual, t.expect])
		elif t.visible and qdef.type == "program":
			lines.append("%s stdin: [code]%s[/code]\nstdout: [code]%s[/code]" % [
				mark, str(t.input).c_escape().replace("[", "[lb]"), str(t.actual).c_escape().replace("[", "[lb]")])
			if not ok:
				lines.append(("Očekáváno: " if Loc.language == "cs" else "Expected: ") + "[code]%s[/code]" % str(t.expect).c_escape().replace("[", "[lb]"))
				if not t.message.is_empty():
					lines.append(str(t.message).replace("[", "[lb]"))
		elif t.visible:
			var call := "%s(%s)" % [entry, ", ".join(t.args.map(func(a): return _fmt(a)))]
			if ok:
				lines.append("%s %s → %s" % [mark, call, _fmt(t.actual)])
			else:
				lines.append("%s %s: čekáno [b]%s[/b], vráceno [b]%s[/b]" % [mark, call, _fmt(t.expect), _fmt(t.actual)])
		else:
			if ok:
				lines.append("%s skrytý test č. %d" % [mark, t.index])
			else:
				var cat: String = t.category if bool(Settings.mode().get("hidden_test_categories", true)) else ""
				lines.append("%s skrytý test č. %d selhal%s" % [mark, t.index, (" (%s)" % cat) if cat != "" else ""])
	if not r.passed and qdef.type not in ["predict_output", "hack", "demo", "program"]:
		for m in EditorHelp.test_mistakes(current_code(), r):
			lines.append("[color=#1d3b2a]Tip: %s[/color]" % m)
	if r.has("statements") and int(r.statements) > 0:
		lines.append("\n[color=#6b3a2e]Příkazů: %d[/color]" % int(r.statements))
	if r.passed:
		var preview := Quests.compute_stars(quest_id, r) if quest_id != "" else 1
		lines.append("\n[color=#2f6b3a][b]Všechny testy prošly![/b][/color]  %s" % ("★".repeat(preview) + "☆".repeat(3 - preview)))
	return "\n".join(lines)


## Čísla z JSONu jsou float – celá čísla vypisuj bez „.0“.
static func _fmt(v) -> String:
	if typeof(v) == TYPE_FLOAT and is_equal_approx(v, round(v)) and absf(v) < 1e9:
		return str(int(v))
	if typeof(v) == TYPE_DICTIONARY:
		return "{" + ", ".join(v.keys().map(func(k): return "%s: %s" % [k, _fmt(v[k])])) + "}"
	if typeof(v) == TYPE_STRING:
		return "\"%s\"" % v
	return str(v).replace("[", "[lb]")


func take_hint() -> String:
	if quest_id == "":
		return ""
	var text := Quests.reveal_hint(quest_id)
	if text == "":
		Audio.play_sfx("error", -6.0)
	_refresh_hints()
	return text


func _refresh_hints() -> void:
	if quest_id == "" or Quests.defs[quest_id].get("hints", []).is_empty():
		_hint_btn.visible = false
		_hints.visible = false
		return
	_hint_btn.visible = true
	var level := int(Quests.hint_level.get(quest_id, 0))
	var total: int = Quests.defs[quest_id].hints.size()
	if level >= total:
		_hint_btn.disabled = true
		_hint_btn.text = "Nápovědy vyčerpány"
	else:
		var cost := Quests.hint_cost(level + 1)
		_hint_btn.disabled = GameState.hint_runes < cost
		_hint_btn.text = "Nápověda %d/%d (%s)  · runy: %d" % [level + 1, total, "zdarma" if cost == 0 else "%d runa" % cost if cost == 1 else "%d runy" % cost, GameState.hint_runes]
	var shown := Quests.revealed_hints(quest_id)
	_hints.visible = not shown.is_empty()
	var lines: Array = []
	for i in shown.size():
		lines.append("[b]%d.[/b] %s" % [i + 1, str(shown[i]).replace("[", "[lb]")])
	if level >= 3:
		lines.append("[i][color=#7a1f2b]Částečné řešení: max. 1★.[/color][/i]")
	_hints.text = "\n".join(lines)


func turn_in() -> bool:
	if quest_id != "":
		var r := Quests.submit(quest_id, current_code())
		last_result = r
		_results.text = format_results(r)
		if not r.passed:
			return false
	else:
		var r := run_tests()
		if not r.passed:
			return false
	if on_solved.is_valid():
		on_solved.call()
		on_solved = Callable()
	if on_challenge.is_valid():
		on_challenge.call()
		on_challenge = Callable()
	quest_id = ""
	close()
	return true

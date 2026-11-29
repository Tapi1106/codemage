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
	left.add_child(code_panel)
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
	var right := VBoxContainer.new()
	right.custom_minimum_size = Vector2(520, 0)
	split.add_child(right)
	_results = RichTextLabel.new()
	_results.bbcode_enabled = true
	_results.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_results.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	_results.add_theme_color_override("default_color", UiTheme.INK)
	right.add_child(_results)
	_hints = RichTextLabel.new()
	_hints.bbcode_enabled = true
	_hints.fit_content = true
	_hints.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	_hints.add_theme_color_override("default_color", UiTheme.INK)
	_hints.visible = false
	right.add_child(_hints)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 12)
	body.add_child(buttons)
	var run := Button.new()
	run.text = Loc.t("ui.run_tests")
	run.pressed.connect(run_tests)
	buttons.add_child(run)
	_turn_in = Button.new()
	_turn_in.text = Loc.t("ui.turn_in")
	_turn_in.disabled = true
	_turn_in.pressed.connect(turn_in)
	buttons.add_child(_turn_in)
	_hint_btn = Button.new()
	_hint_btn.pressed.connect(take_hint)
	buttons.add_child(_hint_btn)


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


func _open(q: Dictionary, title: String, story: String, code: String) -> void:
	qdef = q
	last_result = {}
	title_label.text = title
	_story.text = story
	_meta.text = _meta_line(q)
	var predict: bool = q.type == "predict_output"
	code_panel.visible = not predict
	_answer_box.visible = predict
	if predict:
		_code_view.text = q.code
		_answer.text = str(Quests.solutions.get(quest_id, "")) if quest_id != "" else ""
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
	_results.text = "[color=#6b3a2e]%s[/color]" % ("Spusť testy – každý řádek je jeden testovací případ. Skryté testy uvidíš jen jako číslo." if Loc.language == "cs" else "Run the tests – each row is one test case. Hidden tests show only as a number.")
	_turn_in.disabled = true
	_refresh_hints()
	open()
	if predict:
		_answer.grab_focus()
	else:
		code_panel.editor.grab_focus()


func _meta_line(q: Dictionary) -> String:
	var parts: Array = []
	var type_names := {"write_function": "Napiš funkci", "fix_bug": "Oprav chybu", "fill_blanks": "Doplň kód",
		"predict_output": "Předpověz výstup", "puzzle": "Puzzle", "hack": "Hack", "combat": "Bojová výzva"}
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
	return _answer.text if qdef.get("type", "") == "predict_output" else code_panel.get_code()


func run_tests() -> Dictionary:
	var r: Dictionary = Quests.evaluate(quest_id, current_code()) if quest_id != "" else Quests.evaluate_def(qdef, current_code())
	last_result = r
	_results.text = format_results(r)
	_turn_in.disabled = not r.passed
	return r


## Výsledky pro hráče: viditelné testy se vstupem, očekávanou a skutečnou hodnotou, skryté jen číslo + kategorie.
func format_results(r: Dictionary) -> String:
	var lines: Array[String] = []
	if not r.compile_errors.is_empty():
		lines.append("[color=#7a1f2b][b]Kód se nezkompiloval:[/b][/color]")
		for d in r.compile_errors:
			lines.append("řádek %d: %s" % [d.line, str(d.message).replace("[", "[lb]")])
	for v in r.violations:
		lines.append("[color=#7a1f2b]⚠ %s[/color]" % v)
	var entry: String = qdef.get("entry", "")
	for t in r.results:
		var ok: bool = t.passed
		var mark := "[color=#2f6b3a]✓[/color]" if ok else "[color=#7a1f2b]✗[/color]"
		if qdef.type == "predict_output":
			lines.append("%s tvoje odpověď: „%s“%s" % [mark, t.actual, "" if ok else "  – zkus kód projít řádek po řádku"])
		elif qdef.type == "hack":
			lines.append("%s %s  (cíl: %s)" % [mark, t.actual, t.expect])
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
				lines.append("%s skrytý test č. %d selhal%s" % [mark, t.index, (" (%s)" % t.category) if t.category != "" else ""])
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
	quest_id = ""
	close()
	return true

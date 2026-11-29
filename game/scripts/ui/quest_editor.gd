class_name QuestEditor
extends GameWindow
## Kniha úkolu „napiš funkci“: zadání, editor, spuštění testů s tabulkou výsledků, odevzdání.
## Stejné okno slouží pro zámky beden (on_solved callback).

var code_panel: CodePanel
var _desc: Label
var _results: RichTextLabel
var _turn_in: Button
var quest_id := ""
var fdef: Dictionary = {}
var on_solved: Callable


func _init() -> void:
	super("", "book", Vector2(1500, 900))
	_desc = label("")
	_desc.add_theme_color_override("font_color", UiTheme.TEXT)
	body.add_child(_desc)
	var split := HBoxContainer.new()
	split.size_flags_vertical = Control.SIZE_EXPAND_FILL
	split.add_theme_constant_override("separation", 14)
	body.add_child(split)
	code_panel = CodePanel.new()
	code_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	split.add_child(code_panel)
	_results = RichTextLabel.new()
	_results.bbcode_enabled = true
	_results.custom_minimum_size = Vector2(440, 0)
	_results.add_theme_stylebox_override("normal", UiTheme.parchment_style())
	_results.add_theme_color_override("default_color", UiTheme.INK)
	split.add_child(_results)
	var buttons := HBoxContainer.new()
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


func open_quest(id: String) -> void:
	quest_id = id
	var q: Dictionary = Quests.defs[id]
	open_function(Loc.pick(q, "title"), Loc.pick(q, "desc"), q.function, Quests.solutions.get(id, q.function.template))


func open_function(title: String, desc: String, p_fdef: Dictionary, code: String) -> void:
	fdef = p_fdef
	title_label.text = title
	_desc.text = desc
	code_panel.flags = {"phase": int(fdef.get("phase", GameState.language_phase))}
	code_panel.entry_function = fdef.entry
	code_panel.statement_limit = -1
	code_panel.set_code(code)
	_results.text = "[color=#6b3a2e]%s[/color]" % ("Spusť testy – každý řádek je jeden testovací případ." if Loc.language == "cs" else "Run the tests – each row is one test case.")
	_turn_in.disabled = true
	open()
	code_panel.editor.grab_focus()


func run_tests() -> Dictionary:
	var r := Quests.test_function(fdef, code_panel.get_code())
	if quest_id != "":
		Quests.solutions[quest_id] = code_panel.get_code()
	var lines: Array[String] = []
	if not r.compile_errors.is_empty():
		lines.append("[color=#7a1f2b]Kód se nezkompiloval:[/color]")
		for d in r.compile_errors:
			lines.append("řádek %d: %s" % [d.line, d.message])
	for t in r.results:
		var mark := "[color=#2f6b3a]✓[/color]" if t.pass else "[color=#7a1f2b]×[/color]"
		lines.append("%s %s(%s) → %s   (čeká se %s)" % [mark, fdef.entry, ", ".join(t.args.map(func(a): return _fmt(a))), _fmt(t.got), _fmt(t.expect)])
	if r.ok:
		lines.append("\n[color=#2f6b3a]Všechny testy prošly![/color]")
	_results.text = "\n".join(lines)
	_turn_in.disabled = not r.ok
	return r


## Čísla z JSONu jsou float – celá čísla vypisuj bez „.0“.
static func _fmt(v) -> String:
	if typeof(v) == TYPE_FLOAT and is_equal_approx(v, round(v)) and absf(v) < 1e9:
		return str(int(v))
	if typeof(v) == TYPE_DICTIONARY:
		return "{" + ", ".join(v.keys().map(func(k): return "%s: %s" % [k, _fmt(v[k])])) + "}"
	return str(v)


func turn_in() -> bool:
	var r := run_tests()
	if not r.ok:
		return false
	if quest_id != "":
		Quests.submit_solution(quest_id, code_panel.get_code())
	if on_solved.is_valid():
		on_solved.call()
		on_solved = Callable()
	quest_id = ""
	close()
	return true

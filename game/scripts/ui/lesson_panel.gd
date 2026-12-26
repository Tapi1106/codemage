class_name LessonPanel
extends PanelContainer
## D-155: minilekce před úkolem. Postava, která úkol zadává, vysvětlí nový pojem ve 2–3 větách, hráč si
## v živém příkladu změní číslo a hned vidí výsledek, pak odpoví na jednu rychlou otázku. Teprve potom úkol.
## Program 2. dějství se jen ukáže s výstupem. Obsah roluje, tlačítka zůstávají dole vždy vidět.

signal finished

var concepts: Array = []
var index := 0
var speaker := ""
var answered := false
var _title: Label
var _text: RichTextLabel
var _code: CodeEdit
var _scroll: ScrollContainer
var _try_label: Label
var _value: SpinBox
var _result: RichTextLabel
var _note: Label
var _mistake: RichTextLabel
var _question: Label
var _options: HFlowContainer
var _feedback: RichTextLabel
var _next: Button


func _init() -> void:
	name = "LessonPanel"
	visible = false
	mouse_filter = Control.MOUSE_FILTER_STOP
	add_theme_stylebox_override("panel", UiTheme.parchment_style())
	var margin := MarginContainer.new()
	for side in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + side, 12)
	add_child(margin)
	var outer := VBoxContainer.new()
	outer.add_theme_constant_override("separation", 12)
	margin.add_child(outer)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.follow_focus = true
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	outer.add_child(_scroll)
	var box := VBoxContainer.new()
	box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_theme_constant_override("separation", 12)
	_scroll.add_child(box)
	_title = Label.new()
	_title.add_theme_font_size_override("font_size", UiTheme.TITLE_SIZE)
	_title.add_theme_color_override("font_color", Color("#7a1f2b"))
	box.add_child(_title)
	_text = _rich(22)
	box.add_child(_text)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 20)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(row)
	_code = CodeEdit.new()
	_code.editable = false
	_code.custom_minimum_size = Vector2(340, 200)
	_code.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
	_code.scroll_fit_content_height = true
	_code.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_code.syntax_highlighter = LanguageHighlighter.new(CodeLanguage.current())
	_code.gutters_draw_line_numbers = true
	_code.add_theme_font_size_override("font_size", Settings.editor_font_size)
	var dark := StyleBoxFlat.new()
	dark.bg_color = Color("#1d1a2e")
	dark.set_corner_radius_all(6)
	dark.content_margin_left = 10
	dark.content_margin_top = 8
	for st in ["normal", "read_only", "focus"]:
		_code.add_theme_stylebox_override(st, dark)
	_code.add_theme_color_override("font_readonly_color", Color("#e8e2f4"))
	row.add_child(_code)
	var side := VBoxContainer.new()
	side.custom_minimum_size = Vector2(300, 0)
	side.add_theme_constant_override("separation", 10)
	row.add_child(side)
	_try_label = Label.new()
	_try_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_try_label.add_theme_color_override("font_color", UiTheme.INK)
	side.add_child(_try_label)
	_value = SpinBox.new()
	_value.min_value = -50
	_value.max_value = 100
	_value.custom_minimum_size = Vector2(200, 52)
	_value.value_changed.connect(func(_v): _run())
	side.add_child(_value)
	_result = _rich(33)
	side.add_child(_result)
	_note = Label.new()
	_note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_note.add_theme_color_override("font_color", Color("#5b4a33"))
	side.add_child(_note)
	_mistake = _rich(22)
	box.add_child(_mistake)
	_question = Label.new()
	_question.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_question.add_theme_color_override("font_color", UiTheme.INK)
	box.add_child(_question)
	_options = HFlowContainer.new()
	_options.add_theme_constant_override("h_separation", 12)
	_options.add_theme_constant_override("v_separation", 6)
	box.add_child(_options)
	_feedback = _rich(22)
	box.add_child(_feedback)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 14)
	outer.add_child(buttons)
	var skip := Button.new()
	skip.text = "Přeskočit lekci" if Loc.language == "cs" else "Skip lesson"
	skip.flat = true
	skip.add_theme_color_override("font_color", Color(UiTheme.INK, 0.8))
	skip.add_theme_color_override("font_hover_color", Color("#7a1f2b"))
	skip.pressed.connect(finish)
	buttons.add_child(skip)
	var space := Control.new()
	space.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	buttons.add_child(space)
	_next = UiTheme.make_primary(Button.new())
	_next.custom_minimum_size = Vector2(320, 52)
	_next.pressed.connect(next)
	buttons.add_child(_next)


func _rich(size: int) -> RichTextLabel:
	var r := RichTextLabel.new()
	r.add_theme_stylebox_override("normal", StyleBoxEmpty.new())
	r.bbcode_enabled = true
	r.fit_content = true
	r.scroll_active = false
	r.add_theme_color_override("default_color", UiTheme.INK)
	r.add_theme_font_size_override("normal_font_size", size)
	r.add_theme_font_size_override("bold_font_size", size)
	return r


## Spustí lekce pro dané pojmy. speaker = kdo vysvětluje (zadavatel úkolu).
func start(new_concepts: Array, who: String) -> void:
	concepts = new_concepts
	speaker = who
	index = 0
	visible = true
	_show()


func current() -> String:
	return str(concepts[index]) if index < concepts.size() else ""


func _show() -> void:
	var c := current()
	var l := Lessons.lesson(c)
	Lessons.mark_seen(c)
	answered = false
	var cs := Loc.language == "cs"
	_title.text = ("Nový pojem: %s" if cs else "New concept: %s") % Knowledge.name_of(c) + ("  (%d/%d)" % [index + 1, concepts.size()] if concepts.size() > 1 else "")
	var who := ("[b]%s:[/b] " % speaker) if speaker != "" else ""
	_text.text = who + Lessons.txt(l.text).replace("[", "[lb]")
	var ex: Dictionary = l.example
	var live := Lessons.is_live(c)
	_value.visible = live
	if live:
		_value.set_value_no_signal(float(ex.start))
		_try_label.text = "Zkus změnit číslo:" if cs else "Try changing the number:"
	else:
		_try_label.text = "Program pro skutečný kompilátor." if cs else "A program for a real compiler."
		if ex.has("stdin"):
			_try_label.text += ("\nVstup: " if cs else "\nInput: ") + str(ex.stdin).strip_edges()
	_note.text = Lessons.txt(ex.note)
	_mistake.text = ("[b]Častá chyba:[/b] " if cs else "[b]Common mistake:[/b] ") + Lessons.txt(l.mistake).replace("[", "[lb]")
	_scroll.scroll_vertical = 0
	_run()
	var q: Dictionary = l.question
	_question.text = ("Rychlá otázka: " if Loc.language == "cs" else "Quick question: ") + Lessons.txt(q.q)
	for o in _options.get_children():
		o.queue_free()
	for i in q.options.size():
		var b := Button.new()
		b.text = Lessons.txt(q.options[i])
		b.custom_minimum_size = Vector2(150, 52)
		b.pressed.connect(answer.bind(i))
		_options.add_child(b)
	_feedback.text = ""
	_next.text = (("Další pojem →" if cs else "Next concept →") if index + 1 < concepts.size() else ("Do úkolu →" if cs else "To the task →"))


func _run() -> void:
	var c := current()
	if c == "":
		return
	var ex: Dictionary = Lessons.lesson(c).example
	var v := int(_value.value)
	_code.text = str(ex.code).replace("{v}", str(v))
	var r := Lessons.run_example(c, v)
	var cs := Loc.language == "cs"
	if r.ok:
		_result.text = ("[b]Výsledek:[/b] [color=#2f6b3a]%s[/color]" if cs else "[b]Result:[/b] [color=#2f6b3a]%s[/color]") % str(r.text).replace("[", "[lb]")
	else:
		_result.text = "[color=#7a1f2b]%s[/color]" % str(r.text).replace("[", "[lb]")


## Odpověď na rychlou otázku – vysvětlení se ukáže vždy, správně i špatně.
func answer(i: int) -> bool:
	var q: Dictionary = Lessons.lesson(current()).question
	var ok := i == int(q.correct)
	answered = true
	var cs := Loc.language == "cs"
	var why := Lessons.txt(q.why).replace("[", "[lb]")
	if ok:
		_feedback.text = ("[color=#2f6b3a][b]Správně![/b][/color] " if cs else "[color=#2f6b3a][b]Right![/b][/color] ") + why
		Audio.play_sfx("tests_pass", -8.0)
	else:
		_feedback.text = ("[color=#7a1f2b][b]Skoro.[/b][/color] Správně je „%s“. " if cs else "[color=#7a1f2b][b]Almost.[/b][/color] It is “%s”. ") % Lessons.txt(q.options[int(q.correct)]) + why
	return ok


func next() -> void:
	index += 1
	if index >= concepts.size():
		finish()
	else:
		_show()


func finish() -> void:
	for c in concepts:
		Lessons.mark_seen(str(c))
	visible = false
	finished.emit()

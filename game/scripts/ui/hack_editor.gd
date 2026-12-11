class_name HackEditor
extends Control
## Editor hackování kouzla bosse. Čas běží v REÁLNÉM čase (hra je zpomalená na 5 %).

var hack_system: HackSystem
var code_panel: CodePanel
var _def: BossSpellDef
var _title: Label
var _timer_bar: ProgressBar
var _points: Label
var _hint: Label
var _deadline_ms := 0
var _limit_s := 20.0
var _open := false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	theme = UiTheme.get_theme()
	visible = false
	var dim := ColorRect.new()
	dim.color = Color(0.23, 0.12, 0.31, 0.45)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)

	var panel := PanelContainer.new()
	var book := UiTheme.book_style()
	book.modulate_color = Color(0.75, 0.6, 1.0)
	panel.add_theme_stylebox_override("panel", book)
	Hud.place(panel, Control.PRESET_CENTER, Vector2(-520, -360), Vector2(1040, 720))
	add_child(panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	panel.add_child(v)

	_title = Label.new()
	_title.add_theme_color_override("font_color", UiTheme.HACK)
	v.add_child(_title)
	_timer_bar = ProgressBar.new()
	_timer_bar.show_percentage = false
	_timer_bar.custom_minimum_size = Vector2(0, 14)
	_timer_bar.add_theme_stylebox_override("fill", UiTheme.bar_fill(UiTheme.HACK))
	v.add_child(_timer_bar)
	_points = Label.new()
	v.add_child(_points)
	code_panel = CodePanel.new()
	code_panel.palette_enabled = false
	code_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	code_panel.compiled.connect(_on_compiled)
	v.add_child(code_panel)
	_hint = Label.new()
	_hint.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_hint.add_theme_color_override("font_color", UiTheme.DIM)
	v.add_child(_hint)
	var buttons := HBoxContainer.new()
	v.add_child(buttons)
	var ok := Button.new()
	ok.text = "Potvrdit hack (Ctrl+Enter)"
	ok.pressed.connect(submit)
	buttons.add_child(ok)
	var cancel := Button.new()
	cancel.text = "Vzdát (Esc)"
	cancel.pressed.connect(func(): _end("abort"))
	buttons.add_child(cancel)


func open_session(def: BossSpellDef, code: String, time_limit: float) -> void:
	_def = def
	_open = true
	visible = true
	_limit_s = time_limit
	_deadline_ms = Time.get_ticks_msec() + int(time_limit * 1000.0) if time_limit > 0.0 else 0
	_title.text = "HACK ▸ %s%s" % [def.display_name(), "   (čas stojí – bez limitu)" if time_limit <= 0.0 else ""]
	if GameState.coding_language == "python" and not def.python_mode:
		_title.text += " · C++"
	_hint.text = str(def.meta.get("hint", ""))
	code_panel.python_mode = def.python_mode
	code_panel.flags = def.flags()
	code_panel.entry_function = def.entry
	code_panel.locked_lines = def.locked_lines()
	code_panel.set_code(code)
	code_panel.original_code = code
	code_panel.compile_now()
	code_panel.editor.grab_focus()
	var first: int = def.editable_lines[0] if not def.editable_lines.is_empty() else 0
	code_panel.editor.set_caret_line(first)
	code_panel.editor.set_caret_column(code_panel.editor.get_line(first).length())


func is_open() -> bool:
	return _open


func remaining_seconds() -> float:
	if _deadline_ms == 0:
		return INF
	return maxf(0.0, (_deadline_ms - Time.get_ticks_msec()) / 1000.0)


func _process(_delta: float) -> void:
	if not _open:
		return
	if _deadline_ms > 0:
		var left := remaining_seconds()
		_timer_bar.max_value = _limit_s
		_timer_bar.value = left
		if left <= 0.0:
			_end("timeout")
	else:
		_timer_bar.value = _timer_bar.max_value


func _on_compiled(_r: Dictionary) -> void:
	if _def == null:
		return
	var used := _def.hack_points_used(code_panel.get_code())
	var maxp := Settings.hack_points(int(_def.meta.hack_points))
	var locked_ok := _def.respects_locks(code_panel.get_code())
	_points.text = "Hack Points: %d / %d%s" % [used, maxp, "" if locked_ok else "   (změněn zamčený řádek!)"]
	_points.add_theme_color_override("font_color", UiTheme.ERROR if used > maxp or not locked_ok else UiTheme.OK)


func submit() -> Dictionary:
	code_panel.compile_now()
	return _end("submit")


func _end(reason: String) -> Dictionary:
	if not _open:
		return {}
	_open = false
	visible = false
	return hack_system.finish(code_panel.get_code(), reason)


func _input(event: InputEvent) -> void:
	if not _open or not (event is InputEventKey) or not event.pressed:
		return
	if event.keycode in [KEY_ENTER, KEY_KP_ENTER] and event.ctrl_pressed:
		submit()
		get_viewport().set_input_as_handled()
	elif event.keycode == KEY_ESCAPE:
		_end("abort")
		get_viewport().set_input_as_handled()

class_name HackEditor
extends Control
## Editor hackování kouzla bosse nebo střely monstra. Hra zatím stojí.
## Učeň vidí zvýrazněné řádky, které stojí za úpravu; pokročilí si je najdou sami. Měnit jde všechno.

var hack_system: HackSystem
var code_panel: CodePanel
var _def: BossSpellDef
var _title: Label
var _points: Label
var _time: Label
var _panel: PanelContainer
var _hint: Label
var _ok: Button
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

	_panel = PanelContainer.new()
	var book := UiTheme.frame_style()
	book.modulate_color = Color(0.75, 0.6, 1.0)
	_panel.add_theme_stylebox_override("panel", book)
	add_child(_panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 8)
	_panel.add_child(v)

	_title = Label.new()
	_title.add_theme_font_size_override("font_size", UiTheme.TITLE_SIZE)
	_title.add_theme_color_override("font_color", UiTheme.HACK.lightened(0.25))
	_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(_title)
	var stats := HFlowContainer.new()
	stats.add_theme_constant_override("h_separation", 32)
	v.add_child(stats)
	_time = Label.new()
	_time.add_theme_font_size_override("font_size", UiTheme.TITLE_SIZE)
	_time.text = "Hra stojí" if Loc.language == "cs" else "Game paused"
	stats.add_child(_time)
	_points = Label.new()
	_points.add_theme_font_size_override("font_size", UiTheme.TITLE_SIZE)
	stats.add_child(_points)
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
	buttons.add_theme_constant_override("separation", 12)
	v.add_child(buttons)
	var cancel := Button.new()
	cancel.text = ("Vzdát (Esc)" if Loc.language == "cs" else "Give up (Esc)")
	cancel.pressed.connect(func(): _end("abort"))
	buttons.add_child(cancel)
	var space := Control.new()
	space.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	buttons.add_child(space)
	_ok = UiTheme.make_primary(Button.new())
	_ok.text = ("Potvrdit hack (Ctrl+Enter)" if Loc.language == "cs" else "Confirm hack (Ctrl+Enter)")
	_ok.pressed.connect(submit)
	buttons.add_child(_ok)
	resized.connect(_place_panel)
	_place_panel()


func _place_panel() -> void:
	var viewport := get_viewport_rect().size
	var space := Vector2(minf(1100.0, viewport.x - 24.0), minf(760.0, viewport.y - 16.0))
	Hud.place(_panel, Control.PRESET_CENTER, -space / 2.0, space)


func open_session(def: BossSpellDef, code: String) -> void:
	_def = def
	_open = true
	visible = true
	var cs := Loc.language == "cs"
	var guided := bool(Settings.mode().get("hack_guide", false)) or bool(def.meta.get("freeze", false))
	if not guided:
		code = BossSpellDef.unmarked(code)
	_title.text = "HACK: %s" % def.display_name()
	_hint.text = str(def.meta.get("hint", "")) if guided else (
		"Najdi, co rozhoduje o zásahu, síle nebo cíli. Upravit můžeš cokoliv, ale kód s chybou ti vybuchne v rukou." if cs else
		"Find what decides the hit, the power or the target. You can edit anything, but broken code explodes in your hands.")
	var reflection := str(def.language.profile.hack_reflection).trim_suffix(";")
	if guided and bool(def.meta.get("reflectable", false)) and def.id.begins_with("r") and not _hint.text.contains("strazce") and not _hint.text.contains("guardian"):
		_hint.text += (" Odraz, který sesílatele omráčí: %s." if cs else " A reflection that stuns the caster: %s.") % reflection
	code_panel.code_language = def.language
	code_panel.flags = def.flags()
	code_panel.entry_function = def.entry
	code_panel.guide_lines = def.editable_lines if guided else []
	code_panel.set_code(code)
	code_panel.original_code = code
	code_panel.compile_now()
	code_panel.editor.grab_focus()
	var first: int = def.editable_lines[0] if guided and not def.editable_lines.is_empty() else 0
	code_panel.editor.set_caret_line(first)
	code_panel.editor.set_caret_column(code_panel.editor.get_line(first).length())


func is_open() -> bool:
	return _open


func _on_compiled(_r: Dictionary) -> void:
	if _def == null:
		return
	var used := _def.hack_points_used(code_panel.get_code())
	var maxp := Settings.hack_points(int(_def.meta.hack_points))
	_points.text = "Hack Points: %d / %d" % [used, maxp]
	_points.add_theme_color_override("font_color", UiTheme.ERROR if used > maxp else UiTheme.OK)
	_ok.disabled = used > maxp


func submit() -> Dictionary:
	code_panel.compile_now()
	if _ok.disabled:      # na tolik změn nemáš body, okno zůstane otevřené
		return {"reason": "submit", "outcome": "too_many_points"}
	return _end("submit")


func _end(reason: String) -> Dictionary:
	if not _open:
		return {}
	_open = false
	visible = false
	return hack_system.finish(code_panel.get_code(), reason)


func _input(event: InputEvent) -> void:
	if not _open or not (event is InputEventKey) or not event.pressed or GameWindow.covered(self):
		return
	if event.keycode in [KEY_ENTER, KEY_KP_ENTER] and event.ctrl_pressed:
		submit()
		get_viewport().set_input_as_handled()
	elif event.keycode == KEY_ESCAPE:
		_end("abort")
		get_viewport().set_input_as_handled()

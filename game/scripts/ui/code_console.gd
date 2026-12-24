extends Control
## M2 test scéna: editor kódu + konzole. Napiš `print(1+2);` a stiskni Spustit (Ctrl+Enter).

const DEFAULT_CODE := "print(1+2);\n"

var _runtime: CppLiteRuntime
var _editor: CodeEdit
var _console: RichTextLabel
var _phase: SpinBox


func _ready() -> void:
	_runtime = CppLiteRuntime.new()
	_runtime.set_host(_on_host_call)
	_build_ui()
	_log("[color=#5c6773]cpplite %s – Ctrl+Enter spustí kód[/color]" % CppLiteRuntime.version())


func _build_ui() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	theme = UiTheme.get_theme()
	var bg := ColorRect.new()
	bg.color = Color("#1a1420")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)

	var root := VBoxContainer.new()
	root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	root.add_theme_constant_override("separation", 8)
	root.offset_left = 12
	root.offset_top = 12
	root.offset_right = -12
	root.offset_bottom = -12
	add_child(root)

	var bar := HBoxContainer.new()
	root.add_child(bar)
	var title := Label.new()
	title.text = ("CodeMage – konzole kouzel" if Loc.language == "cs" else "CodeMage – spell console")
	title.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	bar.add_child(title)
	var phase_label := Label.new()
	phase_label.text = ("Fáze:" if Loc.language == "cs" else "Phase:")
	bar.add_child(phase_label)
	_phase = SpinBox.new()
	_phase.min_value = 1
	_phase.max_value = 8
	_phase.value = 8
	bar.add_child(_phase)
	var run_button: Button = UiTheme.make_primary(Button.new())
	run_button.name = "RunButton"
	run_button.text = "Spustit ▶" if Loc.language == "cs" else "Run ▶"
	run_button.pressed.connect(run_code)
	bar.add_child(run_button)

	_editor = CodeEdit.new()
	_editor.name = "Editor"
	_editor.text = DEFAULT_CODE
	_editor.syntax_highlighter = LanguageHighlighter.new()
	_editor.add_theme_font_size_override("font_size", UiTheme.CODE_FONT_SIZE)
	_editor.gutters_draw_line_numbers = true
	_editor.indent_automatic = true
	_editor.auto_brace_completion_enabled = true
	_editor.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_editor.size_flags_stretch_ratio = 2.0
	root.add_child(_editor)

	_console = RichTextLabel.new()
	_console.name = "Console"
	_console.bbcode_enabled = true
	_console.scroll_following = true
	_console.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(_console)


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and event.keycode == KEY_ENTER and event.ctrl_pressed:
		run_code()
		get_viewport().set_input_as_handled()


## Zkompiluje a spustí kód z editoru. Když v něm není žádná funkce, obalí ho do `void main()`.
func run_code() -> Dictionary:
	var source := _editor.text
	var entry := "main"
	var wrapped := not _looks_like_function(source)
	if wrapped:
		source = "void main() {\n" + source + "\n}\n"
	var compiled: Dictionary = _runtime.compile(source, {"phase": int(_phase.value)}, "cs")
	_clear_error_marks()
	for d in compiled.diagnostics:
		var line: int = d.line - (1 if wrapped else 0)
		var color := "#ff6b6b" if d.severity == "error" else "#f2c14e"
		var msg := "[color=%s]řádek %d: %s[/color]" % [color, line, d.message]
		if d.hint != "":
			msg += "\n  [color=#5c6773]nápověda: %s[/color]" % d.hint
		_log(msg)
		if d.severity == "error" and line >= 1:
			_editor.set_line_background_color(line - 1, Color(0.6, 0.1, 0.1, 0.35))
	if not compiled.ok:
		return compiled
	if not wrapped:
		entry = "cast" if _runtime.has_function("cast") else "main"
	var result: Dictionary = _runtime.run(entry, [1, 1] if entry == "cast" else [])
	for e in result.errors:
		_log("[color=#ff6b6b]%s[/color]" % e.message)
	_log("[color=#5c6773](%d kroků)[/color]" % result.steps)
	return result


func _looks_like_function(source: String) -> bool:
	var re := RegEx.new()
	re.compile("^\\s*[A-Za-z_][\\w:<>,\\*& ]*\\s+[A-Za-z_]\\w*\\s*\\([^;{]*\\)\\s*\\{")
	for line in source.split("\n"):
		if re.search(line) != null:
			return true
	return false


func _clear_error_marks() -> void:
	for i in _editor.get_line_count():
		_editor.set_line_background_color(i, Color(0, 0, 0, 0))


func _log(text: String) -> void:
	_console.append_text(text + "\n")


## Herní API pro testovací konzoli – jednoduchý falešný svět.
func _on_host_call(fn: String, args: Array) -> Variant:
	match fn:
		"print":
			_log(args[0])
			return null
		"Mage.hp", "Mage.maxHp", "Mage.mana", "Mage.maxMana":
			return 100
		"Mage.pos":
			return Vector2.ZERO
		"Mage.facing":
			return Vector2.RIGHT
		"World.nearestEnemy":
			return 0
		"World.enemies":
			return []
		"World.time":
			return 0.0
	_log("[color=#7ad3f5]→ %s(%s)[/color]" % [fn, ", ".join(args.slice(1).map(func(a): return str(a)))])
	return null


func get_console_text() -> String:
	return _console.get_parsed_text()


func set_code(code: String) -> void:
	_editor.text = code

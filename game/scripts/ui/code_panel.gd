class_name CodePanel
extends VBoxContainer
## Herní editor C++: zvýraznění syntaxe, čísla řádků, automatické odsazení, doplňování
## herního API, živá kompilace s podtržením chyb a tooltipem, počítadlo příkazů.

signal compiled(result: Dictionary)

var editor: CodeEdit
var status: Label
var diagnostics_view: RichTextLabel
var runtime := CppLiteRuntime.new()
var flags: Dictionary = {"phase": 8}
var language := "cs"
var statement_limit := -1          ## -1 = bez limitu
var entry_function := ""           ## kontrola existence funkce (např. "cast")
var last_result: Dictionary = {}
var locked_lines: Array = []       ## pro hackování: řádky, které nejde upravit
var _diags: Array = []
var _overlay: Control
var _timer: Timer

const API_COMPLETIONS := {
	"Mage": ["shoot(Element::Fire, dir, 8)", "heal(10)", "shield(10, 1.0)", "dash(dir)", "hp()", "maxHp()", "mana()", "maxMana()", "pos()", "facing()"],
	"World": ["nearestEnemy()", "enemies()", "distance(a, b)", "time()"],
	"Enemy": ["hp()", "maxHp()", "pos()", "weakness()", "isBoss()"],
	"Vec2": ["x", "y", "length()", "normalized()", "dot(other)"],
	"Spell": ["hit", "damage", "element", "target", "speed", "count"],
	"Damage": ["amount", "element", "critical", "pierce"],
}
const GLOBAL_COMPLETIONS := ["wait(0.2)", "rand(1, 6)", "print(\"\")", "Element::Fire", "Element::Water",
	"Element::Lightning", "Element::Earth", "Element::Heal", "Element::Neutral", "Vec2(0, 0)", "nullptr",
	"std::abs()", "std::min()", "std::max()", "std::sqrt()", "if () {\n}", "for (int i = 0; i < 3; i++) {\n}",
	"while () {\n}", "return", "int", "double", "bool", "auto", "const", "Enemy*"]


func _ready() -> void:
	add_theme_constant_override("separation", 6)
	editor = CodeEdit.new()
	editor.name = "Code"
	editor.syntax_highlighter = CppHighlighter.new()
	editor.gutters_draw_line_numbers = true
	editor.indent_automatic = true
	editor.indent_size = 4
	editor.indent_use_spaces = true
	editor.auto_brace_completion_enabled = true
	editor.code_completion_enabled = true
	editor.code_completion_prefixes = [".", ">", ":"]
	editor.caret_blink = true
	editor.size_flags_vertical = Control.SIZE_EXPAND_FILL
	editor.add_theme_font_override("font", UiTheme.font())
	editor.add_theme_font_size_override("font_size", Settings.editor_font_size)
	editor.text_changed.connect(_on_text_changed)
	editor.code_completion_requested.connect(_on_completion_requested)
	editor.gui_input.connect(_on_editor_input)
	add_child(editor)

	_overlay = Control.new()
	_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overlay.draw.connect(_draw_squiggles)
	editor.add_child(_overlay)

	status = Label.new()
	status.name = "Status"
	add_child(status)
	diagnostics_view = RichTextLabel.new()
	diagnostics_view.bbcode_enabled = true
	diagnostics_view.custom_minimum_size = Vector2(0, 110)
	diagnostics_view.add_theme_font_size_override("normal_font_size", 22)
	add_child(diagnostics_view)

	_timer = Timer.new()
	_timer.one_shot = true
	_timer.wait_time = 0.25
	_timer.process_callback = Timer.TIMER_PROCESS_IDLE
	_timer.timeout.connect(compile_now)
	add_child(_timer)


func set_code(code: String) -> void:
	editor.text = code
	compile_now()


func get_code() -> String:
	return editor.text


func _on_text_changed() -> void:
	_timer.start()


## Zkompiluje aktuální text a obnoví podtržení, stav a seznam chyb.
func compile_now() -> Dictionary:
	if editor.text.strip_edges() == "":
		last_result = {"ok": false, "diagnostics": [], "statements": 0, "empty": true}
		_diags = []
	else:
		last_result = runtime.compile(editor.text, flags, language)
		_diags = last_result.diagnostics.duplicate()
		if last_result.ok and entry_function != "" and not runtime.has_function(entry_function):
			_diags.append({"line": 1, "col": 1, "length": 1, "severity": "error", "code": "missing_entry",
				"message": "chybí funkce %s(…)" % entry_function, "hint": ""})
			last_result.ok = false
	var count: int = last_result.get("statements", 0)
	var over := statement_limit >= 0 and count > statement_limit
	if over:
		last_result.ok = false
	last_result.over_limit = over
	_refresh_status(count, over)
	_refresh_diagnostics()
	_overlay.queue_redraw()
	_mark_lines()
	compiled.emit(last_result)
	return last_result


func _refresh_status(count: int, over: bool) -> void:
	var limit_text := "" if statement_limit < 0 else " / %d" % statement_limit
	var errors := _diags.filter(func(d): return d.severity == "error").size()
	status.text = "Řádky: %d%s    %s" % [count, limit_text,
		"chyby: %d" % errors if errors > 0 else ("✓ zkompilováno" if last_result.get("ok", false) else "")]
	status.add_theme_color_override("font_color", UiTheme.ERROR if over or errors > 0 else UiTheme.OK)
	if over:
		status.text += "    překročen limit příkazů!"


func _refresh_diagnostics() -> void:
	diagnostics_view.clear()
	var lines: Array[String] = []
	if last_result.get("over_limit", false):
		lines.append("[color=#ff6b6b]Kód má víc příkazů, než předmět unese (%d > %d). Zkrať ho.[/color]" % [last_result.statements, statement_limit])
	for d in _diags:
		var color := "#ff6b6b" if d.severity == "error" else "#f7a33b"
		var t := "[color=%s]řádek %d: %s[/color]" % [color, d.line, str(d.message).replace("[", "[lb]")]
		if str(d.hint) != "":
			t += "\n   [color=#8a86a3]nápověda: %s[/color]" % str(d.hint).replace("[", "[lb]")
		lines.append(t)
	diagnostics_view.append_text("\n".join(lines))


func _mark_lines() -> void:
	for i in editor.get_line_count():
		var c := Color(0, 0, 0, 0)
		if i in locked_lines:
			c = Color(0.35, 0.34, 0.47, 0.25)
		editor.set_line_background_color(i, c)
	for d in _diags:
		if d.severity == "error" and d.line - 1 < editor.get_line_count():
			editor.set_line_background_color(d.line - 1, Color(0.76, 0.21, 0.25, 0.18))


func _draw_squiggles() -> void:
	for d in _diags:
		var line: int = d.line - 1
		if line < 0 or line >= editor.get_line_count():
			continue
		var col: int = maxi(0, d.col - 1)
		var line_len := editor.get_line(line).length()
		col = mini(col, maxi(0, line_len - 1))
		var end_col := mini(line_len, col + maxi(1, d.length))
		var r0 := editor.get_rect_at_line_column(line, col)
		var r1 := editor.get_rect_at_line_column(line, end_col)
		if r0.position.x < 0:
			continue
		var x0 := float(r0.position.x)
		var x1 := maxf(float(r1.position.x), x0 + 8.0)
		var y := float(r0.position.y + r0.size.y) - 2.0
		var color := UiTheme.ERROR if d.severity == "error" else UiTheme.WARN
		var x := x0
		var up := true
		while x < x1:
			_overlay.draw_line(Vector2(x, y + (0 if up else 2)), Vector2(minf(x + 3, x1), y + (2 if up else 0)), color, 1.0)
			x += 3
			up = not up


## Tooltip s chybovou hláškou pod kurzorem myši.
func _on_editor_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		var lc := editor.get_line_column_at_pos(Vector2i(event.position), false)
		var tip := ""
		for d in _diags:
			if d.line - 1 == lc.y:
				tip = str(d.message) + ("\nnápověda: " + str(d.hint) if str(d.hint) != "" else "")
				break
		editor.tooltip_text = tip
	if event is InputEventKey and event.pressed and not event.echo:
		if locked_lines.size() > 0 and editor.get_caret_line() in locked_lines and _is_edit_key(event):
			editor.accept_event()


func _is_edit_key(e: InputEventKey) -> bool:
	if e.ctrl_pressed and e.keycode in [KEY_C, KEY_A]:
		return false
	return e.unicode != 0 or e.keycode in [KEY_BACKSPACE, KEY_DELETE, KEY_ENTER, KEY_KP_ENTER, KEY_TAB]


func _on_completion_requested() -> void:
	var line := editor.get_line(editor.get_caret_line()).substr(0, editor.get_caret_column())
	var options: Array = []
	var re := RegEx.new()
	re.compile("([A-Za-z_]\\w*)\\s*(\\.|->)\\s*\\w*$")
	var m := re.search(line)
	if m:
		var obj := m.get_string(1)
		var t := "Mage" if obj in ["me", "mage"] else ("World" if obj in ["world", "w"] else ("Enemy" if m.get_string(2) == "->" else ""))
		if obj in ["s", "spell", "mySpell"]:
			t = "Spell"
		elif obj in ["incoming", "dmg", "damage"]:
			t = "Damage"
		elif t == "" and m.get_string(2) == ".":
			t = "Vec2"
		options = API_COMPLETIONS.get(t, [])
		for o in options:
			editor.add_code_completion_option(CodeEdit.KIND_FUNCTION, o, o)
	else:
		for o in GLOBAL_COMPLETIONS:
			editor.add_code_completion_option(CodeEdit.KIND_PLAIN_TEXT, o.replace("\n", " "), o)
	editor.update_code_completion_options(true)


func error_count() -> int:
	return _diags.filter(func(d): return d.severity == "error").size()

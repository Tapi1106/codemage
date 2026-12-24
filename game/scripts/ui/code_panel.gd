class_name CodePanel
extends VBoxContainer
## Herní editor C++: zvýraznění syntaxe, čísla řádků, automatické odsazení, doplňování
## herního API, živá kompilace s podtržením chyb, počítadlo příkazů.
## Pomůcky pro začátečníky (DESIGN_ONBOARDING §5): tooltip na každém slově, panel proměnných,
## „Vysvětli řádek“, paleta dílků, přátelské chyby s odkazem do Kodexu, zamčený kód s „okénky“
## k úpravě (prolog), zvýraznění změn oproti původnímu kódu a historie pokusů.

signal compiled(result: Dictionary)
signal codex_requested(id: String)

var editor: CodeEdit
var status: Label
var diagnostics_view: RichTextLabel
var check_elements := false   ## D-169: kód hráče (kouzla, výbava) – element, který hráč neumí, je chyba
var _show_diagnostic_details := false
var variables: VariablesPanel
var runtime: RefCounted = CppLiteRuntime.new()
var python_mode := false:
	set(enabled):
		if python_mode != enabled:
			python_mode = enabled
			runtime = GameState.PythonRuntime.new() if enabled else CppLiteRuntime.new()
			if is_instance_valid(variables):
				variables.python_mode = enabled
			if is_instance_valid(editor):
				editor.syntax_highlighter = _create_highlighter()
				editor.indent_automatic_prefixes = [":"] if enabled else ["{", "[", "("]
var flags: Dictionary = {"phase": 8}
var language := "cs"
var statement_limit := -1          ## -1 = bez limitu
var entry_function := ""           ## kontrola existence funkce (např. "cast")
var last_result: Dictionary = {}
var locked_lines: Array = []       ## pro hackování: řádky, které nejde upravit
## Panel proměnných: Callable(runtime: CppLiteRuntime, statements: bool) -> Dictionary.
var trace_provider: Callable
var original_code := ""            ## zvýraznění změn (oprava cizího kódu, hack)
var history: Array[String] = []    ## historie pokusů (nejstarší první)
var inline_errors := true          ## D-193: chyba vypsaná přímo za chybným řádkem
var compact_tools := true          ## D-193: dílky schované v nabídce „Vložit ▾“ místo řady tlačítek
var _insert_menu: MenuButton
var palette_enabled := true        ## paleta dílků (při hackování vypnutá – měnit jde jen pár řádků)
var native := false                ## 2. dějství: skutečné C++ – kontroluje ho kompilátor hráče, ne herní interpret
var _diags: Array = []
var _overlay: Control
var _timer: Timer
var _tip: PanelContainer
var _tip_label: Label
var _explain: Label
var _palette: HBoxContainer
var _tools: HFlowContainer
var _history_btn: Button
var _debug_bar: HBoxContainer
var _variables_requested := false
var early_steps := false
var _debug_step: Button
var _debug_stop: Button
var _debug_status: Label
var _debug_events: Array = []
var _debug_values: Array = []
var _debug_cursor := 0
var _debug_line := -1
var _debug_end := ""
# zamčený kód s okénky: pevné úseky a okénka (index i = okénko mezi segments[i] a segments[i+1])
var _segments: PackedStringArray = []
var _holes_re: RegEx
var _edit_hole_button: Button
var minimum_editor_lines := 0
var _last_valid := ""
var _reverting := false

const API_COMPLETIONS := {
	"Mage": [["shoot(Element::Fire, me.facing(), 8)", "vystřel kouli: element, směr, síla", "Mage.shoot"],
		["shoot(Element::Fire, me.facing(), 8, 12)", "výstřel s vlastním dosahem v metrech", "Mage.shoot"],
		["heal(10)", "vyléč se", "Mage.heal"], ["shield(10, 1.0)", "štít: síla, sekundy", "Mage.shield"],
		["dash(me.facing())", "rychlý úskok", "Mage.dash"], ["hp()", "tvoje životy", "Mage.hp"],
		["maxHp()", "maximum životů", "Mage.maxHp"], ["mana()", "tvoje mana", "Mage.mana"],
		["maxMana()", "maximum many", "Mage.maxMana"], ["pos()", "kde stojíš (Vec2)", "Mage.pos"],
		["facing()", "kam se díváš (Vec2)", "Mage.facing"]],
	"World": [["nearestEnemy()", "nejbližší nepřítel (Enemy*)", "World.nearestEnemy"],
		["enemies()", "všichni nepřátelé", "World.enemies"], ["distance(a, b)", "vzdálenost dvou bodů", "World.distance"],
		["time()", "herní čas", "World.time"]],
	"Enemy": [["hp()", "životy nepřítele", "Enemy.hp"], ["maxHp()", "maximum životů", "Enemy.maxHp"],
		["pos()", "pozice nepřítele", "Enemy.pos"], ["weakness()", "na jaký element je slabý", "Enemy.weakness"],
		["isBoss()", "je to boss?", "Enemy.isBoss"]],
	"Vec2": [["x", "vodorovná složka", ""], ["y", "svislá složka", ""], ["length()", "délka vektoru", ""],
		["normalized()", "stejný směr, délka 1", ""], ["dot(other)", "skalární součin", ""]],
	"Spell": [["hit", "zasáhne? (bool)", ""], ["damage", "poškození (int)", ""], ["element", "element kouzla", ""],
		["target", "cíl", ""], ["speed", "rychlost", ""], ["count", "počet střel", ""]],
	"Damage": [["amount", "kolik poškození", ""], ["element", "jaký element", ""], ["critical", "kritický zásah", ""],
		["pierce", "průraz štítem", ""]],
}
const ELEMENTS := [["Arcane", "arkánní – čistá magie"], ["Fire", "oheň – pálí"], ["Ice", "led – zpomalí"],
	["Lightning", "blesk – přeskočí na dalšího"], ["Earth", "země – odhodí"], ["Poison", "jed – otráví (sčítá se)"],
	["Wind", "vítr – proletí a odfoukne"], ["Light", "světlo – léčí, ničí nemrtvé"], ["Shadow", "stín – dorazí oslabené"]]
## Paleta dílků: [fáze, popisek, vložený text]. Zobrazují se jen odemčené (princip 1: neukazuj neznámé).
const SNIPPETS := [
	[1, "int", "int jmeno = 0;"], [1, "double", "double jmeno = 0.0;"],
	[1, "výstřel", "me.shoot(Element::Fire, me.facing(), 5);"], [1, "return", "return 0;"],
	[1, "print", "print(\"text\");"], [2, "if", "if (podminka) {\n    \n}"],
	[2, "if/else", "if (podminka) {\n    \n} else {\n    \n}"],
	[3, "for", "for (int i = 0; i < 3; i++) {\n    \n}"], [3, "while", "while (podminka) {\n    \n}"],
	[4, "funkce", "int jmeno(int x) {\n    return x;\n}"],
]
const GLOBAL_COMPLETIONS := [["wait(0.2)", "počkej (sekundy)", 1], ["rand(1, 6)", "náhodné číslo", 1],
	["print(\"\")", "vypiš text", 1], ["Element::", "element kouzla", 1], ["Vec2(0, 0)", "bod / směr", 1],
	["int", "celé číslo", 1], ["double", "desetinné číslo", 1], ["bool", "pravda/nepravda", 1], ["const", "konstanta", 1],
	["auto", "typ odvoď sám", 1], ["return", "vrať hodnotu", 1], ["me.", "ty – kouzelník", 1], ["world.", "svět", 1],
	["if () {\n}", "podmínka", 2], ["nullptr", "nic (prázdný ukazatel)", 2], ["Enemy*", "ukazatel na nepřítele", 2],
	["for (int i = 0; i < 3; i++) {\n}", "cyklus for", 3], ["while () {\n}", "cyklus while", 3],
	["std::abs()", "absolutní hodnota", 1], ["std::min()", "menší ze dvou", 1], ["std::max()", "větší ze dvou", 1]]


func _ready() -> void:
	theme = UiTheme.get_theme()
	add_theme_constant_override("separation", 6)
	# nástroje nad editorem: vložit a krokovat vlevo, vysvětlení vpravo; v úzkém okně se zalomí
	_tools = HFlowContainer.new()
	_tools.add_theme_constant_override("h_separation", 8)
	_tools.add_theme_constant_override("v_separation", 4)
	add_child(_tools)
	# paleta dílků v jednom řádku (při nedostatku místa se posouvá, nezalamuje)
	var pscroll := ScrollContainer.new()
	pscroll.name = "PaletteScroll"
	pscroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pscroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	pscroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_NEVER
	pscroll.custom_minimum_size = Vector2(0, 40)
	_tools.add_child(pscroll)
	_palette = HBoxContainer.new()
	_palette.add_theme_constant_override("separation", 4)
	pscroll.add_child(_palette)
	_insert_menu = MenuButton.new()
	_insert_menu.name = "InsertMenu"
	_insert_menu.text = "+ Vložit" if Loc.language == "cs" else "+ Insert"
	_insert_menu.flat = false
	_insert_menu.focus_mode = Control.FOCUS_NONE
	_insert_menu.tooltip_text = "Vloží připravený kousek kódu na místo kurzoru." if Loc.language == "cs" else "Insert a ready-made piece of code at the caret."
	_insert_menu.get_popup().id_pressed.connect(func(id: int): insert_snippet(str(_insert_menu.get_popup().get_item_metadata(id))))
	_tools.add_child(_insert_menu)
	if compact_tools:
		pscroll.visible = false
		var spacer := Control.new()
		spacer.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		_tools.add_child(spacer)
	_edit_hole_button = _tool_button("Upravit zlaté pole" if Loc.language == "cs" else "Edit golden field", focus_first_hole)
	_edit_hole_button.name = "EditGoldenField"
	_edit_hole_button.hide()
	var explain_btn := _tool_button("Vysvětli řádek" if Loc.language == "cs" else "Explain line", explain_current_line)
	explain_btn.name = "ExplainButton"
	explain_btn.flat = compact_tools
	_history_btn = _tool_button("← Předchozí pokus" if Loc.language == "cs" else "← Previous attempt", restore_previous)
	_history_btn.visible = false
	_history_btn.flat = compact_tools
	_insert_menu.visible = compact_tools

	editor = CodeEdit.new()
	editor.name = "Code"
	editor.syntax_highlighter = _create_highlighter()
	editor.gutters_draw_line_numbers = true
	editor.indent_automatic = true
	editor.indent_size = 4
	editor.indent_use_spaces = true
	editor.auto_brace_completion_enabled = true
	editor.code_completion_enabled = true
	editor.code_completion_prefixes = [".", ">", ":"]
	editor.caret_blink = true
	editor.size_flags_vertical = Control.SIZE_EXPAND_FILL
	editor.text_changed.connect(_on_text_changed)
	editor.code_completion_requested.connect(_on_completion_requested)
	editor.gui_input.connect(_on_editor_input)
	editor.mouse_exited.connect(hide_tip)
	add_child(editor)
	if minimum_editor_lines > 0:
		editor.theme_changed.connect(_reserve_editor_lines, CONNECT_DEFERRED)
		_reserve_editor_lines()

	_overlay = Control.new()
	_overlay.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_overlay.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overlay.draw.connect(_draw_overlay)
	editor.add_child(_overlay)

	variables = VariablesPanel.new()
	variables.python_mode = python_mode
	variables.name = "Variables"
	variables.visible = false
	add_child(variables)
	_build_debug_bar()

	status = Label.new()
	status.name = "Status"
	add_child(status)
	_explain = Label.new()
	_explain.name = "Explain"
	_explain.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_explain.add_theme_color_override("font_color", Color("#9fd8ff"))
	_explain.visible = false
	add_child(_explain)
	diagnostics_view = RichTextLabel.new()
	diagnostics_view.bbcode_enabled = true
	diagnostics_view.custom_minimum_size = Vector2(0, 134)
	diagnostics_view.add_theme_font_size_override("normal_font_size", 22)
	diagnostics_view.meta_clicked.connect(_on_meta)
	add_child(diagnostics_view)

	_tip = PanelContainer.new()
	_tip.name = "TokenTip"
	_tip.top_level = true
	_tip.visible = false
	_tip.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tip.z_index = 100
	_tip.add_theme_stylebox_override("panel", UiTheme.parchment_style())
	_tip_label = Label.new()
	_tip_label.add_theme_color_override("font_color", UiTheme.INK)
	_tip_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_tip_label.custom_minimum_size = Vector2(420, 0)
	_tip.add_child(_tip_label)
	add_child(_tip)

	_timer = Timer.new()
	_timer.one_shot = true
	_timer.wait_time = 0.25
	_timer.process_callback = Timer.TIMER_PROCESS_IDLE
	_timer.timeout.connect(compile_now)
	add_child(_timer)
	refresh_palette()


func _tool_button(text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.focus_mode = Control.FOCUS_NONE
	b.pressed.connect(cb)
	_tools.add_child(b)
	return b


# ---------------------------------------------------------------- kód

func _reserve_editor_lines() -> void:
	var padding := editor.get_theme_stylebox("normal").get_minimum_size().y
	editor.custom_minimum_size.y = minimum_editor_lines * editor.get_line_height() + padding


func set_code(code: String) -> void:
	if _debug_line >= 0:
		_stop_debugging(false)
	_say_debug("")
	_segments = []
	_holes_re = null
	_edit_hole_button.hide()
	_reverting = true
	editor.text = code
	_reverting = false
	_last_valid = code
	compile_now()


func get_code() -> String:
	return editor.text


## Zamčený kód s okénky: v šabloně jsou upravitelná místa v [[…]], vše ostatní je zamčené.
## „[[3]]“ = okénko s počáteční hodnotou 3. Okénko nesmí obsahovat konec řádku.
func set_template(template: String) -> void:
	if _debug_line >= 0:
		_stop_debugging(false)
	_say_debug("")
	var re := RegEx.create_from_string("\\[\\[(.*?)\\]\\]")
	_segments = []
	var text := ""
	var pos := 0
	var pattern := "^"
	for m in re.search_all(template):
		var seg := template.substr(pos, m.get_start() - pos)
		_segments.append(seg)
		pattern += _escape(seg) + "([^\\n]*?)"
		text += seg + m.get_string(1)
		pos = m.get_end()
	var tail := template.substr(pos)
	_segments.append(tail)
	pattern += _escape(tail) + "$"
	text += tail
	_holes_re = RegEx.create_from_string(pattern)
	_edit_hole_button.visible = _segments.size() > 1
	_reverting = true
	editor.text = text
	_reverting = false
	_last_valid = text
	compile_now()


func has_template() -> bool:
	return _holes_re != null


func focus_first_hole() -> void:
	if _holes_re == null:
		return
	var match_result := _holes_re.search(editor.text)
	if match_result == null or match_result.get_group_count() == 0:
		return
	var before := editor.text.left(match_result.get_start(1))
	var line := before.count("\n")
	var column := before.length() - before.rfind("\n") - 1
	var end_column := column + match_result.get_string(1).length()
	editor.grab_focus()
	editor.set_caret_line(line)
	editor.set_caret_column(end_column)
	editor.select(line, column, line, end_column)
	editor.center_viewport_to_caret()


func hole_values() -> Array:
	if _holes_re == null:
		return []
	var m := _holes_re.search(editor.text)
	if m == null:
		return []
	var out: Array = []
	for i in range(1, m.get_group_count() + 1):
		out.append(m.get_string(i))
	return out


## Nastaví okénko (skriptovaný hráč i nápověda Ady). Projde stejnou kontrolou jako psaní.
func set_hole(index: int, value: String) -> bool:
	var vals := hole_values()
	if index < 0 or index >= vals.size():
		return false
	vals[index] = value
	var text := ""
	for i in _segments.size():
		text += _segments[i]
		if i < vals.size():
			text += vals[i]
	return type_text(text)


## Jako by hráč přepsal text v editoru: zamčené části se nesmí změnit (jinak se změna vrátí).
func type_text(text: String) -> bool:
	editor.text = text
	_on_text_changed()
	return editor.text == text


static func _escape(s: String) -> String:
	var out := ""
	for c in s:
		if c in ["\\", ".", "^", "$", "|", "?", "*", "+", "(", ")", "[", "]", "{", "}"]:
			out += "\\" + c
		else:
			out += c
	return out


func _on_text_changed() -> void:
	if _reverting:
		return
	if _holes_re != null and _holes_re.search(editor.text) == null:
		# změna zasáhla zamčenou část – vrátit (princip: hráč mění jen to, co právě poznává)
		var line := editor.get_caret_line()
		var col := editor.get_caret_column()
		_reverting = true
		editor.text = _last_valid
		_reverting = false
		editor.set_caret_line(mini(line, editor.get_line_count() - 1))
		editor.set_caret_column(col)
		_overlay.queue_redraw()
		return
	if _debug_line >= 0:
		_stop_debugging(false)
	_say_debug("")
	_last_valid = editor.text
	_timer.start()
	_overlay.queue_redraw()


## Zkompiluje aktuální text a obnoví podtržení, stav a seznam chyb.
func compile_now() -> Dictionary:
	if native:   # 2. dějství: herní interpret skutečné C++ (#include, std::cout) nekontroluje
		last_result = {"ok": true, "diagnostics": [], "statements": 0, "native": true}
		_diags = []
		status.text = "Skutečné C++ – zkontroluje ho tvůj kompilátor při spuštění testů." if Loc.language == "cs" else "Real C++ – your compiler checks it when you run the tests."
		_refresh_diagnostics()
		_overlay.queue_redraw()
		compiled.emit(last_result)
		return last_result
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
		if check_elements and not python_mode:
			for d in element_locks(editor.text):
				_diags.append(d)
				last_result.ok = false
			_diags.sort_custom(func(a, b): return int(a.get("line", 0)) < int(b.get("line", 0)))
	var count: int = last_result.get("statements", 0)
	var over := statement_limit >= 0 and count > statement_limit
	if over:
		last_result.ok = false
	last_result.over_limit = over
	_refresh_status(count, over)
	_refresh_diagnostics()
	_refresh_variables()
	_overlay.queue_redraw()
	_mark_lines()
	compiled.emit(last_result)
	return last_result


## D-169: Element::X, který hráč ještě neumí → chyba s návodem, jak ho odemknout.
static func element_locks(code: String) -> Array:
	var out: Array = []
	var re := RegEx.create_from_string("Element::(\\w+)")
	var lines := code.split("\n")
	for i in lines.size():
		if lines[i].strip_edges().begins_with("//"):
			continue
		for m in re.search_all(lines[i]):
			var index := -1
			for j in Skills.data.elements.size():
				if str(Skills.data.elements[j].enum) == m.get_string(1):
					index = j
			if index < 0 or Skills.knows_element(index):
				continue
			var cs := Loc.language != "en"
			out.append({"line": i + 1, "col": m.get_start() + 1, "length": m.get_end() - m.get_start(), "severity": "error",
				"code": "element_locked",
				"message": ("Element %s ještě neumíš – nemáš ho odemčený, takže ho nemůžeš použít." if cs
					else "You have not learned %s yet – it is locked, so you cannot use it.") % Skills.element_name(index),
				"hint": LearningProgress.element_lock_text(index)})
	return out


func _refresh_status(count: int, over: bool) -> void:
	var limit_text := "" if statement_limit < 0 else " / %d" % statement_limit
	var errors := _diags.filter(func(d): return d.severity == "error").size()
	var cs := Loc.language == "cs"
	status.text = "%s: %d%s    %s" % ["Řádky" if cs else "Lines", count, limit_text,
		("chyby: %d" if cs else "errors: %d") % errors if errors > 0 else (("✓ zkompilováno" if cs else "✓ compiled") if last_result.get("ok", false) else "")]
	status.add_theme_color_override("font_color", UiTheme.ERROR if over or errors > 0 else UiTheme.OK)
	if over:
		status.text += "    překročen limit příkazů!" if cs else "    statement limit exceeded!"


## Přátelské chyby: kde, co je špatně česky, jak to opravit, odkaz do Kodexu.
func _refresh_diagnostics() -> void:
	diagnostics_view.clear()
	var lines: Array[String] = []
	if last_result.get("over_limit", false):
		lines.append("[color=#ff6b6b]Kód má víc příkazů, než předmět unese (%d > %d). Zkrať ho.[/color]" % [last_result.statements, statement_limit])
	for d in _diags:
		lines.append(format_diagnostic(d, false, _show_diagnostic_details))
	if _diags.any(func(d): return _has_diagnostic_detail(d)):
		var cs := Loc.language == "cs"
		var label := "Skrýt původní hlášky" if _show_diagnostic_details else "Zobrazit původní hlášky"
		if not cs:
			label = "Hide original messages" if _show_diagnostic_details else "Show original messages"
		lines.append("[url=diagnostic-details]%s[/url]" % label)
	diagnostics_view.visible = not lines.is_empty()
	diagnostics_view.append_text("\n".join(lines))


static func _has_diagnostic_detail(d: Dictionary) -> bool:
	var title := str(EditorHelp.friendly(d).get("title", ""))
	var original := str(d.get("message", ""))
	return not title.is_empty() and not original.is_empty() and title != original


static func format_diagnostic(d: Dictionary, on_paper := false, show_detail := true) -> String:
	var cs := Loc.language == "cs"
	var severity := str(d.get("severity", "error"))
	var color := ("#7a1f2b" if severity == "error" else "#865217") if on_paper else ("#ff8b88" if severity == "error" else "#f7a33b")
	var body_color := "#302032" if on_paper else "#e1dac6"
	var link_color := "#653900" if on_paper else "#ffd36e"
	var f := EditorHelp.friendly(d)
	var line := int(d.get("line", 0))
	var col := maxi(1, int(d.get("col", 1)))
	var short := str(f.get("title", ""))
	var message := str(d.get("message", "")).replace("[", "[lb]")
	var where := ""
	if line > 0:
		where = "[url=line:%d:%d]%s %d[/url] · " % [line, col, "Řádek" if cs else "Line", line]
	var t := "[color=%s]%s[b]%s[/b][/color]" % [color, where, short if not short.is_empty() else message]
	var how := str(f.get("how", ""))
	if how.is_empty():
		how = str(d.get("hint", ""))
	if not how.is_empty():
		t += "\n[color=%s]%s %s[/color]" % [body_color, "Jak opravit:" if cs else "Try:", how.replace("[", "[lb]")]
	if show_detail and _has_diagnostic_detail(d):
		t += "\n[color=%s]%s[/color]" % [body_color, message]
	var codex := str(f.get("codex", ""))
	if not codex.is_empty() and Codex.has_entry(codex):
		t += "  [url=codex:%s][color=%s]Kodex ▸ %s[/color][/url]" % [codex, link_color, Codex.title(codex)]
	return t


func _on_meta(meta) -> void:
	var s := str(meta)
	if s == "diagnostic-details":
		_show_diagnostic_details = not _show_diagnostic_details
		_refresh_diagnostics()
	elif s.begins_with("line:"):
		go_to_line(int(s.get_slice(":", 1)), int(s.get_slice(":", 2)))
	elif s.begins_with("codex:"):
		var id := s.substr(6)
		codex_requested.emit(id)
		Codex.request_open(id)


func go_to_line(one_based_line: int, one_based_column := 1) -> void:
	if not editor.is_visible_in_tree() or one_based_line < 1:
		return
	var line := mini(one_based_line - 1, editor.get_line_count() - 1)
	editor.grab_focus()
	editor.set_caret_line(line)
	editor.set_caret_column(clampi(one_based_column - 1, 0, editor.get_line(line).length()))
	editor.center_viewport_to_caret()


func diagnostics() -> Array:
	return _diags


var hint_line := -1    ## D-156: řádek, kam ukazuje 1. nápověda („kde hledat“), 0-based


func show_hint_line(line: int) -> void:
	hint_line = line
	_mark_lines()


func _mark_lines() -> void:
	var changed := changed_lines()
	for i in editor.get_line_count():
		var c := Color(0, 0, 0, 0)
		if i in locked_lines:
			c = Color(0.35, 0.34, 0.47, 0.25)
		if i in changed:
			c = Color(0.3, 0.7, 0.35, 0.2)
		editor.set_line_background_color(i, c)
	if hint_line >= 0 and hint_line < editor.get_line_count():
		editor.set_line_background_color(hint_line, Color(0.95, 0.75, 0.2, 0.32))
	if _debug_line >= 0 and _debug_line < editor.get_line_count():
		editor.set_line_background_color(_debug_line, Color(0.16, 0.62, 0.85, 0.34))
	for d in _diags:
		if d.severity == "error" and d.line - 1 < editor.get_line_count():
			editor.set_line_background_color(d.line - 1, Color(0.76, 0.21, 0.25, 0.18))


## Zvýraznění změn: řádky (0-based), které nejsou v původním kódu na odpovídajícím místě (LCS po řádcích).
func changed_lines() -> Array:
	if original_code == "":
		return []
	var a := original_code.split("\n")
	var b := editor.text.split("\n")
	var n := a.size()
	var m := b.size()
	var dp: Array = []
	for i in n + 1:
		var row := PackedInt32Array()
		row.resize(m + 1)
		dp.append(row)
	for i in range(n - 1, -1, -1):
		for j in range(m - 1, -1, -1):
			dp[i][j] = dp[i + 1][j + 1] + 1 if a[i] == b[j] else maxi(dp[i + 1][j], dp[i][j + 1])
	var out: Array = []
	var i := 0
	var j := 0
	while j < m:
		if i < n and a[i] == b[j]:
			i += 1
			j += 1
		elif i < n and dp[i + 1][j] >= dp[i][j + 1]:
			i += 1
		else:
			out.append(j)
			j += 1
	return out


func _draw_overlay() -> void:
	_draw_holes()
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
	_draw_inline_messages()


## D-193: krátká hláška chyby přímo za koncem chybného řádku (jako v IDE), celé vysvětlení je pod editorem.
func _draw_inline_messages() -> void:
	if not inline_errors:
		return
	var font := editor.get_theme_font("font")
	var size := maxi(17, int(editor.get_theme_font_size("font_size") * 0.8))   # pixelové písmo: pod 17 px je nečitelné
	var done := {}
	for d in _diags:
		var line: int = int(d.line) - 1
		if done.has(line) or line < 0 or line >= editor.get_line_count():
			continue
		done[line] = true
		var text := inline_message(d)
		if text == "":
			continue
		var end := editor.get_rect_at_line_column(line, editor.get_line(line).length())
		if end.position.x < 0:
			continue
		var x := float(end.position.x) + 28.0
		var room := float(editor.size.x) - x - 16.0
		if room < 80.0:
			continue
		var color := UiTheme.ERROR if d.severity == "error" else UiTheme.WARN
		var base := float(end.position.y) + (float(end.size.y) + font.get_ascent(size) - font.get_descent(size)) * 0.5
		_overlay.draw_string(font, Vector2(x, base), "← " + text, HORIZONTAL_ALIGNMENT_LEFT, room, size, Color(color, 0.85))


## Krátký text chyby do řádku – přátelský titulek, jinak původní hláška.
static func inline_message(d: Dictionary) -> String:
	var title := str(EditorHelp.friendly(d).get("title", ""))
	var text := title if title != "" else str(d.get("message", ""))
	return text.split("\n")[0].strip_edges()


## Zlatý rámeček kolem okének, která jde upravit.
func _draw_holes() -> void:
	if _holes_re == null:
		return
	var m := _holes_re.search(editor.text)
	if m == null:
		return
	for g in range(1, m.get_group_count() + 1):
		var start := m.get_start(g)
		var end := m.get_end(g)
		var before := editor.text.substr(0, start)
		var line := before.count("\n")
		var col := start - (before.rfind("\n") + 1)
		var len := end - start
		var r0 := editor.get_rect_at_line_column(line, col)
		if r0.position.x < 0:
			continue
		var r1 := editor.get_rect_at_line_column(line, col + len) if len > 0 else r0
		var w := maxf(float(r1.position.x - r0.position.x), 14.0)
		var rect := Rect2(Vector2(r0.position) - Vector2(3, 1), Vector2(w + 6, r0.size.y + 2))
		_overlay.draw_rect(rect, Color(0.91, 0.7, 0.23, 0.18), true)
		_overlay.draw_rect(rect, UiTheme.ACCENT, false, 2.0)


# ---------------------------------------------------------------- tooltipy

## Text tooltipu pro řádek/sloupec (0-based): chyba na tom místě, jinak vysvětlení slova.
func tooltip_at(line: int, col: int) -> String:
	for d in _diags:
		if d.line - 1 == line and col >= d.col - 1 and col < d.col - 1 + maxi(1, d.length) + 1:
			return str(d.message) + ("\nJak opravit: " + str(d.hint) if str(d.hint) != "" else "")
	if line < 0 or line >= editor.get_line_count():
		return ""
	return EditorHelp.tooltip(editor.get_line(line), col, python_mode)


func show_tip_at(line: int, col: int) -> String:
	var text := tooltip_at(line, col)
	if text == "":
		hide_tip()
		return ""
	_tip_label.text = text
	_tip.reset_size()
	var r := editor.get_rect_at_line_column(line, col)
	var p := editor.global_position + Vector2(r.position) + Vector2(0, r.size.y + 6)
	var vp := get_viewport_rect().size
	_tip.global_position = Vector2(minf(p.x, vp.x - _tip.size.x - 8), minf(p.y, vp.y - _tip.size.y - 8))
	_tip.visible = true
	return text


func hide_tip() -> void:
	if _tip:
		_tip.visible = false


func tip_text() -> String:
	return _tip_label.text if _tip.visible else ""


func _on_editor_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		var lc := editor.get_line_column_at_pos(Vector2i(event.position), false)
		if lc.x < 0 or lc.y < 0:
			hide_tip()
		else:
			show_tip_at(lc.y, lc.x)
		editor.tooltip_text = ""
	if event is InputEventKey and event.pressed and not event.echo:
		hide_tip()
		if locked_lines.size() > 0 and editor.get_caret_line() in locked_lines and _is_edit_key(event):
			editor.accept_event()


func _is_edit_key(e: InputEventKey) -> bool:
	if e.ctrl_pressed and e.keycode in [KEY_C, KEY_A]:
		return false
	return e.unicode != 0 or e.keycode in [KEY_BACKSPACE, KEY_DELETE, KEY_ENTER, KEY_KP_ENTER, KEY_TAB]


# ---------------------------------------------------------------- panel proměnných, Vysvětli řádek

func _build_debug_bar() -> void:
	_debug_bar = HBoxContainer.new()
	_debug_bar.hide()
	_debug_bar.add_theme_constant_override("separation", 8)
	_tools.add_child(_debug_bar)
	_tools.move_child(_debug_bar, _insert_menu.get_index() + 1)
	_debug_step = Button.new()
	_debug_step.text = "Krokovat" if Loc.language == "cs" else "Step through"
	_debug_step.pressed.connect(_step_debugger)
	_debug_bar.add_child(_debug_step)
	_debug_stop = Button.new()
	_debug_stop.text = "Ukončit" if Loc.language == "cs" else "Stop"
	_debug_stop.hide()
	_debug_stop.pressed.connect(_stop_debugging)
	_debug_bar.add_child(_debug_stop)
	_debug_status = Label.new()
	_debug_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_debug_status.hide()
	add_child(_debug_status)


## Hláška krokování má vlastní řádek pod nástroji; prázdná nezabírá místo.
func _say_debug(text: String) -> void:
	_debug_status.text = text
	_debug_status.visible = not text.is_empty()


func set_variables_visible(on: bool) -> void:
	_variables_requested = on
	if _debug_line >= 0:
		_stop_debugging(false)
	_debug_bar.visible = on and not native and (early_steps or GameState.language_phase >= 3) and trace_provider.is_valid()
	_refresh_variables()


func replay_trace() -> void:
	_stop_debugging(false)
	_step_debugger()


func replay_recording(result: Dictionary) -> void:
	_stop_debugging(false)
	_debug_events = result.get("trace", [])
	_debug_values = []
	_debug_cursor = 0
	_debug_end = "Konec záznamu" if Loc.language == "cs" else "End of recording"
	_debug_bar.show()
	_debug_step.text = "Další krok" if Loc.language == "cs" else "Next step"
	_debug_stop.show()
	_advance_debugger()


func _step_debugger() -> void:
	if _debug_line < 0:
		if not compile_now().get("ok", false):
			return
		var result: Dictionary = trace_provider.call(runtime, true)
		_debug_events = result.get("trace", [])
		_debug_values = []
		_debug_cursor = 0
		_debug_end = "Konec běhu" if Loc.language == "cs" else "End of run"
		if result.get("trace_truncated", false):
			_debug_end = "Dosažen limit záznamu" if Loc.language == "cs" else "Trace limit reached"
		elif not result.get("ok", false) and not result.get("errors", []).is_empty():
			_debug_end = str(result.errors[0].message)
		if _debug_events.is_empty():
			_say_debug(_debug_end)
			return
		_debug_step.text = "Další krok" if Loc.language == "cs" else "Next step"
		_debug_stop.show()
	_advance_debugger()


func _advance_debugger() -> void:
	while _debug_cursor < _debug_events.size():
		var entry: Dictionary = _debug_events[_debug_cursor]
		_debug_cursor += 1
		var condition := str(entry.get("condition", ""))
		if entry.get("statement", false) or not condition.is_empty():
			var cs := Loc.language == "cs"
			_debug_line = int(entry.line) - 1
			_say_debug(("Řádek %d" if cs else "Line %d") % int(entry.line))
			var hint := "Před vykonáním řádku." if cs else "Before this line runs."
			if not condition.is_empty():
				var passed: bool = entry.value == "true"
				if condition == "if":
					hint = ("Podmínka platí. Provede se větev if." if cs else "The condition is true. Run the if branch.") if passed else (
						"Podmínka neplatí. Větev if se přeskočí." if cs else "The condition is false. Skip the if branch.")
				else:
					hint = ("Podmínka platí. Cyklus pokračuje." if cs else "The condition is true. Continue the loop.") if passed else (
						"Podmínka neplatí. Cyklus skončí." if cs else "The condition is false. End the loop.")
				_debug_status.text += " · " + hint
			variables.set_trace(_debug_values, hint)
			_mark_lines()
			if _debug_line >= 0 and _debug_line < editor.get_line_count():
				editor.set_caret_line(_debug_line)
				editor.center_viewport_to_caret()
			return
		_debug_values.append(entry)
	variables.set_trace(_debug_values)
	_stop_debugging(false)
	_say_debug(_debug_end)


func _stop_debugging(refresh := true) -> void:
	_debug_line = -1
	_debug_events = []
	_debug_values = []
	_debug_step.text = "Krokovat" if Loc.language == "cs" else "Step through"
	_debug_stop.hide()
	_say_debug("")
	_mark_lines()
	if refresh:
		_refresh_variables()


func _refresh_variables() -> void:
	if variables == null or _debug_line >= 0:
		return
	variables.visible = _variables_requested and not _diags.any(func(d): return d.severity == "error")
	if not variables.visible or not last_result.get("ok", false):
		return
	if not trace_provider.is_valid():
		return
	var r: Dictionary = trace_provider.call(runtime, false)
	if r.is_empty():
		return
	variables.set_trace(r.get("trace", []))


## Výchozí trace pro kouzla: suchý běh cast() nad fantomovým nepřítelem.
static func spell_trace(rt: RefCounted, statements := false) -> Dictionary:
	var host := SpellHost.new(null)
	host.dry = true
	rt.set_host(host.call_api)
	return rt.run("cast", [1, Entities.WORLD_ID], {"max_steps": 20000, "seed": 1, "trace": true, "trace_statements": statements, "max_trace": 200})


func explain_current_line() -> String:
	return explain_line(editor.get_caret_line())


func explain_line(line: int) -> String:
	var t := ""
	if last_result.get("ok", false) or runtime.is_compiled():
		t = runtime.explain_line(line + 1)
	if t == "":
		var src := editor.get_line(line).strip_edges()
		if not python_mode and src in ["{", "}", "};"]:
			t = "Složená závorka ohraničuje blok – příkazy, které patří k sobě (tělo funkce, if, cyklu)."
		elif src.begins_with("#" if python_mode else "//"):
			t = "Komentář – poznámka pro lidi, počítač ho přeskočí."
		elif src == "":
			t = "Prázdný řádek – nic nedělá, jen dělá kód přehlednější."
		elif not last_result.get("ok", false):
			t = "Nejdřív oprav chyby v kódu, pak ti řádek vysvětlím."
	_explain.text = ("Řádek %d: " % (line + 1)) + t if t != "" else ""
	_explain.visible = t != ""
	return t


# ---------------------------------------------------------------- paleta dílků, historie

func refresh_palette() -> void:
	if _palette == null:
		return
	for c in _palette.get_children():
		c.queue_free()
	var popup := _insert_menu.get_popup() if _insert_menu else null
	if popup:
		popup.clear()
		popup.add_theme_font_size_override("font_size", UiTheme.FONT_SIZE)
	if _insert_menu:
		_insert_menu.visible = compact_tools and palette_enabled and not has_template()
	if has_template() or not palette_enabled:
		return
	var phase := int(flags.get("phase", 8))
	var snippets := [[1, "Python print", "print(0)"], [1, "Ohnivá střela", "me.shoot(Element.FIRE, me.facing(), 5)"],
		[2, "if", "if True:\n    pass"], [3, "for", "for i in range(3):\n    pass"]] if python_mode else SNIPPETS
	for s in snippets:
		if int(s[0]) > phase:
			continue
		var b := Button.new()
		b.text = "+ " + str(s[1])
		b.focus_mode = Control.FOCUS_NONE
		b.tooltip_text = ("Vloží: " if Loc.language == "cs" else "Inserts: ") + str(s[2])
		b.pressed.connect(insert_snippet.bind(str(s[2])))
		_palette.add_child(b)
		if popup:
			popup.add_item(str(s[1]))
			popup.set_item_metadata(popup.item_count - 1, str(s[2]))
			popup.set_item_tooltip(popup.item_count - 1, str(s[2]))


func insert_snippet(snippet: String) -> void:
	if has_template() or editor.get_caret_line() in locked_lines:
		return
	var indent := editor.get_line(editor.get_caret_line()).length() - editor.get_line(editor.get_caret_line()).strip_edges(true, false).length()
	editor.insert_text_at_caret(snippet.replace("\n", "\n" + " ".repeat(indent)))
	editor.grab_focus()


## Zapamatuje si aktuální pokus (volá okno při spuštění testů / uložení).
func remember() -> void:
	var code := get_code()
	if history.is_empty() or history.back() != code:
		history.append(code)
		if history.size() > 20:
			history.remove_at(0)
	_history_btn.visible = history.size() > 1


func restore_previous() -> bool:
	var code := get_code()
	for i in range(history.size() - 1, -1, -1):
		if history[i] != code:
			set_code(history[i])
			history.resize(i + 1)
			_history_btn.visible = history.size() > 1
			return true
	return false


# ---------------------------------------------------------------- doplňování

func _api_allowed(key: String) -> bool:
	if key == "":
		return true
	var api: Array = flags.get("api", [])
	return api.is_empty() or key in api


func _on_completion_requested() -> void:
	var line := editor.get_line(editor.get_caret_line()).substr(0, editor.get_caret_column())
	if python_mode:
		var options := ["def ", "if ", "for ", "while ", "return ", "range(", "print(", "len("]
		if RegEx.create_from_string("Element\\.\\w*$").search(line):
			options = []
			for element in GameState.PythonRuntime.ELEMENTS:
				if Skills.knows_element(GameState.PythonRuntime.ELEMENTS.find(element)):
					options.append(element)
		elif RegEx.create_from_string("me\\.\\w*$").search(line):
			options = ["shoot(", "facing()", "pos()", "heal(", "shield(", "hp()", "mana()"]
		elif RegEx.create_from_string("world\\.\\w*$").search(line):
			options = ["nearest_enemy()", "enemies()", "time()"]
		for option in options:
			editor.add_code_completion_option(CodeEdit.KIND_PLAIN_TEXT, option, option)
		editor.update_code_completion_options(true)
		return
	if line.ends_with("Element::") or RegEx.create_from_string("Element::\\w*$").search(line) != null:
		for i in ELEMENTS.size():
			var e: Array = ELEMENTS[i]
			var lock := "" if Skills.knows_element(i) else " 🔒"
			editor.add_code_completion_option(CodeEdit.KIND_CONSTANT, "%s — %s%s" % [e[0], e[1], lock], e[0])
		editor.update_code_completion_options(true)
		return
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
		for o in API_COMPLETIONS.get(t, []):
			if _api_allowed(str(o[2])):
				editor.add_code_completion_option(CodeEdit.KIND_FUNCTION, "%s — %s" % [o[0], o[1]], o[0])
	else:
		var phase := int(flags.get("phase", 8))
		for o in GLOBAL_COMPLETIONS:
			if int(o[2]) <= phase:
				editor.add_code_completion_option(CodeEdit.KIND_PLAIN_TEXT, "%s — %s" % [str(o[0]).replace("\n", " "), o[1]], o[0])
	editor.update_code_completion_options(true)


func error_count() -> int:
	return _diags.filter(func(d): return d.severity == "error").size()


func _create_highlighter() -> SyntaxHighlighter:
	if not python_mode:
		return CppHighlighter.new()
	var highlighter := CodeHighlighter.new()
	highlighter.number_color = Color("#ffc990")
	highlighter.symbol_color = Color("#cfc2dd")
	highlighter.function_color = Color("#a5e5e3")
	highlighter.member_variable_color = Color("#e8d6ed")
	for keyword in ["def", "return", "pass", "if", "elif", "else", "for", "in", "while", "and", "or", "not", "is", "None", "True", "False", "break", "continue", "try", "except", "finally", "raise", "assert"]:
		highlighter.add_keyword_color(keyword, Color("#91c8ff"))
	highlighter.add_color_region("#", "", Color("#9bab92"), true)
	highlighter.add_color_region("\"", "\"", Color("#bedd91"))
	highlighter.add_color_region("'", "'", Color("#bedd91"))
	return highlighter

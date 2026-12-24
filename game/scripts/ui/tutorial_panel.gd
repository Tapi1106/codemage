class_name TutorialPanel
extends Control
## Panel mistryně Ady v prologu: portrét, krok X/13, replika (max. 3 věty), cíl a tlačítko Pomoc.
## Pro kroky Předpověz a Skládačka ukáže vlastní okno uprostřed obrazovky.

signal help_pressed
signal continue_pressed
signal window_visibility_changed

const RollingScroll = preload("res://scripts/ui/rolling_scroll.gd")


func set_scroll_available(available: bool) -> void:
	_scroll_host.visible = available
	_scroll_tab.visible = available

var predict_answered := false
var _title: Label
var _text: Label
var _goal: Label
var _help: Button
var _continue: Button
var _offer: Label
var _window: PanelContainer
var _window_body: VBoxContainer
var parsons: ParsonsPanel
var _parsons_result: Label
var _scroll_host: ScrollContainer
var _portrait: TextureRect
var _shortcut_hint: Label
var _hud: Hud
var _scroll: Control
var _scroll_tab: Button
var _scroll_expanded := true


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	theme = UiTheme.get_theme()
	var panel := PanelContainer.new()
	panel.name = "AdaPanel"
	panel.add_theme_stylebox_override("panel", UiTheme.parchment_style())
	_scroll_host = ScrollContainer.new()
	_scroll_host.mouse_filter = Control.MOUSE_FILTER_PASS
	_scroll_host.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	add_child(_scroll_host)
	_scroll = RollingScroll.new()
	_scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_scroll.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_scroll_host.add_child(_scroll)
	_scroll_tab = Button.new()
	_scroll_tab.text = "Sbalit svitek Ady" if Loc.language == "cs" else "Roll up Ada's scroll"
	add_child(_scroll_tab)
	_scroll_tab.pressed.connect(func():
		_scroll_expanded = not _scroll_expanded
		_scroll_tab.text = ("Sbalit svitek Ady" if _scroll_expanded else "Svitek Ady") if Loc.language == "cs" else ("Roll up Ada's scroll" if _scroll_expanded else "Ada's scroll")
		_scroll.roll(_scroll_expanded)
	)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 14)
	panel.add_child(row)
	var portrait := TextureRect.new()
	_portrait = portrait
	var at := AtlasTexture.new()
	at.atlas = load("res://assets/sprites/characters/npc_ada.png")
	at.region = Rect2(13, 8, 38, 38)
	portrait.texture = at
	portrait.custom_minimum_size = Vector2(112, 112)
	portrait.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	portrait.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	portrait.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	row.add_child(portrait)
	var col := VBoxContainer.new()
	col.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	col.add_theme_constant_override("separation", 6)
	row.add_child(col)
	_title = Label.new()
	_title.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_title.add_theme_color_override("font_color", Color("#7a1f2b"))
	_title.add_theme_font_size_override("font_size", UiTheme.FONT_SIZE)
	col.add_child(_title)
	_text = Label.new()
	_text.name = "AdaText"
	_text.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_text.add_theme_color_override("font_color", UiTheme.INK)
	_text.size_flags_vertical = Control.SIZE_EXPAND_FILL
	col.add_child(_text)
	_goal = Label.new()
	_goal.name = "Goal"
	_goal.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_goal.add_theme_color_override("font_color", Color("#1d3b2a"))
	col.add_child(_goal)
	_offer = Label.new()
	_offer.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_offer.add_theme_color_override("font_color", Color("#7a1f2b"))
	_offer.visible = false
	col.add_child(_offer)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 12)
	col.add_child(buttons)
	_help = Button.new()
	_help.text = "Pomoc" if Loc.language == "cs" else "Help"
	_help.focus_mode = Control.FOCUS_NONE
	_help.pressed.connect(func(): help_pressed.emit())
	buttons.add_child(_help)
	_continue = UiTheme.make_primary(Button.new())
	_continue.text = "Pokračovat" if Loc.language == "cs" else "Continue"
	_continue.visible = false
	_continue.pressed.connect(func(): _hide_window(); continue_pressed.emit())
	buttons.add_child(_continue)
	_scroll.setup(panel, _scroll_expanded)
	resized.connect(_layout_roll)
	_layout_roll()

	_window = PanelContainer.new()
	_window.name = "TutorialWindow"
	_window.add_theme_stylebox_override("panel", UiTheme.frame_style())
	_window.visible = false
	_window.visibility_changed.connect(window_visibility_changed.emit)
	add_child(_window)
	_window_body = VBoxContainer.new()
	_window_body.add_theme_constant_override("separation", 12)
	_window.add_child(_window_body)
	resized.connect(_place_window)
	_place_window()


## Okno skládačky a předpovědi uprostřed; v menší ploše se zúží s ní.
func _place_window() -> void:
	var space := Vector2(minf(1280.0, size.x - 32.0), minf(560.0, size.y - 32.0))
	Hud.place(_window, Control.PRESET_CENTER, -space / 2.0, space)


## Svitek stojí pod zkratkami a nad kouzly a HUD o něm ví, aby pod něj neschoval výzvu.
func follow_hud(hud: Hud) -> void:
	_hud = hud
	_shortcut_hint = hud.shortcut_hint()
	_shortcut_hint.resized.connect(_layout_roll)
	hud.layout_changed.connect(_layout_roll)
	_scroll_host.visibility_changed.connect(_report_side)
	_scroll.resized.connect(_report_side)
	_layout_roll()


func _report_side() -> void:
	if is_instance_valid(_hud) and is_inside_tree():
		var seen := _scroll_host.get_global_rect().intersection(_scroll.get_global_rect())
		_hud.set_side_panel(seen if _scroll_host.is_visible_in_tree() else Rect2())


func _layout_roll() -> void:
	var margin := minf(18.0, size.x * 0.035)
	var available_width := maxf(1.0, size.x - 2.0 * margin)
	var tab_width := minf(maxf(228.0, _scroll_tab.get_combined_minimum_size().x), available_width)
	var panel_width := minf(530.0, available_width)
	var hint_bottom := _shortcut_hint.get_global_rect().end.y - global_position.y if is_instance_valid(_shortcut_hint) else 0.0
	var tab_y := maxf(minf(145.0, size.y * 0.20), hint_bottom + 12.0)
	var tab_height := maxf(40.0, _scroll_tab.get_combined_minimum_size().y)
	Hud.place(_scroll_tab, Control.PRESET_TOP_RIGHT, Vector2(-tab_width - margin, tab_y), Vector2(tab_width, tab_height))
	var panel_y := tab_y + tab_height + 5.0
	var footer := minf(155.0, maxf(76.0, size.x * 0.12))
	if is_instance_valid(_hud):
		footer = maxf(footer, size.y - (_hud.layout.spells as Rect2).position.y + 12.0)
	var available_height := maxf(0.0, size.y - panel_y - footer)
	Hud.place(_scroll_host, Control.PRESET_TOP_RIGHT, Vector2(-panel_width - margin, panel_y), Vector2(panel_width, available_height))
	_portrait.visible = panel_width >= 360.0
	var portrait_size := minf(112.0, panel_width * 0.21)
	_portrait.custom_minimum_size = Vector2(portrait_size, portrait_size)
	_report_side.call_deferred()


func show_step(index: int, total: int, title: String, ada: String, goal: String) -> void:
	_title.text = "Mistryně Ada · krok %d/%d: %s" % [index, total - 1, title]
	_text.text = ada
	_goal.text = ("Cíl: " if Loc.language == "cs" else "Goal: ") + goal
	_continue.visible = false
	predict_answered = false
	hide_help_offer()
	_hide_window()


func say(text: String) -> void:
	if text != "":
		_text.text = text


func ada_text() -> String:
	return _text.text


func goal_text() -> String:
	return _goal.text


func offer_help(text: String) -> void:
	_offer.text = text
	_offer.visible = true


func hide_help_offer() -> void:
	if _offer:
		_offer.visible = false


func show_continue() -> void:
	_continue.visible = true


func _hide_window() -> void:
	if _window:
		_window.visible = false
	if get_tree() and _window_shown_pause:
		get_tree().paused = false
		_window_shown_pause = false


var _window_shown_pause := false


func _open_window(title: String) -> void:
	for c in _window_body.get_children():
		c.queue_free()
	var t := Label.new()
	t.text = title
	t.add_theme_font_size_override("font_size", UiTheme.TITLE_SIZE)
	t.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	t.add_theme_color_override("font_color", UiTheme.ACCENT)
	_window_body.add_child(t)
	_window.visible = true
	if get_tree() and not get_tree().paused:
		get_tree().paused = true
		_window_shown_pause = true


## Předpověz: kódy kouzel vedle sebe a tlačítka s odpověďmi.
func show_predict(p: Dictionary) -> void:
	_open_window("Které kouzlo bude silnější?" if Loc.language == "cs" else "Which spell is stronger?")
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 16)
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_window_body.add_child(row)
	var buttons := HBoxContainer.new()
	buttons.add_theme_constant_override("separation", 16)
	for i in p.options.size():
		var o: Dictionary = p.options[i]
		var label := Tutorial.txt(o.label)
		if str(o.code) != "":
			var v := VBoxContainer.new()
			v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
			row.add_child(v)
			var l := Label.new()
			l.text = "Kouzlo " + label
			l.add_theme_color_override("font_color", UiTheme.TEXT)
			v.add_child(l)
			var code := CodeEdit.new()
			code.editable = false
			code.text = str(o.code)
			code.syntax_highlighter = LanguageHighlighter.new(CodeLanguage.current())
			code.custom_minimum_size = Vector2(0, 120)
			code.size_flags_vertical = Control.SIZE_EXPAND_FILL
			code.wrap_mode = TextEdit.LINE_WRAPPING_BOUNDARY
			code.add_theme_font_size_override("font_size", Settings.editor_font_size)
			v.add_child(code)
		var b := Button.new()
		b.name = "Answer%d" % i
		b.text = ("%s je silnější" % label) if str(o.code) != "" else label.left(1).to_upper() + label.substr(1)
		b.custom_minimum_size = Vector2(180, 48)
		b.pressed.connect(_on_predict.bind(i))
		buttons.add_child(b)
	_window_body.add_child(buttons)
	var note := Label.new()
	note.name = "PredictNote"
	note.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	note.add_theme_color_override("font_color", UiTheme.DIM)
	_window_body.add_child(note)
	var cont: Button = UiTheme.make_primary(Button.new())
	cont.size_flags_horizontal = Control.SIZE_SHRINK_END
	cont.name = "PredictContinue"
	cont.text = "Pokračovat" if Loc.language == "cs" else "Continue"
	cont.visible = false
	cont.pressed.connect(func(): _hide_window(); continue_pressed.emit())
	_window_body.add_child(cont)


func _on_predict(i: int) -> void:
	Tutorial.answer_predict(i)
	var note: Label = _window_body.get_node_or_null("PredictNote")
	if note:
		note.text = _text.text
	var cont: Button = _window_body.get_node_or_null("PredictContinue")
	if cont:
		cont.visible = true


## Skládačka: ParsonsPanel + Zkontrolovat.
func show_parsons(p: Dictionary) -> void:
	_open_window("Skládačka: seřaď řádky funkce" if Loc.language == "cs" else "Puzzle: order the lines")
	parsons = ParsonsPanel.new()
	parsons.custom_minimum_size = Vector2(0, 330)
	_window_body.add_child(parsons)
	parsons.setup(p.lines, p.get("distractors", []), 11)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	_window_body.add_child(row)
	var check: Button = UiTheme.make_primary(Button.new())
	check.name = "ParsonsCheck"
	check.text = "Zkontrolovat" if Loc.language == "cs" else "Check"
	check.pressed.connect(check_parsons)
	row.add_child(check)
	_parsons_result = Label.new()
	_parsons_result.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_parsons_result.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_parsons_result.add_theme_color_override("font_color", UiTheme.DIM)
	row.add_child(_parsons_result)


func check_parsons() -> Dictionary:
	var r := Tutorial.submit_parsons(parsons.code())
	if r.ok:
		_hide_window()
	elif _parsons_result:
		_parsons_result.text = _text.text
	return r


func window_visible() -> bool:
	return _window.visible

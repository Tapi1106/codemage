extends Control
## Hlavní menu: nová hra, pokračovat (nejnovější uložení), Uložené hry, nastavení, konec.

var _settings: SettingsPanel
var saves_panel: VBoxContainer   ## D-174: Uložené hry
var saves_button: Button
var saves_browser: SaveBrowser
var _continue_button: Button
var _menu_scroll: ScrollContainer
var _menu_row: BoxContainer
var _menu_panel: PanelContainer


func _ready() -> void:
	theme = UiTheme.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var bg := ColorRect.new()
	bg.color = Color("#1a1420")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	# Statický snímek kryje start přehrávače a slouží jako záloha.
	var art := TextureRect.new()
	art.name = "MenuArt"
	art.texture = load("res://assets/ui/menu_bg.jpg")
	art.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	art.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	art.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(art)
	_add_flythrough()
	var shade := TextureRect.new()
	var grad := Gradient.new()
	grad.set_color(0, Color(0.06, 0.04, 0.08, 0.88))
	grad.set_color(1, Color(0.06, 0.04, 0.08, 0.05))
	grad.add_point(0.45, Color(0.06, 0.04, 0.08, 0.55))
	var gtex := GradientTexture2D.new()
	gtex.gradient = grad
	gtex.width = 256
	gtex.height = 4
	shade.texture = gtex
	shade.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	shade.stretch_mode = TextureRect.STRETCH_SCALE
	shade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	shade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(shade)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiTheme.frame_style())
	add_child(panel)
	panel.name = "MenuPanel"
	_menu_panel = panel
	var scroll := ScrollContainer.new()
	_menu_scroll = scroll
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	panel.add_child(scroll)
	var row := BoxContainer.new()
	_menu_row = row
	row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.size_flags_vertical = Control.SIZE_EXPAND_FILL
	row.add_theme_constant_override("separation", 30)
	scroll.add_child(row)
	var col := VBoxContainer.new()
	col.custom_minimum_size = Vector2(420, 0)
	col.add_theme_constant_override("separation", 12)
	row.add_child(col)
	var title := Label.new()
	title.text = "CodeMage"
	title.add_theme_font_size_override("font_size", 66)
	title.add_theme_color_override("font_color", UiTheme.ACCENT)
	col.add_child(title)
	var sub := Label.new()
	sub.text = "Jazyk nové hry" if Loc.language == "cs" else "New game language"
	sub.add_theme_color_override("font_color", UiTheme.DIM)
	col.add_child(sub)
	var language_choice := OptionButton.new()
	language_choice.add_item("C++")
	language_choice.add_item("Python")
	col.add_child(language_choice)
	language_choice.item_selected.connect(func(index):
		_new_game_language = "python" if index == 1 else "cpp"
		if is_instance_valid(_skip) and _skip.visible:
			_show_skip_test())
	_button(col, "Nová hra" if Loc.language == "cs" else "New game",
		func(): Tutorial.start_new_game(_new_game_language))
	_button(col, "Už znám základy" if Loc.language == "cs" else "I know the basics", _show_skip_test)
	_continue_button = _button(col, "Pokračovat" if Loc.language == "cs" else "Continue",
		_continue_latest)
	_continue_button.name = "Continue"
	saves_button = _button(col, "Uložené hry" if Loc.language == "cs" else "Saved games", toggle_saves)
	saves_button.toggle_mode = true
	_button(col, Loc.t("ui.settings"), func():
		if is_instance_valid(_skip):
			_skip.hide()
		saves_panel.visible = false
		saves_button.set_pressed_no_signal(false)
		_settings.visible = not _settings.visible
		_fit_panel.call_deferred()
		if _settings.visible:
			_scroll_to_details(_settings)
	)
	var footer := HBoxContainer.new()
	col.add_child(footer)
	_button(footer, Loc.t("ui.keyboard"), func(): KeyboardSettings.open_from(self)).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_button(footer, Loc.t("ui.credits"), _show_credits).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_button(footer, Loc.t("ui.quit"), func(): get_tree().quit()).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_settings = SettingsPanel.new()
	_settings.visible = false
	_settings.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(_settings)
	saves_panel = VBoxContainer.new()
	saves_panel.name = "SavedGames"
	saves_panel.visible = false
	saves_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(saves_panel)
	saves_browser = SaveBrowser.new()
	saves_browser.changed.connect(_refresh_continue)
	saves_panel.add_child(saves_browser)
	_refresh_continue()
	resized.connect(_fit_panel)
	row.minimum_size_changed.connect(_fit_panel, CONNECT_DEFERRED)
	_fit_panel()
	Audio.play_music("village")


func _add_flythrough() -> void:
	const VIDEO := "res://assets/ui/menu_flythrough.ogv"
	if DisplayServer.get_name() == "headless" or not ResourceLoader.exists(VIDEO, "VideoStream"):
		return
	var video := VideoStreamPlayer.new()
	video.name = "RegionFlythrough"
	video.stream = load(VIDEO)
	video.expand = true
	video.loop = true
	video.mouse_filter = Control.MOUSE_FILTER_IGNORE
	video.modulate.a = 0.0
	add_child(video)
	var fit := func() -> void:
		var width := maxf(size.x, size.y * 16.0 / 9.0)
		video.size = Vector2(width, width * 9.0 / 16.0)
		video.position = (size - video.size) * 0.5
	resized.connect(fit)
	fit.call()
	video.play()
	create_tween().tween_property(video, "modulate:a", 1.0, 0.38).set_delay(0.15)


func _fit_panel() -> void:
	var viewport_size := get_viewport_rect().size
	var compact := viewport_size.x < 850.0 or viewport_size.aspect() < 1.25
	_menu_row.vertical = compact
	# D-194: bez otevřených podrobností je panel úzký vlevo, ať je vidět pozadí (dřív půlka prázdného okna)
	var details := _settings.visible or saves_panel.visible or (is_instance_valid(_skip) and _skip.visible)
	var design_size := Vector2(640, 630) if compact else (Vector2(1120, 680) if details else Vector2(500, 560))
	if saves_panel.visible and not compact:
		design_size = Vector2(1300, 700)   # seznam uložení potřebuje víc místa
	var usable_size := (viewport_size - Vector2(36, 36)).max(Vector2.ONE)
	var factor := minf(usable_size.x / design_size.x, usable_size.y / design_size.y)
	if not compact and not details:
		factor = minf(factor, minf(usable_size.x / 1120.0, usable_size.y / 680.0))
	_menu_panel.pivot_offset = design_size / 2.0
	_menu_panel.scale = Vector2.ONE * factor
	Hud.place(_menu_panel, Control.PRESET_CENTER, -design_size / 2.0, design_size)
	if not compact and not details:
		var left := viewport_size.x * 0.07 + design_size.x * (factor - 1.0) / 2.0
		_menu_panel.position.x = left


## D-174: Uložené hry – seznam všech uložení (SaveBrowser).
func toggle_saves() -> void:
	var open_it := not saves_panel.visible
	_settings.visible = false
	if is_instance_valid(_skip):
		_skip.hide()
	saves_panel.visible = open_it
	saves_button.set_pressed_no_signal(open_it)
	_fit_panel.call_deferred()
	if open_it:
		saves_browser.reset_view()
		saves_browser.focus_selected.call_deferred()
		_scroll_to_details(saves_panel)


func _refresh_continue() -> void:
	_continue_button.disabled = GameState.latest_save_slot() == GameState.NO_SAVE


## Pokračovat = nejnovější platné uložení libovolného druhu (ruční, rychlé i automatické).
func _continue_latest() -> void:
	var slot := GameState.latest_save_slot()
	if slot != GameState.NO_SAVE and GameState.load_game(slot):
		return
	_refresh_continue()
	if not saves_panel.visible:
		toggle_saves()


## „Už znám základy“ (DESIGN_ONBOARDING §3): 3 otázky; kdo projde, začne rovnou ve vesnici.
var _skip: VBoxContainer
var _skip_answers: Array = []
var _new_game_language := "cpp"


func _show_skip_test() -> void:
	_settings.visible = false
	saves_panel.visible = false
	saves_button.set_pressed_no_signal(false)
	if _skip:
		_skip.queue_free()
	_skip = VBoxContainer.new()
	_skip.name = "SkipTest"
	_skip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_skip.add_theme_constant_override("separation", 8)
	_settings.get_parent().add_child(_skip)
	_fit_panel.call_deferred()
	var qs := Tutorial.skip_questions(_new_game_language)
	_skip_answers = []
	_skip_answers.resize(qs.size())
	_skip_answers.fill(-1)
	var feedback := VBoxContainer.new()
	feedback.hide()
	for i in qs.size():
		var l := Label.new()
		l.text = "%d. %s" % [i + 1, Tutorial.txt(qs[i].q)]
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.add_theme_color_override("font_color", UiTheme.ACCENT)
		_skip.add_child(l)
		var group := ButtonGroup.new()
		for j in qs[i].options.size():
			var b := CheckBox.new()
			b.button_group = group
			b.text = Tutorial.txt(qs[i].options[j])
			b.toggled.connect(func(on):
				if on:
					_skip_answers[i] = j
					feedback.hide())
			_skip.add_child(b)
	var go := Button.new()
	go.text = "Vyhodnotit" if Loc.language == "cs" else "Check"
	go.name = "Evaluate"
	go.pressed.connect(_submit_skip_test.bind(feedback))
	_skip.add_child(go)
	_skip.add_child(feedback)
	var l := Label.new()
	l.text = "Něco nesedí – nevadí! Prolog s mistryní Adou ti základy ukáže za půl hodiny." if Loc.language == "cs" else "Not quite – the prologue will teach you."
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	feedback.add_child(l)
	var b := Button.new()
	b.text = "Začít prologem" if Loc.language == "cs" else "Start the prologue"
	b.pressed.connect(func(): Tutorial.start_new_game(_new_game_language))
	feedback.add_child(b)
	_scroll_to_details(_skip)


func _scroll_to_details(details: Control) -> void:
	if not _menu_row.vertical:
		return
	await get_tree().process_frame
	if is_instance_valid(details) and details.visible:
		_menu_scroll.scroll_vertical = roundi(details.position.y)


func _submit_skip_test(feedback: VBoxContainer) -> void:
	if Tutorial.check_skip_test(_skip_answers, _new_game_language):
		Tutorial.skip_prologue(true, _new_game_language)
		return
	feedback.show()


func _show_credits() -> void:
	var credits := AcceptDialog.new()
	credits.title = Loc.t("ui.credits")
	credits.dialog_text = Loc.t("ui.credits_text").replace("\\n", "\n")
	credits.ok_button_text = Loc.t("ui.credits_close")
	credits.theme = UiTheme.get_theme()
	credits.confirmed.connect(credits.queue_free)
	credits.canceled.connect(credits.queue_free)
	add_child(credits)
	credits.popup_centered(Vector2i(610, 280))


func _button(parent: Control, text: String, cb: Callable) -> Button:
	var b := Button.new()
	b.text = text
	b.pressed.connect(cb)
	parent.add_child(b)
	return b

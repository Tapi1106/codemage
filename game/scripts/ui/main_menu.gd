extends Control
## Hlavní menu: nová hra, pokračovat (autosave), načíst slot, nastavení, konec.

var _settings: SettingsPanel


func _ready() -> void:
	theme = UiTheme.get_theme()
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var bg := ColorRect.new()
	bg.color = Color("#1a1420")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(bg)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiTheme.book_style())
	add_child(panel)
	var fit_panel := func():
		var size := Vector2(1120, 840).min(get_viewport_rect().size - Vector2(36, 36))
		Hud.place(panel, Control.PRESET_CENTER, -size / 2.0, size)
	resized.connect(fit_panel)
	fit_panel.call()
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 30)
	panel.add_child(row)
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
	sub.text = "Kouzla jsou funkce v C++" if Loc.language == "cs" else "Spells are C++ functions"
	sub.add_theme_color_override("font_color", UiTheme.DIM)
	col.add_child(sub)
	_button(col, "Nová hra" if Loc.language == "cs" else "New game", func(): Tutorial.start_new_game())
	_button(col, "Už znám základy" if Loc.language == "cs" else "I know the basics", _show_skip_test)
	var cont := _button(col, "Pokračovat" if Loc.language == "cs" else "Continue", func(): GameState.load_game(0))
	cont.disabled = not GameState.has_save(0)
	for slot in [1, 2, 3]:
		var b := _button(col, "%s %d" % [Loc.t("ui.load"), slot], func(): GameState.load_game(slot))
		b.disabled = not GameState.has_save(slot)
	_button(col, Loc.t("ui.settings"), func(): _settings.visible = not _settings.visible)
	var footer := HBoxContainer.new()
	col.add_child(footer)
	_button(footer, Loc.t("ui.keyboard"), func(): KeyboardSettings.open_from(self)).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_button(footer, Loc.t("ui.credits"), _show_credits).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_button(footer, Loc.t("ui.quit"), func(): get_tree().quit()).size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_settings = SettingsPanel.new()
	_settings.visible = false
	_settings.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	row.add_child(_settings)
	Audio.play_music("village")


## „Už znám základy“ (DESIGN_ONBOARDING §3): 3 otázky; kdo projde, začne rovnou ve vesnici.
var _skip: VBoxContainer
var _skip_answers: Array = []


func _show_skip_test() -> void:
	_settings.visible = false
	if _skip:
		_skip.queue_free()
	_skip = VBoxContainer.new()
	_skip.name = "SkipTest"
	_skip.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_skip.add_theme_constant_override("separation", 8)
	_settings.get_parent().add_child(_skip)
	var qs: Array = Tutorial.data.get("skip_test", [])
	_skip_answers = []
	_skip_answers.resize(qs.size())
	_skip_answers.fill(-1)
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
			b.toggled.connect(func(on): if on: _skip_answers[i] = j)
			_skip.add_child(b)
	var go := Button.new()
	go.text = "Vyhodnotit" if Loc.language == "cs" else "Check"
	go.pressed.connect(_submit_skip_test)
	_skip.add_child(go)


func _submit_skip_test() -> void:
	if Tutorial.check_skip_test(_skip_answers):
		Tutorial.skip_prologue()
		return
	var l := Label.new()
	l.text = "Něco nesedí – nevadí! Prolog s mistryní Adou ti základy ukáže za půl hodiny." if Loc.language == "cs" else "Not quite – the prologue will teach you."
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_skip.add_child(l)
	var b := Button.new()
	b.text = "Začít prologem" if Loc.language == "cs" else "Start the prologue"
	b.pressed.connect(func(): Tutorial.start_new_game())
	_skip.add_child(b)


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

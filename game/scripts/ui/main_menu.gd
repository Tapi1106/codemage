extends Control
## Hlavní menu: nová hra, pokračovat (autosave), Uložené hry (sloty s datem), nastavení, konec.

var _settings: SettingsPanel
var saves_panel: VBoxContainer   ## D-174: Uložené hry
var saves_button: Button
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
	row.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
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
		func(): _load_slot(GameState.latest_autosave_slot()))
	_refresh_continue()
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
	saves_panel.add_theme_constant_override("separation", 12)
	row.add_child(saves_panel)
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


## D-174: Uložené hry – automatické uložení a 3 sloty, každý s datem a časem uložení, regionem a úrovní.
func toggle_saves() -> void:
	var open_it := not saves_panel.visible
	_settings.visible = false
	if is_instance_valid(_skip):
		_skip.hide()
	saves_panel.visible = open_it
	saves_button.set_pressed_no_signal(open_it)
	_fit_panel.call_deferred()
	if open_it:
		_build_saves()
		_scroll_to_details(saves_panel)


func _build_saves() -> void:
	for c in saves_panel.get_children():
		saves_panel.remove_child(c)
		c.queue_free()
	var cs := Loc.language == "cs"
	var head := Label.new()
	head.text = "Uložené hry" if cs else "Saved games"
	head.add_theme_font_size_override("font_size", 34)
	head.add_theme_color_override("font_color", UiTheme.ACCENT)
	saves_panel.add_child(head)
	for slot in [0, 1, 2, 3]:
		saves_panel.add_child(_save_row(slot))
	if GameState.has_save(GameState.PYTHON_AUTOSAVE):
		saves_panel.add_child(_save_row(GameState.PYTHON_AUTOSAVE))


func _save_row(slot: int) -> Control:
	var cs := Loc.language == "cs"
	var info := GameState.save_slot_info(slot)
	var card := PanelContainer.new()
	card.name = "Slot%d" % slot
	var style := StyleBoxFlat.new()
	style.bg_color = Color(0, 0, 0, 0.16) if info.exists else Color(0, 0, 0, 0.06)
	style.set_corner_radius_all(6)
	style.set_content_margin_all(12)
	card.add_theme_stylebox_override("panel", style)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 14)
	card.add_child(h)
	var left := VBoxContainer.new()
	left.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	h.add_child(left)
	var slot_label := Label.new()
	slot_label.text = ("Automatické uložení" if cs else "Autosave") if slot <= 0 else ("Slot %d" % slot)
	if not info.save_name.is_empty():
		slot_label.text += " · " + info.save_name
	if info.exists and not info.damaged:
		slot_label.text += " · " + GameState.coding_language_label(info.coding_language)
	slot_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	slot_label.add_theme_font_size_override("font_size", 24)
	slot_label.add_theme_color_override("font_color", UiTheme.TEXT if info.exists else UiTheme.DIM)
	left.add_child(slot_label)
	var detail := Label.new()
	detail.name = "Detail"
	detail.add_theme_font_size_override("font_size", 18)
	detail.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	detail.add_theme_color_override("font_color", UiTheme.DIM)
	if not info.exists:
		detail.text = "Prázdný slot" if cs else "Empty slot"
	elif info.damaged:
		detail.text = "Poškozená pozice" if cs else "Damaged save"
	else:
		detail.text = ("%s · úroveň %d" if cs else "%s · level %d") % [LearningProgress.region_name(int(info.region)) if int(info.region) > 0 else "", int(info.level)]
	left.add_child(detail)
	var when := VBoxContainer.new()
	when.custom_minimum_size = Vector2(140, 0)
	h.add_child(when)
	for part in [["Date", info.date], ["Time", info.time]]:
		var l := Label.new()
		l.name = part[0]
		l.text = str(part[1])
		l.horizontal_alignment = HORIZONTAL_ALIGNMENT_RIGHT
		l.add_theme_font_size_override("font_size", 21 if part[0] == "Date" else 20)
		l.add_theme_color_override("font_color", UiTheme.ACCENT if part[0] == "Date" else UiTheme.TEXT)
		when.add_child(l)
	var actions := VBoxContainer.new()
	actions.custom_minimum_size.x = 120
	actions.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(actions)
	var load_button := Button.new()
	load_button.name = "Load"
	load_button.text = Loc.t("ui.load")
	load_button.disabled = not info.exists or info.damaged
	load_button.pressed.connect(_load_slot.bind(slot))
	actions.add_child(load_button)
	if info.exists:
		var rename := _button(actions, "Přejmenovat" if cs else "Rename", _rename_save.bind(slot, info.save_name))
		rename.name = "Rename"
		rename.disabled = info.damaged
		var delete := _button(actions, "Smazat" if cs else "Delete", _confirm_delete_save.bind(slot, slot_label.text))
		delete.name = "Delete"
	return card


func _refresh_continue() -> void:
	var info := GameState.save_slot_info(GameState.latest_autosave_slot())
	_continue_button.disabled = not info.exists or info.damaged


func _rename_save(slot: int, current_name: String) -> void:
	var cs := Loc.language == "cs"
	var dialog := ConfirmationDialog.new()
	dialog.name = "RenameSaveDialog"
	dialog.title = "Přejmenovat pozici" if cs else "Rename save"
	dialog.ok_button_text = Loc.t("ui.save")
	dialog.cancel_button_text = "Zrušit" if cs else "Cancel"
	var field := LineEdit.new()
	field.name = "SaveName"
	field.max_length = GameState.SAVE_NAME_LENGTH
	field.placeholder_text = Loc.t("ui.save_name")
	field.text = current_name
	dialog.add_child(field)
	dialog.confirmed.connect(func():
		if GameState.rename_save(slot, field.text):
			_build_saves()
			_refresh_continue()
		else:
			_save_notice("Pozici se nepodařilo přejmenovat." if cs else "Could not rename the save.")
		dialog.queue_free())
	field.text_submitted.connect(func(_value: String): dialog.get_ok_button().pressed.emit())
	dialog.canceled.connect(dialog.queue_free)
	add_child(dialog)
	dialog.popup_centered(Vector2i(440, 0))
	field.grab_focus()
	field.select_all()


func _confirm_delete_save(slot: int, caption: String) -> void:
	var cs := Loc.language == "cs"
	var dialog := ConfirmationDialog.new()
	dialog.name = "DeleteSaveDialog"
	dialog.title = "Smazat pozici" if cs else "Delete save"
	dialog.dialog_text = ("Opravdu smazat pozici „%s“? Tuto akci nelze vrátit." if cs
		else "Delete “%s”? This cannot be undone.") % caption
	dialog.get_label().autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	dialog.ok_button_text = "Smazat" if cs else "Delete"
	dialog.cancel_button_text = "Zrušit" if cs else "Cancel"
	dialog.confirmed.connect(func():
		if GameState.delete_save(slot):
			_build_saves()
			_refresh_continue()
		else:
			_save_notice("Pozici se nepodařilo smazat." if cs else "Could not delete the save.")
		dialog.queue_free())
	dialog.canceled.connect(dialog.queue_free)
	add_child(dialog)
	dialog.popup_centered(Vector2i(460, 0))
	dialog.get_cancel_button().grab_focus()


func _load_slot(slot: int) -> void:
	if GameState.load_game(slot):
		return
	_save_notice("Pozici se nepodařilo načíst." if Loc.language == "cs" else "Could not load the game.")


func _save_notice(message: String) -> void:
	var notice := AcceptDialog.new()
	notice.dialog_text = message
	notice.confirmed.connect(notice.queue_free)
	notice.canceled.connect(notice.queue_free)
	add_child(notice)
	notice.popup_centered()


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

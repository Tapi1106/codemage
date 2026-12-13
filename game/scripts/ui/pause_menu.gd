class_name PauseMenu
extends GameWindow
## Pauza (Esc): pokračovat, uložit / načíst (3 sloty + autosave), nastavení, hlavní menu.

signal guide_requested

var _status: Label
var _slots_box: VBoxContainer
var _save_panel: VBoxContainer
var _slots := {}
var _editing_slot := 0
var _scroll: ScrollContainer
var _row: BoxContainer
var settings_panel: VBoxContainer
var keyboard_panel: VBoxContainer
var _keyboard: KeyboardSettings
var settings_button: Button
var keyboard_button: Button


func _init() -> void:
	super(Loc.t("ui.paused"), "wood", Vector2(1100, 820))
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	_scroll.follow_focus = true
	body.add_child(_scroll)
	_row = BoxContainer.new()
	_row.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_row.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	_row.add_theme_constant_override("separation", 20)
	_scroll.add_child(_row)
	var left := VBoxContainer.new()
	left.custom_minimum_size = Vector2(360, 0)
	_row.add_child(left)
	for b in [["ui.resume", close], ["ui.settings", _toggle_settings],
			["ui.keyboard", _toggle_keyboard],
			["ui.quit", func(): close(); get_tree().change_scene_to_file("res://scenes/main/main_menu.tscn")]]:
		var btn := Button.new()
		btn.text = Loc.t(b[0])
		btn.pressed.connect(b[1])
		left.add_child(btn)
		if b[0] == "ui.settings":
			settings_button = btn
		elif b[0] == "ui.keyboard":
			keyboard_button = btn
	for b in [settings_button, keyboard_button]:
		b.toggle_mode = true
		b.action_mode = BaseButton.ACTION_MODE_BUTTON_RELEASE
	var guide := Button.new()
	guide.text = "Příručka" if Loc.language == "cs" else "Guidebook"
	guide.pressed.connect(func():
		close()
		guide_requested.emit())
	left.add_child(guide)
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_row.add_child(right)
	_save_panel = VBoxContainer.new()
	right.add_child(_save_panel)
	var heading := label("Uložené pozice" if Loc.language == "cs" else "Saved games", 28)
	heading.add_theme_color_override("font_color", UiTheme.ACCENT)
	_save_panel.add_child(heading)
	_slots_box = VBoxContainer.new()
	_slots_box.add_theme_constant_override("separation", 10)
	_save_panel.add_child(_slots_box)
	for slot in [1, 2, 3, GameState.current_autosave_slot()]:
		_add_slot(slot)
	_status = label("")
	_save_panel.add_child(_status)
	settings_panel = SettingsPanel.new()
	settings_panel.visible = false
	settings_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_child(settings_panel)
	keyboard_panel = VBoxContainer.new()
	keyboard_panel.hide()
	right.add_child(keyboard_panel)
	var keyboard_heading := label(Loc.t("ui.keyboard"), 32)
	keyboard_heading.add_theme_color_override("font_color", UiTheme.ACCENT)
	keyboard_panel.add_child(keyboard_heading)
	_keyboard = KeyboardSettings.new()
	keyboard_panel.add_child(_keyboard)
	_keyboard.close_requested.connect(_toggle_keyboard)


func _ready() -> void:
	super()
	resized.connect(_fit_panel)
	_fit_panel()


func _fit_panel() -> void:
	var viewport_size := get_viewport_rect().size
	var compact := viewport_size.x < 850.0 or viewport_size.aspect() < 1.25
	_row.vertical = compact
	_keyboard.list_min_height = 300.0 if compact else 540.0
	var target := Vector2(640.0, 680.0) if compact else win_size
	var usable := (viewport_size - Vector2(36.0, 36.0)).max(Vector2.ONE)
	var factor := minf(usable.x / target.x, usable.y / target.y)
	panel.pivot_offset = target / 2.0
	panel.scale = Vector2.ONE * factor
	Hud.place(panel, Control.PRESET_CENTER, -target / 2.0, target)


func _toggle_settings() -> void:
	_cancel_save_name(false)
	keyboard_panel.hide()
	settings_panel.visible = not settings_panel.visible
	_save_panel.visible = not settings_panel.visible
	_mark_section()
	if settings_panel.visible:
		await get_tree().process_frame
		if _row.vertical:
			_scroll.ensure_control_visible(settings_panel)
		else:
			_scroll.scroll_vertical = 0


func _toggle_keyboard() -> void:
	_cancel_save_name(false)
	settings_panel.hide()
	keyboard_panel.visible = not keyboard_panel.visible
	_save_panel.visible = not keyboard_panel.visible
	_mark_section()
	if keyboard_panel.visible and _row.vertical:
		await get_tree().process_frame
		_scroll.scroll_vertical = roundi(_row.get_child(1).position.y)


## Zvýrazní tlačítko právě otevřené sekce (Nastavení / Ovládání).
func _mark_section() -> void:
	settings_button.set_pressed_no_signal(settings_panel.visible)
	keyboard_button.set_pressed_no_signal(keyboard_panel.visible)


func _on_open() -> void:
	_cancel_save_name(false)
	for slot in _slots:
		var info := GameState.save_slot_info(slot)
		var row: Dictionary = _slots[slot]
		row.status.text = GameState.save_status_from_info(info)
		row.load_button.disabled = not info.exists or info.damaged
		row.heading.text = row.title if slot <= 0 or info.save_name.is_empty() else row.title + " · " + info.save_name
		if info.exists and not info.damaged:
			row.heading.text += " · " + GameState.coding_language_label(info.coding_language)


func _add_slot(slot: int) -> void:
	# D-193: každá pozice jako čistá karta – vlevo název a čas, vpravo akce
	var card := PanelContainer.new()
	card.name = "SaveCard%d" % slot
	card.add_theme_stylebox_override("panel", UiTheme.section_style())
	_slots_box.add_child(card)
	var group := VBoxContainer.new()
	card.add_child(group)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 12)
	group.add_child(top)
	var info := VBoxContainer.new()
	info.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	top.add_child(info)
	var title := ("Slot %d" % slot) if slot > 0 else ("Automatické uložení" if Loc.language == "cs" else "Autosave")
	var heading := label(title)
	heading.add_theme_color_override("font_color", UiTheme.ACCENT)
	info.add_child(heading)
	var timestamp := label("", 17)
	timestamp.add_theme_color_override("font_color", UiTheme.DIM)
	info.add_child(timestamp)
	var h := HBoxContainer.new()
	h.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	top.add_child(h)
	var row := {"heading": heading, "title": title, "status": timestamp, "actions": h}
	if slot > 0:
		var s := Button.new()
		s.text = Loc.t("ui.save")
		s.pressed.connect(_begin_save_name.bind(slot))
		h.add_child(s)
		row.save_button = s
		_build_name_editor(group, row, slot)
	var load_button := Button.new()
	load_button.text = Loc.t("ui.load")
	load_button.pressed.connect(func():
		if GameState.load_game(slot):
			close()
		else:
			_on_open()
			_status.text = "Pozici se nepodařilo načíst." if Loc.language == "cs" else "Could not load the game.")
	h.add_child(load_button)
	row.load_button = load_button
	_slots[slot] = row


func _build_name_editor(group: VBoxContainer, row: Dictionary, slot: int) -> void:
	var editor := VBoxContainer.new()
	editor.hide()
	group.add_child(editor)
	var field := LineEdit.new()
	field.placeholder_text = Loc.t("ui.save_name")
	field.tooltip_text = field.placeholder_text
	field.max_length = GameState.SAVE_NAME_LENGTH
	field.clear_button_enabled = true
	field.text_submitted.connect(func(_text): _save_slot(slot))
	editor.add_child(field)
	var actions := HBoxContainer.new()
	editor.add_child(actions)
	var confirm := Button.new()
	confirm.text = Loc.t("ui.save")
	confirm.pressed.connect(_save_slot.bind(slot))
	actions.add_child(confirm)
	var cancel := Button.new()
	cancel.text = Loc.t("ui.save_cancel")
	cancel.pressed.connect(_cancel_save_name)
	actions.add_child(cancel)
	row.editor = editor
	row.field = field


func _begin_save_name(slot: int) -> void:
	_cancel_save_name(false)
	_editing_slot = slot
	var row: Dictionary = _slots[slot]
	row.field.text = GameState.save_slot_info(slot).save_name
	row.actions.hide()
	row.editor.show()
	row.field.grab_focus()
	row.field.select_all()


func _cancel_save_name(restore_focus := true) -> void:
	if _editing_slot == 0:
		return
	var row: Dictionary = _slots[_editing_slot]
	_editing_slot = 0
	row.editor.hide()
	row.actions.show()
	if restore_focus:
		row.save_button.grab_focus()


func _input(event: InputEvent) -> void:
	if visible and _editing_slot != 0 and (event.is_action_pressed("pause") or (event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE)):
		_cancel_save_name()
		get_viewport().set_input_as_handled()
		return
	super(event)


func _save_slot(slot: int) -> void:
	if _editing_slot != slot:
		return
	var field: LineEdit = _slots[slot].field
	if GameState.save_game(slot, field.text):
		_status.text = Loc.t("ui.saved")
		_cancel_save_name()
		_on_open()
	else:
		_status.text = "Pozici se nepodařilo uložit." if Loc.language == "cs" else "Could not save the game."

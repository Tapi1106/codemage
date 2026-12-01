class_name KeyboardSettings
extends Window
## Změna hlavní klávesy. Alternativní klávesy a gamepad zůstávají dostupné.

const LABELS := {
	"move_left": ["Pohyb vlevo", "Move left"],
	"move_right": ["Pohyb vpravo", "Move right"],
	"move_up": ["Pohyb nahoru", "Move up"],
	"move_down": ["Pohyb dolů", "Move down"],
	"dash": ["Úskok", "Dash"],
	"interact": ["Interakce", "Interact"],
	"hack": ["Hackování kouzla", "Hack spell"],
	"cast_1": ["Kouzlo 1", "Spell 1"],
	"cast_2": ["Kouzlo 2", "Spell 2"],
	"cast_3": ["Kouzlo 3", "Spell 3"],
	"cast_4": ["Kouzlo 4", "Spell 4"],
	"pause": ["Pauza", "Pause"],
	"quest_log": ["Deník", "Journal"],
	"guide_book": ["Příručka", "Guidebook"],
	"inventory": ["Inventář", "Inventory"],
	"character_stats": ["Statistiky postavy", "Character stats"],
	"knowledge": ["Strom Znalostí", "Knowledge tree"],
	"skills": ["Strom dovedností", "Skill tree"],
	"toggle_map": ["Mapa", "Map"],
}

var _buttons: Dictionary = {}
var _status: Label
var _capturing := ""


static func open_from(parent: Node) -> void:
	var dialog := KeyboardSettings.new()
	parent.add_child(dialog)
	var available := parent.get_viewport().get_visible_rect().size - Vector2(48.0, 64.0)
	dialog.popup_centered(Vector2i(available * Vector2(0.82, 0.88)))


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	title = Loc.t("ui.keyboard")
	transient = true
	exclusive = true
	unresizable = true
	theme = UiTheme.get_theme()
	close_requested.connect(queue_free)
	window_input.connect(_capture_key)

	var frame := PanelContainer.new()
	frame.add_theme_stylebox_override("panel", UiTheme.wood_style())
	add_child(frame)
	frame.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	var body := VBoxContainer.new()
	frame.add_child(body)
	var list := ScrollContainer.new()
	list.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	list.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_SHOW_ALWAYS
	list.size_flags_vertical = Control.SIZE_EXPAND_FILL
	list.follow_focus = true
	body.add_child(list)
	var rows := VBoxContainer.new()
	rows.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_child(rows)
	for action in LABELS:
		var row := HBoxContainer.new()
		rows.add_child(row)
		var label := Label.new()
		label.text = _name_for(action)
		label.add_theme_font_size_override("font_size", 33)
		label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		row.add_child(label)
		var button := Button.new()
		button.custom_minimum_size = Vector2(185, 48)
		button.pressed.connect(_begin_capture.bind(action))
		row.add_child(button)
		_buttons[action] = button
	_status = Label.new()
	_status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	body.add_child(_status)
	var footer := HBoxContainer.new()
	body.add_child(footer)
	var reset := Button.new()
	reset.text = Loc.t("ui.keyboard_reset")
	reset.pressed.connect(_reset)
	footer.add_child(reset)
	var done := Button.new()
	done.text = Loc.t("ui.credits_close")
	done.pressed.connect(queue_free)
	footer.add_child(done)
	_refresh()


func _name_for(action: String) -> String:
	return LABELS.get(action, [action, action])[0 if Loc.language == "cs" else 1]


func _refresh() -> void:
	for action in _buttons:
		_buttons[action].text = Controls.key_caption(action)
	_status.text = Loc.t("ui.keyboard_help")


func _begin_capture(action: String) -> void:
	_refresh()
	_capturing = action
	_buttons[action].text = "…"
	_status.text = Loc.t("ui.keyboard_press") % _name_for(action)


func _capture_key(event: InputEvent) -> void:
	if _capturing.is_empty():
		if event.is_action_pressed("ui_cancel"):
			set_input_as_handled()
			queue_free()
		return
	if not event.is_pressed() or event.is_echo():
		return
	var key := KEY_NONE
	if event is InputEventKey:
		key = event.physical_keycode
	elif event is InputEventMouseButton and _capturing.begins_with("cast_"):
		key = -int(event.button_index)
	if key == KEY_NONE:
		return
	set_input_as_handled()
	var action := _capturing
	_capturing = ""
	if key == KEY_ESCAPE:
		_refresh()
		return
	var conflict := Controls.conflicting_action(action, key)
	if not conflict.is_empty():
		_refresh()
		_status.text = Loc.t("ui.keyboard_conflict") % _name_for(conflict)
		return
	Settings.keyboard_overrides[action] = key
	Settings.apply()
	Settings.save_settings()
	_refresh()


func _reset() -> void:
	_capturing = ""
	Settings.keyboard_overrides = {}
	Settings.apply()
	Settings.save_settings()
	_refresh()
